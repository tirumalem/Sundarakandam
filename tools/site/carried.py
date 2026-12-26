"""The last consonant of a word goes back to the line it belongs to.

    ततो वृक्षै / र्व्यचेष्टन्त   ->  ततो वृक्षैर् / व्यचेष्टन्त      (वृक्षैः व्यचेष्टन्त)
    यस्मि / न्नाश्रमे           ->  यस्मिन् / नाश्रमे              (यस्मिन् आश्रमे)

No letter is added, dropped or changed. The word split ("s") shows where the word ends; a line that starts with a half
consonant of its own word (स्नेह, त्वम्), or of a vowel merger (प्यथ = अपि अथ), stays as it is."""
import re

HALF = re.compile(r'([क-ह])्(?=[क-ह])')
SIGN = dict(zip('ािीुूृेैोौ', 'आइईउऊऋएऐओऔ'))
ASPIRATE = dict.fromkeys('घझढधभ', 'ह') | {'छ': 'श'}      # तद् हि = तद्धि, तत् शुभम् = तच्छुभम्
END = re.compile(r'(?:ः|ं|[क-ह]्)$')
ACCENT = re.compile('[\u0951\u0952\u1cda]')


def words(s):
    return [w for w in re.split(r'[\s\-–।॥,;()०-९]+', ' '.join(s)) if w]


def same(a, w):
    if len(w) > 2 and w[0] in 'अआइईउऊऋएऐओऔ': w = w[1:]        # गुरुः अगमत् = गुरुरगमत्
    n = min(3, len(w))
    return n > 0 and a[-n:] == w[-n:]


def starts(rest, w):
    n = min(3, len(w))
    if rest[:n] == w[:n]: return True
    # the last vowel of a short word may have merged with the next one: तु अपि = त्वपि, च इति = चेति
    return len(w) <= 2 and w[:1] == rest[:1] and w[:1] not in 'अआइईउऊऋएऐओऔ' and w[1:2] != '्'


def belongs(a, b, W):
    """True if the half consonant that starts the line b is the end of the last word of the line a."""
    first = b.split(' ')[0]
    c, rest = first[0], first[2:]
    a = re.split(r'[\s\-–]', a)[-1].replace('ऽ', '')
    if not a or not rest: return False
    nexts = [rest]
    if rest.startswith('च्छ'): nexts.append('श' + rest[3:])
    if rest[0] in ASPIRATE: nexts.append(ASPIRATE[rest[0]] + rest[1:])
    if rest[0] == c and c in 'नङण':                       # यस्मिन् आश्रमे = यस्मिन्नाश्रमे
        nexts.append(SIGN[rest[1]] + rest[2:] if rest[1:2] in SIGN else 'अ' + rest[1:] if rest[1:2] != '्' else '')
    hit = False
    for x, y in zip(W, W[1:]):
        if starts(first, y) and len(y) > 2 and not END.search(x) and same(a, x): return False
        m = END.search(x)
        if m and same(a, x[:m.start()]) and any(n and n[0] == y[0] for n in nexts): hit = True
    return hit


def fix(v, iast, log=None):
    if 'e' not in v or len(v['d']) != len(v['e']) or ACCENT.search(''.join(v['d'])): return 0
    W, n = words(v['s']), 0
    for i in range(1, len(v['d'])):
        a, b = v['d'][i - 1], v['d'][i]
        body = re.sub(r'[\s।॥,]+$', '', a)
        m = HALF.match(b)
        if not m or not re.search('[क-हा-ौऽअ-औ]$', body) or not belongs(body, b, W): continue
        c = iast(m[1] + '्')
        if not v['e'][i].startswith(c): continue
        e = re.sub(r'[\s|,]+$', '', v['e'][i - 1])
        if log is not None: log.append((body.split(' ')[-1], b.split(' ')[0]))
        v['d'][i - 1:i + 1] = [body + m[0] + a[len(body):], b[m.end():]]
        v['e'][i - 1:i + 1] = [e + c + v['e'][i - 1][len(e):], v['e'][i][len(c):]]
        n += 1
    return n
