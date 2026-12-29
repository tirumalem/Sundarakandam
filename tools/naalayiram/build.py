#!/usr/bin/env python3
"""Build the Naalaayiram pages from naalayiram/data/<work>.json.

For each work with a data file, two pages in the Sundarakandam reading format:
  naalayiram/<work>-acharya.html   acharya.org text: Devanagari, Kannada, IAST, simple English
  naalayiram/<work>-prapatti.html  prapatti.com text: Tamil, Kannada, English (no Devanagari)
and naalayiram/index.html, listing every work in naalayiram/works.json.

Under each pāsuram both pages show its verse meaning in English and Kannada, from prabandham/meanings/.
Above the split blocks each pāsuram is shown as its source prints it, from naalayiram/data/printed/
(made by printed.py): Tamil and Kannada on the prapatti.com page, Tamil on the acharya.org page.

Both pages use acharya.org's chanting lines (its * marks), half-verse gaps (its ** in the middle)
and chanted-twice marks. Every script is made by the rules in convert.py; nothing is typed by hand
except the two-readings list, naalayiram/variants.json.

Usage: python3 tools/naalayiram/build.py [work ...]   (default: every work that has a data file)"""
import copy
import html
import json
import os
import re
import sys
from difflib import SequenceMatcher

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import ac_skel, pp_skel
from convert import (devanagari, double_on_second, english, from_acharya, from_prapatti, full_split, iast, join_dropped_u, kannada, like_original, middle_acharya,
                     sanskrit_devanagari, sanskrit_english, sanskrit_kannada, tamil_from_sound, tamil_join, tamil_split)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NDIR = os.path.join(ROOT, 'naalayiram')
TPL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'template.html'), encoding='utf-8').read()
WORKS = json.load(open(os.path.join(NDIR, 'works.json'), encoding='utf-8'))
VARIANTS = json.load(open(os.path.join(NDIR, 'variants.json'), encoding='utf-8'))

# Verse meanings: prabandham/meanings/<name>.txt (format in tools/prabandham/build.py; only the me: and
# mk: lines are used here). Five works keep the names of their pages with meanings.
MEANING_FILE = {'tiruppallaandu': 'thiruppallaandu', 'tiruppaavai': 'thiruppaavai',
                'tiruppalliyezhuchchi': 'thiruppalliyezhuchi', 'kanninun-siruththaambu': 'kanninun-siruththambu'}
MEANING_BLOCKS = [('men', 'Meaning'), ('mkn', 'ಅರ್ಥ (Kannada meaning)')]


def meanings(work):
    """The verse meanings of a work, by pāsuram number as on the page (1.1.1 or 1)."""
    M, cur = {}, None
    path = os.path.join(ROOT, 'prabandham', 'meanings', MEANING_FILE.get(work, work) + '.txt')
    if os.path.exists(path):
        for ln in open(path, encoding='utf-8'):
            if ln.startswith('@ '):
                cur = M.setdefault(ln[2:].strip(), {})
            elif ln[:4] in ('me: ', 'mk: ') and cur is not None:
                cur[ln[:2]] = ln[4:].strip()
    if work == 'tiruppaavai':       # pāsurams 1-3 are in the hand-made sample's data
        for q in json.load(open(os.path.join(ROOT, 'tools', 'tiruppaavai', 'data.json'), encoding='utf-8'))['pasurams']:
            M.setdefault(str(q['n']), {'me': q['me'], 'mk': q['mk']})
    return M

DEV_DIGITS = str.maketrans('0123456789', '०१२३४५६७८९')
KN_DIGITS = str.maketrans('0123456789', '೦೧೨೩೪೫೬೭೮೯')

# For each version: the script blocks, and how one piece of its own text (and of the other site's
# text, for two readings) is drawn in each block, in the Full split ('full') and Middle way ('mid').

def _ac_sound(s, mode, pp_line):
    snd = join_dropped_u(like_original(double_on_second(from_acharya(s)), from_prapatti(pp_line)), from_prapatti(pp_line), mode == 'full')
    return (snd, True) if mode == 'full' else (middle_acharya(snd), True)


def _pp_sound(s, mode, ac_line):
    snd = from_prapatti(s)
    return (full_split(snd, from_acharya(ac_line)), True) if mode == 'full' else (snd, True)


SCRIPT = {'dev': devanagari, 'kan': kannada, 'iast': iast, 'simp': english}

