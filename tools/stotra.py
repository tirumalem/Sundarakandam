#!/usr/bin/env python3
"""Turn a stotra source file written in IAST into a part file for tools/build.py.

  python3 tools/stotra.py data/vsn/part-03.txt [...]     writes data/vsn/part-03.json

Used for the texts taken from prapatti.com IAST PDFs (Vishnu Sahasranamam, the Ramayana
parayana slokas). The .txt file is the one you edit; the .json is made from it.

Source format (UTF-8). Header lines, then one block per verse:

  n: 3                            part number
  name: dhyānam                   part name in IAST (shown in Devanagari)
  t: Meditation verses            part name in English
  source: https://...             where the text comes from

  @ 5  h=śrībhīṣma uvāca  m=upajati
  jagat_prabhuṃ deva_deva/manantaṃ puruṣo_ttamam / ...
  s: jagat-prabhum deva-devam anantam puruṣa-uttamam // ...
  me: English meaning
  mk: Kannada meaning

The "@" line starts a verse: its number as printed ("-" if the source prints none), then
optional h= (a speaker line such as "yudhiṣṭhira uvāca", shown above the verse) and m= (metre).
The next line holds the padas, separated by "/": " / " where the printed text has a space at
the pada end, "/" with no spaces where a printed word runs on into the next pada.
Inside a pada, a space is a printed space and "_" is a chanting break inside a printed word.
Two padas make one printed line of the original (o); the dandas are added here.
"s:" is the sandhi vibhajanam, one printed line per "//". Long vowels e/o may be written e or ē, o or ō;
ḻ (as prapatti.com prints it) and ḷ both give ळ; ' or ’ is the avagraha.

Header "lang: awadhi" (Hanuman Chalisa): a vowel + U+0310 is a nasal vowel (tihu̐, mohi̐), ḍ̣ and ḍ̣h
are ड़ and ढ़, and "·" keeps two vowels apart (barana·u̐, बरनउँ). The Devanagari follows the
prapatti.com Devanagari PDF (अंजनि, संत, मोहिं) and the English follows its IAST PDF (añjani, santa,
mohi̐). "s:" may be left out; it is then made from the padas.

Header "mode: prose" (the gadyams and the lists of names): a verse may have many text lines, each shown
as one chanting line. A line ends in "," where the print has a star (⋆), in "|" or "||" where it has a
danda, or in nothing when the phrase goes on in the next line. "_" is a chanting break, and "=" is a
break at a sandhi, which the Middle way joins again. There is no "s:".
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iast import iast

VOW = [('ai', 'ऐ', 'ै'), ('au', 'औ', 'ौ'), ('ā', 'आ', 'ा'), ('ī', 'ई', 'ी'), ('ū', 'ऊ', 'ू'),
       ('ṝ', 'ॠ', 'ॄ'), ('ṛ', 'ऋ', 'ृ'), ('ē', 'ए', 'े'), ('ō', 'ओ', 'ो'), ('e', 'ए', 'े'),
       ('o', 'ओ', 'ो'), ('a', 'अ', ''), ('i', 'इ', 'ि'), ('u', 'उ', 'ु')]
CON = [('ḍ̣h', 'ढ़'), ('ḍ̣', 'ड़'), ('kh', 'ख'), ('gh', 'घ'), ('ch', 'छ'), ('jh', 'झ'), ('ṭh', 'ठ'), ('ḍh', 'ढ'), ('th', 'थ'),
       ('dh', 'ध'), ('ph', 'फ'), ('bh', 'भ'), ('k', 'क'), ('g', 'ग'), ('ṅ', 'ङ'), ('c', 'च'),
       ('j', 'ज'), ('ñ', 'ञ'), ('ṭ', 'ट'), ('ḍ', 'ड'), ('ṇ', 'ण'), ('t', 'त'), ('d', 'द'),
       ('n', 'न'), ('p', 'प'), ('b', 'ब'), ('m', 'म'), ('y', 'य'), ('r', 'र'), ('l', 'ल'),
       ('v', 'व'), ('ś', 'श'), ('ṣ', 'ष'), ('s', 'स'), ('h', 'ह'), ('ḻ', 'ळ')]
OTHER = {'ṃ': 'ं', 'ṁ': 'ं', 'ḥ': 'ः', "'": 'ऽ', '’': 'ऽ', '-': '-', '_': '_', '̐': 'ँ', '·': ''}


def deva(t):
    """IAST (prapatti.com style allowed) -> Devanagari. Spaces, '_' and '-' are kept."""
    t = t.replace('ḷ', 'ḻ')  # ळ; the vowel ऌ (only in kḷpta) is handled below
    out, i, after_con = [], 0, False
    while i < len(t):
        if t[i] == 'ḻ' and after_con:          # क्लृप्त: vowel ḷ after a consonant
            out[-1] = out[-1][:-1] + 'ॢ'; after_con = False; i += 1; continue
        for k, c in CON:
            if t.startswith(k, i):
                if after_con:
                    pass
                out.append(c + '्'); after_con = True; i += len(k); break
        else:
            for k, ind, sign in VOW:
                if t.startswith(k, i):
                    if after_con:
                        out[-1] = out[-1][:-1] + sign
                    else:
                        out.append(ind)
                    after_con = False; i += len(k); break
            else:
                ch = t[i]
                if ch not in OTHER and not ch.isspace():
                    raise ValueError(f'unknown letter {ch!r} in {t!r}')
                out.append(OTHER.get(ch, ch)); after_con = False; i += 1
    return ''.join(out)


def awadhi(t):
    """Nasals the way the Devanagari PDF prints them: a class nasal is an anusvara (except ण्),
    and a candrabindu over a vowel sign that rises above the line is printed as an anusvara."""
    t = re.sub('[ङञ]्(?=[क-ञ])|न्(?=[त-ध])', 'ं', t)
    return re.sub('(?<=[िीेैोौई])ँ', 'ं', t)


DIG = str.maketrans('0123456789', '०१२३४५६७८९')


def parse(path):
    head, verses, cur = {}, [], None
    for raw in open(path, encoding='utf-8'):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('@'):
            m = re.match(r'@\s*(\S+)(.*)$', line)
            cur = {'num': m.group(1), 'opt': dict(re.findall(r'(\w)=([^=]+?)(?=\s+\w=|$)', m.group(2).strip()))}
            verses.append(cur)
            continue
        key, sep, val = line.partition(':')
        if cur is None:
            head[key.strip()] = val.strip()
        elif sep and key in ('s', 'me', 'mk'):
            cur[key] = val.strip()
        else:
            if head.get('mode') == 'prose':
                cur.setdefault('lines', []).append(line)
                continue
            if 'p' in cur:
                raise ValueError(f'{path}: two pada lines in verse {cur["num"]}: {line}')
            cur['p'] = line
    return head, verses


def build_verse(v, path, lang=''):
    raw = v['p']
    dv = (lambda t: awadhi(deva(t))) if lang == 'awadhi' else deva
    padas, joins = [], []
    for m in re.finditer(r'([^/]+)(/|$)', raw):
        txt = m.group(1)
        padas.append(txt.strip())
        joins.append(txt.endswith(' ') or txt == '')
    # joins[k] is True when pada k ends with a printed space (" / ")
    if len(padas) % 2:
        raise ValueError(f'{path} verse {v["num"]}: odd number of padas ({len(padas)})')
    h = len(padas) // 2
    o, d, e = [], [], []
    for k in range(h):
        a, b = padas[2 * k], padas[2 * k + 1]
        line = dv(a.replace('_', '') + (' ' if joins[2 * k] else '') + b.replace('_', ''))
        last = k == h - 1
        if last:
            line += ' ॥' + (f' {v["num"].translate(DIG)} ॥' if v['num'] != '-' else '')
        else:
            line += ' ।'
        o.append(line)
        for j, p in enumerate((a, b)):
            chunk = dv(p.replace('_', ' '))
            end = '' if j == 0 else (' ॥' if last else ' ।')
            d.append(chunk + end)
            lat = p.replace('_', ' ').replace('·', '') if lang == 'awadhi' else iast(chunk)
            e.append(lat + end.replace('॥', '||').replace('।', '|'))
    if lang == 'awadhi' and 's' not in v:
        v['s'] = ' // '.join(f'{padas[2 * k]} {padas[2 * k + 1]}'.replace('_', '-') for k in range(h))
    sl = [x.strip() for x in v.get('s', '').split('//')]
    if len(sl) != h:
        raise ValueError(f'{path} verse {v["num"]}: "s" has {len(sl)} lines, padas make {h}')
    s = [dv(x) + (' ॥' if k == h - 1 else ' ।') for k, x in enumerate(sl)]
    out = {'o': o, 'd': d, 'e': e, 's': s, 'me': v.get('me', ''), 'mk': v.get('mk', '')}
    # vn: the number the page shows, as printed; "" for a line the source leaves unnumbered.
    out['vn'] = int(v['num']) if v['num'] != '-' else ''
    if 'h' in v['opt']:
        out['h'] = deva(v['opt']['h'].strip())
    if 'm' in v['opt']:
        out['m'] = v['opt']['m'].strip()
    return out


def build_prose(v, path):
    """One section of a prose text: d/e are whole lines (not pairs of padas); k marks the Middle way."""
    o, d, e, k, cur = [], [], [], [], ''
    for line in v['lines']:
        m = re.match(r'(.*?)\s*(,|\|\||\||)$', line)
        body, end = m.group(1), m.group(2)
        danda = {'||': ' ॥', '|': ' ।'}.get(end, end)
        chunk = deva(re.sub('[_=]', ' ', body))
        d.append(chunk + danda)
        e.append(iast(chunk) + (' ' + end if '|' in end else end))
        k.append(re.sub('[^ _=]', '', body).replace('=', '0').replace('_', '1').replace(' ', '1'))
        cur += ('' if not cur else ' ') + deva(re.sub('[_=]', '', body)) + {',': ' ⋆'}.get(end, danda)
        if '|' in end:
            o.append(cur); cur = ''
    if cur:
        o.append(cur.removesuffix(' ⋆'))
    out = {'o': o, 'd': d, 'e': e, 's': [], 'k': k, 'me': v.get('me', ''), 'mk': v.get('mk', ''),
           'vn': int(v['num']) if v['num'] != '-' else ''}
    if 'h' in v['opt']:
        out['h'] = deva(v['opt']['h'].strip())
    return out


def convert(path):
    head, verses = parse(path)
    part = {'n': int(head['n']), 'name': deva(head['name']), 't': head.get('t', ''),
            'source': head.get('source', ''), 'complete': True,
            'verses': [build_prose(v, path) if head.get('mode') == 'prose'
                       else build_verse(v, path, head.get('lang', '')) for v in verses]}
    part['total'] = len(part['verses'])
    out = path[:-4] + '.json'
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(part, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(f'{os.path.relpath(out)}: {len(part["verses"])} verses')


if __name__ == '__main__':
    for p in sys.argv[1:]:
        convert(p)
