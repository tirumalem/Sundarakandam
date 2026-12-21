"""Easy Kannada, easy English and Tamil from the prapatti.com Roman (IAST) text of a pāsuram line.

The rules are in TIRUPPAAVAI-RULES.md. The prapatti.com scheme: ḻ is ள, z is ழ, ṟ is ற, ṭr is ற்ற,
ē/ō long e/o, ` ! ` a pause (written as a comma here).

Input marks (only in the text we write, never in the PDF):
  -   a split inside a printed word, shown as a faint hyphen in the "Split words" view

Use:
  kn(line)  Kannada with <span class="zh|r|j|sp"> marks
  en(line)  English with the same marks
  ta(line)  Tamil script, plain
"""
import re

CONS = ['k', 'g', 'ṅ', 'c', 'j', 'ñ', 'ś', 'ṣ', 's', 'ṭ', 'ḍ', 'ṇ', 't', 'd', 'n', 'p', 'b', 'm',
        'y', 'r', 'l', 'v', 'z', 'ḻ', 'ṟ', 'h']
VOW = ['ai', 'au', 'a', 'ā', 'i', 'ī', 'u', 'ū', 'e', 'ē', 'o', 'ō', 'ṛ']
STOPS = set('k g c j ṭ ḍ t d p b'.split())
NASAL = set('ṅ ñ ṇ n m'.split())
DOUBLE_JOIN = ('kk', 'cc', 'tt', 'pp', 'ṭṭ')


def tokens(s):
    """Split a line into ('c', x) consonants, ('v', x) vowels and ('x', x) anything else."""
    out, i = [], 0
    while i < len(s):
        for v in ('ai', 'au'):
            if s.startswith(v, i):
                out.append(('v', v)); i += 2; break
        else:
            ch = s[i]
            if ch in CONS:
                out.append(('c', ch))
            elif ch in VOW:
                out.append(('v', ch))
            elif ch.isalpha():
                raise ValueError(f'unknown letter {ch!r} in {s!r}')
            else:
                out.append(('x', ch))
            i += 1
    return out


def prepare(line):
    """Normalise the printed line: ' !' becomes ',', and a word that starts with a doubled
    consonant is joined to the word before with a join mark (+)."""
    line = line.replace(' !', ',').replace('!', ',').strip()
    line = re.sub(r' (' + '|'.join(DOUBLE_JOIN) + ')', r'+\1', line)
    return line


# ---------------- Kannada ----------------
KC = dict(k='ಕ', g='ಗ', ṅ='ಙ', c='ಚ', j='ಜ', ñ='ಞ', ś='ಶ', ṣ='ಷ', s='ಸ', ṭ='ಟ', ḍ='ಡ', ṇ='ಣ', t='ತ', d='ದ',
          n='ನ', p='ಪ', b='ಬ', m='ಮ', y='ಯ', r='ರ', l='ಲ', v='ವ', z='ಯ', ḻ='ಳ', ṟ='ರ', h='ಹ')
KV = dict(a='ಅ', ā='ಆ', i='ಇ', ī='ಈ', u='ಉ', ū='ಊ', e='ಎ', ē='ಏ', ai='ಐ', o='ಒ', ō='ಓ', au='ಔ', ṛ='ಋ')
KS = dict(a='', ā='ಾ', i='ಿ', ī='ೀ', u='ು', ū='ೂ', e='ೆ', ē='ೇ', ai='ೈ', o='ೊ', ō='ೋ', au='ೌ', ṛ='ೃ')
VIR = '್'


def syllables(tk):
    """Group tokens into syllables: [consonants..., vowel or None], with the marks between them kept
    as separate items. A nasal before a stop (marks allowed between) becomes an anusvara on the
    syllable before; so does m at the end of a word."""
    items = []  # each: dict(cons=[...], vow=str|None, anus=bool) or ('x', ch)
    cur = []
    for kind, x in tk:
        if kind == 'c':
            cur.append(x)
        elif kind == 'v':
            items.append({'cons': cur, 'vow': x, 'anus': False}); cur = []
        else:
            if cur:
                items.append({'cons': cur, 'vow': None, 'anus': False}); cur = []
            items.append(('x', x))
    if cur:
        items.append({'cons': cur, 'vow': None, 'anus': False})
    return items


