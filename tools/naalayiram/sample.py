#!/usr/bin/env python3
"""Write a Markdown sample showing how one pāsuram becomes easy Kannada, rule by rule.

Usage: python3 tools/naalayiram/sample.py <work> <pāsuram> [more pāsurams] > file.md"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from convert import DOUBLE, english, from_acharya, from_prapatti, join_words, kannada, tamil_join
from build import VARIANTS, line_mode

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def plain(h):
    """Colour spans as Markdown: **bold** for ழ / ற, _italic_ for joined letters."""
    h = re.sub(r'<span class="(zh|r)">(.*?)</span>', r'**\2**', h)
    h = re.sub(r'<span class="j">(.*?)</span>', r'_\1_', h)
    h = re.sub(r'<span class="or">(.*?)</span>', r'*\1*', h)
    return re.sub(r'<[^>]+>', '', h)


def rules(sound):
    """Which rules changed this line, in words."""
    out = []
    for w, joined in join_words(sound):
        if joined:
            out.append(f'join {DOUBLE.match(w).group()}… to the word before')
    if 'ḻ' in sound:
        out.append('ழ → ಯ (red)')
    if re.search(r'nṟ', sound):
        out.append('ன்ற → ನ್ರ (blue)')
    if re.search(r'(?<![nṟ])ṟ(?!ṟ)', sound):
        out.append('ற → ರ (blue)')
    if 'ṟṟ' in sound:
        out.append('ற்ற → ಟ್ರ')
    if re.search(r'ṅ[kg]|ñ[cj]|ṇ[ṭḍ]|n[td]|m[pb]|m(\s|$)', sound):
        out.append('nasal before its stop, and final m → ಂ')
    return '; '.join(dict.fromkeys(out)) or '—'


def main(work, nums):
    d = json.load(open(os.path.join(ROOT, 'naalayiram', 'data', work + '.json'), encoding='utf-8'))
    print(f'# {d["name_en"]} ({d["name_kn"]}): how the easy Kannada is made\n')
    print('Made by `python3 tools/naalayiram/sample.py ' + work + ' ' + ' '.join(map(str, nums)) + '`. '
          'Every line here is produced by the rules in `tools/naalayiram/convert.py`; nothing is typed by hand.\n')
    print('Steps for each line:\n')
    print('1. Take the prapatti.com Roman (IAST) line. Its letters: z = ழ, ḻ = ள, ṟ = ற, ṭr = ற்ற.')
    print('2. Write it in the "sound form" (one letter per Tamil sound): z → ḻ, ḻ → ḷ, ṭr → ṟṟ.')
    print('3. Join a word that starts with a doubled consonant (kk, cc, tt, pp) to the word before (green).')
    print('4. Write each sound with its Kannada letter. ழ → ಯ (red), ற → ರ (blue), ன்ற → ನ್ರ, ற்ற → ಟ್ರ, '
          'ள → ಳ, a nasal before a stop of its own class and a final m → ಂ.')
    print('5. The English line comes from the same sound form (aa ee oo, th dh, zh red, r blue), '
          'so Kannada and English always match.')
    print('6. Full split (the page default, as on the Sundarakandam page): cut long words into chunks where '
          'acharya.org has a word break. No letter changes: a cut never falls inside a written letter, so the '
          'consonant before a vowel goes with that vowel (as पुन रेव, not पुनर् एव), and a doubled consonant '
          'is shared half and half (vidattinuk kanungi). Middle way: the words as prapatti.com writes them, '
          'joined as in step 3.\n')
    print('In the Kannada column **bold** = coloured letter (ಯ for ழ, ರ for ற) and _italic_ = joined letters '
          '(green on the page).\n')
    for n in nums:
        p = d['pasurams'][n - 1]
        p['variants'] = [v for v in VARIANTS if v['work'] == work and v['n'] == p['n']]
        print(f'## Pāsuram {n}' + (' (chanted twice)' if p['twice'] else '') + '\n')
        print('| # | prapatti.com IAST | Tamil | Kannada | English | Rules used |')
        print('|---|---|---|---|---|---|')
        for k, (pp, ta) in enumerate(zip(p['pp'], p['ta'])):
            s = from_prapatti(pp)
            print(f'| {k + 1} | {pp} | {plain(tamil_join(ta))} | {plain(kannada(s, True))} | '
                  f'{plain(english(s, True))} | {rules(s)} |')
            if p['half_after'] == k + 1:
                print('| | *half-verse gap* | | | | |')
        print()
        print('Full split and Middle way, as the page shows them (two readings in the orange "or" form):\n')
        print('| # | Tamil, Full split | Kannada, Full split | Kannada, Middle way | English, Full split |')
        print('|---|---|---|---|---|')
        for k in range(len(p['pp'])):
            row = [plain(line_mode('prapatti', key, p, k, mode))
                   for key, mode in (('tam', 'full'), ('kan', 'full'), ('kan', 'mid'), ('simp', 'full'))]
            print(f'| {k + 1} | ' + ' | '.join(row) + ' |')
        print()
        print('The same pāsuram from the acharya.org letters (its own word split, no joining):\n')
        print('| # | acharya.org | Kannada | English |')
        print('|---|---|---|---|')
        for k, ac in enumerate(p['ac']):
            s = from_acharya(ac)
            print(f'| {k + 1} | {ac} | {plain(kannada(s))} | {plain(english(s))} |')
        print()


if __name__ == '__main__':
    main(sys.argv[1], [int(x) for x in sys.argv[2:]])
