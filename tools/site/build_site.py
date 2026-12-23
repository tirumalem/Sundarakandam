#!/usr/bin/env python3
"""Build the reorganized site into preview/ from the pages that are already built.

    python3 tools/site/build_site.py

It only reads the current pages; it never changes them. Every text becomes small data files under
preview/texts/, shown by one reader (read.html), so the fonts, styles and script are loaded once:

  index.html      the library: search, collections, continue reading
  read.html       the reader, for every text
  parayana.html   the 41-day parayana, day by day (only if tools/site/parayana.html is there)
  catalog.js      the list of texts
  texts/ID/N.js   part N (a sarga, a paththu, a decad) of a text

Families of text, after the template the current page was made with:
  sk  tools/template.html (Sanskrit)      tv  tools/tiruppaavai/template.html (word meanings, upanyasam)
  nl  tools/naalayiram/template.html      tx  shown exactly as typed
"""
import ast, base64, html, json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'preview')
DEC = json.JSONDecoder()
read = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
squash = lambda s: re.sub(r'\s+', ' ', s).strip()
untag = lambda s: html.unescape(squash(re.sub(r'<[^>]+>', '', s)))


def write(path, text):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(text)


def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def lists():
    out = {}
    for n in ast.parse(read('tools/index_pages.py')).body:
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.List):
            out[n.targets[0].id] = ast.literal_eval(n.value)
    return out


# The stotras by category: key, name, texts. Every stotra is in exactly one category of DEITY (checked in main);
# KIND lists some of them again by the kind of text. To move a stotra, move its page name here.
DEITY = [
    ('rama', 'Rama', 'raghuvira-gadyam paramartha-stuti'),
    ('hanuman', 'Hanuman', 'hanuman-chalisa hanuman-ashtottara hanuman-prarthana anjaneya-mangalashtakam hanuman-dvadasha-nama '
                           'hanumat-pancharatnam apaduddharana-hanumat-stotram maaruti-raaya dehi-mangalam'),
    ('vishnu', 'Vishnu and his avataras', 'vishnu-sahasranamam dashavatara-stotram hayagriva-stotram kamasika-ashtakam '
                                          'mangalashasanam divyadesha-mangalashasanam'),
    ('krishna', 'Krishna', 'krishna-ashtottara gopala-vimshati'),
    ('lakshmi', 'Lakshmi and Bhudevi', 'sri-stuti chatusloki bhu-stuti'),
    ('goda', 'Goda (Andal)', 'goda-stuti goda-ashtottara goda-chatusloki'),
    ('ranganatha', 'Ranganatha of Srirangam', 'ranganatha-stotram sriranga-gadyam bhagavad-dhyana-sopanam abhiti-stavam nyasa-tilakam'),
    ('srinivasa', 'Srinivasa of Tirumala', 'srinivasa-gadyam daya-shatakam'),
    ('kshetra', 'Kanchi and other divya desams', 'varadaraja-panchashat nyasa-dashakam ashtabhuja-ashtakam vegasetu-stotram '
                                                 'saranagati-dipika devanayaka-panchashat achyuta-shatakam dehalisha-stuti'),
    ('sudarshana', 'Sudarshana and Garuda', 'sudarshanashtakam shodashayudha-stotram garuda-panchashat garuda-dandakam'),
    ('surya', 'Surya', 'aditya-hridayam'),
    ('acharya', 'Alvars and acharyas', 'parankusha-ashtakam yatiraja-saptati desika-mangalam'),
    ('surrender', 'Surrender and detachment', 'saranagati-gadyam vaikuntha-gadyam nyasa-vimshati vairagya-panchakam'),
]
KIND = [
    ('names', 'Sacred names', 'vishnu-sahasranamam krishna-ashtottara goda-ashtottara hanuman-ashtottara hanuman-dvadasha-nama'),
    ('gadyams', 'Gadyams and prose', 'saranagati-gadyam sriranga-gadyam vaikuntha-gadyam raghuvira-gadyam srinivasa-gadyam garuda-dandakam'),
    ('saranagati', 'Saranagati', 'saranagati-gadyam nyasa-dashakam nyasa-vimshati nyasa-tilakam saranagati-dipika'),
    ('mangalam', 'Mangalam', 'mangalashasanam divyadesha-mangalashasanam anjaneya-mangalashtakam desika-mangalam dehi-mangalam'),
]

