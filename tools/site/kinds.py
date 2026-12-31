"""What each break of a Sanskrit verse is, and where its words have a sandhi. Both are found by matching the letters of the chanting
split ("d") with the words of the word split ("s"), see joints.py.

g   one mark for each break of a "d" line
      2   between two words                               shown by Full split and by Middle way
      1   the sound changes there: between the parts of one word (चतुष् कलश्), or before च, तु … joined to it (विनीतश् च)
                                                          shown by Full split only
      3   between the parts of one word, with no change      shown by Full split and by Middle way
      4   as 1, 5 as 2 or 3: a break that the chanting split did not have, put into a word here. The reader leaves both
          out where the splits are to be as they were before
      0   inside a merged vowel: वेदान्ता चार्य               never shown, वेदान्ताचार्य; also where a part cannot stand by itself, see bound()
p   one mark for each space or hyphen of an "s" line
      A-Z the sound changes where the two meet, सहस्र + अक्षः, ततः + रावण: the letter is the kind of sandhi, see TYPES
      +   the same, of a kind that is not told
      j   parts of one word with no sandhi, written together: सहस्रपात्
      .   left as it is
b   for each "d" line where the visarga of a word is not written: the place in the line and the kind, "5I12L" = after 5 letters it has become
    ओ, after 12 it is not said (I ओ, J र्, K श् ष् स्, L not said). Only where there is one"""
import re

import joints as jn
from joints import NASAL, TRUST, VOWELS, gaps, joints, match, sounds

RUN = re.compile('[\u0900-\u0963]+')


def words(s):
    """The words of the lines with what stands before each: [(letters, line, separators passed so far in the line, ' ' '-' or None)]"""
    out = []
    for i, line in enumerate(s):
        line = re.sub(r'\([^)]*\)', lambda m: 'x' * len(m[0]), line)
        at = None
        for m in RUN.finditer(line):
            x = [c for c, _ in sounds(m[0])]
            if not x: continue
            sep = line[at:m.start()] if at is not None else None
            out.append((x, i, sum(c in ' -' for c in line[:m.start()]) - 1, sep if sep in (' ', '-') else None))
            at = m.end()
    return out


def changed(w, y, A, M, l):
    """Is the end of w or the start of y another sound in the verse? l is the place of the end of w among all sounds."""
    a, b, p, q = w[-1], y[0], M[l], M[l + 1]
    if p is None or q is None: return True
    # म् and the anusvara for it are one sound in two spellings; so is the म् that takes the class of the next consonant
    # तथ्सम् is how the Yajurveda prints तत् सम्
    same = A[p] == a or a in 'मं' and A[p] in NASAL or a == 'त' and A[p] == 'थ' and b == 'स'
    return not same or A[q] != b or q != p + 1


# the names are written out in the reader (SANDHI in reader.js), in the order of these letters
TYPES = dict(savarna='A', guna='B', vriddhi='C', yan='D', purvarupa='E', pararupa='F', ayav='G', yalopa='H',
             utva='I', repha='J', satva='K', lopa='L',
             jashtva='M', shchutva='N', shtutva='O', anunasika='P', ngamut='Q', parasavarna='R', chartva='S', purvasavarna='T',
             shatva='U', natva='V', chhatva='W', tuk='X', nasya='Y')
LIKE = {c: n for n, g in enumerate(['अआ', 'इई', 'उऊ', 'ऋॠ', 'ऌॡ']) for c in g}
VOICE = dict(zip('कचटतप', 'गजडदब'))


