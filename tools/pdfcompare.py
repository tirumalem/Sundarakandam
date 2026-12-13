#!/usr/bin/env python3
"""Compare data/sarga-NN.json with the prapatti.com Sundara Kandam PDF
(Sunder Kidambi, "sundarakaandam-prap-sans.pdf"; download it from
https://www.prapatti.com/slokas/sanskrit/Raamaayanam/sundarakaandam.pdf
and put it in the project folder; it is not kept in git).

Needs PyMuPDF:  python3 -m venv .venv && .venv/bin/pip install pymupdf
Run with that Python, e.g.  .venv/bin/python tools/pdfcompare.py counts

  counts            verse count per sarga, PDF vs ours
  pages N           PDF page range of sarga N
  render P [Q]      save pages P..Q as images in pdfpages/ (read these; see below)
  compare N         verses found only in the PDF / only in ours, for sarga N (rough)

The PDF looks right on screen, but its text layer is scrambled: most conjuncts copy out
as stray symbols, repha comes after its consonant and viramas are lost. So the text layer
is only good for counting verses and for rough matching. Always read the verse text
itself from the rendered page images, never from the text layer."""
import os, re, sys, json, difflib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(ROOT, 'sundarakaandam-prap-sans.pdf')
MARK = re.compile(r'(?:`|Á) ?(?:`|Á) ?(\d+) ?(?:`|Á) ?(?:`|Á)\s*(\d+)?')
CONS = set(chr(c) for c in range(0x915, 0x93A))


def doc():
    import pymupdf
    return pymupdf.open(PDF)


def pdf_verses():
    """[(sarga, verse, page, text)] read from the text layer."""
    out, sarga, last, buf = [], 0, 0, []
    for pno, page in enumerate(doc(), 1):
        for line in page.get_text().split('\n'):
            m = re.search(r'(?:`|Á) ?(?:`|Á) ?(\d+) ?(?:`|Á) ?(?:`|Á)\s*$', line)
            if not m:
                buf.append(line)
                continue
            v = int(m.group(1))
            if v == 1 or v <= last:
                sarga += 1
            last = v
            out.append((sarga, v, pno, ' '.join(buf + [line[:m.start()]])))
            buf = []
    return out


def ours(n):
    return json.load(open(os.path.join(ROOT, 'data', f'sarga-{n:02d}.json'), encoding='utf-8'))['verses']


def skel_ours(s):
    return ''.join(c for c in s.split('॥')[0] if c in CONS)


def skel_pdf(s):
    t = []
    for c in s:
        if c in CONS:
            t.append(c)
        elif c == '्' and t and t[-1] == 'र':      # repha printed after its consonant
            t.pop()
            j = len(t) - 1
            while j >= 0 and t[j] not in CONS:
                j -= 1
            t.insert(max(j, 0), 'र')
        elif not ('ऀ' <= c <= 'ॿ') and not c.isascii() and not c.isspace():
            t.append('?')                         # scrambled conjunct
    return ''.join(t)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'counts'
    if cmd == 'render':
        p = int(sys.argv[2]); q = int(sys.argv[3]) if len(sys.argv) > 3 else p
        os.makedirs(os.path.join(ROOT, 'pdfpages'), exist_ok=True)
        d = doc()
        for i in range(p, q + 1):
            f = os.path.join(ROOT, 'pdfpages', f'p{i:03d}.png')
            d[i - 1].get_pixmap(dpi=110).save(f)
            print(f)
        return
    V = pdf_verses()
    if cmd == 'counts':
        tot = 0
        for n in range(1, 69):
            a = len([v for v in V if v[0] == n]); b = len(ours(n)); tot += a
            print(f'{n:2} pdf {a:3}  ours {b:3}' + ('' if a == b else f'   diff {a - b:+d}'))
        print('total pdf', tot, 'ours', sum(len(ours(n)) for n in range(1, 69)))
    elif cmd == 'pages':
        n = int(sys.argv[2]); pg = [v[2] for v in V if v[0] == n]
        print(f'sarga {n}: pages {min(pg)}-{max(pg)}')
    elif cmd == 'compare':
        n = int(sys.argv[2])
        A, ai, B, bi = [], [], [], []
        for i, v in enumerate(ours(n), 1):
            s = skel_ours(' '.join(v['o'])); A += s; ai += [i] * len(s)
        for k, (_, v, _, t) in enumerate([v for v in V if v[0] == n]):
            s = skel_pdf(t)
            if k == 0:
                s = s[-40:]                       # drop the prose summary before verse 1
            B += s; bi += [v] * len(s)
        sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
        ma, mb = [0] * len(A), [0] * len(B)
        for a, b, z in sm.get_matching_blocks():
            for x in range(z):
                ma[a + x] = mb[b + x] = 1
        def low(idx, hit, seq):
            r = {}
            for j, k in enumerate(idx):
                if seq[j] != '?':
                    t = r.setdefault(k, [0, 0]); t[0] += hit[j]; t[1] += 1
            return [k for k, (m, t) in r.items() if t >= 8 and m / t < 0.5]
        print('only in the PDF (verse numbers as in the PDF):', low(bi, mb, B))
        print('only in ours:', low(ai, ma, A))
        print('Rough: check each against the page images before changing anything.')


if __name__ == '__main__':
    main()