DOCS = {}


def put(id, fam, title, parts, info, sub='', unit='Part', count='verses', **more):
    """parts: [(label, payload, number of verses)]"""
    for i, (_, payload, _) in enumerate(parts, 1):
        write(f'texts/{id}/{i}.js', f'T({js(f"{id}/{i}")},{js(dict(payload, info=info))});\n')
    DOCS[id] = dict(f=fam, title=title, sub=sub, unit=unit, count=count,
                    parts=[[l, n] for l, _, n in parts], **more)


def note_foot(h):
    n = re.search(r'<p class="note">(.*?)</p>', h, re.S)
    f = re.search(r'<footer class="band">(.*?)</footer>', h, re.S)
    return squash(n.group(1)) if n else '', squash(f.group(1)) if f else ''


# The split lines show a hyphen where the printed text has no space ("say it together")
MARKS = re.compile(r'[।॥|०-९0-9,]')
VOWEL = dict(zip('आइईउऊऋॠएऐओऔ', 'ािीुूृॄेैोौ'), अ='')


def together(v):
    """For each pada, one mark per gap of the split: '1' if the printed verse has no space there, else '0'."""
    clean = lambda t: squash(MARKS.sub('', t))
    printed = clean(' '.join(v['o']).replace('⋆', ' '))  # the star is a breath in the gadyams
    spaces, x = set(), 0
    for ch in printed:
        if ch == ' ': spaces.add(x)
        else: x += 1
    letters, out, joined = printed.replace(' ', ''), [], ''
    for p in map(clean, v['d']):
        marks, gap = '', False
        for ch in p:
            if ch == ' ':
                marks, gap = marks + ('0' if len(joined) in spaces else '1'), True
                continue
            # the print may write a final consonant and the next vowel as one letter: ...ैर् + आ... is ...ैरा...
            if ch in VOWEL and joined.endswith('्') and letters[len(joined) - 1:len(joined)] != '्':
                joined, ch = joined[:-1], VOWEL[ch]
                if gap: marks = marks[:-1] + '1'
            joined, gap = joined + ch, False
        out.append(marks)
    assert joined == letters, (joined, letters)
    return out


def sk_page(file, id):
    h = read(file)
    data, _ = DEC.raw_decode(h[h.index('const SARGAS=') + 13:])
    h1 = untag(re.search(r'<h1>(.*?)<small', h, re.S).group(1))
    m = re.search(r"\$\('range'\)\.textContent=(\"(?:[^\"\\]|\\.)*\");", h)
    sub = json.loads(m.group(1)) if m else ''
    info = dict(zip(('note', 'foot'), note_foot(h)))
    prose = 'p.map((l,i)' in h
    for s in data:
        for v in s['verses']:
            v['h2'] = together(v)
            for d, e, k in zip(v['d'], v['e'], v['h2']):  # the English lines have the same gaps
                assert re.sub(r' [।॥]+$', '', d).count(' ') == re.sub(r' \|+$', '', e).count(' ') == len(k), d
    verse = re.search(r"\$\{k===''\?[^:]*:`(\w+) \$\{", h).group(1)
    sarga = 't' not in data[0]
    many = {'Name': 'names', 'Passage': 'passages'}.get(verse, 'verses')
    parts = []
    for s in data:
        c = sum(v.get('vn', 1) != '' for v in s['verses'])
        label = f"Sarga {s['n']}" if sarga else s['t']
        parts.append((label, dict(n=s['n'], name=s['name'], verses=s['verses']), c))
    put(id, 'sk', h1, parts, info, sub, unit='Sarga' if sarga else 'Part', count=many, prose=prose, verse=verse, hy=True,
        numbered=sarga or len(data) > 1, nasal=file == 'hanuman-chalisa.html',
        dot="ḥ(,?" in h, first=data[0]['n'])


