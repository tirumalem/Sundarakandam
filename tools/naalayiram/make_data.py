"""Make naalayiram/data/<work>.json from the text of the downloaded PDFs.

    python3 tools/naalayiram/make_data.py <work> <source folder>

The source folder holds, for each part of the work (names from naalayiram/works.json):
  <name>-english.txt   prapatti.com Roman text      (name = last part of the "prapatti" path)
  <name>-tamil.txt     prapatti.com Tamil text
  ac-<code>.txt        acharya.org English text     (code = the acharya PDF name without -en.pdf)
each made from the PDF with pypdf (see NAALAYIRAM-REPRODUCE.md). The PDFs stay outside the repository.

For every pāsuram it keeps: the Roman lines as printed, the Tamil lines (letters from the Tamil PDF,
word spaces from the Roman text), chanted twice (‡), the half-verse line from acharya.org (**), the
koyil.org commentary link, and any place where the sources disagree.
"""
import json, os, re, sys, unicodedata, difflib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import conv, extract


def sk_iast(s):
    s = s.replace('ś', 's').replace('ṣ', 's').replace('ṭr', 'tr')
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c))
    return re.sub(r'[^a-z]', '', s.lower().replace('h', ''))


def sk_ac(s):
    return re.sub(r'[^a-z]', '', s.lower().replace('h', ''))


def acharya_pasurams(text):
    """The pāsurams of an acharya.org English text, last-numbered first: {number: body}."""
    text = re.sub(r'Nalayira DivyaPrabandham.*?http://acharya\.org', '', text, flags=re.S)
    out = []
    for m in re.finditer(r'(.*?)\s(\d+)\s*\n', text, flags=re.S):
        if '*' in m.group(1):
            out.append(m.group(1))
    return out


def acharya_breaks(lines, body):
    """Compare the acharya.org breaks with the prapatti.com line ends.
    Returns (twice, half_after_line or 0, differences)."""
    b = body.strip()
    # the first pāsuram's body also holds the headings before it: keep from the last blank line
    b = re.split(r'\n\s*\n', b)[-1].strip()
    twice = b.startswith('**')
    b = re.sub(r'^\*\*', '', b)
    sk, brk = '', []
    for part in re.split(r'(\*\*|\*)', b):
        if part in ('*', '**'):
            brk.append((len(sk), part))
        else:
            sk += sk_ac(part)
    ps, ends = '', []
    for l in lines:
        ps += sk_iast(l); ends.append(len(ps))
    sm = difflib.SequenceMatcher(None, sk, ps, autojunk=False)

    def mp(i):
        for a, b2, size in sm.get_matching_blocks():
            if a <= i <= a + size:
                return b2 + (i - a)
        return None
    acends = [(mp(i), k) for i, k in brk]
    near = lambda x, e: x is not None and abs(x - e) <= 1
    diffs = []
    for e in ends[:-1]:
        if not any(near(x, e) for x, _ in acends):
            diffs.append(f'prapatti.com breaks the line after "…{ps[max(0, e - 10):e]}", acharya.org does not')
    for x, _ in acends:
        if x is not None and not any(near(x, e) for e in ends[:-1]):
            diffs.append(f'acharya.org breaks after "…{ps[max(0, x - 10):x]}", prapatti.com does not')
    half = 0
    for x, k in acends:
        if k == '**' and x is not None:
            half = min(range(len(ends)), key=lambda j: abs(ends[j] - x)) + 1
    return twice, half, diffs


def main(work, src):
    works = json.load(open(os.path.join(ROOT, 'naalayiram', 'works.json'), encoding='utf-8'))
    w = works[work]
    out = {'work': work, **{k: v for k, v in w.items() if k not in ('parts', 'koyil')}, 'parts': [], 'pasurams': []}
    path = os.path.join(ROOT, 'naalayiram', 'data', work + '.json')
    old = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'parts': [], 'pasurams': []}
    old_part = {pt['roman']: i for i, pt in enumerate(old['parts'])}
    for pi, part in enumerate(w['parts']):
        name = part['prapatti'].split('/')[-1]
        roman = f"https://www.prapatti.com/slokas/english/naalaayiram/{part['prapatti']}.pdf"
        if not os.path.exists(os.path.join(src, name + '-english.txt')) and roman in old_part:
            # this part's source text is not in the folder: keep what was made from it before
            out['parts'].append(old['parts'][old_part[roman]])
            out['pasurams'] += [{**p, 'part': pi} for p in old['pasurams'] if p['part'] == old_part[roman]]
            continue
        en = extract.pasurams(open(os.path.join(src, name + '-english.txt'), encoding='utf-8').read())
        tm = extract.pasurams(open(os.path.join(src, name + '-tamil.txt'), encoding='utf-8').read())
        code = part['acharya'].rsplit('/', 1)[1].replace('-en.pdf', '')
        ac = acharya_pasurams(open(os.path.join(src, 'ac-' + code + '.txt'), encoding='utf-8').read())[-len(en):]
        assert len(en) == len(tm) == len(ac), (name, len(en), len(tm), len(ac))
        out['parts'].append({k: part[k] for k in ('title', 'title_kn') if k in part} |
                            {'roman': f"https://www.prapatti.com/slokas/english/naalaayiram/{part['prapatti']}.pdf",
                             'tamil': f"https://www.prapatti.com/slokas/tamil/naalaayiram/{part['prapatti']}.pdf",
                             'acharya': part['acharya']})
        for i, (pe, pt, body) in enumerate(zip(en, tm, ac)):
            assert pe['num'] == pt['num'] and len(pe['lines']) == len(pt['lines']), pe['num']
            n = pe['num'] if w['number'] == 'full' else pe['num'].split('.')[-1]
            notes = []
            lines = []
            for le, lt in zip(pe['lines'], pt['lines']):
                t, d = conv.ta_from_pdf(le, extract.tamil_letters(lt))
                lines.append({'iast': le, 'ta': t})
            twice_ac, half, bd = acharya_breaks(pe['lines'], body)
            if twice_ac != pe['twice']:
                notes.append('chanted twice: prapatti.com and acharya.org differ')
            notes += bd
            out['pasurams'].append({'n': n, 'part': pi, 'twice': pe['twice'], 'half': half, 'lines': lines,
                                    'koyil': w.get('koyil', {}).get(n, ''), 'acharya_idx': part['acharya_idx'] + i,
                                    **({'notes': notes} if notes else {})})
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{path}: {len(out["pasurams"])} pasurams')
    for p in out['pasurams']:
        for nt in p.get('notes', []):
            print(f'  {p["n"]}: {nt}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