VERSIONS = {
    'acharya': {
        'src': 'ac', 'other': 'pp', 'lang': 'sa',
        'blocks': [('dev', 'Devanagari'), ('kan', 'Kannada'), ('iast', 'English (IAST)'), ('simp', 'English (simple)')],
        'hide': ['iast'],
        'end': {'dev': lambda n: f' ॥ {str(n).translate(DEV_DIGITS)} ॥', 'kan': lambda n: f' ॥ {str(n).translate(KN_DIGITS)} ॥',
                'iast': lambda n: f' || {n} ||', 'simp': lambda n: f' || {n} ||'},
        'printed': [('ata', 'தமிழ் (as printed, acharya.org)', 'ac_ta', 'ta')],
        'title': 'acharya.org text',
        'note': ('Each line is one chanting part and ends where the prapatti.com print ends its line; the half-verse gap is the ** of acharya.org. Full split: the words '
                 'as the original and acharya.org write them apart, a doubled sound whole on the second word. Middle way: a final u that drops before a vowel is left out '
                 'and the two words are written as one. Green after a hyphen: say the word together with the one before, no letter changes. Violet after a hyphen: the u before it drops, and the words are said as one, as written in the parentheses. Take a breath at the end of each line, so a doubled sound is not carried over from one line to the next; the small gap is the half-verse. Devanagari, '
                 'Kannada and English are made from the acharya.org letters by fixed rules, so every script says '
                 'the same sounds; the letter ಶ (ś) and the spaces between words follow the Kannada original. Sample for checking: not yet compared with a printed book. '
                 'தமிழ் (as printed): the acharya.org Tamil book, its own lines, words and * marks, not split.'),
    },
    'prapatti': {
        'src': 'pp', 'other': 'ac', 'lang': 'ta',
        'blocks': [('tam', 'தமிழ் · Tamil'), ('kan', 'ಕನ್ನಡ · Kannada'), ('simp', 'English')],
        'hide': [],
        'end': {k: (lambda n: f' ‖ {n} ‖') for k in ('tam', 'kan', 'simp')},
        'printed': [('pta', 'தமிழ் (as printed)', 'pp_ta', 'ta'), ('pkn', 'ಕನ್ನಡ (as printed)', 'pp_kn', 'kn')],
        'title': 'prapatti.com text',
        'note': ('The prapatti.com text. Each line ends where its print ends the line; the half-verse gap is the ** of acharya.org. '
                 'Full split: long words are cut into chunks where acharya.org has a word break, without changing '
                 'any letter; a doubled sound is written whole on the second word, as in the Kannada print. Middle way: the words as prapatti.com writes them. '
                 'Green after a hyphen: a doubled sound, said together with the word before. Take a breath at the '
                 'end of each line; the small gap is the half-verse. The chanted-twice marks are prapatti.com\'s own. '
                 'Kannada and English follow TIRUPPAAVAI-RULES.md. '
                 'Sample for checking: not yet compared with a printed book. '
                 'தமிழ் / ಕನ್ನಡ (as printed): the prapatti.com Tamil and Kannada editions, their own lines, words '
                 'and ⋆ marks, not split.'),
    },
}


def piece(ver, key, text, ta, mode, other):
    """Draw a piece of this version's own text in one block and split mode. other: the same piece in the other
    site's text (where the words are cut, and for acharya.org the original's ś and word spaces)."""
    if ver == 'acharya':
        snd, join = _ac_sound(text, mode, other)
        return SCRIPT[key](snd, join)
    if key == 'tam':
        if mode == 'mid':
            return tamil_join(ta)
        snd, _ = _pp_sound(text, mode, other)
        t = tamil_split(snd, ta)
        return re.sub(r'(([கசதபடற])்)(?= \2)', r'<span class="j">\1</span>', html.escape(t) if t else tamil_join(ta, join=False))
    snd, join = _pp_sound(text, mode, other)
    if mode == 'full':            # the Tamil line above keeps the halves apart, as Tamil is printed
        snd = double_on_second(snd)
    return SCRIPT[key](snd, join)


def alt_piece(ver, key, text):
    """Draw the other site's reading (two readings), as written, without split or join."""
    if ver == 'acharya':
        return SCRIPT[key](from_prapatti(text))
    if key == 'tam':
        return html.escape(tamil_from_sound(from_acharya(text)))
    return SCRIPT[key](like_original(double_on_second(from_acharya(text)), ''))


def line_mode(ver, key, p, k, mode):
    V = VERSIONS[ver]
    text, ta, other = p[V['src']][k], p['ta'][k], p[V['other']][k]
    for v in p.get('variants', []):
        if v['line'] != k + 1:
            continue
        i, it, ia = text.find(v[V['src']]), ta.find(v['ta']), other.find(v[V['other']])
        assert i >= 0 and it >= 0 and ia >= 0, (p['n'], key, v)

        def cut(s, j, w):
            return [s[:j], w, s[j + len(w):]]
        # Each of the three parts is split against the same part of the other site's line.
        parts = zip(cut(text, i, v[V['src']]), cut(ta, it, v['ta']), cut(other, ia, v[V['other']]))
        out = []
        for n, (tx, tt, to) in enumerate(parts):
            if not tx.strip():
                continue
            h = piece(ver, key, tx.strip(), tt.strip(), mode, to.strip())
            if n == 1:
                h = f'<span class="alt">{h} ({alt_piece(ver, key, v[V["other"]])})</span>'
            out.append(h)
        return ' '.join(out)
    return piece(ver, key, text, ta, mode, other)


