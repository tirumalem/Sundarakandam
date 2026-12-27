"""The chanting split and the meanings of the verses in aradanam-pers.txt, from aradanam-pers-words.txt."""
import re

SKIP = re.compile(r'[\s\u0951\u0952\u1cda।॥|0-9೦-೯,:¦‑-]')


def units(t):
    """[letter to compare, where it ends in t]: marks, spaces and dandas left out; a nasal before its own class and a final m count as ಂ."""
    at = [i for i, c in enumerate(t) if not SKIP.match(c)]
    s, out, i = ''.join(t[k] for k in at), [], 0
    while i < len(s):
        m = re.match('[ಙಞಮ]್|ಣ್(?=[ಟ-ಢ])|ನ್(?=[ತ-ಧ])', s[i:])
        n = 2 if m else 1
        out.append(('ಂ' if m else s[i], at[i + n - 1] + 1))
        i += n
    return out


def letters(t):
    return ''.join(u for u, _ in units(t))


def cuts(split):
    """the numbers of letters after which the split has a gap"""
    out, u, k = set(), units(split), 0
    for m in re.finditer(r'\s+', split):
        while k < len(u) and u[k][1] <= m.start():
            k += 1
        out.add(k)
    return out


def join(text, split):
    """the lines of the text with ‑ wherever only the split has a gap; None if the letters are not the same"""
    a, c = units(text), cuts(split)
    if ''.join(u for u, _ in a) != letters(split):
        return None
    out, p = '', 0
    for k, (_, end) in enumerate(a, 1):
        while end < len(text) and text[end] in '\u0951\u0952\u1cda':
            end += 1
        out += text[p:end]
        p = end
        if k in c and end < len(text) and re.match('[ಅ-ಹ]', text[end]):
            out += '‑'
    return out + text[p:]


def words(text):
    """[start of the verse in letters, words it must have, split, English, Kannada]"""
    out = []
    for b in re.split(r'^@ ', text, flags=re.M)[1:]:
        key, *rest = b.strip().split('\n')
        f = dict(x.split(': ', 1) for x in rest if re.match('(s|me|mk): ', x))
        key, _, must = key.partition(' | ')
        assert f.get('me') and f.get('mk'), key
        out.append((letters(key.replace('/', '')), letters(must), f.get('s', '').replace(' / ', '\n'), f['me'], f['mk']))
    return out


def find(L, lines):
    """the longest entry that begins this verse"""
    n = letters('\n'.join(lines))
    hit = [e for e in L if n.startswith(e[0]) and e[1] in n]
    return max(hit, key=lambda e: (len(e[1]), len(e[0]))) if hit else None
