#!/usr/bin/env python3
"""Build the stotras/ folder: a copy of the prapatti.com "Stotras by Category" index, with our pages.

    python3 tools/prapatti_site.py

  data/prapatti/catalog.json            the categories and folders (tools/prapatti_catalog.py)
  data/prapatti/naalaayiram-links.json  where each Nālāyiram PDF starts on our pages (tools/prapatti_naal_links.py)
  data/prapatti/<slug>/text.json        one text: its title (IAST and English) and source PDF
  data/prapatti/<slug>/part-NN.txt      its text in the data/stotras format; tools/stotra.py makes part-NN.json

Writes stotras/<slug>.html (a chanting page for each text in data/prapatti), stotras/index.html (the 37
categories, in prapatti.com's order), stotras/<category>.html (the texts of a category, in prapatti.com's order,
with its folders) and stotras/<folder>.html (the texts of a folder, such as the Vālmīki Rāmāyaṇam kāṇḍas).

Each row of a list opens, in this order: a page at the top of the site made from the same prapatti.com PDF (the
Dhanur Masam, Hanuman and Desika texts; no page is made for such a text in stotras/); our page in stotras/; our Naalaayiram page at the right pāsuram; or,
for a text we have not made yet, the prapatti.com PDF itself (marked "PDF")."""
import contextlib, glob, html, io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build                                   # noqa: E402  (tools/build.py: the page template and PAGES)
import stotra                                   # noqa: E402
from stotra import deva                        # noqa: E402

SITE = 'https://www.prapatti.com'
OUT = os.path.join(ROOT, 'stotras')
E = lambda s: html.escape(s, False)


def kn(t):
    """Devanagari -> Kannada, as the page's own kn() does (ऴ is ೞ and ऩ is ನ in the Tamil texts)."""
    t = t.replace('ऴ', '\u0cde').replace('ऩ', 'न')
    return ''.join(chr(ord(c) + 0x380) if 0x0901 <= ord(c) <= 0x094D or 0x0966 <= ord(c) <= 0x096F else c for c in t)


def source_pdf(line):
    """The prapatti.com IAST PDF of a "source:" line, if the file is made from the whole of one PDF."""
    m = re.match(r'source:\s*https://www\.prapatti\.com(/slokas/english/\S+?\.pdf)\s*(\([^)]*\))?\s*$', line.strip())
    return m.group(1) if m else None


def our_texts():
    """The texts in data/prapatti: pdf -> info."""
    out = {}
    for d in sorted(glob.glob(os.path.join(ROOT, 'data', 'prapatti', '*', 'text.json'))):
        slug = os.path.basename(os.path.dirname(d))
        meta = json.load(open(d, encoding='utf-8'))
        for t in sorted(glob.glob(os.path.join(os.path.dirname(d), 'part-*.txt'))):   # the .json are made here, not kept
            j = t[:-4] + '.json'
            if not os.path.exists(j) or os.path.getmtime(j) < max(os.path.getmtime(t), os.path.getmtime(stotra.__file__)):
                with contextlib.redirect_stdout(io.StringIO()):
                    stotra.convert(t)
        parts = sorted(glob.glob(os.path.join(os.path.dirname(d), 'part-*.json')))
        if not parts:
            continue
        P = [json.load(open(p, encoding='utf-8')) for p in parts]
        verses = sum(1 for p in P for v in p['verses'] if v.get('vn') != '')
        meta.update(slug=slug, parts=len(P), verses=verses, lines=sum(len(p['verses']) for p in P))
        out[meta['pdf']] = meta
    return out


def site_pages():
    """Pages at the top of the site made from one whole prapatti.com PDF: pdf -> page."""
    out = {}
    for pg in build.PAGES:
        for f in sorted(glob.glob(os.path.join(ROOT, pg['data']))):
            txt = f[:-5] + '.txt'
            if not os.path.exists(txt):
                continue
            for line in open(txt, encoding='utf-8'):
                if line.startswith('source:'):
                    pdf = source_pdf(line)
                    if pdf and len(glob.glob(os.path.join(ROOT, pg['data']))) == 1:
                        out.setdefault(pdf, pg['out'])
                    break
    for pdf, page in SAME_TEXT.items():
        if os.path.exists(os.path.join(ROOT, page)):
            out.setdefault(pdf, page)
    return out


# Pages at the top of the site whose text is that of a prapatti.com PDF, though made from another copy of it.
SAME_TEXT = {'/slokas/english/aanjaneyamangalaashtakam.pdf': 'anjaneya-mangalashtakam.html',
             '/slokas/english/hanumaanachaaliisaa.pdf': 'hanuman-chalisa.html',
             '/slokas/english/Raamaayanam/sundarakaandam.pdf': 'sundarakandam-index.html'}