# ---------- the split lines break where the original breaks ----------

def words(line):
    """The words of a line without its * marks and without the '-' that opens a half."""
    return [t for t in line.replace('*', ' ').split() if t != '-']


def in_common(a, b):
    """How many letters a and b share in the same order (longest common subsequence)."""
    row = [0] * (len(b) + 1)
    for x in a:
        corner = 0
        for j, y in enumerate(b, 1):
            corner, row[j] = row[j], corner + 1 if x == y else max(row[j], row[j - 1])
    return row[-1]


def cut_like(lines, model, skel, model_skel):
    """Break the words of `lines` into len(model) lines so that each sounds as near as can be to the same line of
    `model` (the same text in another spelling). Also returns how well the worst line fits (0..1)."""
    ws, n = [t for l in lines for t in words(l)], len(model)
    want = [model_skel(m) for m in model]
    own, at = set(), 0                        # the breaks of `lines` itself: kept where they are as good
    for l in lines:
        at += len(words(l)); own.add(at)
    size = [len(skel(t)) for t in ws]
    best = {0: (0, [])}                       # words used so far: (score, breaks)
    for k, m in enumerate(want):
        new = {}
        for i, (score, cuts) in best.items():
            for j in range(i + 1, len(ws) + 1):
                # acharya.org prints the closing lines of three works again: those words stay with the last line
                if k < n - 1 and sum(size[i:j]) > 1.6 * len(m) + 12:
                    break
                h = skel(' '.join(ws[i:j]))
                same = in_common(h, m)
                ends = 6 * (h[:3] == m[:3]) + 6 * (h[-3:] == m[-3:])
                v = score + 2 * same - len(h) - len(m) + ends + 5 * (j in own)
                if j not in new or v > new[j][0]:
                    new[j] = (v, cuts + [j])
        best = new
    cuts = [0] + best[len(ws)][1]
    out = [' '.join(ws[x:y]) for x, y in zip(cuts, cuts[1:])]
    assert len(out) == n and all(out), (lines, model)
    return out, min(SequenceMatcher(None, skel(x), m, False).ratio() for x, m in zip(out, want))


def cut_letters(lines, model, norm):
    """Break `lines` where `model`, the same letters, breaks."""
    ws, out, cur, k = [t for l in lines for t in l.split()], [], [], 0
    for t in ws:
        cur.append(t)
        if k < len(model) - 1 and norm(''.join(cur)) == norm(model[k]):
            out.append(' '.join(cur)); cur = []; k += 1
    out.append(' '.join(cur))
    assert len(out) == len(model), (lines, model)
    return out


def tamil_letters(s):
    return re.sub(r'[^\u0b80-\u0bff]', '', re.sub(r'\(.*?\)', '', s))


FITS = []


def kn_at(kn, i):
    return kn[i] if i < len(kn) else ''


def at_the_star(ta, kn):
    """The Tamil print sometimes runs past a break (its star) to fill the line. Where its Kannada print ends the
    line at that star, so does this: the words after it go to the next line."""
    out = list(ta)
    for i, l in enumerate(ta[:-1]):
        a, star, b = l.partition('⋆')
        if b.strip() and '⋆' not in b and len(kn) == len(ta) and '⋆' not in kn[i].rstrip(' ⋆') and kn[i].rstrip().endswith('⋆'):
            out[i], out[i + 1] = a + star, b.strip() + ' ' + out[i + 1]
        # the other way round: the last word before the star was pushed to the next line
        a, star, b = ta[i + 1].partition('⋆')
        if '⋆' not in l and b.strip() and '⋆' not in kn_at(kn, i + 1).rstrip(' ⋆') and kn_at(kn, i).rstrip().endswith('⋆') and len(kn) == len(ta):
            out[i], out[i + 1] = out[i] + ' ' + a + star, b.strip()
    return out


