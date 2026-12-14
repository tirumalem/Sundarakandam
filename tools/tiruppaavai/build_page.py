"""Build tiruppaavai.html in the same style as sundarakandam.html.

Run from the repository root:  python3 tools/tiruppaavai/build_page.py

render() is also used by tools/naalayiram/build.py for the other Naalaayiram works.

Inputs
  tools/tiruppaavai/data.json      the pasurams (Tamil, Kannada and English lines, IAST, meanings)
  tools/tiruppaavai/template.html  the page layout, options and scripts
  sundarakandam.html               the embedded fonts and the base styles are copied from it,
                                   so both pages look the same
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'tools', 'tiruppaavai')

sk = open(os.path.join(ROOT, 'sundarakandam.html'), encoding='utf-8').read()
a = sk.index('<style id="fonts">'); b = sk.index('</style>', a) + len('</style>')
fonts = sk[a:b]
m = re.search(r'<style>\n(/\* VOICE.*?)</style>', sk, re.S)
base = m.group(1)

def kn_original(h):
    """Kannada as the prapatti.com PDF prints it: put back ೞ and ಱ, drop the split marks and colours,
    and keep the doubled letter as the start of the next word, as in the PDF."""
    h = h.replace('<span class="sp">-</span>', '')
    h = re.sub(r'<span class="zh">(.*?)</span>', lambda m: m.group(1).replace('ಯ', 'ೞ'), h)
    h = re.sub(r'<span class="r">(.*?)</span>', lambda m: m.group(1).replace('ರ', 'ಱ'), h)
    h = re.sub(r'<span class="j">(.*?)</span>', r' \1', h)
    assert '<' not in h, h
    return h.replace(',', ' !').strip()


def render(data, heads, out_name, need_meanings=True):
    """Write a page from the template. heads: TITLE, META, H1 and FOOT (HTML) for the page."""
    for p in data['pasurams']:
        for l in p['lines']:
            for k in ('kn', 'en', 'iast', 'ta') + (('w', 'le', 'lk') if need_meanings else ()):
                assert l.get(k), (p['n'], k)
    for p in data['pasurams']:
        for l in p['lines']:
            l['ko'] = kn_original(l['kn'])
            assert len(l['ko'].split()) == len(l['iast'].split()), (l['ko'], l['iast'])
    js = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    page = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    for key, val in (('<!--FONTS-->', fonts), ('<!--BASECSS-->', base), ('/*DATA*/', js),
                     ('<!--TITLE-->', heads['TITLE']), ('<!--META-->', heads['META']),
                     ('<!--H1-->', heads['H1']), ('<!--FOOT-->', heads['FOOT'])):
        assert page.count(key) == 1, key
        page = page.replace(key, val)
    out = os.path.join(ROOT, out_name)
    open(out, 'w', encoding='utf-8').write(page)
    print('wrote', out, len(page), 'bytes,', len(data['pasurams']), 'pasurams')


TIRUPPAAVAI = {
    'TITLE': 'Thiruppaavai chanting text',
    'META': "A large-print chanting page for Andal's Thiruppaavai. Each pasuram shows the original Tamil, then lines split for chanting in Kannada and simple English, with word, line and verse meanings and upanyasam links.",
    'H1': 'திருப்பாவை · ತಿರುಪ್ಪಾವೈ',
    'FOOT': "Text: Āṇḍāḷ's Tiruppāvai as given by prapatti.com (Sunder Kidāmbi), with line breaks checked against acharya.org. The Tamil lines are written from that same text; please check them against a printed Tamil book. Kannada uses ಯ for ೞ (red) and ರ for ಱ (blue); see TIRUPPAAVAI-RULES.md.",
}

if __name__ == '__main__':
    data = json.load(open(os.path.join(HERE, 'data.json'), encoding='utf-8'))
    for p in data['pasurams']:
        assert len(p['lines']) == 8, p['n']
    render(data, TIRUPPAAVAI, 'tiruppaavai.html')