def page_for(meta):
    """The PAGES entry for one of our texts."""
    slug, lang, mode = meta['slug'], meta.get('lang', ''), meta.get('mode', '')
    name = deva(meta['name'], lang + ('-ḻ' if meta.get('zha') == 'ḻ' else ''))
    names = mode == 'prose' and meta.get('kind') == 'names'
    count = (f'{meta["verses"]} names' if names else f'{meta["verses"]} verses') if meta['verses'] else f'{meta["lines"]} passages'
    note, swap = '', []
    if mode == 'prose':
        note, swap = (build.NAMES_NOTE, build.unit('Name', 'names')) if names else (build.PROSE_NOTE, build.unit('Passage', 'passages'))
    if lang == 'tamil':
        note = ('This text is in Tamil, written as prapatti.com writes it. Each line is half a verse, split into chanting chunks '
                'without changing any sound. e and o are short, ē and ō long; ' + ('ḻ is ழ (ೞ), ḷ is ள (ಳ)' if meta.get('zha') == 'ḻ' else 'z is ழ (ೞ), ḻ is ள (ಳ)') + ' and ṟ is ற (ಱ).')
        swap = list(swap) + [('const kn=t=>[...t]', "const kn=t=>[...t.replace(/ऴ/g,'\u0cde').replace(/ऩ/g,'न')]")]
        if mode != 'prose':
            swap.append(('Sandhi vibhajanam', 'Word split'))
    if lang == 'awadhi':
        note = ('This text is in Awadhi, an old form of Hindi. Each line is half a verse. In the English lines a small sign '
                'over a vowel (or an n after it, in the simple lines) means the vowel is said through the nose.')
        swap = list(swap) + [('const kn=t=>[...t]', "const kn=t=>[...t.replace(/([िीेैोौई])ं(?=[\\s,]|$)/g,'$1ँ')]"),
                             (".replace(/ḍ/g,'D')", ".replace(/ḍ\u0323?/g,'D').replace(/\u0310/g,'n')")]
    by = meta.get('author') or 'prapatti.com'
    return build.stotra_page(f'data/prapatti/{slug}/part-*.json', f'stotras/{slug}.html', meta['t'],
                             re.sub(r'[^A-Za-z0-9]+', '-', meta['t']).strip('-') or slug,
                             f'{name} · {kn(name)}', f'the {meta["t"]}', f'{by} · {count}', SITE + meta['pdf'],
                             single=meta['parts'] == 1, note=note, also=meta.get('also', ''), credit=meta.get('credit', ''), swap=list(swap) + SHARED_FONTS)


# The template embeds its fonts (about 890 KB) so a page works offline. Hundreds of pages would repeat them, so these
# pages link one copy, stotras/fonts.css. The page still reads that file's text, so "Save for offline" embeds the fonts.
SHARED_FONTS = [
    ("const fontLink=()=>`<style id=\"fonts\">${$('fonts').textContent}</style>`;",
     "let FONTS='';fetch('fonts.css').then(r=>r.text()).then(t=>{FONTS=t}).catch(()=>{});\n"
     "const fontLink=()=>`<style id=\"fonts\">${FONTS}</style>`;"),
    ('re:<style id="fonts">\n.*?</style>', '<link rel="stylesheet" href="fonts.css">\n<style id="fonts"></style>'),   # after fontLink
]


def write_fonts():
    t = open(os.path.join(ROOT, 'tools', 'template.html'), encoding='utf-8').read()
    css = re.search(r'<style id="fonts">(.*?)</style>', t, re.S).group(1)
    open(os.path.join(ROOT, 'stotras', 'fonts.css'), 'w', encoding='utf-8').write(css.strip() + '\n')


CSS_EXTRA = '''<style>
.card.pdf{opacity:.85}.card.pdf .go{font-weight:500}
.card.folder h2::before{content:"\\1F4C1  ";font-size:.8em}
.count{margin:.3em 0 0;opacity:.8}
</style>'''


def shell(title, desc, h1, sub, back, body, foot, style, script):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%238e1016'/%3E%3Cpath d='M5.6 4.6Q7.5 4 9.4 4.6V15.5C9.4 20.4 12 23 16 23S22.6 20.4 22.6 15.5V4.6Q24.5 4 26.4 4.6V16C26.4 23.4 22.4 28 16 28S5.6 23.4 5.6 16Z' fill='%23fff'/%3E%3Cpath d='M16 4.6C17.7 10 18.3 17 17.9 23.4H14.1C13.7 17 14.3 10 16 4.6Z' fill='%23ffc22e'/%3E%3C/svg%3E">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{style}
{CSS_EXTRA}
</head>
<body>
<header>
  <div class="wrap">
    <p class="back">{back}</p>
    <h1>{h1}</h1>
    <p>{sub}</p>
  </div>
</header>
<main>
  <div class="wrap cards">
{body}  </div>
</main>
<footer>
  <div class="wrap">{foot}</div>
