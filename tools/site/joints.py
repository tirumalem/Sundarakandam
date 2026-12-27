"""Where the words of a verse meet, found from its sandhi vibhajanam.

The letters of the split lines ("d") are matched, sound by sound, with the words of the word split ("s"). Each joint of two
words then has a place in the letters of the verse:

    पक्षिभिरावृताम् , पक्षिभिः आवृताम्      the joint is after र्      पक्षिभिर् आवृताम्
    कोकिलाकुल    , कोकिल आकुल         two vowels are one         कोकिला कुल  (after the vowel)
    इत्यपि        , इति अपि             a vowel became य्           इत्य पि      (after the next vowel) or no break"""
import re

SIGN = dict(zip('ािीुूृॄॢेैोौॆॊ', 'आइईउऊऋॠऌएऐओऔऎऒ'))
UNSIGN = {v: k for k, v in SIGN.items()} | {'अ': ''}
VOWELS = set('अ') | set(SIGN.values())
CONS = set(map(chr, range(0x915, 0x93a))) | {'\u0958', '\u0959', '\u095a', '\u095b', '\u095c', '\u095d', '\u095e', '\u095f'}
SOUND = VOWELS | CONS | set('ंःँऽ')
GROUP = {}
for n, g in enumerate(['कखगघङह', 'चछजझञशय', 'टठडढणषळ', 'तथदधनसल', 'पफबभमव']):
    for c in g: GROUP[c] = n
NASAL, ENDS = set('ङञणनमंँ'), set('ःरसशषऽओ')
SEMI = {'य': 'इईएऐ', 'व': 'उऊओऔ', 'र': 'ऋॠ', 'ल': 'ऌ'}


def sounds(t):
    """[(sound, index in t of its letter)]; the inherent vowel is अ at the index of its consonant + 0.5."""
    out, n = [], len(t)
    for i, c in enumerate(t):
        if c in CONS:
            out.append((c, i))
            x = t[i + 1] if i + 1 < n else ''
            if x == '़': x = t[i + 2] if i + 2 < n else ''
            if x != '्' and x not in SIGN: out.append(('अ', i))
        elif c in SIGN: out.append((SIGN[c], i))
        elif c in VOWELS or c in 'ंःँऽ': out.append((c, i))
    return out


COST = {}


def _cost(a, b):
    if a == b or {a, b} == {'अ', 'ऽ'}: return 0
    if a in NASAL and b in NASAL: return 1
    va, vb = a in VOWELS, b in VOWELS
    if va and vb: return 2 if a not in 'अआ' or b not in 'अआ' else 1
    if a in SEMI and b in SEMI[a]: return 1
    if b == 'ः' and a in ENDS or a == 'ः' and b in ENDS: return 1
    if va or vb: return 9
    return 2 if GROUP.get(a, 8) == GROUP.get(b, 9) else 2 if a == 'र' or b == 'ः' else 5


def cost(a, b):
    k = a + b
    if k not in COST: COST[k] = _cost(a, b)
    return COST[k]


BAND = 8


def match(A, B):
    """For each sound of B, the index in A of the sound it became, or None."""
    n, m, INF = len(A), len(B), 10 ** 6
    # equal sounds at both ends need no search
    lo = 0
    slope = n / m if m else 1
    rows, prev = [], {j: 2 * j for j in range(0, min(n, BAND) + 1)}
    first = {j: 1 for j in prev}
    rows.append(first)
    for i in range(1, m + 1):
        b, mid = B[i - 1], int(i * slope)
        cur, how = {}, {}
        drop = 1 if b in VOWELS or b in 'ःंऽ' else 3
        for j in range(max(0, mid - BAND), min(n, mid + BAND) + 1):
            best, h = prev.get(j, INF) + drop, 2                     # b left no letter
            if j:
                x = prev.get(j - 1, INF) + cost(A[j - 1], b)
                if x <= best: best, h = x, 0
                y = cur.get(j - 1, INF) + (2 if A[j - 1] != 'ऽ' else 1)
                if y < best: best, h = y, 1
            cur[j], how[j] = best, h
        rows.append(how); prev = cur
    if n not in prev: return None, INF
    out, i, j = [None] * m, m, n
    while i > 0:
        h = rows[i][j]
        if h == 0: out[i - 1] = j - 1; i -= 1; j -= 1
        elif h == 2: i -= 1
        else: j -= 1
    return out, prev[n]


