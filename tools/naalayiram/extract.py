#!/usr/bin/env python3
"""Make naalayiram/data/<work>.json from the downloaded source PDFs.

Sources (download them yourself, outside this repository; see NAALAYIRAM-REPRODUCE.md):
  <src>/ac-dp1-en.pdf                acharya.org, Mudhal Aayiram in English letters
                                     https://acharya.org/bk/eb/dp/dp1-gr-en.pdf
  <src>/pp-english-<file>.pdf        prapatti.com, the text in Roman letters (IAST)
  <src>/pp-tamil-<file>.pdf          prapatti.com, the text in Tamil letters
  (for Thiruppallaandu the taniyans are in a separate file, periyaazvaartaniyan)

What is kept for each pāsuram:
  ac   the acharya.org text, cut at its * marks (the chanting lines)
  pp   the prapatti.com Roman text, cut at its ⋆ marks
  ta   the prapatti.com Tamil text, cut at its ⋆ marks, letters put back in reading order
  twice       chanted twice (** at the start on acharya.org, ‡ on prapatti.com)
  half_after  the line after which the half-verse gap goes (** in the middle on acharya.org)

Usage: python3 -I tools/naalayiram/extract.py <src folder> [work ...]   (needs pymupdf; default: every work)"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdftext import lines as pdflines
from tamil import decode as tamil_decode
from compare import ac_skel, pp_skel

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORKS = json.load(open(os.path.join(ROOT, 'naalayiram', 'works.json'), encoding='utf-8'))

AC_HEADERS = {'Nalayira DivyaPrabandham', 'Sri:', 'Mudhal Ayiram', 'Srimathe Ramanujaya Nama:',
              'Azhvar Emberumanar Jeeyar Thiruvadigale Sharanam', 'http://acharya.org'}


# ---------- acharya.org ----------

def ac_section(L, w):
    """The lines of one work: from its taniyan heading to '... thiruvaDigaLE sharaNam'."""
    start = next(i for i, l in enumerate(L) if l == w['ac_taniyan_heading'])
    end = next(i for i in range(start, len(L)) if l_end(L[i]))
    return [l for l in L[start + 1:end] if l not in AC_HEADERS]


def l_end(l):
    return l.endswith('thiruvaDigaLE sharaNam')


def ac_parse(sec, w):
    """Split the section into taniyans and pāsurams."""
    # the work's own title line comes again after the taniyans: "<aazhvaar> aruLich cheydha" + title
    k = next(i for i in range(len(sec) - 1)
             if re.search(r'aruLich (cheydha|seydha)$', sec[i]) and sec[i + 1] == w['ac_title'])
    tani, body = sec[:k], sec[k + 2:]
    # taniyans: "<who> aruLich cheydhadhu/cheydhavai", then verses of 4 printed lines each
    tans, who, buf = [], None, []
    for l in tani:
        if re.search(r'aruLich cheydha(dhu|vai)$', l):
            who = l
            continue
        buf.append(l)
        if len(buf) == 4:
            tans.append({'by': who, 'kind': 'sa' if '|' in ''.join(buf) else 'ta', 'ac': buf})
            buf = []
    assert not buf, (w['work'], buf)
    # pāsurams: text, then the number alone on a line; skip subtitles before the first one
    pas, buf, n = [], [], 1
    for l in body:
        if l.startswith('aDivaravu'):
            break
        if re.fullmatch(r'\d+', l):
            assert int(l) == n, (w['work'], l, n)
            pas.append(ac_pasuram(' '.join(buf), n, w))
            buf, n = [], n + 1
            continue
        if not buf and '*' not in l and n == 1:
            continue                       # a subtitle such as "nammAzhvAr viShayam"
        buf.append(l)
    assert not buf, (w['work'], buf)
    return tans, pas


def ac_pasuram(text, n, w):
    toks = text.split()
    twice = bool(toks) and toks[0] == '**'
    if twice:
        toks = toks[1:]
    segs, cur, half = [], [], None
    for t in toks:
        if t in ('*', '**'):
            segs.append(' '.join(cur))
            cur = []
            if t == '**':
                half = len(segs)
        elif t.endswith('*') and t.strip('*'):
            raise ValueError(f'{w["work"]} {n}: star glued to a word: {t}')
        else:
            cur.append(t)
    if cur:
        segs.append(' '.join(cur))
    if half == len(segs):
        half = None
    return {'n': n, 'twice': twice, 'half_after': half, 'ac': segs}


# ---------- prapatti.com ----------

def pp_lines(path, w, tamil=False):
    """The lines of a prapatti.com PDF, without the running headers. Tamil is put in reading order."""
    L = pdflines(path)
    if tamil:
        L = [tamil_decode(l) for l in L]
    heads = set(w.get('pp_headers', [])) | {'www.prapatti.com', 'Sunder Kidāmbi', 'This document has been prepared by'}
    out = []
    for l in L:
        if l in heads or re.fullmatch(r'\d+', l):
            continue
        out.append(l)
    return out


VERSE_END = re.compile(r'\s*Á\s*Á\s*([\d.]+)\s*Á\s*Á\s*$')


def pp_parse(L, w, first):
    """Pāsurams from the line `first` on, each a list of ⋆ lines."""
    i = next(k for k, l in enumerate(L) if l.startswith(first) or l.startswith('‡ ' + first))
    pas, segs, carry = [], [], ''
    rows = []
    for l in L[i:]:                               # a ⋆ inside a line ends a part too
        parts = l.split('⋆')
        rows += [x.strip() + ' ⋆' for x in parts[:-1]] + ([parts[-1].strip()] if parts[-1].strip() else [])
    for l in rows:
        m = VERSE_END.search(l)
        if m:
            segs.append((carry + ' ' + l[:m.start()]).strip())
            twice = segs[0].startswith('‡')
            segs[0] = segs[0].lstrip('‡ ').strip()
            pas.append({'n': int(m.group(1).split('.')[-1]), 'twice': twice, 'segs': segs})
            segs, carry = [], ''
            if len(pas) == w['count']:
                break
            continue
        if l.endswith('⋆'):
            segs.append((carry + ' ' + l[:-1]).strip())
            carry = ''
        else:
            carry = (carry + ' ' + l).strip()     # a line that runs on (no ⋆ at its end)
    assert len(pas) == w['count'], (w['work'], len(pas))
    return pas


def pp_taniyans(L, start, stop, shape=None):
    """Taniyans between the lines `start` and `stop`: Sanskrit ones end with ÁÁ, Tamil ones with a
    line that has no ⋆. The Tamil PDFs leave out some of the marks, so for them `shape` (the kinds
    and line counts found in the Roman PDF) is used instead."""
    i = L.index(start) + 1
    j = next(k for k in range(i, len(L)) if L[k].lstrip('‡ ').startswith(stop))
    if shape:
        body, tans = L[i:j], []
        assert len(body) == sum(len(t['lines']) for t in shape), (start, len(body))
        for t in shape:
            n = len(t['lines'])
            lines = [re.sub(r'\s*[Á⋆](\s*Á)*\s*$', '', x).strip() for x in body[:n]]
            tans.append({'kind': t['kind'], 'lines': lines})
            body = body[n:]
        return tans
    tans, buf, tamil = [], [], False
    for l in L[i:j]:
        if not buf:
            tamil = l.endswith('⋆')           # a Tamil venba's first line ends with ⋆
        if l.replace(' ', '').endswith('ÁÁ'):
            buf.append(re.sub(r'\s*Á\s*Á\s*$', '', l))
            tans.append({'kind': 'sa', 'lines': [re.sub(r'\s*Á\s*$', '', x) for x in buf]})
            buf = []
        elif l.endswith('⋆'):
            buf.append(l[:-1].strip())
        else:
            buf.append(l)
            if tamil:
                tans.append({'kind': 'ta', 'lines': buf})
                buf = []
    assert not buf, buf
    return tans


# Misprints in the acharya.org book, corrected here (work, pāsuram, wrong, right)
AC_FIXES = [
    ('tiruppalliyezhuchchi', 7, 'una kOyilin', 'un kOyilin'),
    ('kanninun-siruththaambu', 6, 'thirukkugUr', 'thirukkurugUr'),
]


def merge_to(ac, pp, ta):
    """When prapatti.com breaks a line that acharya.org keeps whole, join prapatti.com's parts so
    both have acharya.org's lines. Parts are matched by the length of their sound skeletons."""
    n, m = len(ac), len(pp)
    if m == n:
        return pp, ta, []
    assert m > n, (ac, pp)
    A = [len(ac_skel(x)) for x in ac]
    P = [len(pp_skel(x)) for x in pp]
    INF = float('inf')
    best = [[INF] * (m + 1) for _ in range(n + 1)]
    back = [[0] * (m + 1) for _ in range(n + 1)]
    best[0][0] = 0
    for i in range(1, n + 1):
        for j in range(i, m + 1):
            for k in range(i - 1, j):
                c = best[i - 1][k] + abs(sum(P[k:j]) - A[i - 1])
                if c < best[i][j]:
                    best[i][j], back[i][j] = c, k
    cuts, j = [], m
    for i in range(n, 0, -1):
        k = back[i][j]
        cuts.append((k, j))
        j = k
    cuts.reverse()
    pp2 = [' '.join(pp[a:b]) for a, b in cuts]
    ta2 = [' '.join(ta[a:b]) for a, b in cuts] if len(ta) == m else ta
    return pp2, ta2, [i + 1 for i, (a, b) in enumerate(cuts) if b - a > 1]


