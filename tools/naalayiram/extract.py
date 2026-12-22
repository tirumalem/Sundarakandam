#!/usr/bin/env python3
"""Make naalayiram/data/<work>.json from the downloaded source PDFs.

Sources (download them yourself, outside this repository; see NAALAYIRAM-REPRODUCE.md):
  <src>/ac-dp<book>-en.pdf      acharya.org, one Aayiram in English letters (book 1 to 4)
                                https://acharya.org/bk/eb/dp/dp<book>-gr-en.pdf
  <src>/pp-english-<file>.pdf   prapatti.com, one work in Roman letters (IAST)
  <src>/pp-tamil-<file>.pdf     prapatti.com, the same work in Tamil letters
<file> is the last part of the work's `pp_file` in naalayiram/works.json.

What is kept for each pāsuram:
  ac   the acharya.org text, cut at its * marks (the chanting lines)
  pp   the prapatti.com Roman text, grouped into the same lines
  ta   the prapatti.com Tamil text, grouped into the same lines
  twice       chanted twice (** at the start on acharya.org, ‡ on prapatti.com)
  half_after  the line after which the half-verse gap goes (** in the middle on acharya.org)
  dec, dn     for works in decads: [paththu, thirumozhi] (or [thirumozhi]) as acharya.org counts
              them, and the pāsuram's number inside its decad
  pp_id       prapatti.com's number for the pāsuram

Usage: python3 -I tools/naalayiram/extract.py <src folder> [work ...]   (needs pymupdf; default: every work)"""
import difflib
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdftext import lines as pdflines
from tamil import decode as tamil_decode
from compare import ac_skel, pp_skel, ta_letters

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORKS = json.load(open(os.path.join(ROOT, 'naalayiram', 'works.json'), encoding='utf-8'))


# ---------- acharya.org ----------

AC_HEADERS = {'Nalayira DivyaPrabandham', 'Sri:', 'Srimathe Ramanujaya Nama:', 'http://acharya.org',
              'Azhvar Emberumanar Jeeyar Thiruvadigale Sharanam',
              'Mudhal Ayiram', 'Irandam Ayiram', 'Moondram Ayiram', 'Nangam Ayiram'}
AC_START = re.compile(r'(aruLich?\s+(chey|sey)(dha|da|tha|ta)|thiruvAy malarndharuLiya)$')
AC_BY = re.compile(r'aruLich?\s+(chey|sey)(dh|d|th|t)(adhu|athu|adu|avai)$')
ORDINAL = ['mudhal', 'iraNDAm', 'mUnRAm', 'nAnkAm', 'aindhAm', 'ARAm', 'EzhAm', 'eTTAm', 'onbadhAm', 'paththAm',
           'padhinOrAm', 'panniraNDAm', 'padhinmUnRAm', 'padhinAnkAm']
ORD_ALT = {'muthal': 1, 'nAlAm': 4, 'nAngAm': 4, 'onbathAm': 9, 'paththAm': 10}

_books = {}


def ordinal(word):
    return ORDINAL.index(word) + 1 if word in ORDINAL else ORD_ALT[word]


def ac_units(src, book):
    """The book cut into units. A unit starts with '<aazhvaar> aruLich cheydha' and runs to the next.
    Its heads are the lines before its first verse or taniyan; its body stops at the aDivaravu."""
    if book in _books:
        return _books[book]
    L = [l for l in pdflines(os.path.join(src, f'ac-dp{book}-en.pdf')) if l not in AC_HEADERS]
    units, cur = [], None
    for l in L:
        if AC_START.search(l):
            cur = []
            units.append(cur)
        elif cur is not None:
            cur.append(l)
    out = []
    for ls in units:
        k = 0
        while k < len(ls) and '*' not in ls[k] and not AC_BY.search(ls[k]):
            k += 1
        body = ls[k:]
        cut = next((i for i, l in enumerate(body) if l.startswith('aDivaravu') or l.endswith('sharaNam')), len(body))
        body = body[:cut]
        out.append({'heads': ls[:k], 'body': body, 'tan': bool(body) and AC_BY.search(body[0]) is not None})
    _books[book] = out
    return out


