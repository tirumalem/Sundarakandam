#!/usr/bin/env python3
"""The acharya.org Tamil books, converted to Unicode Tamil, and their pāsurams.

The books (https://acharya.org/bk/eb/dp/dp<N>-gr-ta.pdf) are set in BRHTamilTabRN, an 8-bit font in
the TAB encoding (the Tamil Nadu bilingual standard): each byte is one glyph, and copying the text
gives Latin-1 letters, e.g. "ðô¢ô£í¢´" for பல்லாண்டு. TAB has one code for each consonant, vowel
and vowel sign, and one code for each consonant with u or ū (கு, கூ…), as those are drawn as one
glyph. TAB writes the signs ெ ே ை before their consonant, as they are drawn; ொ ோ are ெ/ே +
consonant + ா, and ௌ is ெ + consonant + ள. decode() maps every code and puts the signs after their
consonant.

Usage: python3 -I tools/naalayiram/actamil.py <file.pdf>   (prints the lines in Unicode)"""
import difflib
import os
import re
import sys
import unicodedata
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import ac_skel, ta_skel

# One TAB code (as PyMuPDF reads it, Latin-1 / Windows-1252) -> Unicode Tamil
TAB = {
    # vowels
    'Ü': 'அ', 'Ý': 'ஆ', 'Þ': 'இ', 'ß': 'ஈ', 'à': 'உ', 'á': 'ஊ', 'â': 'எ', 'ã': 'ஏ', 'ä': 'ஐ', 'å': 'ஒ',
    'æ': 'ஓ', 'ç': 'ஃ',
    # consonants
    'è': 'க', 'é': 'ங', 'ê': 'ச', 'ë': 'ஞ', 'ì': 'ட', 'í': 'ண', 'î': 'த', 'ï': 'ந', 'ð': 'ப', 'ñ': 'ம',
    'ò': 'ய', 'ó': 'ர', 'ô': 'ல', 'õ': 'வ', 'ö': 'ழ', '÷': 'ள', 'ø': 'ற', 'ù': 'ன', 'ú': 'ஸ', 'û': 'ஷ',
    'ü': 'ஜ', 'ý': 'ஹ', 'þ': 'க்ஷ', 'Ÿ': 'ஶ', 'ÿ': 'ஸ்ரீ',
    # signs after the consonant (§ ¨ are u, ū after the grantha consonants)
    '¢': '்', '£': 'ா', '¤': 'ி', '¦': 'ீ', '§': 'ு', '¨': 'ூ',
    # consonant + i, ī drawn as one glyph
    '®': 'டி', '¯': 'டீ',
    # consonant + u
    '°': 'கு', '±': 'ஙு', '²': 'சு', '³': 'ஞு', '´': 'டு', 'µ': 'ணு', '¶': 'து', '¸': 'நு', '¹': 'பு',
    'º': 'மு', '»': 'யு', '¼': 'ரு', '½': 'லு', '¾': 'வு', '¿': 'ழு', 'À': 'ளு', 'Á': 'று', 'Â': 'னு',
    # consonant + ū
    'Ã': 'கூ', 'Ä': 'ஙூ', 'Å': 'சூ', 'Æ': 'ஞூ', 'Ç': 'டூ', 'È': 'ணூ', 'É': 'தூ', 'Ë': 'நூ', 'Ì': 'பூ',
    'Í': 'மூ', 'Î': 'யூ', 'Ï': 'ரூ', 'Ö': 'லூ', '×': 'வூ', 'Ø': 'ழூ', 'Ù': 'ளூ', 'Ú': 'றூ', 'Û': 'னூ',
}
PRE = {'ª': 'ெ', '«': 'ே', '¬': 'ை'}
SIGNS = set('¢£¤¦§¨')
PLAIN = set(' !"\'(),-.:;?[]|*0123456789')
CONS = set('கஙசஞடணதநபமயரலவழளறனஸஷஜஹஶ')


def decode(s):
    """TAB text -> Unicode Tamil, the prefix signs put after their consonant."""
    out, i = [], 0
    while i < len(s):
        ch = s[i]
        if ch in PRE and i + 1 < len(s) and s[i + 1] in TAB and TAB[s[i + 1]][0] in CONS:
            cons = TAB[s[i + 1]]
            j = i + 2
            sign = PRE[ch]
            if ch in 'ª«' and j < len(s) and s[j] == '£':        # ொ ோ
                sign = 'ொ' if ch == 'ª' else 'ோ'
                j += 1
            elif ch == 'ª' and j < len(s) and s[j] == '÷' and (j + 1 == len(s) or s[j + 1] not in SIGNS):
                sign = 'ௌ'                                       # ௌ is ெ + consonant + ள (மௌவல்);
                j += 1                                           # ள with a sign after it is ள (மெள்ள)
            out.append(cons + sign)
            i = j
            continue
        if ch in TAB:
            out.append(TAB[ch])
        elif ch in PLAIN:
            out.append(ch)
        else:
            raise ValueError(f'unknown TAB code {ch!r} in {s!r}')
        i += 1
    return ''.join(out)


def lines(path):
    """The lines of a book, the Tamil font decoded (other fonts kept as they are)."""
    import pymupdf
    out = []
    for page in pymupdf.open(path):
        for b in page.get_text('rawdict')['blocks']:
            for l in b.get('lines', []):
                t = []
                for sp in l['spans']:
                    txt = ''.join(c['c'] for c in sp['chars'])
                    t.append(decode(txt) if 'TamilTab' in sp['font'] else txt)
                s = ' '.join(''.join(t).split())
                if s:
                    out.append(s)
    return out


