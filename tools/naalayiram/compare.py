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