def ac_taniyans(body):
    """'<who> aruLich cheydhadhu' lines, then verses. A Tamil venba ends at its first line without
    a *; a Sanskrit verse ends with ||."""
    tans, who, i = [], None, 0
    while i < len(body):
        if AC_BY.search(body[i]):
            who, i = body[i], i + 1
            continue
        nxt = body[i:i + 4]
        j = i
        if any('*' in x for x in nxt) and not any('|' in x for x in nxt):
            # a venba has at least 4 lines; it ends at a line without * (or before the next author)
            while j < len(body) - 1 and not AC_BY.search(body[j + 1]) and ('*' in body[j] or j - i < 3):
                j += 1
            kind = 'ta'
        else:
            while j < len(body) - 1 and not body[j].rstrip().endswith('||'):
                j += 1
            kind = 'sa'
        tans.append({'by': who, 'kind': kind, 'ac': body[i:j + 1]})
        i = j + 1
    return tans


def ac_pasuram(text, w):
    toks = re.sub(r'\s*(\*+)\s*', r' \1 ', text).split()     # a * written against a word
    twice = bool(toks) and toks[0] == '**'
    if twice:
        toks = toks[1:]
    segs, cur, half = [], [], None
    for t in toks:
        if t in ('*', '**'):
            if ' '.join(cur).strip(' -'):
                segs.append(' '.join(cur))
            cur = []
            if t == '**':
                half = len(segs)
        else:
            cur.append(t)
    if ' '.join(cur).strip(' -'):
        segs.append(' '.join(cur))
    if half is not None and (half >= len(segs) or half == 0):
        half = None
    return {'twice': twice, 'half_after': half, 'ac': segs}


def ac_verses(body, w):
    """The verses of one unit: text, then the number alone on a line."""
    body = [l for l in body if 'aDivaravu' not in l]        # 'dasaka aDivaravu' after every ten
    if w.get('kind') == 'single':
        return [ac_pasuram(' '.join(body), w)]
    if w.get('kind') == 'madal':
        return [{'text': ' '.join(body)}]       # cut into kannis later, where prapatti.com numbers them
    pas, buf, n = [], [], 1
    for l in body:
        if re.fullmatch(r'\d+', l):
            assert int(l) == n, (w['work'], l, n)
            pas.append(ac_pasuram(' '.join(buf), w))
            buf, n = [], n + 1
            continue
        buf.append(l)
    assert '*' not in ' '.join(buf), (w['work'], buf)       # only the end of an aDivaravu may be left
    return pas


def ac_work(src, w):
    title = w['ac_title']
    U = ac_units(src, w['ac_book'])
    tan_title = w.get('ac_taniyans_of', title)
    tans = [t for u in U if u['tan'] and tan_title in u['heads'] for t in ac_taniyans(u['body'])]
    pas, paththu, tm, heads = [], 0, 0, {}
    for u in U:
        if u['tan'] or title not in u['heads']:
            continue
        vs = ac_verses(u['body'], w)
        if w.get('decads'):
            ph = [h for h in u['heads'] if h.endswith(' paththu')]
            if ph and ordinal(ph[0].split()[0]) != paththu:
                paththu, tm = ordinal(ph[0].split()[0]), 0
            tm += 1
            dec = [paththu, tm] if paththu else [tm]
            for k, v in enumerate(vs):
                v['dec'], v['dn'] = dec, k + 1
        pas += vs
    return tans, pas


# ---------- prapatti.com ----------

