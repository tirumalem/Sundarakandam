"""The English originals of the Tamil texts, unsplit, for the preview site.

  pen  prapatti.com English: their Roman letters and words
  aen  acharya.org English: their letters (capitals are the long and the hard sounds) and words

Naalaayiram: pen has the lines and ⋆ marks of prapatti.com's Tamil print (naalayiram/data/printed); aen breaks at
each * of acharya.org's English book, ** at the half verse. A verse of another text gets aen when it is a pasuram of
the Naalaayiram, found by its letters."""
import glob, html, json, os, re, unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import convert, stotra

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load = lambda p: json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
COUNT = Counter()
letters = lambda t: ''.join(c for c in unicodedata.normalize('NFC', t.lower()) if c.isalpha())


def ac_lines(p):
    """acharya.org's lines with their * marks."""
    n = len(p['ac'])
    out = [l + ('' if k == n - 1 else ' **' if p['half_after'] == k + 1 else ' *') for k, l in enumerate(p['ac'])]
    if p['twice']: out[0] = '** ' + out[0]
    return out


def pp_lines(p, printed):
    """prapatti.com's Roman words on the lines of their Tamil print, which has the same words and marks."""
    ws = ' '.join(p['pp']).split()
    if not printed: return p['pp']
    if sum(t != '⋆' for l in printed for t in l.split()) != len(ws):
        COUNT['pasurams kept on the chanting lines'] += 1
        return p['pp']
    it = iter(ws)
    return [' '.join(t if t == '⋆' else next(it) for t in l.split()) for l in printed]


