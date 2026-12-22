#!/usr/bin/env python3
"""Write data/prapatti/naalaayiram-links.json: for each Nālāyiram PDF in the prapatti.com catalog (a whole work or
one decad), the place on our Naalaayiram pages where it starts: naalayiram/<work>-prapatti[-<paththu>].html#p<n>.

    python3 tools/prapatti_naal_links.py DIR

DIR holds the pdftotext output of each PDF, named by its path under /slokas/english/naalaayiram/ with "/" as
"__" (aandaal__tiruppaavai.txt). A PDF is matched to the pasuram whose first line appears first in it (taniyans
are passed over: only pasurams are looked for), and a whole-work PDF to its work through works.json."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'naalayiram'))
KEEP = re.compile(r'[^a-zāīūṛēōṃḥṅñṭḍṇśṣḻṟ]')


def letters(s):
    s = s.lower().replace('ē', 'e').replace('ō', 'o').replace('ḷ', 'ḻ').replace('ṉ', 'n')
    return KEEP.sub('', s)


def main(d):
    works = json.load(open(os.path.join(ROOT, 'naalayiram', 'works.json'), encoding='utf-8'))
    cat = json.load(open(os.path.join(ROOT, 'data', 'prapatti', 'catalog.json'), encoding='utf-8'))
    pdfs = sorted({r['pdf'] for x in cat['categories'] + cat['folders'] for r in x['rows'] if r['pdf'] and '/naalaayiram/' in r['pdf']})
    first = []          # (letters of a pasuram's first line, work, pasuram)
    data = {}
    for w in works:
        p = os.path.join(ROOT, 'naalayiram', 'data', w['work'] + '.json')
        if not os.path.exists(p):
            continue
        data[w['work']] = json.load(open(p, encoding='utf-8'))
        for ps in data[w['work']]['pasurams']:
            key = letters(' '.join(ps['pp'][:2]))
            if len(key) >= 14:
                first.append((key, w, ps))
    def page(w, ps):
        part = ps['dec'][0] if w.get('pages') == 'paththu' else None
        f = f'{w["work"]}-prapatti.html' if part is None else f'{w["work"]}-prapatti-{part}.html'
        return f'naalayiram/{f}#p{ps["n"]}'
    out, miss = {}, []
    whole = {w['sources']['roman'].replace('https://www.prapatti.com', ''): w for w in works}
    for pdf in pdfs:
        if pdf in whole and whole[pdf]['work'] in data:
            w = whole[pdf]; out[pdf] = f'naalayiram/{w["work"]}-prapatti' + ('-1' if w.get('pages') == 'paththu' else '') + '.html'
            continue
        path = os.path.join(d, pdf.replace('/slokas/english/naalaayiram/', '').replace('/', '__')[:-4] + '.txt')
        if not os.path.exists(path):
            miss.append(pdf); continue
        t = letters(open(path, encoding='utf-8').read())
        best = None
        for key, w, ps in first:
            i = t.find(key)
            if i >= 0 and (best is None or i < best[0]):
                best = (i, w, ps)
        if best:
            out[pdf] = page(best[1], best[2])
        else:
            miss.append(pdf)
    p = os.path.join(ROOT, 'data', 'prapatti', 'naalaayiram-links.json')
    json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{os.path.relpath(p, ROOT)}: {len(out)} of {len(pdfs)} PDFs placed; not placed: {miss}')


if __name__ == '__main__':
    main(sys.argv[1])