def as_printed(p, name):
    """Break ac, pp and ta of a pāsuram where the original (data/printed) breaks its lines. The half-verse gap
    stays only if the half ends with a line."""
    pr = p.get('printed') or {}
    if not pr.get('pp_ta'):
        return
    model = at_the_star(pr['pp_ta'], pr.get('pp_kn') or [])
    ends = lambda ls: [len(tamil_letters(''.join(ls[:i + 1]))) for i in range(len(ls))]
    old = ends(p['ta'])
    if old == ends(model):
        return
    ta = cut_letters(p['ta'], model, tamil_letters)
    # the Roman text has the same words as the Tamil, so it breaks after the same number of words
    ws, pp = ' '.join(p['pp']).split(), []
    assert len(ws) == len(' '.join(ta).split()), (name, p['n'], ws, ta)
    for l in ta:
        k = len(l.split())
        pp.append(' '.join(ws[:k])); ws = ws[k:]
    ac, r = cut_like(p['ac'], pp, ac_skel, pp_skel)
    FITS.append((r, name, 'ac', p['n'], ac, pp))
    # the two-readings list names a line by its number
    for v in p.get('variants', []):
        v['line'] = next(i for i, l in enumerate(ta) if v['ta'] in l and (len(ta) == 1 or v['ac'] in ac[i])) + 1
    if p['half_after']:
        e = old[p['half_after'] - 1]
        p['half_after'] = ends(ta).index(e) + 1 if e in ends(ta) else None
    p['ta'], p['pp'], p['ac'] = ta, pp, ac


HANG = re.compile(r'(?:th|ch|[kctp])([ ,!?*-]*)$')
KIND = {'k': 'kg', 'c': 'csśj', 't': 'td', 'p': 'pb'}


def no_hanging(lines, sound):
    """A line is followed by a breath, so a doubled consonant is not said across the break: the half that acharya.org
    leaves at the end of the line is dropped (varattanāyt / tōlā -> varattanāy / tōlā), and so is the extra half at
    the start of a line (ppaiṅgamala). prapatti.com's Kannada print writes the line ends the same way."""
    out = list(lines)
    for k, l in enumerate(out[:-1]):
        m = re.search(r'(?:^|[^kctpṭṟ])([kctp])[ ,!?*-]*$', sound(l))
        if m and sound(out[k + 1]).lstrip('- *')[:1] in tuple(KIND[m[1]]):
            out[k] = HANG.sub(r'\1', l)
    return [re.sub(r'^([- *]*)([kctp])(?=\2)', r'\1', l) for l in out]


def taniyan_as_printed(t, pp_t, name, i):
    """acharya.org's lines of a Tamil taniyan are the lines of its page, not of the verse: use the original's."""
    if t['kind'] == 'ta' and t.get('pp') is not None:
        t['ac'], r = cut_like(t['ac'], pp_t[t['pp']]['pp'], ac_skel, pp_skel)
        FITS.append((r, name, 'taniyan', i, t['ac'], pp_t[t['pp']]['pp']))


def line_html(ver, key, p, k):
    full, mid = line_mode(ver, key, p, k, 'full'), line_mode(ver, key, p, k, 'mid')
    if full == mid:
        return full
    return f'<span class="sf">{full}</span><span class="sm">{mid}</span>'


def twice(ver, p):
    return p['twice'] if ver == 'acharya' else p.get('twice_pp', p['twice'])


def label(p):
    """The pāsuram's number as people use it: 1.1.1 in works with decads, else 1."""
    return '.'.join(map(str, p['dec'] + [p['dn']])) if 'dec' in p else str(p['n'])


def verse_html(ver, w, p):
    V = VERSIONS[ver]
    gnum = w['first_number'] + p['n'] - 1
    tw2 = twice(ver, p)
    blocks = []
    pr = p.get('printed') or {}
    for key, lbl, field, lang in V['printed']:
        if pr.get(field):
            blocks.append(printed_html(key, lbl, lang, pr[field], tw2 and ver == 'prapatti',
                                       f'‖ {p["dn"] if "dn" in p else p["n"]} ‖'))
    for key, lbl in V['blocks']:
        rows = []
        n = len(p[V['src']])
        for k in range(n):
            h = line_html(ver, key, p, k)
            if k == 0 and tw2:
                h = '<span class="rep">**</span> ' + h
            if k == n - 1:
                h += ' <span class="vend">' + V['end'][key](p['dn'] if 'dn' in p else p['n']).strip() + '</span>'
            rows.append(f'<p class="ln">{h}</p>')
            if p['half_after'] == k + 1:
                rows.append('<div class="half"></div>')
        blocks.append(f'<div class="blk {key}"><p class="lbl">{lbl}</p>{"".join(rows)}</div>')
    m = p.get('mean') or {}
    for (key, lbl), k, lang in zip(MEANING_BLOCKS, ('me', 'mk'), ('en', 'kn')):
        if m.get(k):
            blocks.append(f'<div class="blk mng {key}"><p class="lbl">{lbl}</p><p lang="{lang}">{html.escape(m[k])}</p></div>')
    tw = '<span class="tw">chanted twice</span>' if tw2 else ''
    return (f'<section class="verse" id="p{p["n"]}"><div class="num">{label(p)}<span>Naalaayiram {gnum}</span>{tw}</div>'
            f'<div>{"".join(blocks)}</div></section>')


