"""The chanting split and the meanings of the verses in aradanam-pers.txt, from aradanam-pers-words.txt."""
import re

SKIP = re.compile(r'[\s\u0951\u0952\u1cda।॥|0-9೦-೯,:¦‑\ue000-]')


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


MATRA = dict(zip('ಅಆಇಈಉಊಋಏಐಓಔ', ['', 'ಾ', 'ಿ', 'ೀ', 'ು', 'ೂ', 'ೃ', 'ೇ', 'ೈ', 'ೋ', 'ೌ']))
ALONE = {v: k for k, v in MATRA.items() if v}


def inner(split, have):
    """ಹರಿಮ್ ಅರ್ಚಯಾಮಿ, where the text writes ಹರಿಮರ್ಚಯಾಮಿ: the gap is inside the letter ಮ. Marked \ue000, with the text's letters"""
    p = 0
    while m := re.compile('([ಕ-ಹ])್\\s+([ಅ-ಔ])').search(split, p):
        n = len(units(split[:m.start()]))
        if have[n:n + 1] == [m[1]] and have[n + 1:n + 2] != ['್']:
            split = split[:m.start()] + m[1] + '\ue000' + MATRA[m[2]] + split[m.end():]
        p = m.start() + 1
    return split


def cuts(split, gap=r'\s+'):
    """the numbers of letters after which the split has a gap"""
    out, u, k = set(), units(split), 0
    for m in re.finditer(gap, split):
        while k < len(u) and u[k][1] <= m.start():
            k += 1
        out.add(k)
    return out


def join(text, split):
    """the lines of the text with ‑ wherever only the split has a gap; None if the letters are not the same"""
    a = units(text)
    split = inner(split, [u for u, _ in a])
    c, mid = cuts(split), cuts(split, '\ue000')
    if ''.join(u for u, _ in a) != letters(split):
        return None
    out, p = '', 0
    for k, (_, end) in enumerate(a, 1):
        while end < len(text) and text[end] in '\u0951\u0952\u1cda':
            end += 1
        out += text[p:end]
        p = end
        if k in mid:                    # the vowel sign after it, if any, becomes a letter
            sign = ALONE.get(text[end:end + 1])
            p = end + 1 if sign else end
            out += '್‑' + (sign or 'ಅ')
        elif k in c and end < len(text) and re.match('[ಅ-ಹ]', text[end]):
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


# ---- the word split: the words joined again by the rules of sandhi must give the line of the text
SIGN = dict(zip('ಾಿೀುೂೃೄೆೇೈೊೋೌ', 'ಆಇಈಉಊಋೠಎಏಐಒಓಔ'))
VOWEL = 'ಅಆಇಈಉಊಋೠಎಏಐಒಓಔ'
SOFT = 'ಗಘಙಜಝಞಡಢಣದಧನಬಭಮಯರಲಳವಹ'


def sounds(t):
    """a line as single sounds: consonants without their a, vowels as letters; spaces, hyphens and signs left out"""
    t, out = re.sub(r'[\s।॥,‑ಽ-]', '', t), ''
    for i, c in enumerate(t):
        n = t[i + 1:i + 2]
        out += SIGN.get(c, '' if c == '್' else c)
        if 'ಕ' <= c <= 'ಹ' and n != '್' and n not in SIGN:
            out += 'ಅ'
    return out


def nasals(z):
    """one way of writing the nasals"""
    return re.sub('[ಙಞಣನಮ](?=[ಕ-ಘಚ-ಝಟ-ಢತ-ಧಪ-ಭ])|ಮ(?=[^ಅ-ಔಂ]|$)', 'ಂ', re.sub('ಂ(?=[ಅ-ಔ])', 'ಮ', z))


def joined(a, b):
    """the ways the sounds a and b can meet"""
    x, y, r = a[-1:], b[:1], {a + b}
    if not x or not y:
        return r
    A, B = a[:-1], b[1:]
    if x in VOWEL and y in VOWEL:
        if x in 'ಅಆ':
            r.add(A + {'ಅ': 'ಆ', 'ಆ': 'ಆ', 'ಇ': 'ಏ', 'ಈ': 'ಏ', 'ಉ': 'ಓ', 'ಊ': 'ಓ', 'ಋ': 'ಅರ', 'ಏ': 'ಐ', 'ಐ': 'ಐ', 'ಓ': 'ಔ', 'ಔ': 'ಔ'}[y] + B)
        elif x in 'ಇಈ':
            r.add(A + ('ಈ' if y in 'ಇಈ' else 'ಯ' + y) + B)
        elif x in 'ಉಊ':
            r.add(A + ('ಊ' if y in 'ಉಊ' else 'ವ' + y) + B)
        elif x in 'ಏಓ' and y == 'ಅ':
            r.add(a + B)
    elif x == 'ಃ':
        v = A[-1:]
        if v == 'ಅ' and (y in SOFT or y == 'ಅ'):
            r.add(A[:-1] + 'ಓ' + (B if y == 'ಅ' else b))
        elif v in 'ಅಆ' and (y in VOWEL or v == 'ಆ' and y in SOFT):
            r.add(A + b)
        elif y in SOFT or y in VOWEL:
            r.add(A + 'ರ' + b)
        if y in 'ಚಛತಥ':
            r.add(A + ('ಶ' if y in 'ಚಛ' else 'ಸ') + b)
    elif x == 'ತ':
        if y in 'ನಮ':
            r.add(A + 'ನ' + b)
        elif y in 'ಲಚಜ':
            r.add(A + y + b)
        elif y in SOFT or y in VOWEL:
            r.add(A + 'ದ' + b)
    elif x == 'ಕ' and (y in SOFT or y in VOWEL):
        r.add(A + 'ಗ' + b)
    elif x == 'ನ' and y == 'ಚ':
        r.add(A + 'ಂಶ' + b)
    elif x == 'ನ' and y in VOWEL and A[-1:] in 'ಅಇಉ':
        r.add(a + 'ನ' + b)
    elif x == 'ಂ' and y in VOWEL:   # ಮ್ before a vowel
        r.add(A + 'ಮ' + b)
    return r


def pada_ok(line, split):
    want, have = nasals(sounds(line)), {''}
    for w in re.split(r'[\s।॥,-]+', split):
        have = {z for a in have for z in joined(a, sounds(w)) if want.startswith(nasals(z)[:-3])}
    return want in {nasals(z) for z in have}


def padas(text):
    """[start of the verse in letters, its lines]"""
    out = []
    for b in re.split(r'^@ ', text, flags=re.M)[1:]:
        key, *rest = b.strip().split('\n')
        out.append((letters(key), rest))
    return out


def pada(L, lines):
    """the word split of a verse, or None; every line is checked by joining its words again"""
    n = letters('\n'.join(lines))
    hit = [p for k, p in L if n.startswith(k)]
    if not hit:
        return None
    p = max(hit, key=len)
    assert len(p) == len(lines), ('word split: other number of lines', lines[0])
    bad = [(a, b) for a, b in zip(lines, p) if not pada_ok(a, b)]
    assert not bad, ('word split does not join to the text', bad)
    return p