def kind(w, y, A, M, at):
    """The kind of sandhi between w and y, whose first sound is the at-th of all."""
    a, b = w[-1], y[0]
    # the sounds of the verse from the end of w to the start of y, with nothing of the sounds beside them
    l, r = at - 2, at + 1
    while l >= 0 and M[l] is None: l -= 1
    while r < len(M) and M[r] is None: r += 1
    lo, hi = (M[l] + 1 if l >= 0 else 0), (M[r] if r < len(M) else len(A))
    R = ''.join(A[lo:hi])
    if a == 'ः':
        if b != 'ओ' and ('ओ' in R or l >= 0 and A[M[l]] == 'ओ' and w[-2:-1] == ['अ']): return 'utva'
        if 'र' in (R[:-1] if b == 'र' else R): return 'repha'
        if R[:1] in ('श', 'ष', 'स') and (len(R) > 1 or b not in 'शषस'): return 'satva'
        return 'lopa'
    if a in VOWELS and b in VOWELS:
        if a in 'एओ' and b == 'अ' and not set(R) & set('यव'): return 'purvarupa'
        if a in 'एऐओऔ': return 'ayav' if set(R) & set('यव') else 'yalopa'
        if a in LIKE and LIKE[a] == LIKE.get(b): return 'savarna'
        if a in 'अआ':
            if 'ऐ' in R or 'औ' in R or b in 'ऋॠ' and 'आ' in R: return 'vriddhi'
            if b in 'इईउऊऋॠऌ' and (set(R) & set('एओरल')): return 'guna'
            return 'pararupa' if b in 'एओ' and b in R else None
        return 'yan' if set(R) & set('यवरल') else None
    if b == 'छ' and 'च' in R and a in VOWELS: return 'tuk'
    if a in 'तदन' and b == 'श' and 'छ' in R: return 'chhatva'
    c, d = R[:1], R[-1:]
    if a in VOWELS or c == a:
        if a in 'ङणन' and b in VOWELS and R[:2] == a * 2: return 'ngamut'
        if b in 'सथतध' and d in 'षठटढ' and d: return 'shatva' if b in 'सथत' else 'shtutva'
        if b == 'न' and d == 'ण': return 'natva'
        return None
    if a in 'मं': return None
    if a == 'न':
        if set(R) & set('ंँ') and set(R) & set('शषस'): return 'nasya'
        return 'shchutva' if c == 'ञ' else 'shtutva' if c == 'ण' else 'parasavarna' if c in ('ल', 'ँ', 'ं') else None
    if b == 'ह' and set(R) & set('घझढधभ'): return 'purvasavarna'
    if c in NASAL and c not in 'ंँ': return 'anunasika'
    if a in 'तथदध':
        if c in ('च', 'छ', 'ज', 'झ', 'श'): return 'shchutva'
        if c in ('ट', 'ठ', 'ड', 'ढ'): return 'shtutva'
        if c == 'ल': return 'parasavarna'
    if VOICE.get(a) == c: return 'jashtva'
    if VOICE.get(c) == a: return 'chartva'
    if a in 'रस' and c in ('श', 'ष', 'स', 'र', 'ओ', 'ः'): return {'र': 'repha', 'ओ': 'utva'}.get(c, 'satva')
    return None


SAFE = set('.jIJKMNPL')  # kinds of joints at which both words can stand by themselves


# not words by themselves: अवरुन्धे, परिस्फुरन् are not cut
PREFIX = {''.join(c for c, _ in sounds(x)) for x in 'प्र परा अप सम् सं अनु अव निस् निर् निः दुस् दुर् दुः वि आ नि अधि अपि अति सु उत् उद् अभि प्रति परि उप'.split()} - {'अपइ'}


# first parts that are not cut off: सलक्ष्मणः (with Lakshmana) is not स लक्ष्मणः (he, Lakshmana)
SMALL = {''.join(c for c, _ in sounds(x)) for x in 'स सु त्रि द्वि नृ'.split()}
# words that stay with the word before them in the Middle way where the sound changes: विनीतश्च
AFTER = {''.join(c for c, _ in sounds(x)) for x in 'च तु हि वा'.split()}
# names, the first part and how the second starts
NAMES = [tuple(''.join(c for c, _ in sounds(x))[:n] for x, n in ((a, 99), (b, 3))) for a, b in (
    ('दश', 'ग्रीव'), ('जन', 'स्थान'), ('मधु', 'वन'), ('यजुः', 'वेद'), ('यजुर्', 'वेद'), ('धनुः', 'वेद'), ('धनुर्', 'वेद'), ('ऋक्', 'वेद'), ('ऋग्', 'वेद'),
    ('साम', 'वेद'), ('अथर्व', 'वेद'), ('आयुः', 'वेद'), ('आयुर्', 'वेद'))]
# पूर्वजेन, हृदिस्थं: the root words -ज -ग -द -प -स्थ -घ्न -ज्ञ with any ending
ROOTS = {''.join(c for c, _ in sounds(a + b)) for a in 'ज ग द प स्थ घ्न ज्ञ'.split()
         for b in ['', 'ः', 'ं', 'म्', 'ा', 'ो', 'ौ', 'े', 'ाः', 'ां', 'ाम्', 'ान्', 'ानि', 'ेन', 'ाय', 'ात्', 'स्य', 'ेषु', 'ैः']}


