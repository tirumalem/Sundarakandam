#!/usr/bin/env python3
"""Build the chanting pages from tools/template.html and the sarga data files.

  data/sarga-NN.json       -> sundarakandam.html        (Sundara Kanda)
  data/bala/sarga-NN.json  -> sankshepa-ramayanam.html  (Bala Kanda, Sarga 1)

Usage: python3 tools/build.py"""
import json, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from middle import middle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = open(os.path.join(ROOT, 'tools', 'template.html'), encoding='utf-8').read()

def mask(full, mid):
    # for each space in the full split, ' ' if the Middle way keeps it, else '-'
    out, j = [], 0
    for ch in full:
        if ch == ' ':
            keep = j < len(mid) and mid[j] == ' '
            out.append(' ' if keep else '-')
            if keep:
                j += 1
        else:
            j += 1
    return out


PAGES = [
    {'data': 'data/sarga-*.json', 'out': 'sundarakandam.html', 'swap': []},
    {'data': 'data/bala/sarga-*.json', 'out': 'sankshepa-ramayanam.html', 'swap': [
        ('<title>Sundarakandam chanting text</title>',
         '<title>Sankshepa Ramayanam chanting text</title>'),
        ("A large-print chanting page for the Sundara Kandam of Valmiki's Ramayana.",
         "A large-print chanting page for the Sankshepa Ramayanam (Bala Kanda, Sarga 1) of Valmiki's Ramayana."),
        ('<h1>सुन्दरकाण्डम् · ಸುಂದರಕಾಂಡಮ್', '<h1>सङ्क्षेप रामायणम् · ಸಂಕ್ಷೇಪ ರಾಮಾಯಣಮ್'),
        ('`Sarga ${SARGAS[0].n}, verses 1–', '`Bala Kanda, Sarga ${SARGAS[0].n}, verses 1–'),
        ('Sundara Kandam, Sarga ${sg.n}', 'Bala Kanda, Sarga ${sg.n}'),
        ('Sundarakandam-Sarga-', 'Sankshepa-Ramayanam-Sarga-'),
        ('Sundarakandam-chanting.html', 'Sankshepa-Ramayanam-chanting.html'),
    ]},
]

for pg in PAGES:
    sargas = []
    for f in sorted(glob.glob(os.path.join(ROOT, pg['data']))):
        sg = json.load(open(f, encoding='utf-8'))
        if sg.get('verses'):
            for v in sg['verses']:
                # k: per pada, one digit per gap in the full split; 0 = the Middle way joins it
                v['k'] = [''.join('1' if c == ' ' else '0' for c in mask(full, mid))
                          for full, mid in zip(v['d'], middle(v))]
            sargas.append({k: sg[k] for k in ('n', 'name', 'verses')})
    sargas.sort(key=lambda s: s['n'])
    tpl = TPL
    for old, new in pg['swap']:
        n = tpl.count(old)
        assert n >= 1, f'{pg["out"]}: template text not found: {old}'
        tpl = tpl.replace(old, new)
    data = json.dumps(sargas, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    assert tpl.count('/*SARGAS*/[]') == 1
    out = os.path.join(ROOT, pg['out'])
    open(out, 'w', encoding='utf-8').write(tpl.replace('/*SARGAS*/[]', data))
    print(f'Built {pg["out"]}: {len(sargas)} sargas, {sum(len(s["verses"]) for s in sargas)} verses')