</footer>
{script}
</body>
</html>
'''


def main():
    cat = json.load(open(os.path.join(ROOT, 'data', 'prapatti', 'catalog.json'), encoding='utf-8'))
    naal = json.load(open(os.path.join(ROOT, 'data', 'prapatti', 'naalaayiram-links.json'), encoding='utf-8'))
    top = site_pages()
    ours = {pdf: m for pdf, m in our_texts().items() if pdf not in top}     # a page already at the top of the site wins
    os.makedirs(OUT, exist_ok=True)
    write_fonts()
    for meta in ours.values():
        build.build(page_for(meta))
    lists = {c['url']: c['key'] for c in cat['categories']} | {f['url']: f['key'] for f in cat['folders']}
    folder_size = {f['url']: len(f['rows']) for f in cat['folders']} | {c['url']: len(c['rows']) for c in cat['categories']}

    def card(r):
        name, author = r['name'], r['author']
        if r['folder']:
            href = lists.get(r['folder'])
            if not href:
                return ''
            return (f'    <a class="card folder" href="{href}.html">\n      <h2>{E(name)}</h2>\n'
                    f'      <p class="what">{E(author) + " · " if author else ""}a folder of {folder_size.get(r["folder"], 0)} texts</p>\n'
                    '      <span class="go">Open →</span>\n    </a>\n')
        pdf = r['pdf']
        if pdf in ours:
            m = ours[pdf]; dv = deva(m['name'], m.get('lang', ''))
            n = f'{m["verses"]} verses' if m['verses'] else f'{m["lines"]} passages'
            return (f'    <a class="card" href="{m["slug"]}.html">\n      <h2>{E(dv)}</h2>\n      <p class="kn">{E(kn(dv))}</p>\n'
                    f'      <p class="en">{E(name)}</p>\n      <p class="what">{E(author) + " · " if author else ""}{n}</p>\n'
                    '      <span class="go">Open →</span>\n    </a>\n')
        href = ('../' + top[pdf]) if pdf in top else ('../' + naal[pdf]) if pdf in naal else \
            '../naalayiram/index.html' if pdf and '/naalaayiram/' in pdf else None
        if href:
            return (f'    <a class="card" href="{href}">\n      <h2>{E(name)}</h2>\n'
                    f'      <p class="what">{E(author) + " · " if author else ""}{"Naalaayiram page" if "naalayiram/" in href else "chanting page"}</p>\n'
                    '      <span class="go">Open →</span>\n    </a>\n')
        if not pdf:
            return ''
        return (f'    <a class="card pdf" href="{SITE + pdf}" target="_blank" rel="noopener">\n      <h2>{E(name)}</h2>\n'
                f'      <p class="what">{E(author) + " · " if author else ""}not made yet: the prapatti.com PDF</p>\n'
                '      <span class="go">PDF ↗</span>\n    </a>\n')

    s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    style = s[s.index('<style>'):s.index('</style>') + 8]
    script = s[s.rindex('<script>'):s.rindex('</script>') + 9]
    foot = ('A copy of the <a href="https://www.prapatti.com/stotrasbycategory.html">prapatti.com Stotras by Category</a> index, '
            'in its order. The texts are from prapatti.com (prepared by Sunder Kidāmbi), split for chanting, with English and '
            'Kannada meanings written by Claude; not yet reviewed by a scholar. Texts marked PDF are not made yet.')
    made = lambda rows: sum(1 for r in rows if r['pdf'] and (r['pdf'] in ours or r['pdf'] in top or r['pdf'] in naal or '/naalaayiram/' in r['pdf']))
    for lst in cat['categories'] + cat['folders']:
        rows = lst['rows']
        body = ''.join(card(r) for r in rows)
        title = lst.get('title') or lst['heading']
        open(os.path.join(OUT, lst['key'] + '.html'), 'w', encoding='utf-8').write(shell(
            f'{lst["heading"] or title} · chanting texts', f'{lst["heading"]}: the prapatti.com list, as chanting pages with meanings.',
            E(lst['heading'] or title), f'{len(rows)} texts · {made(rows)} with chanting pages',
            '<a href="index.html">← All categories</a> &nbsp; <a href="../index.html">All texts</a>', body, foot, style, script))
    cards = ''.join(
        f'    <a class="card" href="{c["key"]}.html">\n      <h2>{E(c["title"])}</h2>\n      <p class="en">{E(c["heading"])}</p>\n'
        f'      <p class="what">{len(c["rows"])} texts · {made(c["rows"])} with chanting pages</p>\n      <span class="go">Open →</span>\n    </a>\n'
        for c in cat['categories'])
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(shell(
        'Stotras by category · chanting texts', 'The prapatti.com stotras by category, as large-print chanting pages with meanings in English and Kannada.',
        'स्तोत्राणि · ಸ್ತೋತ್ರಾಣಿ', 'Stotras by category, as on prapatti.com', '<a href="../index.html">← All texts</a>', cards, foot, style, script))
    print(f'stotras/: {len(ours)} pages, {len(cat["categories"])} categories, {len(cat["folders"])} folders')


if __name__ == '__main__':
    main()
