"""Join the checked pieces into data/vedic/SLUG/text.txt: header lines, mantra numbers, anuvaka parts.

    python3 tools/vedic_join.py WORK [-v]

WORK is the folder of tools/vedic_chunk.py, with the annotations in WORK/out. A text with a missing or failing piece
is listed and left alone.
"""
import json, os, re, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = os.path.abspath(sys.argv[1])
sys.path.insert(0, R + '/tools')
import vedic_check, vedic
catalog = json.load(open(f'{R}/data/vedic/catalog.json'))
units = json.load(open(f'{V}/units.json'))

def plain(t):
    for a, b in (('ṣ', 'sh'), ('ś', 'sh'), ('Ṣ', 'Sh'), ('Ś', 'Sh'), ('ṛ', 'ri'), ('ḻ', 'l'), ('ḷ', 'l')):
        t = t.replace(a, b)
    return ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c))

def head(t):
    slug, full = t['file'], t['name']
    short = re.sub(r'\s*\(a\.k\.a\.[^)]*\)', '', full)
    m = re.match(r'braahmanam_(\d)_(\d+)', slug)
    if m: sub = f'Krishna Yajurveda, Taittiriya Brahmana {m.group(1)}.{int(m.group(2))}'
    elif slug.startswith('aaranyakam'): sub = f'Krishna Yajurveda, Taittiriya Aranyaka, prashna {int(slug[-2:])}'
    elif slug.startswith('ekaagni'): sub = f'Krishna Yajurveda, Ekagni Kanda, prashna {int(slug[-2:])}'
    else: sub = 'Vedic chant, with svara marks'
    return [f'name: {short.lower()}', f'title: {plain(full)}', f'sub: {sub}',
            f'what: {plain(short)}, with svara marks, chanting splits, sandhi and meanings.',
            f'pdf: https://www.prapatti.com/slokas/sanskrit/{slug}.pdf']

done, failed = [], []
for t in catalog:
    slug = t['file']
    us = sorted((u for u in units if u['slug'] == slug), key=lambda u: u['part'])
    if not us: continue
    L = json.load(open(f'{V}/lines/{slug}.json'))
    blocks, bad = [], []
    for u in us:
        s, o = f'{V}/src/{slug}.{u["part"]}.txt', f'{V}/out/{slug}.{u["part"]}.txt'
        if not os.path.exists(o): bad.append(f'{u["part"]}: missing (job {u["job"]})'); continue
        try: e = vedic_check.check(s, o)
        except BaseException as x: e = [str(x)]
        if e: bad.append(f'{u["part"]}: job {u["job"]}: {e[0][:200]}'); continue
        blocks += vedic_check.blocks(o)
    if bad: failed.append((slug, bad)); continue

    content = [(i, x) for i, x in enumerate(L) if x['kind'] != 'h']
    # sections from headings inside the text, anuvakas from the runs of summary lines
    sect_at, cur = {}, ''
    for i, x in enumerate(L):
        if x['kind'] == 'h':
            h = x['t'].strip('| ')
            if i > 3 and ('vallī' in h and 'samāpt' not in h or slug == 'panchasuuktam' and 'iti ' not in h or h.startswith('prokṣaṇa')):
                cur = h
        sect_at[i] = cur
    if slug == 'panchasuuktam': sect_at = {i: s or 'puruṣasūktam' for i, s in sect_at.items()}
    if slug == 'taittiriiyopanishat': sect_at = {i: s or 'śīkṣāvallī prathamā' for i, s in sect_at.items()}
    # the summary lines after a passage end with the number of the (last) anuvaka they sum up
    groups = []                                              # [section, lines of the passage and summary, summary text]
    prev = None
    for i, x in content:
        sect = sect_at[i]
        if not groups or sect != groups[-1][0] or (prev == 's' and x['kind'] != 's'):
            groups.append([sect, [], ''])
        groups[-1][1].append(i)
        if x['kind'] == 's':
            groups[-1][2] += ' ' + x['t']
        prev = x['kind']
    anu, last = {}, {}
    for sect, lines, summary in groups:
        if not summary:
            for i in lines: anu[i] = 'Closing'
            continue
        m = re.search(r'\|(\d+)\|', summary)
        lo = last.get(sect, 0) + 1
        hi = int(m.group(1)) if m and int(m.group(1)) >= lo else lo
        last[sect] = hi
        for i in lines: anu[i] = f'Anuvaka {hi}' if hi == lo else f'Anuvakas {lo}–{hi}'
    total_runs = sum(bool(g[2]) for g in groups)

    pos, rows = 0, []
    for b in blocks:
        i = content[pos][0]
        kinds = [content[pos + k][1]['kind'] for k in range(len(b['lines']))]
        rows.append(dict(b=b, i=i, kinds=kinds, sect=sect_at[i], anu=anu[i]))
        pos += len(b['lines'])
    assert pos == len(content), (slug, pos, len(content))

    title = lambda x: x[:1].upper() + x[1:]
    if total_runs >= 3:
        for r in rows:
            r['part'] = ' · '.join(x for x in (title(r['sect']), r['anu']) if x)
    elif any(r['sect'] for r in rows):
        for r in rows: r['part'] = title(r['sect'] or 'Opening')
    elif len(rows) > 150:
        k, size = 1, 0
        for r in rows:
            r['part'] = f'Part {k}'; size += 1
            if size >= 60 and (r['b']['lines'][-1][1].split('¦')[0].rstrip().endswith('|') and re.search(r'\|\d+\|', r['b']['lines'][-1][1]) or size >= 80):
                k, size = k + 1, 0
    else:
        for r in rows: r['part'] = ''

    out, n, cur = head(t), 0, None
    for r in rows:
        b = r['b']
        if r['part'] != cur and r['part']:
            out += ['', f'%part {r["part"]}']
        cur = r['part']
        if b['n'] == '-': out += ['', '@ -']
        else: n += 1; out += ['', f'@ {n}']
        out += [l for _, l in b['lines']] + [f'me: {b["me"]}', f'mk: {b["mk"]}']
    os.makedirs(f'{R}/data/vedic/{slug}', exist_ok=True)
    p = f'{R}/data/vedic/{slug}/text.txt'
    open(p, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    try:
        h, v = vedic.read(p)
        vedic.dv(h['name'])
        done.append((slug, n, len(h['parts'])))
    except Exception as e:
        os.remove(p); failed.append((slug, [f'convert: {e!r}']))
print('done', len(done), 'failed', len(failed))
for f in failed: print('  ', f[0], f[1][:3])
if '-v' in sys.argv: print(done)
