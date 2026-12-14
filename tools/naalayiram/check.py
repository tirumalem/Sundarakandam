#!/usr/bin/env python3
"""Check naalayiram/data/<work>.json before building.

Reports, for each work:
  - pāsuram count against naalayiram/works.json
  - lines: acharya.org, prapatti.com Roman and Tamil must have the same number of lines
  - where prapatti.com's lines were joined to match acharya.org (pp_joined)
  - letters left over after conversion that are not Kannada / Devanagari / plain English
  - words that differ between the two sites by sound and are not in naalayiram/variants.json
    (most are sandhi spellings such as enRu orukAl / enṟoru kāl; real two readings go in variants.json)

Usage: python3 tools/naalayiram/check.py [work ...]      exit code 1 if there are errors"""
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import ac_skel, pp_skel
from convert import devanagari, english, from_acharya, from_prapatti, kannada

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NDIR = os.path.join(ROOT, 'naalayiram')
WORKS = json.load(open(os.path.join(NDIR, 'works.json'), encoding='utf-8'))
VARIANTS = json.load(open(os.path.join(NDIR, 'variants.json'), encoding='utf-8'))
TAG = re.compile(r'<[^>]+>')
OK = {
    'kan': re.compile(r'[ಀ-೿ !?.,\'’]'),
    'dev': re.compile(r'[ऀ-ॿ !?.,\'’]'),
    'en': re.compile(r'[a-z !?.,\'’]'),
}


def main(names):
    errors = 0
    for w in WORKS:
        path = os.path.join(NDIR, 'data', w['work'] + '.json')
        if (names and w['work'] not in names) or not os.path.exists(path):
            continue
        d = json.load(open(path, encoding='utf-8'))
        pas = d['pasurams']
        print(f"== {w['work']}: {len(pas)} pāsurams (expected {w['count']}), {len(d['taniyans'])} taniyans")
        if len(pas) != w['count']:
            print('  ERROR count'); errors += 1
        for p in pas:
            n = p['n']
            if not len(p['ac']) == len(p['pp']) == len(p['ta']):
                print(f'  ERROR {n}: lines ac {len(p["ac"])} pp {len(p["pp"])} ta {len(p["ta"])}'); errors += 1
            if p.get('pp_joined'):
                print(f'  note {n}: prapatti.com lines joined to match acharya.org at line {p["pp_joined"]}')
            for k, line in enumerate(p['ac']):
                for key, txt in (('kan', kannada(from_acharya(line))), ('dev', devanagari(from_acharya(line))),
                                 ('en', english(from_acharya(line)))):
                    bad = {c for c in TAG.sub('', txt) if not OK[key].match(c)}
                    if bad:
                        print(f'  ERROR {n}.{k + 1} acharya {key}: {"".join(sorted(bad))}'); errors += 1
            for k, line in enumerate(p['pp']):
                for key, txt in (('kan', kannada(from_prapatti(line), True)), ('en', english(from_prapatti(line), True))):
                    bad = {c for c in TAG.sub('', txt) if not OK[key].match(c)}
                    if bad:
                        print(f'  ERROR {n}.{k + 1} prapatti {key}: {"".join(sorted(bad))}'); errors += 1
            listed = [v for v in VARIANTS if v['work'] == w['work'] and v['n'] == n]
            a, b = ' '.join(p['ac']), ' '.join(p['pp'])
            for v in listed:
                a, b = a.replace(v['ac'], ''), b.replace(v['pp'], '')
            sa, sb = ac_skel(a), pp_skel(b)
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_opcodes():
                if op == 'equal':
                    continue
                # dropped or added u / y / v between words is sandhi spelling, not a different word
                if {sa[i1:i2], sb[j1:j2]} <= {'', 'u', 'y', 'v'} or (op == 'replace' and {sa[i1:i2], sb[j1:j2]} in
                                                                       ({'l', 'r'}, {'m', 'n'}, {'p', 'v'})):
                    continue
                print(f'  look {n}: acharya …{sa[max(0, i1 - 8):i2 + 8]}… prapatti …{sb[max(0, j1 - 8):j2 + 8]}…')
    print('errors:', errors)
    return errors


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1:]) else 0)
