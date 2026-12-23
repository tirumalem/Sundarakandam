#!/usr/bin/env python3
"""Devanagari -> IAST, in the conventions of the "e" field (ṃ for anusvara, m̐ for
candrabindu, ' for avagraha, | and || for dandas). Spaces are kept as they are."""
V = {'अ':'a','आ':'ā','इ':'i','ई':'ī','उ':'u','ऊ':'ū','ऋ':'ṛ','ॠ':'ṝ','ऌ':'ḷ','ॡ':'ḹ','ए':'e','ऐ':'ai','ओ':'o','औ':'au'}
M = {'ा':'ā','ि':'i','ी':'ī','ु':'u','ू':'ū','ृ':'ṛ','ॄ':'ṝ','ॢ':'ḷ','ॣ':'ḹ','े':'e','ै':'ai','ो':'o','ौ':'au'}
C = dict(zip('ऴऱऩकखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ',
 ['z','ṟ','ṉ','k','kh','g','gh','ṅ','c','ch','j','jh','ñ','ṭ','ṭh','ḍ','ḍh','ṇ','t','th','d','dh','n',
  'p','ph','b','bh','m','y','r','l','v','ś','ṣ','s','h','ḷ']))
O = {'ं':'ṃ','ः':'ḥ','ँ':'m̐','ऽ':"'",'॥':'||','।':'|'}

def iast(t):
    out = []; i = 0
    while i < len(t):
        ch = t[i]
        if ch in C:
            out.append(C[ch]); nx = t[i+1] if i+1 < len(t) else ''
            if nx == '्': i += 2; continue
            if nx in M: out.append(M[nx]); i += 2; continue
            out.append('a'); i += 1; continue
        out.append(V.get(ch, O.get(ch, ch))); i += 1
    return ''.join(out)

if __name__ == '__main__':
    import sys
    print(iast(' '.join(sys.argv[1:])))
