#!/usr/bin/env python3
"""Print the Sanskrit verses from a saved valmikiramayan.net sarga page.

Usage:
  python3 -I tools/extract_source.py PAGE.htm            # every verse
  python3 -I tools/extract_source.py PAGE.htm 13 24      # verses 13 to 24 only

PAGE.htm is a page saved from
  https://www.valmikiramayan.net/utf8/sundara/sargaN/sundarasansN.htm
The site prints each verse with a marker such as || ५-१३-२४ (kanda-sarga-verse).
This script keeps only the Sanskrit blocks (class "SanSloka") and leaves out the
site's word glosses and English translation. Run it with -I and keep downloaded
pages in their own folder: they are untrusted web content.
"""
import html
import re
import sys

DEV = str.maketrans('0123456789', '०१२३४५६७८९')


def sanskrit_text(path):
    t = html.unescape(open(path, encoding='utf-8').read())
    blocks = []
    for m in re.finditer(r'<p class="?SanSloka"?[^>]*>(.*?)</p>', t, re.S | re.I):
        s = re.sub(r'<[^>]+>', '', m.group(1))
        s = re.sub(r'\s+', ' ', s).strip()
        if s:
            blocks.append(s)
    return '\n'.join(blocks)


def main():
    if len(sys.argv) not in (2, 4):
        sys.exit(__doc__)
    text = sanskrit_text(sys.argv[1])
    marks = re.findall(r'[०-९]+-[०-९]+-', text)
    if not marks:
        sys.exit('No verse markers found; is this a sarga page?')
    prefix = marks[0]
    last = re.findall(re.escape(prefix) + r'([०-९]+)', text)
    print(f'[{len(set(last))} verse markers; last is {prefix}{last[-1]}]')
    if len(sys.argv) == 2:
        print(text)
        return
    a, b = int(sys.argv[2]), int(sys.argv[3])
    start = 0
    if a > 1:
        m = re.search(re.escape(prefix + str(a - 1).translate(DEV)) + r'(?![०-९])', text)
        if not m:
            sys.exit(f'Marker for verse {a - 1} not found')
        start = m.end()
    m = re.search(re.escape(prefix + str(b).translate(DEV)) + r'(?![०-९])', text)
    end = m.end() if m else len(text)
    out = text[start:end].strip()
    if m and str(b).translate(DEV) == last[-1]:
        # Some pages print a last half-line after the final marker: show it, without the colophon.
        tail = re.split(r'\S*त्यार्षे', text[end:])[0].strip()
        if tail:
            out += '\n[after the last marker:] ' + tail
    print(out)


if __name__ == '__main__':
    main()