VERSE_END = re.compile(r'\s*Á\s*Á\s*(\d+(?:\.\d+)*)\s*Á\s*Á\s*$')
DEC_HEAD = re.compile(r'^(\d+(?:\.\d+)*) – (.*)$')
JUNK = re.compile(r'^(www\.prapatti\.com|Sunder Kidāmbi|\d+|śrīḥ|śrīmatē .*|ஶ்ரீ:|ஶ்ரீமதே .*|ಶ್ರೀಃ|ಶ್ರೀಮತೇ .*|'
                  r'.*taniya(n|ṅgaḻ|ngaḻ)|.*தனியன்(கள்)?|.*ತನಿಯನ್(ಗಳ್)?|.*(muṭriṭru|முற்றிற்று|ಮುಟ್ರಿಟ್ರು)|'
                  r'.*(śaraṇam|சரணம்|ಶರಣಂ))$')
ADIVARAVU = ('aḍivaravu', 'அடிவரவு', 'ಅಡಿವರವು')
SARANAM = ('śaraṇam', 'சரணம்', 'ಶರಣಂ')


def pp_rows(path, tamil, L=None, with_lines=False):
    """The text rows of a prapatti.com PDF, cut at ⋆, without the title page, contents, running
    heads, decad headings and aḍivaravu. Also returns the decad names by number.
    L: the PDF's lines, already read (printed.py passes the decoded Kannada lines).
    with_lines: also return, for each row, the number of the PDF line it came from."""
    if L is None:
        L = pdflines(path)
        if tamil:
            L = [tamil_decode(l) for l in L]
    start = next(i for i, l in enumerate(L) if l.startswith('His Holiness')) + 1
    dots = [i for i, l in enumerate(L) if '. . .' in l]
    if dots:
        start = dots[-1] + 1
    counts = Counter(L[start:])
    names, keep, skip = {}, [], False
    for li in range(start, len(L)):
        l = L[li]
        m = DEC_HEAD.match(l)
        if m:
            names.setdefault(m.group(1), m.group(2))
            continue
        if l.startswith(ADIVARAVU):
            skip = True
        if skip:
            if l.endswith(SARANAM):
                skip = False
            continue
        if JUNK.match(l):
            continue
        if counts[l] >= 3 and '⋆' not in l and 'Á' not in l:     # a running head
            continue
        keep.append((l, li))
    rows, ids = [], []
    for l, li in keep:
        parts = l.split('⋆')
        got = [x.strip() + ' ⋆' for x in parts[:-1] if x.strip()]
        if parts[-1].strip():
            got.append(parts[-1].strip())
        rows += got
        ids += [li] * len(got)
    return (rows, names, ids) if with_lines else (rows, names)


def pp_items(rows):
    """Taniyans (before the first verse) and verses. A verse ends with its number between Á Á; a
    Sanskrit taniyan with Á Á alone; a Tamil taniyan with a row that has no ⋆."""
    tans, pas, buf, verse = [], [], [], False
    for r in rows:
        verse = verse or r.startswith('‡')       # ‡ starts a verse: no more taniyans
        m = VERSE_END.search(r)
        if m:
            buf.append(r[:m.start()].strip())
            twice = buf[0].startswith('‡')
            buf[0] = buf[0].lstrip('‡ ').strip()
            pas.append({'id': m.group(1), 'twice': twice, 'rows': buf})
            buf = []
            continue
        if pas or verse:
            buf.append(r)
            continue
        if r.replace(' ', '').endswith('ÁÁ'):
            buf.append(re.sub(r'\s*Á\s*Á\s*$', '', r))
            tans.append({'kind': 'sa', 'lines': [re.sub(r'\s*[Á⋆]\s*$', '', x).strip() for x in buf]})
            buf = []
            continue
        buf.append(r)
        if not r.endswith(('⋆', 'Á')) and any(x.endswith('⋆') for x in buf):
            tans.append({'kind': 'ta', 'lines': [re.sub(r'\s*[Á⋆]\s*$', '', x).strip() for x in buf]})
            buf = []
    return tans, pas


