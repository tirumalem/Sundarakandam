#!/usr/bin/env python3
"""Make naalayiram/data/printed/<work>.json: each pāsuram as its source prints it, unsplit.

Three texts, each with the source's own line breaks and words (see NAALAYIRAM-REPRODUCE.md):
  pp_ta  prapatti.com Tamil PDF (the lines of the page, with its ⋆ marks)
  pp_kn  prapatti.com Kannada PDF, decoded by knpdf.py. Kept only for pāsurams whose every line
         equals prapatti.com's Roman line written in Kannada by the rule in roman_kannada()
  ac_ta  acharya.org Tamil book, converted from its TAB font by actamil.py (with its * marks)

Sources (download them yourself, outside this repository):
  <src>/pp-tamil-<file>.pdf     https://www.prapatti.com/slokas/tamil/naalaayiram/<aazhvaar>/<file>.pdf
  <src>/pp-english-<file>.pdf   https://www.prapatti.com/slokas/english/naalaayiram/<aazhvaar>/<file>.pdf
  <src>/pp-kannada-<file>.pdf   https://www.prapatti.com/slokas/kannada/naalaayiram/<aazhvaar>/<file>.pdf
  <src>/ac-dp<book>-ta.pdf      https://acharya.org/bk/eb/dp/dp<book>-gr-ta.pdf

Each text is checked against another source (prapatti.com Tamil against the Tamil in data/<work>.json,
Kannada against the Roman PDF, acharya.org Tamil against prapatti.com Tamil). The report of the
checks is written to naalayiram/data/printed/check.txt.

Usage: python3 -I tools/naalayiram/printed.py <src folder> [work ...]   (needs pymupdf)"""
import difflib
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import VERSE_END, clean_pp, pp_items, pp_rows
import knpdf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NDIR = os.path.join(ROOT, 'naalayiram')
WORKS = json.load(open(os.path.join(NDIR, 'works.json'), encoding='utf-8'))


# ---------- prapatti.com: the lines of each pāsuram ----------

def pp_printed(path, tamil=False, L=None):
    """The pāsurams of a prapatti.com PDF as {'id', 'lines'}: the PDF's own lines, the ‡ and the
    number left out. A word broken with a hyphen at a line end is put back on the first line."""
    rows, _, ids = pp_rows(path, tamil, L=L, with_lines=True)
    _, pas = pp_items(rows)
    ends = [i for i, r in enumerate(rows) if VERSE_END.search(r)]
    assert len(ends) == len(pas), (path, len(ends), len(pas))
    out = []
    for p, end in zip(pas, ends):
        start = end - len(p['rows']) + 1
        lines, last = [], None
        for r, li in zip(p['rows'], ids[start:end + 1]):
            if li == last:
                lines[-1] += ' ' + r
            else:
                lines.append(r)
            last = li
        fixed = []
        for l in lines:
            l = ' '.join(l.split())
            if fixed and re.search(r'\S -$', fixed[-1]):         # 'pa -' / 'ḍai': one word
                first, _, rest = l.partition(' ')
                fixed[-1] = fixed[-1][:-2] + first
                l = rest
            if l:
                fixed.append(l)
        out.append({'id': p['id'], 'lines': [x.replace(' !', '!').replace(' ?', '?') for x in fixed]})
    return out


def pp_work(src, w, lang):
    f = w['pp_file'].split('/')[-1]
    path = os.path.join(src, f'pp-{lang}-{f}.pdf')
    L = None
    if lang == 'kannada':
        # the running heads of the Kannada PDFs carry the work's name before the decad
        # ('ಪೆರಿಯ ತಿರುಮೊೞಿ ೧೦.೧೦ – ತಿರುತ್ತಾಯ್'), so they are not taken for decad headings
        L = [l for l in knpdf.lines(path) if not re.search(r'\S [೦-೯]+(\.[೦-೯]+)* – ', l)]
    pas = pp_printed(path, lang == 'tamil', L)
    skip = tuple(d + '.' for d in w.get('pp_skip_decads', []))
    return [p for p in pas if not p['id'].startswith(skip)]


# ---------- prapatti.com Roman -> Kannada, to check the decoded Kannada ----------

KN_VOWEL = {'a': 'ಅ', 'ā': 'ಆ', 'i': 'ಇ', 'ī': 'ಈ', 'u': 'ಉ', 'ū': 'ಊ', 'ṛ': 'ಋ', 'ṝ': 'ೠ', 'e': 'ಎ', 'ē': 'ಏ',
            'ai': 'ಐ', 'o': 'ಒ', 'ō': 'ಓ', 'au': 'ಔ'}
