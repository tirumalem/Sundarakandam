#!/usr/bin/env python3
"""Build Sundarakandam.html from tools/template.html and every data/sarga-NN.json.
Usage: python3 tools/build.py"""
import json, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tpl = open(os.path.join(ROOT, 'tools', 'template.html'), encoding='utf-8').read()
sargas = []
for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'sarga-*.json'))):
    sg = json.load(open(f, encoding='utf-8'))
    if sg.get('verses'):
        sargas.append({k: sg[k] for k in ('n', 'name', 'verses')})
sargas.sort(key=lambda s: s['n'])
data = json.dumps(sargas, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
assert tpl.count('/*SARGAS*/[]') == 1
out = os.path.join(ROOT, 'Sundarakandam.html')
open(out, 'w', encoding='utf-8').write(tpl.replace('/*SARGAS*/[]', data))
print(f'Built {out}: {len(sargas)} sargas, {sum(len(s["verses"]) for s in sargas)} verses')