def joints(d, s):
    """(sounds of the lines d joined, {place: kind}, cost per sound). A place p is before the p-th sound."""
    A = [c for c, _ in sounds(''.join(d))]
    W = [w for w in re.split(r'[^\u0900-\u0963]+', re.sub(r'\([^)]*\)', ' ', ' '.join(s))) if w]
    W = [x for x in ([c for c, _ in sounds(w)] for w in W) if x]
    B = [c for w in W for c in w]
    if not A or not B: return A, {}, 99
    M, c = match(A, B)
    if M is None: return A, {}, 99
    J, at = {}, 0
    for w, y in zip(W, W[1:]):
        at += len(w)
        # the last sound of w and the first of y that are left in the verse
        l = at - 1
        while l >= 0 and M[l] is None: l -= 1
        f = at
        while f < len(B) and M[f] is None: f += 1
        if l < 0 or f >= len(B): continue
        p, q = M[l] + 1, M[f]
        last = len(w) - 1
        tail = w[-2] if w[-1] in 'ःं' and len(w) > 1 else w[-1]
        lost_x = tail in VOWELS and M[at - 1 - (w[-1] in 'ःं' and len(w) > 1)] is None
        lost_y = y[0] in VOWELS and M[at] is None
        if tail in VOWELS and y[0] in VOWELS and w[-1] == tail:
            if lost_x and not lost_y and A[q] in VOWELS: J[q + 1] = 'fused'; continue
            if lost_y and not lost_x and A[p - 1] in VOWELS: J[p] = 'fused'; continue
            if not lost_x and A[M[at - 1]] in SEMI: J[p] = 'semi'; J[q + 1] = 'half'; continue
        if y[0] in 'ऋॠ' and A[q] == 'र' or q + 1 < len(A) and y[0] in 'ऋॠ' and A[q] in 'अआ' and A[q + 1] == 'र':
            J[q + (1 if A[q] == 'र' else 2)] = 'fused'; continue          # नर ऋषभ = नरर् षभ
        for z in range(p, q + 1): J[z] = 'clean'
        if q < p: J[p] = 'clean'
        if w[-1] in NASAL and w[-1] != 'ं' and len(w) > 1 and w[-2] != w[-1] and y[0] in VOWELS and q > 1 and A[q - 1] == A[q - 2] == w[-1]:
            J[q - 1] = 'clean'                    # यस्मिन् आश्रमे = यस्मिन्नाश्रमे: यस्मिन् नाश्रमे
    return A, J, c / len(A)


def gaps(d):
    """[(place, line, kind)] for every break: 'in' a line or at the 'end' of one."""
    out, n = [], 0
    for i, l in enumerate(d):
        ch = l.split(' ')
        for x, c in enumerate(ch):
            k = len(sounds(c))
            n += k
            if x < len(ch) - 1 and k and any(sounds(z) for z in ch[x + 1:]): out.append((n, i, 'in'))
        if i < len(d) - 1: out.append((n, i, 'end'))
    return out


VIRAMA = re.compile('([क-हळ])्([अ-औॠ])')
LONG = 8                    # a word of the word split broken in two is joined when it has at most eight syllables
STOP = re.compile(r'[।॥|⋆*()\[\]–-]')
TRUST = .9


def join(a, b):
    """पक्षिभिर् + आवृताम् = पक्षिभिरावृताम्"""
    if a.endswith('्') and b[:1] in UNSIGN: return a[:-1] + UNSIGN[b[0]] + b[1:]
    return a + b


def cut(t, n):
    """t in two, before its n-th sound: पक्षिभिरावृताम्, 7 = पक्षिभिर्, आवृताम्"""
    S = sounds(t)
    c, i = S[n]
    if c in VOWELS and t[i] not in UNSIGN:            # the vowel of a consonant
        inherent = t[i] in CONS
        z = i + 1 if inherent else i
        while inherent and t[z:z + 1] == '़': z += 1
        return t[:z] + '्', c + t[z if inherent else i + 1:]
    return t[:i], t[i:]


def syllables(t):
    return sum(c in VOWELS for c, _ in sounds(t))