def tv_page(file, id):
    h = read(file)
    d, _ = DEC.raw_decode(h[h.index('const DATA=') + 11:])
    w = {k: v for k, v in d.get('work', {}).items() if k in ('en', 'ta', 'kn', 'by', 'links') and v}
    heads = [p['head'] for p in d.get('work', {}).get('parts') or []]
    info = dict(zip(('note', 'foot'), note_foot(h)), work=w)
    ps = d['pasurams']
    title = untag(re.search(r'<h1>(.*?)<small', h, re.S).group(1))
    if len(ps) > 150:
        parts = []
        for i, head in enumerate(heads):
            mine = [p for p in ps if p['part'] == i]
            parts.append((head, dict(verses=mine, heads=heads), len(mine)))
    else:
        parts = [(untag(title), dict(verses=ps, heads=heads), len(ps))]
    put(id, 'tv', title, parts, info, w.get('by', 'Āṇḍāḷ'), unit='Decad', count='pāsurams')


SEC = re.compile(r'<h2 class="sh".*?</h2>|<h3 class="dh".*?</h3>|<section class="verse".*?</section>', re.S)


def nl_page(files, id):
    parts, info, title, sub = [], None, '', ''
    for i, f in enumerate(files, 1):
        h = read(f)
        m = h[h.index('<main'):h.index('</main>')]
        if info is None:
            note, foot = note_foot(h)
            note = squash(re.sub(r'<a href="[^"]*">Open the .*?</a>\.?', '', note))
            info = dict(note=note, foot=foot)
            a = re.search(r'<h1>(.*?)<small>(.*?)</small>', h, re.S)
            title, sub = untag(a.group(1)), untag(a.group(2))
        items = SEC.findall(m)
        # nothing of the text may be left behind
        assert sum(x.startswith('<section') for x in items) == m.count('<section'), f
        n = sum('id="p' in x[:60] for x in items if x.startswith('<section'))
        parts.append((f'Paththu {i}' if len(files) > 1 else title, dict(items=items), n))
    if len(files) > 1:
        title = re.sub(r' · 1$', '', title)
        sub = re.sub(r' · Paththu 1 of .*', f' · {sum(p[2] for p in parts):,} pāsurams', sub)
    put(id, 'nl', title, parts, info, sub, unit='Paththu', count='pāsurams', script='dev' if 'acharya' in id else 'tam')


