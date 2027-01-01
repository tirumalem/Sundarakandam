"""SOURCES-TO-FIND.md: the texts and pages that do not yet show where they come from.   python3 tools/site/sources.py
A text shows its source in the note or the foot under it. Run this after a build."""
import base64, json, os, re, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
read = lambda f: open(os.path.join(ROOT, f), encoding='utf8').read()
cat = read('preview/catalog.js')
def const(name):
    i = cat.index(f'const {name}=') + len(name) + 7
    return json.JSONDecoder().raw_decode(cat[i:])[0]
WORKS, SHOWS = const('WORKS'), re.compile(r'(?i)prapatti|acharya\.org|koyil|madurai|source|edition|text')
kinds = {}
for i, w in WORKS.items():
    for doc, _ in w['docs']:
        d = os.path.join(ROOT, 'preview/texts', doc)
        if not os.path.isdir(d):
            continue
        first = sorted(os.listdir(d), key=lambda f: (len(f), f))[0]
        t = read(f'preview/texts/{doc}/{first}')
        s = t[t.index(',') + 1:t.rindex(')')]   # Z(...) holds the part compressed (build_site.py part_file)
        info = json.loads(zlib.decompress(base64.b64decode(s[1:-1])) if t.startswith('Z(') else s).get('info') or {}   # the note and the foot shown under the text
        if not SHOWS.search(info.get('note', '') + info.get('foot', '')):
            known = 'prapatti.com' if os.path.isdir(os.path.join(ROOT, 'data/prapatti', doc)) else 'data/' + next((x for x in ('epics', 'vedic') if os.path.isdir(os.path.join(ROOT, 'data', x, doc))), '')
            kinds.setdefault((w.get('group') or 'Other', known), []).append(w['en'])
pages = [f for f in sorted(os.listdir(os.path.join(ROOT, 'preview'))) if f.endswith('.html') and not re.search(r'[Ss]ource|written by AI|Written with AI', read('preview/' + f)) and f not in ('index.html', 'read.html', 'settings.html', 'space.html', 'birthdays.html', 'sankalpam.html', 'videos.html')]
out = ['# Sources to find', '', 'Made by `python3 tools/site/sources.py`. Texts whose own page does not name a source yet.',
       'Where the files say which site a text came from, that is given. Nothing is guessed; the rest has to be looked up.', '',
       f'{sum(map(len, kinds.values()))} of {len(WORKS)} texts, in groups.', '']
for (g, known), L in sorted(kinds.items(), key=lambda x: -len(x[1])):
    out.append(f'- [ ] **{g}**: {len(L)} texts. ' + ('In the files: from prapatti.com; to be shown on the page.' if known == 'prapatti.com' else f'Look in {known}.' if known != 'data/' else 'Source not known.') + ' ' + '; '.join(L[:4]) + ('; ...' if len(L) > 4 else ''))
out += ['', '## Pages', ''] + [f'- [ ] {p}' for p in pages] + ['', '## Rules without a source, not written on the pages', '',
    '- [ ] Pranayama, dhupa and dipa, sattrumurai: what they are for, from a named text', '- [ ] Whether mantras within a rite are free from the anadhyayana rule',
    '- [ ] Weekday customs, such as Friday for Lakshmi and Saturday for Venkatesa', '- [ ] Guides of Ahobila Mutt and Andavan Ashramam on daily practice', '']
open(os.path.join(ROOT, 'SOURCES-TO-FIND.md'), 'w', encoding='utf8').write('\n'.join(out))
print(out[5], len(pages), 'pages')