def printed_html(key, lbl, lang, lines, twice_mark, end):
    """A pāsuram as its source prints it (naalayiram/data/printed/): its own lines and words, not
    split; the source's chanting marks (⋆ or *) in grey. prapatti.com's ‡ (chanted twice) is put
    back on the first line; acharya.org's ** is in its text."""
    rows = []
    for k, l in enumerate(lines):
        h = re.sub(r'(\*+|⋆)', r'<span class="mk">\1</span>', html.escape(l))
        h = re.sub(r'^<span class="mk">\*\*</span>', '<span class="rep">**</span>', h)
        if k == 0 and twice_mark:
            h = '<span class="rep">‡</span> ' + h
        if k == len(lines) - 1:
            h += ' <span class="vend">' + end.strip() + '</span>'
        rows.append(f'<p class="ln">{h}</p>')
    return f'<div class="blk {key}" lang="{lang}"><p class="lbl">{lbl}</p>{"".join(rows)}</div>'


def decad_html(ver, d, p):
    """The heading before the first pāsuram of a decad: its number and name in each script."""
    key = '.'.join(map(str, p['dec']))
    nm = d.get('decads', {}).get(key, {})
    snd = from_prapatti(nm.get('pp', ''))
    names = [x for x in (nm.get('ta', ''), _plain(kannada(snd)), _plain(english(snd))) if x]
    return f'<h3 class="dh" id="d{key}">{key} · {" · ".join(html.escape(x) for x in names)}</h3>'


def _plain(h):
    import re
    return re.sub(r'<[^>]+>', '', h)


def taniyan_html(ver, d, t, i):
    """A taniyan as its own site gives it. Sanskrit taniyans are written from prapatti.com's IAST
    (acharya.org's English letters lose the Sanskrit sounds) when the same taniyan is there."""
    V = VERSIONS[ver]
    pp_t = d['taniyans_pp']
    if ver == 'acharya':
        by = english(from_acharya(t['by'])) if t.get('by') else ''
        twin = pp_t[t['pp']] if 'pp' in t else None
        ac_lines = t['ac']
    else:
        mine = [a for a in d['taniyans_ac'] if a.get('pp') == i - 1]
        by = english(from_acharya(mine[0]['by'])) if mine and mine[0].get('by') else ''
        twin = t
        ac_lines = mine[0]['ac'] if mine else None
    blocks = []
    for key, lbl in V['blocks']:
        if t['kind'] == 'sa' and twin:
            f = {'dev': sanskrit_devanagari, 'kan': sanskrit_kannada, 'iast': lambda x: html.escape(x.replace('ḻ', 'ḷ')),
                 'simp': sanskrit_english, 'tam': None}[key]
            rows = [html.escape(x) for x in twin['ta']] if key == 'tam' else [f(x) for x in twin['pp']]
        elif t['kind'] == 'sa':
            rows = [SCRIPT.get(key, kannada)(from_acharya(x)) for x in t['ac']]
        elif ver == 'acharya':
            rows = []
            pp_l = twin['pp'] if twin and len(twin['pp']) == len(t['ac']) else [''] * len(t['ac'])
            for x, y in zip(t['ac'], pp_l):
                f, m = (piece(ver, key, x, '', mode, y) for mode in ('full', 'mid'))
                rows.append(f if f == m else f'<span class="sf">{f}</span><span class="sm">{m}</span>')
        else:
            ac_all = ' '.join(ac_lines) if ac_lines else None
            rows = []
            for x, ta in zip(t['pp'], t['ta']):
                if ac_all:
                    f, m = (piece(ver, key, x, ta, mode, ac_all) for mode in ('full', 'mid'))
                else:
                    f = m = piece(ver, key, x, ta, 'mid', '')
                rows.append(f if f == m else f'<span class="sf">{f}</span><span class="sm">{m}</span>')
        blocks.append(f'<div class="blk {key}"><p class="lbl">{lbl}</p>' +
                      ''.join(f'<p class="ln">{r}</p>' for r in rows) + '</div>')
    kind = 'Sanskrit' if t['kind'] == 'sa' else 'Tamil'
    by_html = f'<p class="by">{by}</p>' if by else ''
    return (f'<section class="verse" id="t{i}"><div class="num">T{i}<span>taniyan · {kind}</span></div>'
            f'<div>{by_html}{"".join(blocks)}</div></section>')


BOOK = {1: 'Mudhal Ayiram', 2: 'Irandam Ayiram', 3: 'Moondram Ayiram', 4: 'Nangam Ayiram'}


def parts_of(w, d):
    """The pages of a work: one, or one per paththu for the big works."""
    if w.get('pages') != 'paththu':
        return [(None, d['pasurams'])]
    out = {}
    for p in d['pasurams']:
        out.setdefault(p['dec'][0], []).append(p)
    return sorted(out.items())


