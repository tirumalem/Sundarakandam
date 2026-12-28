"""Build the Naalaayiram pages (other than the Thiruppaavai sample) in the Thiruppaavai design.

    python3 tools/prabandham/build.py              all works in prabandham/works.json that have data
    python3 tools/prabandham/build.py <work>

Inputs
  prabandham/data/<work>.json       the text (from make_data.py): Roman lines as printed, Tamil lines
  prabandham/meanings/<work>.txt    the meanings, written by hand (format below)
  tools/tiruppaavai/template.html   the page, shared with tiruppaavai.html

Meanings file
  @ 1                  a pāsuram (its number as on the page)
  me: ...              verse meaning, English
  mk: ...              verse meaning, Kannada
  1: words = gloss = ಗ್ಲಾಸ್ ; words = gloss = ಗ್ಲಾಸ್     line 1, word by word
  le: ...              line 1 meaning, English
  lk: ...              line 1 meaning, Kannada
  2: ...

The word groups of a line, in order, must spell the printed line exactly (` !` left out).
A "-" inside a word group marks where a long word is split for chanting.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'tiruppaavai'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import conv
import build_page
import stotra

SP = '<span class="sp">-</span>'
SIMPLE = str.maketrans({'ā': 'aa', 'ī': 'ee', 'ū': 'oo', 'ṛ': 'ri', 'ṃ': 'm', 'ḥ': 'h', 'ṅ': 'n', 'ñ': 'n', 'ṇ': 'n',
                        'ṭ': 't', 'ḍ': 'd', 'ś': 'sh', 'ṣ': 'sh', 'ḻ': 'l', 'c': 'ch'})


def sanskrit_row(t):
    """A line of a Sanskrit verse (IAST, _ = chanting break): Devanagari takes the place of the Tamil."""
    d = [stotra.deva(x) for x in t.split('_')]
    kn = [''.join(chr(ord(c) + 0x380) if 0x901 <= ord(c) <= 0x94D else c for c in x) for x in d]
    kn = [re.sub('[ಙಞಣನಮ]್(?=[ಕ-ಘಚ-ಝಟ-ಢತ-ಧಪ-ಭ])', 'ಂ', x) for x in kn]
    return {'kn': SP.join(kn), 'en': SP.join(x.translate(SIMPLE) for x in t.split('_')),
            'iast': t.replace('_', ''), 'ta': stotra.deva(t.replace('_', ''))}


plain = lambda h: re.sub(r'<[^>]+>', '', h)
DOUBLE = conv.DOUBLE_JOIN


def read_meanings(path):
    M, cur = {}, None
    for raw in open(path, encoding='utf-8'):
        ln = raw.rstrip('\n')
        if not ln.strip() or ln.startswith('#'):
            continue
        m = re.match(r'@ (\S+)$', ln)
        if m:
            cur = M.setdefault(m.group(1), {'lines': {}}); last = None; continue
        k, _, v = ln.partition(':')
        k, v = k.strip(), v.strip()
        if k in ('me', 'mk'):
            cur[k] = v
        elif k.isdigit():
            last = cur['lines'].setdefault(int(k), {})
            last['w'] = [[x.strip() for x in g.split(' = ')] for g in v.split(' ; ')]
            for g in last['w']:
                assert len(g) == 3, (path, ln, g)
        elif k in ('le', 'lk'):
            last[k] = v
        else:
            raise ValueError(f'{path}: cannot read line: {ln}')
    return M


def marked(iast, groups, where):
    """The printed line with the "-" split marks of the word groups put in."""
    keys = ' '.join(groups)
    bare = iast.replace(' !', '')
    if keys.replace('-', '') != bare:
        raise ValueError(f'{where}: word groups do not spell the line\n  line:   {bare}\n  groups: {keys.replace("-", "")}')
    out, i, j = [], 0, 0
    while i < len(iast):
        if iast.startswith(' !', i):
            out.append(' !'); i += 2; continue
        while j < len(keys) and keys[j] == '-':
            out.append('-'); j += 1
        assert keys[j] == iast[i], (where, keys[j], iast[i])
        out.append(iast[i]); i += 1; j += 1
    return ''.join(out)


def word_form(key):
    k = key.replace('-', '')
    if k[:2] in DOUBLE:
        k = k[1:]
    return plain(conv.en(k)), plain(conv.kn(k))


def spans(decads):
    """['1.1', '1.2', '3.1', ..., '4.10'] -> '1.1–1.2, 3.1–4.10' (ten decads to a hundred)"""
    runs = []
    for d in decads:
        a, b = map(int, d.split('.'))
        k = a * 10 + b
        if runs and runs[-1][2] == k - 1:
            runs[-1][1:] = [d, k]
        else:
            runs.append([d, d, k])
    return ', '.join(a if a == b else f'{a}–{b}' for a, b, _ in runs)


def break_notes(pasurams):
    """Where the two sites differ: in full when there are few, else the pāsuram numbers only."""
    notes = [(p['n'], n) for p in pasurams for n in p.get('notes', [])]
    twice = [f'{n}: {t}' for n, t in notes if t.startswith('chanted twice')]
    brk = [(n, t) for n, t in notes if not t.startswith('chanted twice')]
    out = ''
    if len(brk) > 8:
        out = ' The two sites break some lines differently in ' + ', '.join(dict.fromkeys(n for n, _ in brk)) + '.'
    elif brk:
        out = ' Where the two sites break a line differently: ' + '; '.join(f'{n}: {t}' for n, t in brk) + '.'
    if twice:
        out += ' ' + '; '.join(twice) + '.'
    return out + ' The page follows prapatti.com.' if out else ''


def build(work):
    data = json.load(open(os.path.join(ROOT, 'prabandham', 'data', work + '.json'), encoding='utf-8'))
    mpath = os.path.join(ROOT, 'prabandham', 'meanings', work + '.txt')
    M = read_meanings(mpath) if os.path.exists(mpath) else {}
    missing, errors = [], []
    P = []
    for p in data['pasurams']:
        mp = M.get(p['n'], {'lines': {}})
        lines = []
        for i, l in enumerate(p['lines'], 1):
            if p.get('sa'):
                row, ml = sanskrit_row(l['sa']), mp['lines'].get(i)
                if ml:      # word and line meanings of a Sanskrit verse: the words spell it, without the chanting breaks
                    marked(row['iast'], [g[0] for g in ml['w']], f'{work} {p["n"]} line {i}')
                    row['w'] = [[plain(sanskrit_row(k)['en']), plain(sanskrit_row(k)['kn']), ge, gk] for k, ge, gk in ml['w']]
                    row['le'], row['lk'] = ml.get('le', ''), ml.get('lk', '')
                else:
                    missing.append(f'{p["n"]}.{i}')
                lines.append(row); continue
            ml = mp['lines'].get(i)
            line = l['iast']
            if ml:
                try:
                    line = marked(l['iast'], [g[0] for g in ml['w']], f'{work} {p["n"]} line {i}')
                except ValueError as e:
                    errors.append(str(e)); ml = None
            row = {'kn': conv.kn(line), 'en': conv.en(line), 'iast': l['iast'], 'ta': l['ta']}
            if ml:
                row['w'] = [[*word_form(k), ge, gk] for k, ge, gk in ml['w']]
                row['le'], row['lk'] = ml.get('le', ''), ml.get('lk', '')
            else:
                missing.append(f'{p["n"]}.{i}')
            lines.append(row)
        P.append({'n': p['n'], 'part': p['part'], 'twice': p['twice'], 'half': p['half'], 'lines': lines,
                  'me': mp.get('me', ''), 'mk': mp.get('mk', ''), 'koyil': p['koyil'], 'acharya_idx': p['acharya_idx'], **({'sa': 1} if p.get('sa') else {})})
    yt = data['en'].replace('aa', 'a')
    vol = data['aayiram']
    # the decad number of each part, from its first pāsuram: 3.1.1 -> 3.1
    decads = [next(p['n'] for p in P if p['part'] == i).rpartition('.')[0] for i in range(len(data['parts']))]
    work_js = {
        'en': data['en'], 'ta': data['ta'], 'kn': data['kn'], 'by': data['by'], 'file': data['file'],
        'key': f'nl-{work}-settings',
        'links': [
            ['Text', 'Commentary on this pāsuram (English, from vyākhyānams and upanyāsams)', 'divyaprabandham.koyil.org', 'koyil'],
            ['Text', 'This pāsuram at acharya.org: text, commentary and upanyāsam links', 'acharya.org',
             f'http://acharya.org/dp/index.php?dp={vol}&Idx={{i}}.0&Comm=y'],
            ['Video', 'Velukkudi Krishnan upanyāsam, pāsuram {n} (Tamil)', 'YouTube search, not one checked video',
             f'yt:Velukkudi Krishnan {yt} pasuram {{n}}'],
            ['Video', 'Dushyanth Sridhar upanyāsam, pāsuram {n}', 'YouTube search, not one checked video',
             f'yt:Dushyanth Sridhar {yt} pasuram {{n}}'],
        ],
        'parts': [{'head': pt['head']} if 'head' in pt else {'head': f"{decads[i]} · {pt.get('title', data['en'])} · {pt.get('title_kn', data['kn'])}"}
                  for i, pt in enumerate(data['parts'])] if len(data['parts']) > 1 else None,
        'range': spans(decads) if len(data['parts']) > 1 and decads[0] else None,
    }
    if work == 'saattumurai':
        work_js['links'] = [['Text', 'Saatrumurai, simple explanation (English; covers verses 14 to 21)', 'divyaprabandham.koyil.org', 'koyil'],
                            ['Video', 'Saatrumurai recitation, Thenkalai', 'YouTube search, not one checked video',
                             'yt:Thenkalai sattumurai divya prabandham']]
    heads = {
        'TITLE': f'{data["en"]} chanting text',
        'META': f'A large-print chanting page for {data["by"]}\'s {data["en"]}. Each pasuram shows the original Tamil, '
                'then lines split for chanting in Kannada and simple English, with word, line and verse meanings and upanyasam links.',
        'H1': f'{data["ta"]} · {data["kn"]}',
        'FOOT': (f'Text: {data["by"]}\'s {data["en"]} as given by prapatti.com (Sunder Kidāmbi), with line breaks and the '
                 'chanted-twice marks checked against acharya.org. The Tamil lines take their letters from the prapatti.com '
                 'Tamil text and their word spaces from the Roman text; please check them against a printed Tamil book. '
                 'Kannada uses ಯ for ೞ (red) and ರ for ಱ (blue); see TIRUPPAAVAI-RULES.md.'
                 + break_notes(data['pasurams'])),
    }
    if work == 'saattumurai':
        heads['META'] = ('A large-print chanting page for the Saatumurai verses said at the end of the Divya Prabandham '
                         'recitation (Thenkalai sampradaya), in Tamil, Kannada and simple English, with verse meanings.')
        heads['FOOT'] = ('Text: the Thenkalai Saatrumurai as given by prapatti.com (Sunder Kidāmbi). Verses 14 to 18 are in '
                         'Sanskrit and are shown in Devanagari first. The chanting lines end at the printed pause marks. The Tamil '
                         'lines take their letters from the prapatti.com Tamil text and their word spaces from the Roman text; '
                         'please check them against a printed book. Kannada uses ಯ for ೞ (red) and ರ for ಱ (blue); see TIRUPPAAVAI-RULES.md.')
    if errors:
        raise SystemExit('\n'.join(errors))
    out = {'work': work_js, 'pasurams': P}
    if work == 'thiruppaavai':
        # pāsurams 1-3 have hand-made lines with word and line meanings; the page keeps its own links and settings
        own = json.load(open(os.path.join(ROOT, 'tools', 'tiruppaavai', 'data.json'), encoding='utf-8'))['pasurams']
        out = {'pasurams': own + P[len(own):]}
        heads = dict(build_page.TIRUPPAAVAI)
        missing = [m for m in missing if int(m.split('.')[0]) > len(own)]
    build_page.render(out, heads, data['page'], need_meanings=False)
    if work == 'saattumurai':       # its breaks come from the printed text only, and it has no half-verse mark
        path = os.path.join(ROOT, data['page'])
        s = open(path, encoding='utf-8').read()
        s, k = re.subn(r'<span class="ac">Breaks as in acharya\.org:.*?</span>',
                       '<span class="ac">Each line ends at a <b>*</b>, where the printed text marks a pause.</span>', s, count=1)
        assert k == 1
        open(path, 'w', encoding='utf-8').write(s)
    if missing:
        print(f'  {work}: no meanings yet for {len(missing)} lines (first: {missing[0]})')


if __name__ == '__main__':
    works = json.load(open(os.path.join(ROOT, 'prabandham', 'works.json'), encoding='utf-8'))
    todo = sys.argv[1:] or [w for w in works if os.path.exists(os.path.join(ROOT, 'prabandham', 'data', w + '.json'))]
    for w in todo:
        build(w)
