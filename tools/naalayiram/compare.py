#!/usr/bin/env python3
"""Sound skeletons, to compare the acharya.org and prapatti.com texts letter by letter.

Both are reduced to the same rough letters (voicing, length, doubling and the dots dropped), so two
spellings of the same word give the same skeleton and only real differences remain."""
import re

AC = [('ngg', 'nk'), ('ngk', 'nk'), ('RR', 'r'), ('zh', 'z'), ('Sh', 's'), ('sh', 's'), ('ch', 's'), ('nj', 'n'),
      ('th', 't'), ('dh', 't'), ('kh', 'k'), ('gh', 'k'), ('bh', 'p'), ('ph', 'p'),
      ('A', 'a'), ('I', 'i'), ('U', 'u'), ('E', 'e'), ('O', 'o'), ('L', 'l'), ('R', 'r'), ('T', 't'), ('D', 't'),
      ('N', 'n'), ('d', 't'), ('g', 'k'), ('j', 's'), ('b', 'p'), ('h', '')]
PP = [('ṭr', 'r'), ('ā', 'a'), ('ī', 'i'), ('ū', 'u'), ('ē', 'e'), ('ō', 'o'), ('ḻ', 'l'), ('ṟ', 'r'),
      ('ṭ', 't'), ('ḍ', 't'), ('d', 't'), ('ṇ', 'n'), ('ñ', 'n'), ('ṅ', 'n'), ('g', 'k'), ('c', 's'), ('ś', 's'),
      ('ṣ', 's'), ('j', 's'), ('b', 'p'), ('h', '')]


def skel(s, table):
    s = re.sub(r'[^A-Za-zāīūēōḻṟṭḍṇñṅśṣ]', '', s)
    for a, b in table:
        s = s.replace(a, b)
    s = s.lower()
    s = s.replace('ai', 'ay').replace('au', 'av')
    return re.sub(r'(.)\1+', r'\1', s)


def ac_skel(s):
    return skel(s, AC)


def pp_skel(s):
    return skel(s, PP)


TA_C = dict(zip('கஙசஞடணதநபமயரலவழளறனஜஷஸஹஶ', ['k', 'n', 's', 'n', 't', 'n', 't', 'n', 'p', 'm', 'y', 'r', 'l', 'v', 'z',
                                              'l', 'r', 'n', 's', 's', 's', '', 's']))
TA_V = dict(zip('அஆஇஈஉஊஎஏஐஒஓஔ', ['a', 'a', 'i', 'i', 'u', 'u', 'e', 'e', 'ay', 'o', 'o', 'av']))
TA_S = dict(zip('ாிீுூெேைொோௌ', ['a', 'i', 'i', 'u', 'u', 'e', 'e', 'ay', 'o', 'o', 'av']))


def ta_letters(s):
    """Tamil text as a list of (skeleton letters, index in s), one per Tamil letter."""
    out = []
    for i, ch in enumerate(s):
        if ch in TA_C:
            out.append([TA_C[ch] + 'a', i])
        elif ch in TA_V:
            out.append([TA_V[ch], i])
        elif ch in TA_S and out:
            out[-1][0] = out[-1][0][:-1] + TA_S[ch]
        elif ch == '்' and out:
            out[-1][0] = out[-1][0][:-1]
    return out


def ta_skel(s):
    return re.sub(r'(.)\1+', r'\1', ''.join(x for x, _ in ta_letters(s)))