def fix(v, iast, log=None):
    """Every break of the split lines goes to a joint of the word split. No letter is added, dropped or changed."""
    if 'e' not in v or 's' not in v or len(v['d']) != len(v['e']): return 0
    A, J, c = joints(v['d'], v['s'])
    if c > TRUST: return 0
    L = [[list(x) for x in zip(d.split(' '), e.split(' '))] if d.count(' ') == e.count(' ') else None for d, e in zip(v['d'], v['e'])]
    if None in L: return 0
    clean = lambda q: J.get(q) == 'clean'
    n, at = 0, 0
    first = lambda q: q < len(A) and A[q] != 'ऽ'
    easy = lambda q: q + 1 < len(A) and A[q] != 'ऽ' and (A[q] in VOWELS or A[q + 1] in VOWELS or A[q + 1] in 'यरव')

    def put(x, y, q, how, comma=''):
        """the chunks x and y, whose sounds start at `at`, cut again before the sound q; None: joined"""
        nonlocal n
        a, b, ea, eb = x[0], y[0], x[1], y[1]
        if comma: a, ea = a[:-1], ea[:-1]
        if STOP.search(a + b) or ',' in a + b.rstrip(',') or iast(a) != ea or iast(b) != eb: return None
        t = join(a, b)
        if iast(t) != ea + eb: return None
        new = [t] if q is None else list(cut(t, q - at))
        if ''.join(map(iast, new)) != ea + eb: return None
        if log is not None: log.append((how, a, b, ' '.join(new), v))
        n += 1
        return [[z, iast(z)] for z in new]

    for i, row in enumerate(L):
        x = 0
        while x < len(row):
            k = len(sounds(row[x][0]))
            # the break after this chunk, inside the line
            while k and x + 1 < len(row):
                m = len(sounds(row[x + 1][0]))
                p = at + k
                kind = J.get(p)
                # परमो त्सुकाः and इत्य पि are said better in one piece, if it is short
                weak = kind == 'half' or kind == 'fused' and not easy(p)
                if not m or kind and not (weak and syllables(row[x][0]) + syllables(row[x + 1][0]) <= LONG): break
                Q = [] if weak else sorted((q for q in range(at + 1, p + m) if clean(q) and first(q)), key=lambda q: abs(q - p))
                got = None
                if Q:
                    q = Q[0]
                    if q - 1 in Q and A[q - 1] in NASAL and A[q - 2] == A[q - 1]: q -= 1          # सन् नभि, not सन्न् अभि
                    got = put(row[x], row[x + 1], q, 'moved')
                elif syllables(row[x][0]) + syllables(row[x + 1][0]) <= LONG:
                    got = put(row[x], row[x + 1], None, 'joined')
                else:
                    Q = sorted((q for q in range(at + 1, p + m) if J.get(q) == 'fused' and easy(q)), key=lambda q: abs(q - p))
                    if Q: got = put(row[x], row[x + 1], Q[0], 'moved')
                if got is None:
                    if log is not None: log.append(('left', row[x][0], row[x + 1][0], '', v))
                    break
                row[x:x + 2] = got
                k = len(sounds(row[x][0]))
                if len(got) == 2: break
            at += k
            x += 1
        # the end of the line
        if i + 1 == len(L) or not L[i + 1] or at in J: continue
        nxt = L[i + 1]
        if STOP.search(' '.join(z[0] for z in row)) or not sounds(nxt[0][0]) or not sounds(row[-1][0]): continue
        k, m, p = len(sounds(row[-1][0])), len(sounds(nxt[0][0])), at
        Q = [q for q in range(p - k + 1, p + m) if clean(q) and first(q)]
        if len(row) > 1 and p - k in J and first(p - k): Q.append(p - k)
        if len(nxt) > 1 and p + m in J and first(p + m) and sounds(nxt[1][0]): Q.append(p + m)
        Q.sort(key=lambda q: (abs(q - p), q))
        if not Q: Q = sorted((q for q in range(p - k + 1, p + m) if J.get(q) == 'fused' and easy(q)), key=lambda q: abs(q - p))
        got = None
        if Q:
            q, comma = Q[0], ',' if row[-1][0].endswith(',') else ''
            if q - 1 in Q and A[q - 1] in NASAL and A[q - 2] == A[q - 1]: q -= 1
            at -= k
            if q in (p - k, p + m):
                got = put(row[-1], nxt[0], None, 'line', comma)
                if got and q == p - k: row.pop(); nxt[0] = got[0]
                elif got: row[-1] = got[0]; nxt.pop(0)
            else:
                got = put(row[-1], nxt[0], q, 'line', comma)
                if got: row[-1], nxt[0] = got
            if got and comma: row[-1] = [z + ',' for z in row[-1]]
            at = q if got else p
        if got is None and log is not None: log.append(('left line', row[-1][0], nxt[0][0], '', v))
    if n:
        v['d'] = [' '.join(z[0] for z in r) for r in L]
        v['e'] = [' '.join(z[1] for z in r) for r in L]
    return n