def fname_of(w, ver, part):
    return f'{w["work"]}-{ver}.html' if part is None else f'{w["work"]}-{ver}-{part}.html'


def page(ver, w, d, part, pas, nparts):
    V = VERSIONS[ver]
    other = 'prapatti' if ver == 'acharya' else 'acharya'
    body, jump = [], []
    if nparts > 1:
        links = ' '.join(f'<a href="{fname_of(w, ver, k)}"{" aria-current=page" if k == part else ""}>{k}</a>'
                         for k in range(1, nparts + 1))
        body.append(f'<nav class="parts" aria-label="Paththu">Paththu {links}</nav>')
    tans = d['taniyans_ac'] if ver == 'acharya' else d['taniyans_pp']
    if tans and part in (None, 1):
        body.append('<h2 class="sh" id="taniyans">தனியன்கள் · ತನಿಯನ್ಗಳ್ · Taniyans</h2>')
        body += [taniyan_html(ver, d, t, i + 1) for i, t in enumerate(tans)]
        jump.append('<option value="taniyans">Taniyans</option>')
    head = f'{d["name_ta"]} · {d["name_kn"]} · {d["name_en"]}' + (f' · {part}' if part else '')
    body.append(f'<h2 class="sh" id="pasurams">{head}</h2>')
    last = None
    for p in pas:
        if 'dec' in p and p['dec'] != last:
            last = p['dec']
            body.append(decad_html(ver, d, p))
            key = '.'.join(map(str, p['dec']))
            jump.append(f'<option value="d{key}">{key}</option>')
        body.append(verse_html(ver, w, p))
    if 'dec' not in pas[0]:
        jump += [f'<option value="p{p["n"]}">Pāsuram {p["n"]}</option>' for p in pas]
    fname = fname_of(w, ver, part)
    note = (html.escape(V['note']) + f' <a href="{fname_of(w, other, part)}">Open the '
            f'{VERSIONS[other]["title"]} version</a>.')
    s = w['sources']
    if ver == 'acharya':
        foot = (f'<p>Text and chanting marks: Nalayira DivyaPrabandham, {BOOK[w["ac_book"]]}, '
                f'<a href="{s["acharya"]}">acharya.org</a> (TCA Venkatesan); as printed in Tamil: the same book in '
                f'<a href="{s["acharya"].replace("-en.pdf", "-ta.pdf")}">Tamil</a>. Second readings in parentheses are from the '
                f'prapatti.com text (Sunder Kidāmbi).</p>')
    else:
        foot = (f'<p>Text: <a href="{s["roman"]}">prapatti.com Roman</a>, <a href="{s["tamil"]}">Tamil</a> and '
                f'<a href="{s["tamil"].replace("/slokas/tamil/", "/slokas/kannada/")}">Kannada</a> '
                f'editions (Sunder Kidāmbi). Half verses and word breaks: <a href="{s["acharya"]}">acharya.org</a>. '
                f'Second readings in parentheses are those of acharya.org.</p>')
    has_pr = {key for key, _, field, _ in V['printed'] if any((p.get('printed') or {}).get(field) for p in pas)}
    has_m = any(p.get('mean') for p in pas)
    foot += ('<p>Built by tools/naalayiram/build.py from naalayiram/data/'
             f'{w["work"]}.json' + (', naalayiram/data/printed (the as printed text)' if has_pr else '') + (' and prabandham/meanings. The verse meanings were written by Claude as simple '
             'helps for chanting, not taken from a vyaakhyaanam; they are to be read by someone who knows the text, '
             'the Kannada especially.</p>' if has_m else '.</p>'))
    blks = [(k, l) for k, l, _, _ in V['printed'] if k in has_pr] + V['blocks'] + (MEANING_BLOCKS if has_m else [])
    hide_css = '\n'.join(f'body.no-{k} .{k}{{display:none}}' for k, _ in blks)
    sub = f'{d["aazhvaar_en"]} · {V["title"]} · ' + (
        f'Paththu {part} of {nparts} · {len(pas)} of {len(d["pasurams"])} pāsurams' if part else f'{len(pas)} pāsurams')
    h1 = f'{d["name_kn"]} · {d["name_ta"]}' if ver == 'prapatti' else f'{d["name_kn"]} · {d["name_en"]}'
    title = f'{d["name_en"]}' + (f' {part}' if part else '') + f' — {V["title"]}'
    rep = {
        '{{LANG}}': V['lang'], '{{TITLE}}': title, '{{H1}}': h1,
        '{{SUB}}': html.escape(sub), '{{NOTE}}': note, '{{BODY}}': '\n'.join(body), '{{FOOTER}}': foot,
        '{{JUMP}}': ''.join(jump), '{{BLOCKS}}': json.dumps([[k, l] for k, l in blks], ensure_ascii=False),
        '{{DEFAULT_HIDE}}': json.dumps(V['hide']), '{{STORE}}': f'naal-{ver}', '{{FILENAME}}': fname,
        '{{HIDE_CSS}}': hide_css,
    }
    out = TPL
    for k, v in rep.items():
        assert out.count(k) >= 1, k
        out = out.replace(k, v)
    open(os.path.join(NDIR, fname), 'w', encoding='utf-8').write(out)
    return fname