# ---------- the pāsurams of a work ----------
#
# The English and Tamil books are the same text with the same words and * marks. So each book is
# read as a list of words (a * is a word), the words of the two books are lined up by their sound
# skeletons, and the English words of each pāsuram (its `ac` lines in data/<work>.json, which were
# cut from the English book) are found in the English book. That gives each pāsuram's Tamil words,
# and the Tamil book's own lines.

def words(lines):
    """(word, line number) for every word of the book; * and ** are words of their own."""
    out = []
    for k, l in enumerate(lines):
        for t in re.sub(r'\s*(\*+)\s*', r' \1 ', l).split():
            out.append((t, k))
    return out


def _key(t, tamil):
    if set(t) <= set('*-|'):
        return t
    if t.isdigit():
        return '#' + t
    k = ta_skel(t) if tamil else ac_skel(t)
    return k or t


_books = {}


def book(src, n):
    """The Tamil book's lines and words, and for each word of the English book the Tamil word
    it lines up with (None if none)."""
    if n in _books:
        return _books[n]
    from pdftext import lines as pdflines
    en = words([l for l in pdflines(os.path.join(src, f'ac-dp{n}-en.pdf'))])
    ta_lines = lines(os.path.join(src, f'ac-dp{n}-ta.pdf'))
    # the page heads (book name, ஸ்ரீ:, the Aayiram, …, http://acharya.org) are left out
    count = Counter(ta_lines)
    ta_lines = [l for l in ta_lines if count[l] < 20 or '*' in l or l.isdigit()]
    ta = words(ta_lines)
    a, b = [_key(t, False) for t, _ in en], [_key(t, True) for t, _ in ta]
    to_ta = [None] * len(en)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal' or (op == 'replace' and a1 - a0 == b1 - b0):
            for k in range(a1 - a0):
                to_ta[a0 + k] = b0 + k
        elif op == 'replace':
            # the books split some words differently (pala kODi / பலகோடி): line up the letters
            for k, j in _by_letters(a[a0:a1], b[b0:b1]).items():
                to_ta[a0 + k] = b0 + j
    _books[n] = (en, ta_lines, ta, to_ta)
    return _books[n]


def _by_letters(a, b):
    """For words a and b that say the same thing split differently: for each word of a, the word
    of b where its first letter is."""
    ca, cb = [], []
    for k, x in enumerate(a):
        ca += [(ch, k) for ch in x]
    for j, x in enumerate(b):
        cb += [(ch, j) for ch in x]
    sm = difflib.SequenceMatcher(None, [c for c, _ in ca], [c for c, _ in cb], autojunk=False)
    pos = {}
    for i0, j0, size in sm.get_matching_blocks():
        for d in range(size):
            pos[i0 + d] = j0 + d
    out, i = {}, 0
    for k, x in enumerate(a):
        hit = next((pos[i + d] for d in range(len(x)) if i + d in pos), None)
        if hit is not None:
            out[k] = cb[hit][1]
        i += len(x)
    return out


def work(src, w, pas):
    """For each pāsuram of a work: {'lines': its Tamil lines as the acharya.org book prints them,
    'notes': [...]}, or {'notes': [...]} if it could not be found."""
    en, ta_lines, ta, to_ta = book(src, w['ac_book'])
    # the work's words, from data/<work>.json, found in the English book in order
    mine = [(t, i) for i, p in enumerate(pas) for l in p['ac'] for t in l.split()]
    a = [t for t, _ in mine]
    plain = [k for k, (t, _) in enumerate(en) if not set(t) <= set('*')]    # the data has no * marks
    text = [en[k][0] for k in plain]
    start = _start(text, a)
    b = text[start:start + 2 * len(a) + 500]        # not as far as the sāṟṟumuṟai at the book's end
    at = [None] * len(mine)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal' or (op == 'replace' and a1 - a0 == b1 - b0):
            for k in range(a1 - a0):
                at[a0 + k] = plain[start + b0 + k]
    out = []
    for i, p in enumerate(pas):
        pairs = [(x, to_ta[x]) for x, (_, j) in zip(at, mine) if j == i and x is not None and to_ta[x] is not None]
        idx = [y for _, y in pairs]
        n_words = sum(1 for _, j in mine if j == i)
        # the check of the conversion: the Tamil word says the same sounds as the English word
        same = sum(1 for x, y in pairs if _key(en[x][0], False) == _key(ta[y][0], True))
        if len(idx) < n_words * 0.9:
            out.append({'notes': [f'not found ({len(idx)} of {n_words} words lined up)']})
            continue
        lo, hi = min(idx), max(idx)
        while lo > 0 and set(ta[lo - 1][0]) <= set('*') and (lo < 2 or ta[lo - 2][1] != ta[lo - 1][1]):
            lo -= 1                     # the chanted-twice ** at the start of the first line
        while hi + 1 < len(ta) and set(ta[hi + 1][0]) <= set('*-'):  # a * after the last word
            hi += 1
        rows, last = [], None
        for t, k in ta[lo:hi + 1]:
            if k == last:
                rows[-1] += ' ' + t
            else:
                rows.append(t)
            last = k
        notes = []
        if same < 0.9 * n_words:
            notes.append(f'{same} of {n_words} words sound the same as in the English book')
        out.append({'lines': [unicodedata.normalize('NFC', r) for r in rows], 'same': same, 'words': n_words,
                    'notes': notes})
    return out


def _start(text, a):
    """Where the work's text starts in the English book's words: the first place with its first
    six words."""
    first = ' '.join(a[:6])
    joined = ' '.join(text)
    pos = joined.find(first)
    return len(joined[:pos].split()) if pos >= 0 else 0


if __name__ == '__main__':
    print('\n'.join(lines(sys.argv[1])))
