#!/usr/bin/env python3
"""Read a Vedic text (data/vedic/SLUG/text.txt), taken from the prapatti.com PDFs, for the reader in tools/site.

Header lines (name, title, sub, what, pdf), then one block per mantra: "@ number" ("-" for the opening and closing
words), one line for each printed line, and the meanings "me:" and "mk:". A printed line is

  chanting line in IAST | the same words with the sandhi undone

The "|" is the printed danda; "||" is a printed double danda and "|3|" the printed number ॥ 3 ॥.
Svara marks are typed right after the vowel (or final consonant) they belong to, before ṃ or ḥ:
॒ anudatta (below), ॑ svarita (above), ᳚ long svarita (two strokes above).
"_" is a chanting break inside a printed word, "=" a break where sandhi joined two words (the Middle way joins it
again), and "~" keeps two consonants from forming one letter (शीर्‌षा). gṃ is the Yajurveda ग्ं.
"""
import re
from stotra import deva, DIG

SVARA = '॒॑᳚'
ZWNJ = '\u200c'


def dv(t):
    """IAST with svara marks -> Devanagari"""
    out = ''.join(x if x in SVARA + '~' else deva(x) if x else '' for x in re.split(f'([{SVARA}~])', t))
    # fonts join the svara to its letter only when it comes after the anusvara or visarga
    return re.sub(f'([{SVARA}])([ंः])', r'\2\1', out).replace('~', ZWNJ)


def kannada(t):
    """A printed Devanagari line as the prapatti.com Kannada PDF writes it: ಂ for a final म्, for a nasal before a
    consonant of its own class (not after the bracket of ओ(४)म्, where a font cannot draw it), for ङ् always and for म् before य (ಗ್ರಾಂಯಾಶ್ಚ)."""
    t = re.sub(r'(?<!\))म्(?=\s|$)|ङ्|ञ्(?=[च-झ])|ण्(?=[ट-ढ])|न्(?=[त-ध])|म्(?=[प-भय])', 'ं', t)
    t = re.sub(f'([{SVARA}])ं', r'ं\1', t)
    return ''.join(chr(ord(c) + 0x380) if 'ँ' <= c <= '्' or '०' <= c <= '९' else c for c in t)


def read(path):
    head, verses = {}, []
    for raw in open(path, encoding='utf-8'):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('@'):
            n = line[1:].strip()
            verses.append(dict(o=[], ko=[], d=[], e=[], s=[], k=[], me='', mk='', vn='' if n == '-' else int(n)))
            continue
        if not verses:
            k, v = line.split(':', 1)
            head[k] = v.strip()
            continue
        v = verses[-1]
        if line[:3] in ('me:', 'mk:'):
            v[line[:2]] = line[3:].strip()
            continue
        body, mark, split = re.fullmatch(r'(.*?)\s*(\|\d+\||\|\||\|)\s*(.*)', line).groups()
        num = mark.strip('|')
        end = ' ।' if mark == '|' else ' ॥'
        v['o'].append(dv(re.sub('[_=]', '', body)) + end + (f' {num.translate(DIG)} ॥' if num else ''))
        v['ko'].append(kannada(v['o'][-1]))
        chant = re.sub('[_=]', ' ', body)
        v['d'].append(dv(chant) + end)
        v['e'].append(chant.replace('~', '').replace('’', "'") + end.replace('॥', '||').replace('।', '|'))
        v['k'].append(re.sub('[^ _=]', '', body).replace('=', '0').replace('_', '1').replace(' ', '1'))
        v['s'].append(dv(split) + end)
    return head, verses
