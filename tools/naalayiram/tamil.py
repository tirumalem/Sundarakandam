#!/usr/bin/env python3
"""Put the Tamil text of the prapatti.com PDFs back in reading order.

The PDFs store Tamil in the order the letters are drawn: the vowel signs ெ ே ை come before
their consonant, and ொ ோ are split into ெ/ே + consonant + ா. The short i sign ி is drawn with
several glyphs that copy out as ¦ ¥ § Ȋ ȉ ȋ. This undoes all of that.

Sanskrit lines keep prapatti.com's small digits (க₃ = ga) and ’ after ரு (ṛ)."""
import re

CONS = 'கஙசஞடணதநபமயரலவழளறனஜஷஸஹஶ'
PRE = 'ெேை'
SUB = '₂₃₄'


def decode(s):
    for g in '¦¥§Ȋȉȋ':
        s = s.replace(g, 'ி')
    out, i = [], 0
    while i < len(s):
        ch = s[i]
        if ch in PRE and i + 1 < len(s) and s[i + 1] in CONS:
            j = i + 1
            cons = s[j]
            j += 1
            if cons == 'க' and s[j:j + 2] == '்ஷ':          # the ligature க்ஷ
                cons += '்ஷ'
                j += 2
            sub = ''
            if j < len(s) and s[j] in SUB:
                sub = s[j]
                j += 1
            sign = ch
            if ch in 'ெே' and j < len(s) and s[j] == 'ா':
                sign = 'ொ' if ch == 'ெ' else 'ோ'
                j += 1
            if not sub and j < len(s) and s[j] in SUB:
                sub = s[j]
                j += 1
            out.append(cons + sign + sub)
            i = j
            continue
        out.append(ch)
        i += 1
    return ''.join(out)


if __name__ == '__main__':
    import sys
    for line in sys.stdin:
        print(decode(line.rstrip('\n')))