KN_SIGN = {'a': '', 'ā': 'ಾ', 'i': 'ಿ', 'ī': 'ೀ', 'u': 'ು', 'ū': 'ೂ', 'ṛ': 'ೃ', 'ṝ': 'ೄ', 'e': 'ೆ', 'ē': 'ೇ',
           'ai': 'ೈ', 'o': 'ೊ', 'ō': 'ೋ', 'au': 'ೌ'}
KN_CONS = {'kh': 'ಖ', 'gh': 'ಘ', 'ch': 'ಛ', 'jh': 'ಝ', 'ṭh': 'ಠ', 'ḍh': 'ಢ', 'th': 'ಥ', 'dh': 'ಧ', 'ph': 'ಫ',
           'bh': 'ಭ', 'k': 'ಕ', 'g': 'ಗ', 'ṅ': 'ಙ', 'c': 'ಚ', 'j': 'ಜ', 'ñ': 'ಞ', 'ṭ': 'ಟ', 'ḍ': 'ಡ', 'ṇ': 'ಣ',
           't': 'ತ', 'd': 'ದ', 'n': 'ನ', 'p': 'ಪ', 'b': 'ಬ', 'm': 'ಮ', 'y': 'ಯ', 'r': 'ರ', 'l': 'ಲ', 'v': 'ವ',
           'ś': 'ಶ', 'ṣ': 'ಷ', 's': 'ಸ', 'h': 'ಹ', 'ḻ': 'ಳ', 'z': 'ೞ', 'ṟ': 'ಱ'}
KN_MARK = {'ṃ': 'ಂ', 'ḥ': 'ಃ'}
_RTOK = sorted(list(KN_VOWEL) + list(KN_CONS) + list(KN_MARK), key=len, reverse=True)


def roman_kannada(s):
    """prapatti.com's Roman letters written in Kannada, letter by letter (ḻ = ಳ, z = ೞ, ṟ = ಱ)."""
    s = unicodedata.normalize('NFC', s)
    out, i, prev_cons = [], 0, False
    while i < len(s):
        t = next((t for t in _RTOK if s.startswith(t, i)), None)
        if t is None:
            if prev_cons:
                out.append('್')
            out.append(s[i])
            prev_cons = False
            i += 1
            continue
        i += len(t)
        if t in KN_CONS:
            if prev_cons:
                out.append('್')
            out.append(KN_CONS[t])
            prev_cons = True
        elif t in KN_VOWEL:
            out.append(KN_SIGN[t] if prev_cons else KN_VOWEL[t])
            prev_cons = False
        else:
            if prev_cons:
                out.append('್')
            out.append(KN_MARK[t])
            prev_cons = False
    if prev_cons:
        out.append('್')
    return ''.join(out)


NASAL = {}
for _n, _cs in (('ಙ', 'ಕಖಗಘ'), ('ಞ', 'ಚಛಜಝ'), ('ಣ', 'ಟಠಡಢ'), ('ನ', 'ತಥದಧ'), ('ಮ', 'ಪಫಬಭ')):
    for _c in _cs:
        NASAL[_c] = _n


def kn_norm(s):
    """The same Kannada written one way, for comparing: ಂ before a stop as the nasal of its class
    with ್, any other ಂ as ಮ್; ಂಶ as ಞ್ಜ; no ⋆, ‡, daṇḍa or spaces."""
    s = unicodedata.normalize('NFC', s)
    out = []
    for k, ch in enumerate(s):
        if ch == 'ಂ':
            nxt = s[k + 1] if k + 1 < len(s) else ''
            out.append(NASAL.get(nxt, 'ಮ') + '್')
        else:
            out.append(ch)
    s = re.sub(r'[⋆‡Á\s]', '', ''.join(out))
    return re.sub('ಮ್ಶ|ಞ್ಶ', 'ಞ್ಜ', s)       # prapatti.com's Kannada writes ஞ்ச (Roman ñj) as ಂಜ or ಂಶ


def check_kannada(kn, en):
    """Compare a pāsuram's decoded Kannada with its Roman text written in Kannada. The two PDFs
    wrap some long lines at different words, so the whole pāsuram is compared, not line by line.
    Returns the places that differ."""
    x = kn_norm(' '.join(kn))
    y = kn_norm(roman_kannada(' '.join(en)))
    if x == y:
        return []
    bad = []
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if op != 'equal':
            bad.append(f'PDF …{x[max(0, a0 - 6):a1 + 6]}… Roman …{y[max(0, b0 - 6):b1 + 6]}…')
    return bad


