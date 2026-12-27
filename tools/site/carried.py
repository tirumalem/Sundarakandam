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


def whole(w, W):
    """True if the chunk starts where a word of the word split starts, so that a line may begin with it."""
    w = w.replace('ऽ', '')
    return any(x[:n] == w[:n] for x in W for n in [min(3, len(w), max(2, len(x) - 1))])


def avagraha(v, log=None):
    """A line does not begin with ऽ: it is the end of the long vowel before it, and that word is said in one breath.

    दययैव भूयो / ऽप्यध्यापयिष्यो   ->  दययैव / भूयोऽप्यध्यापयिष्यो

    The word before comes down to its ऽ. If it is alone on its line, or starts with a letter of an earlier word
    (देव मग्रे = देवम् अग्रे), the chunk with the ऽ goes up instead; if that is a
    whole line, only the ऽ goes up. Where the text prints a danda between them it stays."""
    if 'e' not in v or len(v['d']) != len(v['e']) or ACCENT.search(''.join(v['d'])): return 0
    W, n = words(v['s']), 0
    for i in range(1, len(v['d'])):
        a, b, ea, eb = v['d'][i - 1], v['d'][i], v['e'][i - 1], v['e'][i]
        if not b.startswith('ऽ') or re.search('[।॥]', a): continue
        assert eb.startswith("'"), (b, eb)
        comma = ',' if a.endswith(',') else ''
        a, ea = a.rstrip(','), ea.rstrip(',')
        left, _, last = a.rpartition(' ')
        eleft, _, elast = ea.rpartition(' ')
        first, _, rest = b.partition(' ')
        efirst, _, erest = eb.partition(' ')
        if left and whole(last, W):
            new, enew, how = [left + comma, last + b], [eleft + comma, elast + eb], 'down'
            if v.get('k'): v['k'][i - 1] = v['k'][i - 1][:-1]
        elif re.search('[क-ह]', rest):
            new, enew, how = [a + first + comma, rest], [ea + efirst + comma, erest], 'up'
            if v.get('k'): v['k'][i] = v['k'][i][1:]
        else:                                     # one long word on each side: धराभिलोलोऽ / प्यधराभिलोलः
            z = len(b) - len(b.lstrip('ऽ'))
            new, enew, how = [a + b[:z] + comma, b[z:]], [ea + eb[:z] + comma, eb[z:]], 'mark'
        if log is not None: log.append((how, a, b, new))
        v['d'][i - 1:i + 1], v['e'][i - 1:i + 1] = new, enew
        n += 1
    return n


PREFIX = set('प्रति परि अभि अनु अति अधि उप नि वि सु अव अप प्र परा दुर् निर् सम् उत् त्रि महा'.split())
LONG = 6                                                  # a chunk joined by the last two rules has at most six syllables


def syllables(t):
    return len(re.findall('[अ-औ]|[क-हळ](?!्)', t))


def one_word(a, b, parts):
    """True if the gap between a and b is inside one word of the word split: पूरया मास, विश्वा मित्रो."""
    x = a[-3:] + b[:3]
    return any(x in w and (len(a) > 2 or w.startswith(x)) and (len(b) > 2 or w.endswith(x)) for w in parts)


def new_word(a, b, W):
    """True if b is, or starts with, the whole short word that follows a in the word split: स प्र, सा त्वम्."""
    return any(same(a, x) and not END.search(x) and (b == y or len(y) > 2 and b.startswith(y)) for x, y in zip(W, W[1:]))


def inside(v, iast, joined, log=None):
    """The same rules at the breaks inside a line.

    पोषो ऽप्य        ->  पोषोऽप्य        ऽ is the end of the vowel before it
    यत स्त्वम्        ->  यतस् त्वम्       a carried consonant goes back to its word
    पूरया मास        ->  पूरयामास        no break inside one word
    महा बलः         ->  महाबलः         nor after a prefix (महा-बलः), up to six syllables

    joined: for each line one mark per gap, '1' where the printed text has no space (build_site.together), or None if it
    is not known. In a text with svara marks only the first rule is used. No letter is added, dropped or changed."""
    if 'e' not in v or len(v['d']) != len(v['e']): return 0
    vedic, W, n = ACCENT.search(''.join(v['d'])), words(v['s']), 0
    s = ' ' + re.sub(r'[।॥,०-९]', '', ' '.join(v['s'])) + ' '
    parts = [w for w in re.split(r'[\s\-–]+', s) if w]
    for i in range(len(v['d'])):
        D, E = v['d'][i].split(' '), v['e'][i].split(' ')
        if len(D) != len(E): continue
        k = list(v['k'][i]) if v.get('k') else None
        h = joined[i] if joined else ''
        d, e, keep = [D[0]], [E[0]], []
        for x in range(1, len(D)):
            a, b, ea, eb, how = d[-1], D[x], e[-1], E[x], None
            print_joined = h[x - 1:x] == '1'
            if re.search(r'[।॥,|⋆*]', a) or not re.match('[अ-हऽळ]', b): pass
            elif b[0] == 'ऽ' and eb[0] == "'": how = 'avagraha'
            elif vedic: pass
            elif HALF.match(b) and re.search('[क-हा-ौऽअ-औ]$', a) and belongs(a, b, W) and not new_word(a, b, W):
                c = iast(b[:2])
                if eb.startswith(c) and len(eb) > len(c):
                    if log is not None: log.append(('carried', a, b))
                    d[-1], e[-1], b, eb, n = a + b[:2], ea + c, b[2:], eb[len(c):], n + 1
            elif print_joined and len(a) > 1 and syllables(a + b) <= LONG:
                if one_word(a, b, parts): how = 'word'
                elif a in PREFIX and re.search(r'[\s-]' + re.escape(a + '-' + b[:3]), s): how = 'prefix'
            if how:
                if log is not None: log.append((how, a, b))
                d[-1], e[-1], n = a + b, ea + eb, n + 1
            else:
                d.append(b); e.append(eb); keep.append(x - 1)
        v['d'][i], v['e'][i] = ' '.join(d), ' '.join(e)
        if k is not None and len(d) < len(D):
            v['k'][i] = ''.join(k[x] for x in keep if x < len(k))
    return n