def next_letter(tk, i):
    """The next consonant or vowel after position i, skipping split and join marks."""
    for kind, x in tk[i + 1:]:
        if kind in ('c', 'v'):
            return kind, x
        if x not in '-+':
            return None, None
    return None, None


def kn(line):
    s = prepare(line)
    tk = tokens(s)
    # mark the nasals that become an anusvara
    anus = set()
    for i, (kind, x) in enumerate(tk):
        if kind == 'c' and x in NASAL:
            nk, nx = next_letter(tk, i)
            prev = tk[i - 1] if i else None
            if prev and prev[0] == 'c' and prev[1] == x:
                continue  # second of a doubled nasal: ನ್ನ, ಮ್ಮ
            if nk == 'c' and nx in STOPS:
                anus.add(i)
            elif x == 'm' and nk is None:
                anus.add(i)
    out = []
    cur = None  # (text, colour classes)

    def flush():
        nonlocal cur
        if cur:
            txt, cls = cur
            out.append(f'<span class="{cls}">{txt}</span>' if cls else txt)
        cur = None

    i = 0
    join_next = False
    while i < len(tk):
        kind, x = tk[i]
        if kind == 'x':
            flush()
            if x == '-':
                out.append('<span class="sp">-</span>')
            elif x == '+':
                out.append('<span class="sp">-</span>'); join_next = True
            else:
                out.append(x)
            i += 1; continue
        if i in anus:  # a nasal written as ಂ on the syllable before
            if cur:
                cur = (cur[0] + 'ಂ', cur[1])
            else:
                raise ValueError(f'anusvara with no syllable before it in {line!r}')
            i += 1; continue
        # a syllable: consonants (a cluster stops at a mark or an anusvara) then an optional vowel
        cons = []
        while i < len(tk) and tk[i][0] == 'c' and i not in anus:
            cons.append(tk[i][1]); i += 1
        vow = None
        if i < len(tk) and tk[i][0] == 'v':
            vow = tk[i][1]; i += 1
        flush()
        if cons:
            txt = VIR.join(KC[c] for c in cons) + (KS[vow] if vow is not None else VIR)
        else:
            txt = KV[vow]
        cls = ''
        if join_next:
            cls = 'j'; join_next = False
        elif 'z' in cons:
            cls = 'zh'
        elif 'ṟ' in cons:
            cls = 'r'
        cur = (txt, cls)
    flush()
    return ''.join(out)


# ---------------- English ----------------
def en(line):
    s = prepare(line)
    tk = tokens(s)
    out = []
    join = False
    i = 0
    while i < len(tk):
        kind, x = tk[i]
        prev = tk[i - 1] if i else ('x', ' ')
        nxt = tk[i + 1] if i + 1 < len(tk) else ('x', ' ')
        if kind == 'x':
            if x == '-':
                out.append('<span class="sp">-</span>')
            elif x == '+':
                out.append('<span class="sp">-</span>'); join = True
                # the doubled consonant that follows is green
                a, b = tk[i + 1][1], tk[i + 2][1]
                g = {'tt': 'tth', 'cc': 'cch'}.get(a + b, a + b).replace('ṭ', 't')
                out.append(f'<span class="j">{g}</span>'); i += 3; continue
            else:
                out.append(x)
            i += 1; continue
        if kind == 'v':
            out.append({'ā': 'aa', 'ī': 'ee', 'ū': 'oo', 'ē': 'e', 'ō': 'o', 'ṛ': 'ri'}.get(x, x))
            i += 1; continue
        c = x
        if c == 'z':
            out.append('<span class="zh">zh</span>')
        elif c == 'ṟ':
            out.append('<span class="r">r</span>')
        elif c == 't':
            if nxt == ('c', 't'):
                out.append('tth'); i += 2; continue
            out.append('th')
        elif c == 'd':
            out.append('dh')
        elif c == 'c':
            if nxt == ('c', 'c'):
                out.append('cch'); i += 2; continue
            out.append('ch')
        else:
            out.append({'ṭ': 't', 'ḍ': 'd', 'ṅ': 'n', 'ñ': 'n', 'ṇ': 'n', 'ś': 's', 'ṣ': 'sh', 'ḻ': 'l'}.get(c, c))
        i += 1
    return ''.join(out)