def parts_of(rows):
    """A verse's rows as chanting parts: a row without ⋆ runs on into the next."""
    segs, carry = [], ''
    for r in rows:
        if r.endswith('⋆'):
            segs.append((carry + ' ' + r[:-1]).strip())
            carry = ''
        else:
            carry = (carry + ' ' + r).strip()
    if carry:
        segs.append(carry)
    return segs


def pp_work(src, w, tamil):
    lang = 'tamil' if tamil else 'english'
    f = w['pp_file'].split('/')[-1]
    rows, names = pp_rows(os.path.join(src, f'pp-{lang}-{f}.pdf'), tamil)
    tans, pas = pp_items(rows)
    if w.get('pp_taniyan_file'):
        tf = w['pp_taniyan_file'].split('/')[-1]
        tans, _ = pp_items(pp_rows(os.path.join(src, f'pp-{lang}-{tf}.pdf'), tamil)[0])
    skip = tuple(d + '.' for d in w.get('pp_skip_decads', []))
    return tans, [p for p in pas if not p['id'].startswith(skip)], names


def clean_pp(s):
    s = re.sub(r'(\S) - (\S)', r'\1\2', s)          # a word broken with a hyphen at a line end
    return ' '.join(s.replace(' !', '!').replace(' ?', '?').split())


# ---------- lining up ----------

def cut_at(skels, text, letters):
    """Cut `text` into as many parts as `skels` (the sound skeletons of the parts wanted), at the
    word boundaries nearest to where each part ends. `letters` is the text as (skeleton, index)."""
    rs, bounds = '', []
    for k in skels:
        rs += k
        bounds.append(len(rs))
    ts, pos = '', []
    for letters_, i in letters:
        for ch in letters_:
            if not ts or ts[-1] != ch:
                ts += ch
                pos.append(i)
    blocks = difflib.SequenceMatcher(None, rs, ts, autojunk=False).get_matching_blocks()

    def to_text(b):
        for a, t, size in blocks:
            if a <= b <= a + size:
                return t + (b - a)
        prev = max((blk for blk in blocks if blk[0] + blk[2] <= b), key=lambda x: x[0], default=(0, 0, 0))
        return prev[1] + prev[2]
    spaces = [j for j, ch in enumerate(text) if ch == ' ']
    cuts = []
    for b in bounds[:-1]:
        k = to_text(b)
        i = pos[k] if k < len(pos) else len(text)
        c = min(spaces, key=lambda j: abs(j - i)) if spaces else i
        cuts.append(max([c] + cuts))
    out, last = [], 0
    for c in cuts + [len(text)]:
        out.append(text[last:c].strip())
        last = c
    return out


def split_like(roman, tamil):
    """Cut the Tamil text where the Roman parts end."""
    text = ' '.join(tamil)
    return cut_at([pp_skel(r) for r in roman], text, ta_letters(text))


def pp_letters(text, skel=pp_skel):
    out, i = [], 0
    for w in text.split(' '):
        out.append([skel(w), i])
        i += len(w) + 1
    return out


def madal_kannis(ac_text, en_pas, w):
    """A madal is one long text on acharya.org; prapatti.com numbers its kannis. Cut the
    acharya.org text where each prapatti.com kanni ends, matched by sound."""
    text = ' '.join(ac_text.split())
    parts = cut_at([pp_skel(' '.join(p['rows'])) for p in en_pas], text, pp_letters(text, ac_skel))
    return [ac_pasuram(x, w) for x in parts]


