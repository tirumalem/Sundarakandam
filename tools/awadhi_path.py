#!/usr/bin/env python3
"""Write data/awadhi-path/part-*.json: the Awadhi Sundarakandam in the order Guruji Ashwinkumar Pathak (Jay Shree Ram
Sundarkand Parivar, Ahmedabad) recites it. The order is that of https://jayshreeramsundarkandparivar.org/sundarkand-doha/ :
prayers, Kishkindhakand from doha 29, the Sundarakandam with the refrain after every doha, the Hanuman Chalisa, the aarti
and closing prayers. Kishkindhakand and Sundarakandam are this site's prapatti.com texts: compared word by word with his page on 2026-12-25, only its typing slips differ. The Chalisa is his own.

    python3 tools/awadhi_path.py"""
import contextlib, copy, glob, io, json, os, re
import stotra

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'data/awadhi-path')
RCM = 'data/prapatti/raamacharitamaanasa-'


def text(path):
    """The verses of a source .txt, and its name and title."""
    path = os.path.join(ROOT, path)
    with contextlib.redirect_stdout(io.StringIO()):
        stotra.convert(path)
    j = path[:-4] + '.json'
    d = json.load(open(j, encoding='utf-8'))
    if os.path.dirname(path) == DIR: os.remove(j)
    return d


def main():
    for f in glob.glob(DIR + '/part-*.json'): os.remove(f)
    refrain = lambda: copy.deepcopy(text('data/awadhi-path/refrain.txt')['verses'])
    parts = []
    def add(d, t, verses): parts.append(dict(name=d['name'], t=t, source=d['source'], complete=True, verses=verses, total=len(verses)))

    d = text('data/awadhi-path/opening.txt')
    hanuman = [v for p in sorted(glob.glob(os.path.join(ROOT, RCM + 'baalakaanda/part-*.txt'))) if 'pavanakumāra' in open(p, encoding='utf-8').read()
               for v in text(os.path.relpath(p, ROOT))['verses'] if re.search('पवनकुमार', ''.join(v['o']))]
    assert len(hanuman) == 1, len(hanuman)
    hanuman[0]['vn'] = ''
    add(d, d['t'], d['verses'] + hanuman)

    a, b = text(RCM + 'kishkindhaakaanda/part-31.txt'), text(RCM + 'kishkindhaakaanda/part-32.txt')
    add(b, 'Kishkindha Kand, dohas 29 and 30', [a['verses'][-1]] + refrain() + b['verses'][:-1] + refrain())   # without the colophon

    files = sorted(glob.glob(os.path.join(ROOT, RCM + 'sundarakaanda/part-*.txt')))
    S = [text(os.path.relpath(f, ROOT)) for f in files]
    for i, s in enumerate(S):
        v, t = s['verses'], s['t']
        if t == 'Doha 60':
            k = next(k for k, x in enumerate(v) if x.get('h', '').startswith('छ'))
            v = v[:k] + refrain() + v[k:]
        elif i + 1 == len(S) or S[i + 1]['t'] != t:      # a doha printed in two parts has the refrain once, at its end
            v = v + refrain()
        add(s, t, v)
    c = text('data/awadhi-path/chalisa.txt')
    add(c, 'Hanuman Chalisa', refrain() + c['verses'] + refrain())
    r = text('data/awadhi-path/aarti.txt')
    again = lambda: [dict(copy.deepcopy(r['verses'][0]))]
    v = r['verses']
    add(r, r['t'], v[:3] + again() + v[3:5] + again() + v[5:7] + again() + v[7:9] + again() + v[9:11] + again() + v[11:] + again())
    d = text('data/awadhi-path/closing.txt')
    add(d, d['t'], d['verses'])
    for n, p in enumerate(parts, 1):
        with open(f'{DIR}/part-{n:02d}.json', 'w', encoding='utf-8') as f:
            json.dump(dict(n=n, **p), f, ensure_ascii=False, indent=1); f.write('\n')
    print(len(parts), 'parts,', sum(p['total'] for p in parts), 'verses and refrains')


if __name__ == '__main__':
    main()
