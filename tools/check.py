#!/usr/bin/env python3
"""Check sarga data files.  Usage: python3 tools/check.py [data/sarga-NN.json ...]
Errors (exit 1): missing fields, wrong line counts, misplaced dandas, letters changed by the chanting split.
A verse may have 1-3 half-lines as printed (2, 4 or 6 padas); "d" and "e" then have twice as many padas.
Warnings: padas that are not 8 syllables (the Ramayana has a few real exceptions)."""
import json, re, sys, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONS = set(chr(c) for c in range(0x915, 0x93A)) | set(chr(c) for c in range(0x958, 0x960))
VOWEL = set(chr(c) for c in range(0x904, 0x915)) | {'ॠ', 'ॡ'}
SIGN = set(chr(c) for c in range(0x93E, 0x94D)) | {'ॢ', 'ॣ'}
VIRAMA = '्'

JOIN = {'अ': '', 'आ': 'ा', 'इ': 'ि', 'ई': 'ी', 'उ': 'ु', 'ऊ': 'ू', 'ऋ': 'ृ', 'ॠ': 'ॄ',
        'ए': 'े', 'ऐ': 'ै', 'ओ': 'ो', 'औ': 'ौ'}

def letters(t):
    t = re.sub(r'[\s,।॥|0-9०-९‌‍.]', '', t)
    # "धीमान् उरसा" (split at a pada end) is the same letters as "धीमानुरसा"
    return re.sub('्([' + ''.join(JOIN) + '])', lambda m: JOIN[m.group(1)], t)

def syllables(t):
    n, chars = 0, [c for c in t if c not in ' ,।॥']
    for i, c in enumerate(chars):
        if c in VOWEL:
            n += 1
        elif c in CONS:
            nxt = chars[i + 1] if i + 1 < len(chars) else ''
            if nxt != VIRAMA:
                n += 1
    return n

def check(path):
    err, warn = [], []
    sg = json.load(open(path, encoding='utf-8'))
    for k in ('n', 'name', 'verses'):
        if k not in sg:
            err.append(f'missing "{k}"')
    numbered = 0  # stotra parts carry unnumbered lines (refrains); count only numbered verses
    for i, v in enumerate(sg.get('verses', []), 1):
        tag = f'{sg.get("n")}.{i}'
        # A verse has 1, 2 or 3 half-lines as printed (2, 4 or 6 padas); 2 is the usual.
        o = v.get('o')
        h = len(o) if isinstance(o, list) and 1 <= len(o) <= 3 else 2
        if h != 2:
            warn.append(f'{tag}: {h} half-lines ({2 * h} padas); keep only if the source prints it so')
        for k, ln in (('o', h), ('d', 2 * h), ('e', 2 * h), ('s', h)):
            if not isinstance(v.get(k), list) or len(v[k]) != ln:
                err.append(f'{tag}: "{k}" must be a list of {ln} lines')
        if not (err and err[-1].startswith(tag)):
            for k, mid, end in (('d', '।', '॥'), ('e', '|', '||')):
                for p, pada in enumerate(v[k], 1):
                    t = pada.rstrip()
                    want = end if p == 2 * h else (mid if p % 2 == 0 else '')
                    got = t.split()[-1] if t.split() and t.split()[-1] in ('।', '॥', '|', '||') else ''
                    if got != want:
                        err.append(f'{tag}: "{k}" pada {p} should end with {want!r}, not {got!r}')
        for k in ('me', 'mk'):
            if not str(v.get(k, '')).strip():
                err.append(f'{tag}: "{k}" (meaning) is empty')
        if err and err[-1].startswith(tag):
            continue
        if letters(''.join(v['o'])) != letters(''.join(v['d'])):
            err.append(f'{tag}: chanting split changes letters\n   o: {letters("".join(v["o"]))}\n   d: {letters("".join(v["d"]))}')
        m = re.search(r'॥\s*([०-९0-9]+)\s*॥', v['o'][-1])
        if m:
            num = int(m.group(1).translate(str.maketrans('०१२३४५६७८९', '0123456789')))
            numbered += 1
            if num != numbered:
                err.append(f'{tag}: original carries verse number {num}')
        for p, pada in enumerate(v['d'], 1):
            s = syllables(pada)
            if s != 8:
                warn.append(f'{tag} pada {p}: {s} syllables ({pada})')
    return sg, err, warn

def main():
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, 'data', 'sarga-*.json')))
    bad = False
    for f in files:
        sg, err, warn = check(f)
        print(f'{os.path.basename(f)}: {len(sg.get("verses", []))} verses, {len(err)} errors, {len(warn)} metre warnings')
        for e in err:
            print('  ERROR', e)
        for w in warn:
            print('  warn ', w)
        bad |= bool(err)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