# ---------- main ----------

def ta_letters_only(s):
    return re.sub(r'[^\u0B80-\u0BFF]', '', unicodedata.normalize('NFC', s))


def ta_norm(s):
    return clean_pp(re.sub(r'[⋆‡]', ' ', s)).replace(' ', '')


def main(src, names):
    import actamil
    report = []
    totals = {'pp_ta': 0, 'pp_kn': 0, 'ac_ta': 0, 'all': 0}
    same, ratios = [0, 0], []
    for w in WORKS:
        if names and w['work'] not in names:
            continue
        d = json.load(open(os.path.join(NDIR, 'data', w['work'] + '.json'), encoding='utf-8'))
        pas = d['pasurams']
        ta = pp_work(src, w, 'tamil')
        en = pp_work(src, w, 'english')
        kn = pp_work(src, w, 'kannada')
        for who, got in (('Tamil', ta), ('Roman', en), ('Kannada', kn)):
            assert len(got) == len(pas), (w['work'], who, len(got), len(pas))
        ac = actamil.work(src, w, pas)
        out = []
        for p, t, e, k, a in zip(pas, ta, en, kn, ac):
            assert p['pp_id'] == t['id'] == e['id'] == k['id'], (w['work'], p['n'], p['pp_id'], t['id'], e['id'], k['id'])
            lab = '.'.join(map(str, p['dec'] + [p['dn']])) if 'dec' in p else str(p['n'])
            q = {'n': p['n']}
            # prapatti.com Tamil: the same letters as the chanting lines in data/<work>.json
            if ta_norm(' '.join(t['lines'])) == ta_norm(' '.join(p['ta'])):
                q['pp_ta'] = t['lines']
            else:
                report.append(f"{w['work']} {lab}: prapatti.com Tamil lines differ from data/{w['work']}.json")
            bad = check_kannada(k['lines'], e['lines'])
            if bad:
                report.append(f"{w['work']} {lab}: Kannada not shown\n    " + '\n    '.join(bad) +
                              '\n    PDF:   ' + ' / '.join(k['lines']) + '\n    Roman: ' + ' / '.join(e['lines']))
            else:
                q['pp_kn'] = k['lines']
            if a.get('lines'):
                q['ac_ta'] = a['lines']
                same[0] += a['same']
                same[1] += a['words']
                r = difflib.SequenceMatcher(None, ta_letters_only(' '.join(a['lines'])),
                                            ta_letters_only(' '.join(p['ta'])), autojunk=False).ratio()
                ratios.append(r)
                if r < 0.9:
                    report.append(f"{w['work']} {lab}: acharya.org Tamil and prapatti.com Tamil only {r:.0%} the same letters")
            for note in a.get('notes', []):
                report.append(f"{w['work']} {lab}: acharya.org Tamil {note}")
            for key in ('pp_ta', 'pp_kn', 'ac_ta'):
                totals[key] += key in q
            totals['all'] += 1
            out.append(q)
        path = os.path.join(NDIR, 'data', 'printed', w['work'] + '.json')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write('{"work": "%s", "pasurams": [\n' % w['work'])
            fh.write(',\n'.join(json.dumps(q, ensure_ascii=False) for q in out))
            fh.write('\n]}\n')
        print(f"{w['work']}: {len(out)} pāsurams; Tamil {sum('pp_ta' in q for q in out)}, "
              f"Kannada {sum('pp_kn' in q for q in out)}, acharya.org Tamil {sum('ac_ta' in q for q in out)}")
    summary = (f"{totals['all']} pāsurams: prapatti.com Tamil {totals['pp_ta']}, prapatti.com Kannada {totals['pp_kn']}, "
               f"acharya.org Tamil {totals['ac_ta']}")
    if ratios:
        ratios.sort()
        summary += (f"\nacharya.org Tamil: {same[0]} of {same[1]} words ({same[0] / same[1]:.1%}) say the same sounds as "
                    f"the acharya.org English book; letters the same as prapatti.com's Tamil: median "
                    f"{ratios[len(ratios) // 2]:.1%}, {sum(r >= 0.9 for r in ratios)} pāsurams at 90% or more")
    print(summary)
    if not names:
        with open(os.path.join(NDIR, 'data', 'printed', 'check.txt'), 'w', encoding='utf-8') as fh:
            fh.write('Made by tools/naalayiram/printed.py. ' + summary + '\n\n' + '\n'.join(report) + '\n')
    else:
        print('\n'.join(report))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