AAYIRAM = {1: 'முதலாயிரம் · ಮುದಲಾಯಿರಂ · Mudhal Aayiram', 2: 'இரண்டாமாயிரம் · ಇರಂಡಾಮಾಯಿರಂ · Irandaam Aayiram',
           3: 'மூன்றாமாயிரம் (இயற்பா) · ಮೂನ್ರಾಮಾಯಿರಂ (ಇಯರ್ಪಾ) · Moonraam Aayiram (Iyarpaa)',
           4: 'நான்காமாயிரம் · ನಾನ್ಕಾಮಾಯಿರಂ · Naangaam Aayiram'}


def index(built):
    rows, cur = [], None
    for w in WORKS:
        if w['aayiram'] != cur:
            if cur is not None:
                rows.append('</ul>')
            cur = w['aayiram']
            rows.append(f'<h2>{AAYIRAM[cur]}</h2><ul>')
        last = w['first_number'] + w['count'] - 1
        nums = f'{w["first_number"]}' + (f'–{last}' if last != w['first_number'] else '')
        if w['work'] in built:
            if w.get('pages') == 'paththu':
                n = len(built[w['work']])
                links = ''.join(
                    f'<div class="pt"><b>{t}</b>' + ''.join(
                        f'<a href="{fname_of(w, ver, k)}">{k}</a>' for k in range(1, n + 1)) + '</div>'
                    for ver, t in (('acharya', 'acharya.org text'), ('prapatti', 'prapatti.com text')))
                links = f'<div class="parts">{links}</div>'
            else:
                links = (f'<a href="{w["work"]}-acharya.html">acharya.org text<small>Devanagari · Kannada · English</small></a>'
                         f'<a href="{w["work"]}-prapatti.html">prapatti.com text<small>Tamil · Kannada · English</small></a>')
        else:
            links = '<span class="soon">Not converted yet</span>'
        count = f'{w["count"]} pāsurams' if w['count'] > 1 else 'one long pāsuram'
        rows.append(f'<li><div class="nm"><b>{w["name_kn"]} · {w["name_ta"]}</b><span>{w["name_en"]} · '
                    f'{w["aazhvaar_en"]} · {count} · {nums}</span></div><div class="ls">{links}</div></li>')
    rows.append('</ul>')
    out = INDEX.replace('{{ROWS}}', '\n'.join(rows))
    open(os.path.join(NDIR, 'index.html'), 'w', encoding='utf-8').write(out)


