#!/usr/bin/env python3
"""Read a Vedic text (data/vedic/SLUG/text.txt), taken from the prapatti.com PDFs, for the reader in tools/site.

Header lines (name, title, sub, what, pdf), then one block per mantra: "@ number" ("-" for the opening and closing
words and the summary lines), one line for each printed line, and the meanings "me:" and "mk:". "%part name" starts
a part (an anuvaka). A printed line is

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
    consonant of its own class (not after the bracket of ओ(४)म् or at the start of a line, where it has no letter to stand on), for ङ् always and for म् before य (ಗ್ರಾಂಯಾಶ್ಚ)."""
    t = re.sub(r'(?<![(){}\[\]\s])(?<!^)(?:म्(?=\s|$)|ङ्|ञ्(?=[च-झ])|ण्(?=[ट-ढ])|न्(?=[त-ध])|म्(?=[प-भय]))', 'ं', t)
    t = re.sub(f'([{SVARA}])ं', r'ं\1', t)
    return ''.join(chr(ord(c) + 0x380) if 'ँ' <= c <= '्' or '०' <= c <= '९' else c for c in t)


END = re.compile(r'\s*((?:\|\d+\||\|\||\|)(?:\s*[\])])?(?:\s*\|\d+\|)*)\s*$')     # the danda or number a line ends with


def danda(t):
    """| and || and |3| in a line -> the dandas as the Devanagari print has them"""
    t = re.sub(r'\|(\d+)\|', lambda m: f'॥ {m.group(1).translate(DIG)} ॥', t)
    return t.replace('||', '॥').replace('|', '।')


def read(path):
    """head and verses of one text. "%part name" lines start a part: head['parts'] lists the names and each verse has
    the part's number in 'pt'. A line is "chanting line | split" (see above) or "chanting line ¦ split", where the
    chanting line keeps the print's own dandas, whatever it ends with."""
    head, verses, parts = {}, [], []
    for raw in open(path, encoding='utf-8'):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('%part'):
            parts.append(line[5:].strip())
            continue
        if line.startswith('@'):
            n = line[1:].strip()
            verses.append(dict(o=[], ko=[], d=[], e=[], s=[], k=[], me='', mk='', vn='' if n == '-' else int(n),
                               pt=max(len(parts) - 1, 0)))
            continue
        if not verses:
            k, v = line.split(':', 1)
            head[k] = v.strip()
            continue
        v = verses[-1]
        if line[:3] in ('me:', 'mk:'):
            v[line[:2]] = line[3:].strip()
            continue
        if '¦' in line:
            body, split = (x.strip() for x in line.split('¦', 1))
            m = END.search(body)
            mark = m.group(1) if m else ''
            body = body[:m.start()] if m else body
        else:
            body, mark, split = re.fullmatch(r'(.*?)\s*(\|\d+\||\|\||\|)\s*(.*)', line).groups()
        full = f' {danda(mark)}' if mark else ''                  # the printed number only in the lines as printed
        plain = re.sub(r'(\|\|)(\s*\|\|)+', r'\1', re.sub(r'\|\d+\|', '||', mark))
        end = f' {danda(plain)}' if plain else ''
        chant = re.sub('[_=]', ' ', body)
        inner = lambda t: ''.join(x if re.match(r'[|]', x) else dv(x) for x in re.split(r'(\|\d+\||\|\||\|)', t))
        v['o'].append(danda(inner(re.sub('[_=]', '', body))) + full)
        v['ko'].append(kannada(v['o'][-1]))
        v['d'].append(danda(inner(chant)) + end)
        v['e'].append(chant.replace('~', '').replace('’', "'") + (f' {plain}' if plain else ''))
        v['k'].append(re.sub('[^ _=]', '', body).replace('=', '0').replace('_', '1').replace(' ', '1'))
        v['s'].append(dv(split) + end)
    head['parts'] = parts
    return head, verses
