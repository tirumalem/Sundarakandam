#!/usr/bin/env python3
"""The "Middle way" chanting split, made from a verse's full split (d), the printed
original (o) and the sandhi vibhajanam (s).

Middle way: words joined by sandhi stay together (रामस्तु, पदमन्वेष्टुं, वाल्मीकिर्मुनि);
compound members are still split where they meet unchanged (शोक सन्तप्तो, पुष्प मयो,
मुनि पुङ्गवम्). Rule for each space in the full split:
  - the printed original has a space there            -> keep it
  - the vibhajanam shows a hyphen or space there, letters
    unchanged on both sides (पुष्प-मय, दण्डकान् प्र)    -> keep it
  - otherwise (sandhi across the gap)                 -> join
Letters are never changed, only spaces removed."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import letters


def middle(v, apart=True):
    """apart: द्युतिभिर् अवदात stays apart, for pages that cannot write र् and अ together (the reader can: द्युतिभिरवदात)"""
    o = re.sub(r'॥\s*[०-९0-9]+\s*॥', '', ' '.join(v['o'])).replace('।', ' ')
    spaces, seen = set(), ''
    for w in o.split():
        spaces.add(len(letters(seen)))
        seen += w
    s = ' '.join(v['s'])
    out, done = [], ''
    for p in v['d']:
        body = p.rstrip(' ।॥')
        suf = p[len(body):]
        parts = []
        for c in body.split(' '):
            n = len(letters(done))
            if parts:
                left, right = parts[-1].split(' ')[-1], c
                clean = any((left[-3:] + sep + right[:2]) in s for sep in '- ')
                hiatus = left.endswith('्') and right[:1] in 'अआइईउऊऋॠएऐओऔ'
                if n in spaces or (apart if hiatus else clean):
                    parts.append(c)
                else:
                    parts[-1] += c
            else:
                parts.append(c)
            done += c
        out.append(' '.join(parts) + suf)
    return out


if __name__ == '__main__':
    import json
    f, i = sys.argv[1], int(sys.argv[2])
    v = json.load(open(f, encoding='utf-8'))['verses'][i - 1]
    for a, b in zip(v['d'], middle(v)):
        print(f'{a:40} | {b}')