def clean_pp(s):
    return ' '.join(s.replace(' !', '!').replace(' ?', '?').split())


def main(src, names):
    L_ac = pdflines(os.path.join(src, 'ac-dp1-en.pdf'))
    for w in WORKS:
        if names and w['work'] not in names:
            continue
        sec = ac_section(L_ac, w)
        ac_tans, ac_pas = ac_parse(sec, w)
        assert len(ac_pas) == w['count'], (w['work'], len(ac_pas))
        f = w['pp_file']
        en = pp_lines(os.path.join(src, f'pp-english-{f}.pdf'), w)
        ta = pp_lines(os.path.join(src, f'pp-tamil-{f}.pdf'), w, tamil=True)
        pp_pas = pp_parse(en, w, w['pp_first'])
        ta_pas = pp_parse(ta, w, w['ta_first'])
        if w.get('pp_taniyan_file'):
            tf = w['pp_taniyan_file']
            en_t = pp_lines(os.path.join(src, f'pp-english-{tf}.pdf'), w)
            ta_t = pp_lines(os.path.join(src, f'pp-tamil-{tf}.pdf'), w, tamil=True)
        else:
            en_t, ta_t = en, ta
        pp_tans = pp_taniyans(en_t, w['pp_taniyan_start'], w['pp_taniyan_stop'])
        ta_tans = pp_taniyans(ta_t, w['ta_taniyan_start'], w['ta_taniyan_stop'], pp_tans)
        assert len(ac_tans) == len(pp_tans) == len(ta_tans), (w['work'], len(ac_tans), len(pp_tans), len(ta_tans))
        tans = []
        for a, p, t in zip(ac_tans, pp_tans, ta_tans):
            assert a['kind'] == p['kind'] == t['kind'], (w['work'], a, p, t)
            tans.append({'kind': a['kind'], 'by': a['by'], 'ac': a['ac'],
                         'pp': [clean_pp(x) for x in p['lines']],
                         'ta': [clean_pp(x) for x in t['lines']]})
        pas = []
        for a, p, t in zip(ac_pas, pp_pas, ta_pas):
            assert a['n'] == p['n'] == t['n'], (w['work'], a['n'], p['n'], t['n'])
            for fw, fn, wrong, right in AC_FIXES:
                if fw == w['work'] and fn == a['n']:
                    hit = [k for k, x in enumerate(a['ac']) if wrong in x]
                    assert len(hit) == 1, (fw, fn, wrong)
                    a['ac'][hit[0]] = a['ac'][hit[0]].replace(wrong, right)
            pp_s = [clean_pp(x) for x in p['segs']]
            ta_s = [clean_pp(x) for x in t['segs']]
            pp_s, ta_s, joined = merge_to(a['ac'], pp_s, ta_s)
            assert len(a['ac']) == len(pp_s) == len(ta_s), (w['work'], a['n'], len(a['ac']), len(pp_s), len(ta_s))
            assert a['twice'] == p['twice'], (w['work'], a['n'])
            e = {'n': a['n'], 'twice': a['twice'], 'half_after': a['half_after'],
                 'ac': a['ac'], 'pp': pp_s, 'ta': ta_s}
            if joined:
                e['pp_joined'] = joined
            pas.append(e)
        out = {k: w[k] for k in ('work', 'name_en', 'name_kn', 'name_ta', 'aazhvaar_en', 'aazhvaar_kn',
                                 'aazhvaar_ta', 'aayiram', 'sources', 'first_number')}
        out['taniyans'] = tans
        out['pasurams'] = pas
        path = os.path.join(ROOT, 'naalayiram', 'data', w['work'] + '.json')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
        print(f"{w['work']}: {len(tans)} taniyans, {len(pas)} pāsurams")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