def bound(a, b):
    """Whether two parts of one word (their sounds) stay together, since apart one of them is no word or means something else"""
    a, b = ''.join(a), ''.join(b)
    return a in PREFIX or a in SMALL or b in ROOTS or sum(c in VOWELS for c in b) < 2 and b not in AFTER \
        or a[-1:] in 'ईऊ' and b[:2] in ('कृ', 'कऋ', 'भू', 'भऊ') or any(a == x and b.startswith(y) for x, y in NAMES)


def missing(v, A, B, M, W, iast):
    """Puts breaks into the long words of the split lines where the word split has a joint and they have none (marks 4 and 5)."""
    D, E, G, H = v['d'], v.get('e'), v['g'], v['h2']
    at, C = 0, {}
    for n, (y, line, k, sep) in enumerate(W):
        if n and sep and v['p'][line][k] in SAFE and None not in (M[at], M[at - 1]) and M[at] == M[at - 1] + 1 and A[M[at]] == B[at] != 'ऽ' \
                and not (sep == '-' and bound(W[n - 1][0], y)):
            q = M[at]
            if q > 1 and A[q] in VOWELS and A[q - 1] in NASAL and A[q - 2] == A[q - 1]: q -= 1     # सन् नभि, not सन्न् अभि
            C[q] = '5' if sep != '-' or v['p'][line][k] == 'j' else '4'
        at += len(y)
    base = 0
    for i, line in enumerate(D):
        ch, g, h = line.split(' '), list(G[i]), list(H[i].ljust(len(G[i]), '0'))
        e = E[i].split(' ') if iast else ch[:]
        size = [len(sounds(x)) for x in ch]
        first = [base + sum(size[:x]) for x in range(len(ch) + 1)]
        base = first[-1]
        if len(e) != len(ch): continue
        a, put = 0, []
        while a < len(ch):
            b = a
            while b < len(g) and g[b] == '0': b += 1
            Q = [q for q in range(first[a] + 1, first[b + 1]) if q in C and q not in first]
            ends = [first[a], *Q, first[b + 1]]
            put += [q for p, q, z in zip(ends, ends[1:], ends[2:]) if min(sum(c in VOWELS for c in A[x:y]) for x, y in ((p, q), (q, z)))]
            a = b + 1
        for q in reversed(put):
            x = next(x for x in range(len(ch)) if first[x] < q < first[x + 1])
            new = list(jn.cut(ch[x], q - first[x]))
            lat = [iast(z) for z in new] if iast else new
            if iast and ''.join(lat) != e[x] or not all(new): continue
            ch[x:x + 1], e[x:x + 1] = new, lat
            first.insert(x + 1, q)
            g.insert(x, C[q]); h.insert(x, '1')
        if len(ch) == len(size): continue
        D[i], G[i], H[i] = ' '.join(ch), ''.join(g), ''.join(h)
        if iast: E[i] = ' '.join(e)


def settle(v, A, B, M, W):
    """What the Middle way shows: all breaks but those inside a word, or before च, where the sound changes. And no break at all where a part
    cannot stand by itself (bound), or where the न् of प्रविशन् is doubled before a vowel: प्रविशन्नभ्र is no नभ्र."""
    at, J = 0, {}
    for n, (y, line, k, sep) in enumerate(W):
        if n and sep and M[at] is not None: J[M[at]] = (v['p'][line][k], sep, W[n - 1][0], y)
        at += len(y)
    base = 0
    for i, line in enumerate(v['d']):
        ch, g = line.split(' '), list(v['g'][i])
        for x, z in enumerate(g):
            base += len(sounds(ch[x]))
            if z in '45': continue
            c, sep, a, y = J.get(base, (None,) * 4)
            joined = v['h2'][i][x:x + 1] == '1'
            two = J.get(base + 1)
            if z in '12' and not c and two and joined and two[3][0] in VOWELS and A[base] == A[base - 1] and A[base] in 'नङण' and A[base + 1] == two[3][0]: g[x] = '0'
            elif z == '2':
                if joined and sep == ' ' and c != '.' and ''.join(y) in AFTER and ch[x].endswith('्'): g[x] = '1'
            elif z == '1' and c:
                g[x] = '0' if sep == '-' and bound(a, y) else '3' if c == 'j' else '1'
        base += len(sounds(ch[-1]))
        v['g'][i] = ''.join(g)