# ---------------- Tamil ----------------
TC = dict(k='க', g='க', ṅ='ங', c='ச', ś='ச', s='ச', j='ஜ', ñ='ஞ', ṭ='ட', ḍ='ட', ṇ='ண', t='த', d='த',
          p='ப', b='ப', m='ம', y='ய', r='ர', l='ல', v='வ', z='ழ', ḻ='ள', ṟ='ற', h='ஹ', ṣ='ஷ')
TV = dict(a='அ', ā='ஆ', i='இ', ī='ஈ', u='உ', ū='ஊ', e='எ', ē='ஏ', ai='ஐ', o='ஒ', ō='ஓ', au='ஔ')
TS = dict(a='', ā='ா', i='ி', ī='ீ', u='ு', ū='ூ', e='ெ', ē='ே', ai='ை', o='ொ', ō='ோ', au='ௌ')
PULLI = '்'


def ta(line, overrides=()):
    """Tamil script from the IAST. Doubled consonants that start a word are written the Tamil way,
    with the first half at the end of the word before (மார்கழித் திங்கள்). ṭr is ற்ற, nṟ is ன்ற.
    n is ந at the start of a word and before t/d, otherwise ன. overrides: (iast, tamil) pairs
    for words that do not follow the rules."""
    s = line.replace(' !', '').replace('!', '').replace('-', '').strip()
    s = re.sub(r' (' + '|'.join(DOUBLE_JOIN) + ')', lambda m: m.group(1)[0] + ' ' + m.group(1)[1:], s)
    words = s.split(' ')
    res = []
    for w in words:
        hit = dict(overrides).get(w)
        if hit:
            res.append(hit); continue
        w2 = w.replace('ṭr', 'ṟṟ').replace('ñj', 'ñc')
        tk = tokens(w2)
        out = []
        for i, (kind, x) in enumerate(tk):
            if kind == 'v':
                if i and tk[i - 1][0] == 'c':
                    out[-1] = out[-1][:-1] + TS[x]  # replace the pulli with the vowel sign
                else:
                    out.append(TV[x])
                continue
            if kind == 'x':
                out.append(x); continue
            if x == 'n':
                nxt = tk[i + 1] if i + 1 < len(tk) else None
                start = i == 0
                letter = 'ந' if start or (nxt and nxt[1] in ('t', 'd')) else 'ன'
                if i and tk[i - 1] == ('c', 'n') and out[-1] == 'ந' + PULLI:
                    letter = 'ந'
            else:
                letter = TC[x]
            out.append(letter + PULLI)
        res.append(''.join(out))
    return ' '.join(res)


def ta_from_pdf(line, pdf):
    """Tamil with the letters of the Tamil PDF and the word spaces of the IAST.

    pdf is the PDF line after extract.tamil_letters (its spaces are unreliable). Where the two
    differ (ந or ன, a joining consonant the IAST leaves out at the end of a line), the PDF wins.
    The PDF text cannot tell ி from ீ apart reliably, so in matching stretches the IAST's vowel is kept.
    Returns (tamil, differences)."""
    import difflib
    gen = ta(line)
    g = [c for c in gen if c != ' ']
    spaces = set()
    k = 0
    for c in gen:
        if c == ' ':
            spaces.add(k)
        else:
            k += 1
    b = [c for c in re.sub(r'[\s!,]', '', pdf)]
    fold = lambda xs: [x.replace('ீ', 'ி') for x in xs]
    sm = difflib.SequenceMatcher(None, fold(g), fold(b), autojunk=False)
    out, diffs = [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            seg = [(i, g[i]) for i in range(i1, i2)]
        else:
            diffs.append((''.join(g[i1:i2]), ''.join(b[j1:j2])))
            # the PDF letters take the place of ours; a space before position i1 is kept
            seg = [(i1, c) for c in b[j1:j2]]
            if not seg and i1 in spaces:
                out.append(' ')
        for n, (i, c) in enumerate(seg):
            if i in spaces and (op == 'equal' or n == 0):
                out.append(' ')
            out.append(c)
    return ''.join(out).strip(), diffs