def tx_page(file, id):
    h = read(file)
    body = h[h.index('<main'):h.index('</main>')]
    body = body[body.index('>') + 1:]
    f = re.search(r'<footer>(.*?)</footer>', h, re.S)
    title = untag(re.search(r'<h1>(.*?)</h1>', h, re.S).group(1))
    put(id, 'tx', title, [(title, dict(html=body.strip()), 0)], dict(note='', foot=squash(f.group(1)) if f else ''), count='lines')


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    # shared fonts, once
    src = read('sundarakandam.html')
    css, seen = [], 0
    for b in re.findall(r'@font-face\s*\{.*?\}', src, re.S):
        fam = re.search(r"font-family:\s*'([^']+)'", b).group(1)
        seen += 1
        name = f"{fam.lower().replace(' ', '-')}-{seen}.woff2"
        data = re.search(r'base64,([^)]+)\)', b).group(1)
        os.makedirs(os.path.join(OUT, 'assets/fonts'), exist_ok=True)
        open(os.path.join(OUT, 'assets/fonts', name), 'wb').write(base64.b64decode(data))
        css.append(re.sub(r'url\([^)]*\)', f'url(fonts/{name})', b))
    write('assets/fonts.css', '\n'.join(css) + '\n')
    for f in ('app.css', 'common.js', 'reader.js', 'home.js'):
        shutil.copy(os.path.join(HERE, f), os.path.join(OUT, 'assets', f))
    for f in ('index.html', 'read.html', 'parayana.html'):
        if os.path.exists(os.path.join(HERE, f)):
            shutil.copy(os.path.join(HERE, f), os.path.join(OUT, f))

    # the texts on the start page: file, titles, one line about each, group
    start = read('index.html')
    cards, sec = {}, ''
    for t in re.finditer(r'<h2 class="sec">(.*?)</h2>|<a class="card" href="([^"]+)">(.*?)</a>', start, re.S):
        if t.group(1):
            sec = html.unescape(t.group(1)); continue
        f, c = t.group(2), t.group(3)
        g = lambda k: untag(re.search(k, c, re.S).group(1))
        if sec and f != 'naalayiram/index.html':
            cards[f] = dict(h=g(r'<h2>(.*?)</h2>'), kn=g(r'class="kn">(.*?)</p>'), en=g(r'class="en">(.*?)</p>'),
                            what=g(r'class="what">(.*?)</p>'), group=sec)
    works = {}
    for f, c in cards.items():
        id = f[:-5]
        h = read(f)
        if 'const SARGAS=' in h: sk_page(f, id)
        elif 'const DATA=' in h: tv_page(f, id)
        else: tx_page(f, id)
        works[id] = dict(c, docs=[[id, 'Word meanings' if DOCS[id]['f'] == 'tv' else '']])

    # Naalaayiram: join each work's two versions, and the page with word meanings, into one entry
    nl = read('naalayiram/index.html')
    same = {'tiruppallaandu': 'thiruppallaandu', 'tiruppalliyezhuchchi': 'thiruppalliyezhuchi',
            'kanninun-siruththaambu': 'kanninun-siruththambu'}
    used, order, sec = set(), [], ''
    for t in re.finditer(r'<h2>(.*?)</h2>|<li>(.*?)</li>', nl, re.S):
        if t.group(1):
            sec = untag(t.group(1)); continue
        c = t.group(2)
        name = untag(re.search(r'<b>(.*?)</b>', c).group(1))
        line = untag(re.search(r'<span>(.*?)</span>', c, re.S).group(1))
        files = re.findall(r'href="([^"]+)"', c)
        used.update(files)
        base = re.sub(r'-(acharya|prapatti)(-\d+)?\.html$', '', files[0])
        docs = []
        for ver, label in (('acharya', 'acharya.org text'), ('prapatti', 'prapatti.com text')):
            fs = ['naalayiram/' + f for f in files if f'-{ver}' in f]
            if fs:
                nl_page(fs, f'{base}.{ver}')
                docs.append([f'{base}.{ver}', label])
        id = same.get(base, base)
        kn, _, ta = name.partition(' · ')
        en, _, rest = line.partition(' · ')
        w = works.get(id) or dict(h=ta, kn=kn, en=en, docs=[])
        w['en'] = re.sub(r' \d+\.\d+–\d+\.\d+$', '', w['en'])
        w.update(group='Divya Prabandham', sec=sec, what=rest, docs=w['docs'] + docs)
        works.pop(id, None); works[id] = w; order.append(id)
    built = {os.path.basename(p) for p in os.listdir(os.path.join(ROOT, 'naalayiram')) if p.endswith('.html')} - {'index.html'}
    assert used == built, built ^ used

    L = lists()
    ids = lambda name: [r[1][:-5] for r in L[name]]
    coll = [['sundara', 'Sundara Kandam', ids('SUNDARA')], ['dhanur', 'Dhanur Masam', ids('DHANUR')],
            ['hanuman', 'Hanuman', ids('HANUMAN')], ['desika', 'Swami Desika', ids('DESIKA')],
            ['prabandham', 'Divya Prabandham', order + [i for i, w in works.items() if w['group'] == 'Divya Prabandham' and i not in order]]]
    for c in coll:
        assert all(i in works for i in c[2]), c
    cats = [[[k, name, t.split()] for k, name, t in group] for group in (DEITY, KIND)]
    placed = [i for c in cats[0] for i in c[2]]
    stotras = [i for i, w in works.items() if w['group'] != 'Divya Prabandham' and i not in ids('SUNDARA')]
    assert sorted(placed) == sorted(stotras), set(placed) ^ set(stotras)
    assert all(i in stotras for c in cats[1] for i in c[2])
    write('catalog.js', f'const DOCS={js(DOCS)};\nconst WORKS={js(works)};\nconst COLLECTIONS={js(coll)};\nconst CATEGORIES={js(cats)};\n')
    size = lambda d: sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(d) for f in fs)
    print(len(works), 'texts,', len(DOCS), 'versions,', sum(len(d['parts']) for d in DOCS.values()), 'parts;',
          round(size(OUT) / 1e6, 1), 'MB; fonts', round(size(os.path.join(OUT, 'assets/fonts')) / 1e6, 2), 'MB')


if __name__ == '__main__':
    main()