INDEX = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%238e1016'/%3E%3Cpath d='M5.6 4.6Q7.5 4 9.4 4.6V15.5C9.4 20.4 12 23 16 23S22.6 20.4 22.6 15.5V4.6Q24.5 4 26.4 4.6V16C26.4 23.4 22.4 28 16 28S5.6 23.4 5.6 16Z' fill='%23fff'/%3E%3Cpath d='M16 4.6C17.7 10 18.3 17 17.9 23.4H14.1C13.7 17 14.3 10 16 4.6Z' fill='%23ffc22e'/%3E%3C/svg%3E">
<title>Naalaayira Divya Prabandham — chanting pages</title>
<style>
:root{color-scheme:light;--bg:#ffffff;--ink:#1b1513;--soft:#5b4f4a;--red:#a8141a;--band:#8e1016;--gold:#e2a32a;--panel:#fbf4ea}
:root[data-mode=dark]{color-scheme:dark;--bg:#141012;--ink:#f1e9e4;--soft:#c2b4ad;--red:#ff7a6b;--band:#3a0d10;--gold:#b98420;--panel:#1f191b}
@media(prefers-color-scheme:dark){:root:not([data-mode]){color-scheme:dark;--bg:#141012;--ink:#f1e9e4;--soft:#c2b4ad;--red:#ff7a6b;--band:#3a0d10;--gold:#b98420;--panel:#1f191b}}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}*{box-sizing:border-box}html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:18px/1.55 "Noto Sans",system-ui,sans-serif}
header{background:var(--band);color:#fff6ef;padding:28px 16px;padding:clamp(28px,5vw,56px) max(5vw,16px)}
.wrap{max-width:980px;margin:0 auto}
.home{color:#fff6ef;opacity:.85;text-decoration:none;font-weight:600;font-size:15px}
h1{font:600 clamp(30px,5vw,46px)/1.1 "Noto Serif Tamil","Noto Serif Kannada","Noto Serif",serif;margin:10px 0 0}
header p{margin:12px 0 0;opacity:.9}
main{padding:24px 16px;padding:clamp(24px,4vw,48px) max(5vw,16px)}
h2{font:600 26px/1.2 "Noto Serif",serif;color:var(--red);margin:0 0 12px}
ul{list-style:none;margin:0;padding:0}
li{display:flex;flex-wrap:wrap;gap:12px 24px;justify-content:space-between;align-items:center;padding:18px 0;border-top:1.5px solid var(--gold)}
.nm b{display:block;font:600 24px/1.3 "Noto Serif Kannada","Noto Serif Tamil",serif;color:var(--red)}
.nm span{color:var(--soft);font-size:16px}
.ls{display:flex;flex-wrap:wrap;gap:10px}
.ls a{display:block;padding:10px 16px;border-radius:12px;background:var(--panel);border:1.5px solid var(--gold);color:var(--ink);text-decoration:none;font-weight:600}
.ls a:hover{border-color:var(--red)}
.ls small{display:block;font-weight:400;color:var(--soft);font-size:14px}
.soon{color:var(--soft);font-size:15px}
h2{margin-top:36px}
.parts{display:grid;gap:8px}.pt{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.pt b{font-size:15px;min-width:140px}
.pt a{padding:4px 12px;border-radius:8px;background:var(--panel);border:1.5px solid var(--gold);color:var(--ink);text-decoration:none;font-weight:600}
.note{color:var(--soft);font-size:16px;max-width:70ch}
footer{padding:0 16px 40px;padding:0 max(5vw,16px) 40px;color:var(--soft);font-size:15px}
</style>
</head>
<body>
<header><div class="wrap">
<a class="home" href="../index.html">← All texts</a>
<h1>நாலாயிர திவ்யப்ரபந்தம் · ನಾಲಾಯಿರ ದಿವ್ಯಪ್ರಬಂಧಮ್</h1>
<p>Naalaayira Divya Prabandham, split for chanting, in two versions</p>
</div></header>
<main><div class="wrap">
<p class="note"><b>acharya.org text</b>: acharya.org's words and chanting marks, in Devanagari, Kannada and English.
<b>prapatti.com text</b>: prapatti.com's words, cut into the same chanting lines, in Tamil, Kannada and easy English.
Both are made by rule from the source texts. Every pāsuram has a verse meaning in English and Kannada (the Meaning switches). Pages with upanyāsam links are under Divya Prabandham on the <a href="../index.html">start page</a>.</p>
{{ROWS}}
</div></main>
<footer><div class="wrap">Sources: acharya.org (TCA Venkatesan) and prapatti.com (Sunder Kidāmbi). The source PDFs are not kept here.</div></footer>
<script>
try{var m=JSON.parse(localStorage.getItem('naal-acharya')||'{}').mode;if(m==='light'||m==='dark')document.documentElement.dataset.mode=m}catch(e){}
</script>
</body>
</html>
'''


def main(names):
    for w in WORKS:
        path = os.path.join(NDIR, 'data', w['work'] + '.json')
        if (names and w['work'] not in names) or not os.path.exists(path):
            continue
        d = json.load(open(path, encoding='utf-8'))
        M = meanings(w['work'])
        ppath = os.path.join(NDIR, 'data', 'printed', w['work'] + '.json')
        PR = {q['n']: q for q in json.load(open(ppath, encoding='utf-8'))['pasurams']} if os.path.exists(ppath) else {}
        for p in d['pasurams']:
            p['printed'] = PR.get(p['n'])
            p['mean'] = M.get(label(p))
            p['variants'] = [copy.copy(v) for v in VARIANTS if v['work'] == w['work'] and v['n'] == p['n']]
            as_printed(p, w['work'])
            p['ac'], p['pp'] = no_hanging(p['ac'], from_acharya), no_hanging(p['pp'], from_prapatti)
        for i, t in enumerate(d['taniyans_ac'], 1):
            taniyan_as_printed(t, d['taniyans_pp'], w['work'], i)
            if t['kind'] == 'ta':
                t['ac'] = no_hanging(t['ac'], from_acharya)
        P = parts_of(w, d)
        for ver in VERSIONS:
            for part, pas in P:
                page(ver, w, d, part, pas, len(P))
        print(f'Built {w["work"]}: {len(P)} page(s) per version')
    built = {}
    for w in WORKS:
        path = os.path.join(NDIR, 'data', w['work'] + '.json')
        if os.path.exists(path):
            built[w['work']] = [k for k, _ in parts_of(w, json.load(open(path, encoding='utf-8')))]
    index(built)
    print(f'Built index.html: {len(built)} works')


if __name__ == '__main__':
    main(sys.argv[1:])