def align(ac, pp, ta):
    """Group the lines of both sites so each group says the same words. Most pāsurams are 1 to 1.
    Where prapatti.com breaks a line that acharya.org keeps whole, its parts are joined; where
    acharya.org breaks more, its lines are joined. Returns the groups, the joins, and for each
    acharya.org line the group it went to."""
    n, m = len(ac), len(pp)
    if n == m:
        return ac, pp, ta, [], [], list(range(n))
    A = [len(ac_skel(x)) for x in ac]
    P = [len(pp_skel(x)) for x in pp]
    INF = float('inf')
    best = [[INF] * (m + 1) for _ in range(n + 1)]
    back = {}
    best[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if best[i][j] == INF:
                continue
            for a in range(1, 5):
                for b in range(1, 5):
                    if i + a > n or j + b > m or (a > 1 and b > 1):
                        continue
                    c = best[i][j] + abs(sum(A[i:i + a]) - sum(P[j:j + b])) + 3 * (a - 1) + 3 * (b - 1)
                    if c < best[i + a][j + b]:
                        best[i + a][j + b] = c
                        back[(i + a, j + b)] = (i, j)
    if (n, m) not in back:
        # too different to join: cut prapatti.com's text at acharya.org's line ends
        text = ' '.join(pp)
        pp2 = cut_at([ac_skel(x) for x in ac], text, pp_letters(text))
        return ac, pp2, split_like(pp2, ta), [], [-1], list(range(n))
    groups, ij = [], (n, m)
    while ij != (0, 0):
        groups.append((back[ij], ij))
        ij = back[ij]
    groups.reverse()
    ac2, pp2, ta2, ac_j, pp_j, amap = [], [], [], [], [], []
    for (i0, j0), (i1, j1) in groups:
        if i1 - i0 > 1:
            # acharya.org breaks more: cut prapatti.com's line at the same words, if it cuts cleanly
            line = pp[j0]
            parts = cut_at([ac_skel(x) for x in ac[i0:i1]], line, pp_letters(line))
            if all(parts):
                tparts = split_like(parts, [ta[j0]])
                if all(tparts):
                    for k in range(i1 - i0):
                        ac2.append(ac[i0 + k])
                        pp2.append(parts[k])
                        ta2.append(tparts[k])
                        amap.append(len(ac2) - 1)
                        pp_j.append(-len(ac2))      # negative: a prapatti.com line cut here
                    continue
        ac2.append(' '.join(ac[i0:i1]))
        pp2.append(' '.join(pp[j0:j1]))
        ta2.append(' '.join(ta[j0:j1]))
        amap += [len(ac2) - 1] * (i1 - i0)
        if i1 - i0 > 1:
            ac_j.append(len(ac2))
        if j1 - j0 > 1:
            pp_j.append(len(pp2))
    return ac2, pp2, ta2, ac_j, pp_j, amap


# Misprints in the acharya.org books, corrected here (work, pāsuram, wrong, right)
AC_FIXES = [
    ('tiruppalliyezhuchchi', 7, 'una kOyilin', 'un kOyilin'),
    ('kanninun-siruththaambu', 6, 'thirukkugUr', 'thirukkurugUr'),
]


def match_taniyans(ac_t, pp_t):
    """Which prapatti.com taniyan each acharya.org taniyan is, by sound (None if not there)."""
    used, out = set(), []
    for a in ac_t:
        sa = ac_skel(' '.join(a['ac']))
        best, bi = 0.0, None
        for k, p in enumerate(pp_t):
            if k in used:
                continue
            r = difflib.SequenceMatcher(None, sa, pp_skel(' '.join(p['pp'])), autojunk=False).ratio()
            if r > best:
                best, bi = r, k
        e = {'kind': a['kind'], 'by': a['by'], 'ac': a['ac']}
        if best > 0.6:
            used.add(bi)
            e['pp'] = bi
        out.append(e)
    return out


def main(src, names):
    for w in WORKS:
        if names and w['work'] not in names:
            continue
        ac_tans, ac_pas = ac_work(src, w)
        en_tans, en_pas, en_names = pp_work(src, w, False)
        ta_tans, ta_pas, ta_names = pp_work(src, w, True)
        if w.get('kind') == 'madal':
            ac_pas = madal_kannis(ac_pas[0]['text'], en_pas, w)
        for who, got in (('acharya.org', ac_pas), ('prapatti.com', en_pas), ('prapatti.com Tamil', ta_pas)):
            assert len(got) == w['count'], (w['work'], who, len(got), w['count'])
        # The Tamil PDFs leave out some taniyan marks and wrap lines differently, so cut the Tamil
        # taniyans where the Roman lines end
        en_lines = [l for t in en_tans for l in t['lines']]
        flat = split_like(en_lines, [r for t in ta_tans for r in t['lines']])
        pp_t = []
        for t in en_tans:
            k = len(t['lines'])
            pp_t.append({'kind': t['kind'], 'pp': [clean_pp(x) for x in t['lines']],
                         'ta': [clean_pp(x) for x in flat[:k]]})
            flat = flat[k:]
        ac_t = match_taniyans(ac_tans, pp_t)
        pas = []
        for k, (a, p, t) in enumerate(zip(ac_pas, en_pas, ta_pas)):
            n = k + 1
            assert p['id'] == t['id'], (w['work'], n, p['id'], t['id'])
            for fw, fn, wrong, right in AC_FIXES:
                if fw == w['work'] and fn == n:
                    hit = [i for i, x in enumerate(a['ac']) if wrong in x]
                    assert len(hit) == 1, (fw, fn, wrong)
                    a['ac'][hit[0]] = a['ac'][hit[0]].replace(wrong, right)
            pp_s = [clean_pp(x) for x in parts_of(p['rows'])]
            ta_s = [clean_pp(x) for x in parts_of(t['rows'])]
            if len(ta_s) != len(pp_s):
                ta_s = split_like(pp_s, ta_s)
                print(f"  {w['work']} {n}: Tamil parts cut to match the Roman")
            ac_s, pp_s, ta_s, ac_j, pp_j, amap = align(a['ac'], pp_s, ta_s)
            half = a['half_after']
            if half is not None:
                half = amap[half - 1] + 1 if amap[half] != amap[half - 1] else None
            e = {'n': n, 'twice': a['twice'], 'twice_pp': p['twice'], 'half_after': half,
                 'ac': ac_s, 'pp': pp_s, 'ta': ta_s, 'pp_id': p['id']}
            if 'dec' in a:
                e['dec'], e['dn'] = a['dec'], a['dn']
            if pp_j:
                e['pp_joined'] = pp_j
            if ac_j:
                e['ac_joined'] = ac_j
            pas.append(e)
        decs = {}
        if w.get('decads'):
            ac_sizes = list(Counter(tuple(e['dec']) for e in pas).values())
            pp_sizes = list(Counter(e['pp_id'].rsplit('.', 1)[0] for e in pas).values())
            assert ac_sizes == pp_sizes, (w['work'], 'decad sizes differ', ac_sizes, pp_sizes)
            for e in pas:
                pid = e['pp_id'].rsplit('.', 1)[0]
                decs.setdefault('.'.join(map(str, e['dec'])), {'pp': en_names.get(pid, ''), 'ta': ta_names.get(pid, '')})
        out = {k: w[k] for k in ('work', 'name_en', 'name_kn', 'name_ta', 'aazhvaar_en', 'aazhvaar_kn',
                                 'aazhvaar_ta', 'aayiram', 'sources', 'first_number')}
        out['taniyans_ac'] = ac_t
        out['taniyans_pp'] = pp_t
        if decs:
            out['decads'] = decs
        out['pasurams'] = pas
        path = os.path.join(ROOT, 'naalayiram', 'data', w['work'] + '.json')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
        nj = sum(1 for e in pas if 'pp_joined' in e or 'ac_joined' in e)
        print(f"{w['work']}: {len(ac_t)} acharya.org + {len(pp_t)} prapatti.com taniyans, {len(pas)} pāsurams, "
              f"{nj} with lines joined")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
