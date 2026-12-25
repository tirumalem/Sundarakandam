#!/usr/bin/env python3
"""Write data/prapatti/catalog.json: the prapatti.com "Stotras by Category" index, its 36 categories, the category of ashtottarams, and the
folders inside them (rows that open another list, such as the Vālmīki Rāmāyaṇam kāṇḍas or the Pādukāsahasram
paddhatis), each row with its name, author/source and Roman-letter (IAST) PDF.

    python3 tools/prapatti_catalog.py [--cache DIR]

It reads https://www.prapatti.com/stotrasbycategory.html, then each category page and each folder page, one
second apart. With --cache DIR it reads saved copies instead (stotrasbycategory.html, stotras-rama.html,
categories_valmikiramayanam.html ...: the page's path with "/" as "_"). The pages themselves are not kept."""
import html, json, os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://www.prapatti.com'
CACHE = sys.argv[sys.argv.index('--cache') + 1] if '--cache' in sys.argv else None


def get(path):
    if CACHE:
        return open(os.path.join(CACHE, path.strip('/').replace('/', '_')), encoding='utf-8', errors='ignore').read()
    time.sleep(1)
    req = urllib.request.Request(SITE + path, headers={'User-Agent': 'Mozilla/5.0 (chanting-pages catalog)'})
    return urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'ignore')


def text(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def rows(page):
    """The rows of a list page: name, author/source, IAST PDF (or None), folder page (or None)."""
    body = page[page.find('<tbody>'):page.rfind('</tbody>')]
    out = []
    for tr in re.findall(r'<tr>(.*?)</tr>', body, re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
        if len(tds) < 2:
            continue
        pdf = re.search(r'href="(/slokas/english/[^"]+\.pdf)"', tr)
        folder = re.search(r'href="(/categories/[^"]+\.html)"', tr)
        other = re.search(r'href="(/ebooks/english/[^"]+\.pdf)"', tr)
        out.append({'name': text(tds[0]), 'author': text(tds[1]),
                    'pdf': pdf.group(1) if pdf else (other.group(1) if other else None),
                    'folder': folder.group(1) if folder and not pdf else None})
    return out


def ashtottarams():
    """The category "Ashtottarams": prapatti.com keeps it as two lists outside its Stotras by Category page, the
    stotrams and the namavalis. A PDF that a list names twice (Andal and Goda, Rama and Srirama) is kept once.
    MORE are two texts of the same kind that its lists of deities have and these two lists leave out."""
    out, seen = [], set()
    for url, kind in (('/categories/ashtottaram.html', 'stotram'), ('/categories/ashtottarashatanamaavali.html', 'names')):
        for r in rows(get(url)):
            if r['pdf'] not in seen:
                seen.add(r['pdf'])
                out.append(dict(r, kind=kind))
    return {'key': 'ashtottaram', 'url': '/categories/ashtottaram.html', 'title': 'Ashtottarams',
            'heading': 'Ashtottarams: stotrams and lists of 108 names', 'rows': out}


MORE = ['/slokas/english/sriinivaasaashtottarashatanaamastuti.pdf', '/slokas/english/mahaalakshmyaashtottarashatanaamagunastuti.pdf']


def heading(page):
    m = re.search(r'<section class="titles[^>]*>.*?<h3>(.*?)</h3>', page, re.S)
    return text(m.group(1)) if m else ''


def main():
    top = get('/stotrasbycategory.html')
    cats, folders = [], {}
    for m in re.finditer(r'href="(/(?:stotras-|categories/)[^"]+\.html)"[^>]*>(.*?)</a>', top, re.S):
        url, label = m.group(1), text(m.group(2))
        title, count = re.match(r'(.*?)\s*(\d+)$', label).groups()
        page = get(url)
        cats.append({'key': re.sub(r'^/(stotras-|categories/)|\.html$', '', url), 'url': url, 'title': title,
                     'heading': heading(page), 'count': int(count), 'rows': rows(page)})
    for c in cats:
        for r in c['rows']:
            f = r['folder']
            if f and f not in folders and not any(x['url'] == f for x in cats):
                page = get(f)
                folders[f] = {'key': re.sub(r'^/categories/|\.html$', '', f), 'url': f, 'heading': heading(page), 'rows': rows(page)}
    a = ashtottarams()
    for pdf in MORE:
        a['rows'].append(dict(next(r for c in cats for r in c['rows'] if r['pdf'] == pdf), kind='stotram'))
    cats.append(dict(a, count=len(a['rows'])))
    out = os.path.join(ROOT, 'data', 'prapatti', 'catalog.json')
    json.dump({'source': SITE + '/stotrasbycategory.html', 'categories': cats, 'folders': list(folders.values())},
              open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    n = sum(len(c['rows']) for c in cats)
    print(f'{os.path.relpath(out, ROOT)}: {len(cats)} categories ({n} rows), {len(folders)} folders '
          f'({sum(len(f["rows"]) for f in folders.values())} rows)')


if __name__ == '__main__':
    main()