def visarga(v, A, B, M, W):
    """Writes v['b'], see above. J and K only at the end of a written word: inside one the letter is joined to the next."""
    D, at, out = v['d'], 0, [[] for _ in v['d']]
    S = [sounds(x) for x in D]
    base = [sum(map(len, S[:i])) for i in range(len(S))]
    for n, (y, line, k, sep) in enumerate(W):
        if n and sep and W[n - 1][0][-1] == 'ः' and v['p'][line][k] in 'IJKL':
            c, f, l = v['p'][line][k], at, at - 1
            while f < at + len(y) and M[f] is None: f += 1
            while l >= at - len(W[n - 1][0]) and M[l] is None: l -= 1
            if f < at + len(y) and l >= at - len(W[n - 1][0]) and M[l] < M[f]:
                a, z = M[l], M[f]
                want = {'I': 'ओ', 'J': 'र', 'K': 'शषस'}.get(c)
                # the last sound that is still of the first word
                q = next((x for x in range(a, z + (c == 'K')) if A[x] in want), None) if want else z - 1 if f == at else a
                if q is not None and (c != 'L' or A[q] in VOWELS):
                    i = max(x for x in range(len(D)) if base[x] <= q and S[x])
                    here = S[i][q - base[i]:]
                    if here:
                        x = here[0][1] + 1
                        while x < len(D[i]) and D[i][x] in '\u093c\u094d\u0951\u0952\u1cda': x += 1
                        if c in 'IL' or D[i][x - 1] == '्' and D[i][x:x + 1] in ('', ' '): out[i].append((x, c))
        at += len(y)
    if any(out): v['b'] = [''.join(f'{x}{c}' for x, c in sorted(set(o))) for o in out]


def fix(v, iast=None, add=True):
    """Writes v['g'], v['p'] and v['b']. Returns False if the word split does not fit the verse closely enough to tell."""
    d, s = v['d'], v['s']
    h = v.get('h2')
    if not h: return False
    W = words(s)
    A = [c for c, _ in sounds(''.join(d))]
    B = [c for w in W for c in w[0]]
    if not A or not B: return False
    M, c = match(A, B)
    if M is None or c / len(A) > TRUST: return False
    J = joints(d, s)[1]
    # the place in the verse where each word starts, and whether it is a part of the word before it
    start, at = {}, 0
    P = [['.'] * sum(ch in ' -' for ch in line) for line in s]
    for n, (y, line, k, sep) in enumerate(W):
        if n:
            w = W[n - 1][0]
            if sep: P[line][k] = TYPES.get(kind(w, y, A, M, at), '+') if changed(w, y, A, M, at - 1) else 'j' if sep == '-' else '.'
            f = at
            while f < at + len(y) and M[f] is None: f += 1
            l = at - 1
            while l >= at - len(w) and M[l] is None: l -= 1
            # णो श्वि for णः अश्वि: without its first vowel the second is no word
            what = '0' if y[0] in VOWELS and M[at] is None and len(y) > 1 else '1' if sep == '-' else '2'
            if f < at + len(y) and l >= at - len(w):
                for z in range(min(M[l] + 1, M[f]), max(M[l] + 1, M[f]) + 1): start[z] = what
        at += len(y)
    G = [''] * len(d)
    marks = {}
    for p, i, where in gaps(d):
        if where == 'in': marks.setdefault(i, []).append(p)
    for i, line in enumerate(d):
        ps, n = marks.get(i, []), 0
        ch = line.split(' ')
        for x in range(len(ch) - 1):
            real = sounds(ch[x]) and any(sounds(z) for z in ch[x + 1:])
            p = ps[n] if real else None
            n += bool(real)
            if h[i][x:x + 1] != '1' or p is None: G[i] += '2'
            elif J.get(p) in ('fused', 'semi', 'half'): G[i] += '0'
            else: G[i] += start.get(p, '1' if J.get(p) else '0')
    v['g'], v['p'] = G, [''.join(x) for x in P]
    if add: missing(v, A, B, M, W, iast)
    settle(v, A, B, M, W)
    visarga(v, A, B, M, W)
    return True