WORK, PAS, FIRST = {}, {}, defaultdict(list)
for f in sorted(glob.glob(os.path.join(ROOT, 'naalayiram/data/*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'pasurams' not in d: continue
    w = d['work']
    path = f'naalayiram/data/printed/{w}.json'
    pr = {p['n']: p for p in load(path)['pasurams']} if os.path.exists(os.path.join(ROOT, path)) else {}
    WORK[w] = d
    for p in d['pasurams']:
        p['aen'], p['pen'] = ac_lines(p), pp_lines(p, (pr.get(p['n']) or {}).get('pp_ta'))
        p['print'] = pr.get(p['n']) or {}
        k = letters(''.join(p['pp']))
        PAS.setdefault(k, p['aen'])
        FIRST[k[:9]].append(k)
    for t in d['taniyans_ac']:
        if t['kind'] == 'ta' and t.get('pp') is not None:
            k = letters(''.join(d['taniyans_pp'][t['pp']]['pp']))
            PAS.setdefault(k, t['ac']); FIRST[k[:9]].append(k)


def acharya_for(roman):
    """acharya.org's lines for a verse given in prapatti.com's Roman letters, or None."""
    k = letters(roman)
    if k in PAS: COUNT['found, same letters'] += 1; return PAS[k]
    best = max(((SequenceMatcher(None, k, c, False).ratio(), c) for c in FIRST.get(k[:9], [])), default=(0, ''))
    if best[0] > .93: COUNT['found, a few letters differ'] += 1; return PAS[best[1]]
    return None


def block(key, label, lines, end='', twice=False):
    rows = []
    for i, l in enumerate(lines):
        h = re.sub(r'(\*+|⋆)', r'<span class="mk">\1</span>', html.escape(l))
        if i == 0:
            h = re.sub(r'^<span class="mk">\*\*</span>', '<span class="rep">**</span>', h)
            if twice: h = '<span class="rep">‡</span> ' + h
        rows.append(f'<p class="ln">{h}{end if i == len(lines) - 1 else ""}</p>')
    return f'<div class="blk {key}" lang="ta-Latn"><p class="lbl">{label}</p>{"".join(rows)}</div>'


def naalayiram(items, id):
    """Put the two English originals after the original Kannada of every verse."""
    work, ver = id.split('.')
    d, out = WORK[work], []
    pas = {p['n']: p for p in d['pasurams']}
    for x in items:
        m = re.match(r'<section class="verse" id="([pt])(\d+)"', x)
        if m:
            n, bl = int(m.group(2)), []
            if m.group(1) == 'p':
                p = pas[n]
                end = re.search(r' <span class="vend">[^<]*</span>', x).group()
                num = re.search(r'\d+', html.unescape(re.search(r'class="blk pkn".*?class="vend">([^<]*)', x, re.S).group(1))).group()
                end = f' <span class="vend">‖ {num} ‖</span>'
                bl = [block('aen', 'English (original, acharya.org)', p['aen'], end),
                      block('pen', 'English (original, prapatti.com)', p['pen'], end, p.get('twice_pp', p['twice']))]
            else:
                if ver == 'acharya': a = d['taniyans_ac'][n - 1]; b = d['taniyans_pp'][a['pp']] if a.get('pp') is not None else None
                else: b = d['taniyans_pp'][n - 1]; a = next((t for t in d['taniyans_ac'] if t.get('pp') == n - 1), None)
                if a: bl.append(block('aen', 'English (original, acharya.org)', a['ac']))
                if b: bl.append(block('pen', 'English (original, prapatti.com)', b['pp']))
            y = re.sub(r'(<div class="blk pkn".*?</div>)', lambda k: k.group() + ''.join(bl), x, count=1, flags=re.S)
            assert y != x, (id, x[:60])
            x = y; COUNT['Naalaayiram ' + ver] += 1
        out.append(x)
    return out


NASAL = {'ಕಗ': 'ಙ್', 'ಚಜ': 'ಞ್', 'ಟಡ': 'ಣ್', 'ತದ': 'ನ್', 'ಪಬ': 'ಮ್'}


def generated_kannada(ac, pp):
    """acharya.org's lines in Kannada letters. They print no Kannada: it is made from their English letters by the rules of
    the split text, with their own words, not split, and with the letters ೞ and ಱ as prapatti.com's Kannada print has them.
    pp: the same lines of prapatti.com, which tell ś from s."""
    snd = [convert.from_acharya(l) for l in ac]
    said = convert.like_original(' '.join(snd), ' '.join(convert.from_prapatti(l) for l in pp)).replace(' ', '')
    it, out = iter(said), []
    for l in snd:
        t = re.sub(r'ś(?= c)', 'c', ''.join(c if c == ' ' else next(it) for c in l))
        h = re.sub(r'<span class="(zh|r)">(.*?)</span>', lambda m: re.sub('(?<!್)ಯ', 'ೞ', m[2]) if m[1] == 'zh' else m[2].replace('ಟ್ರ', '\0').replace('ರ', 'ಱ').replace('\0', 'ಟ್ರ'), convert.kannada(t))
        h = re.sub(r'<[^>]+>', '', h)
        out.append(re.sub('(?<=್)ಂ(?=([ಕಗಚಜಟಡತದಪಬ]))', lambda m: next(n for k, n in NASAL.items() if m[1] in k), h))
    assert next(it, None) is None, ac
    return out


LBL = {'ata': 'தமிழ் (original, acharya.org)', 'akn': 'ಕನ್ನಡ (generated, acharya.org)', 'aen': 'English (original, acharya.org)',
       'pta': 'தமிழ் (original, prapatti.com)', 'pkn': 'ಕನ್ನಡ (original, prapatti.com)', 'pen': 'English (original, prapatti.com)'}


def both_prints(items, id):
    """Both versions of a work get the originals of both sites, so that the original of either can stand above the split
    of either; and acharya.org's text in Kannada letters. The site of the version stands first."""
    work, ver = id.split('.')
    d, out = WORK[work], []
    pas = {p['n']: p for p in d['pasurams']}
    for x in items:
        m = re.match(r'<section class="verse" id="([pt])(\d+)"', x)
        if m:
            n, get = int(m.group(2)), {}
            for k in LBL:
                b = re.search(rf'<div class="blk {k}".*?</div>', x, re.S)
                if b: get[k] = b.group(); x = x.replace(b.group(), '\0', 1) if '\0' not in x else x.replace(b.group(), '', 1)
            if m.group(1) == 'p':
                p = pas[n]
                end = re.search(r' <span class="vend">[^<]*</span>', get['aen']).group()
                assert p['print'].get('pp_ta') and p['print'].get('ac_ta') and len(p['ac']) == len(p['pp']), (id, n)
                if 'pta' not in get: get['pta'] = block('pta', '', p['print']['pp_ta'], end, p.get('twice_pp', p['twice']))
                if 'ata' not in get: get['ata'] = block('ata', '', p['print']['ac_ta'], end)
                mark = [re.search(r' \*+$', l) for l in p['aen']]
                kn = [k + (e.group() if e else '') for k, e in zip(generated_kannada(p['ac'], p['pp']), mark)]
                if p['twice']: kn[0] = '** ' + kn[0]
                get['akn'] = block('akn', '', kn, end)
            else:
                if ver == 'acharya': a = d['taniyans_ac'][n - 1]; b = d['taniyans_pp'][a['pp']] if a.get('pp') is not None else None
                else: b = d['taniyans_pp'][n - 1]; a = next((t for t in d['taniyans_ac'] if t.get('pp') == n - 1), None)
                if a and a['kind'] == 'ta': get['akn'] = block('akn', '', generated_kannada(a['ac'], b['pp'] if b else []))
                # a Sanskrit taniyan is the same in both: acharya.org's English letters lose its sounds
                else: get['akn'] = get['pkn'].replace('class="blk pkn"', 'class="blk akn same"')
            for k in get:
                get[k] = re.sub(r'<p class="lbl">.*?</p>', f'<p class="lbl">{LBL["pkn" if " same" in get[k][:30] else k]}</p>', get[k], count=1)
                get[k] = re.sub(r' lang="[^"]*"', ' lang="%s"' % ('kn' if k[1:] == 'kn' else 'ta' if k[1:] == 'ta' else 'ta-Latn'), get[k], count=1)
            order = sorted(get, key=lambda k: (k[0] != ver[0], list(LBL).index(k)))
            assert x.count('\0') == 1, (id, n)
            x = x.replace('\0', ''.join(get[k] for k in order))
            COUNT['generated Kannada'] += 1
        out.append(x)
    return out


def printed_roman(v, prose):
    """A verse of data/prapatti as prapatti.com prints it: the marks that split it for chanting are taken out."""
    if prose:
        out, cur = [], ''
        for line in v['lines']:
            body, end = re.match(r'(.*?)\s*(,|\|\||\||)$', line).groups()
            cur += (' ' if cur else '') + re.sub('[_=]', '', body) + ({',': ' ⋆', '': ''}.get(end, ' ' + end))
            if '|' in end: out.append(cur); cur = ''
        return out + ([cur.removesuffix(' ⋆')] if cur else [])
    bits = re.findall(r'([^/]+)(/|$)', v['p'])
    pad = [(a.strip(), a.endswith(' ')) for a, _ in bits]
    rows = [(pad[i][0] + (' ' if pad[i][1] else '') + pad[i + 1][0]).replace('_', '') for i in range(0, len(pad), 2)]
    return [r + (' |' if i < len(rows) - 1 else ' ||' + (f' {v["num"]} ||' if v['num'] != '-' else '')) for i, r in enumerate(rows)]


def stotra_text(slug, data):
    """v['pen'], and v['aen'] where there is one, for every verse of a Tamil text of data/prapatti."""
    files = sorted(glob.glob(os.path.join(ROOT, 'data/prapatti', slug, 'part-*.txt')))
    parts = {}
    for f in files:
        head, vs = stotra.parse(f)
        parts[int(head['n'])] = (head, vs)
    for s in data:
        head, vs = parts[s['n']]
        lang = head.get('lang', '') + ('-ḻ' if head.get('zha') == 'ḻ' else '')
        assert len(vs) == len(s['verses']), slug
        for raw, v in zip(vs, s['verses']):
            rows = printed_roman(raw, head.get('mode') == 'prose')
            # checked: written in Devanagari the line is the original already on the page
            bare = lambda t: re.sub(r'[।॥|⋆\s०-९0-9.\-]', '', t).replace('क्ळ्प्त', 'कॢप्त')
            back = [bare(stotra.deva(re.sub(r'\|\|.*|\||⋆', '', r), lang)) for r in rows]
            assert back == [bare(x) for x in v['o']], (slug, raw['num'], back, v['o'])
            v['pen'] = [r.replace('·', '') for r in rows]
            a = acharya_for(''.join(re.sub(r'\|\|.*', '', r) for r in rows))
            if a: v['aen'] = a
            COUNT['other texts, verses'] += 1


def word_pages(ps):
    """The pages with word meanings: their iast lines are prapatti.com's English already."""
    for p in ps:
        if p.get('sa'): continue
        a = acharya_for(''.join(l['iast'] for l in p['lines']))
        COUNT['pages with word meanings, verses'] += 1
        if a: p['aen'] = a
