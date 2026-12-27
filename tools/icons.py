"""Give every page the site icon as a file: the Vadakalai namam, tools/site/img/namam-vadakalai*.png.

Browsers keep the icon of a page for weeks under the name of its file. When the picture changes, change the file's name here
too, or old visitors go on seeing the old one. The drawing written into each page (tools/favicon.svg) stays beside it, for
pages opened without the site. Run by tools/site/build_site.py; safe to run again.

Usage: python3 tools/icons.py"""
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = re.compile(r'\n?<link rel="(?:icon" type="image/png"|apple-touch-icon")[^>]*>')
SVG = re.compile(r'<link rel="icon" type="image/svg\+xml"[^>]*>')


def main():
    n = 0
    pages = subprocess.run(['git', 'ls-files', '-z', '*.html'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\0')
    for f in filter(None, pages):
        path = os.path.join(ROOT, f)
        if f.startswith('tools/') or not os.path.exists(path):
            continue
        s = open(path, encoding='utf-8', newline='').read()
        up = os.path.relpath(os.path.join(ROOT, 'preview/assets/img'), os.path.dirname(path)).replace(os.sep, '/')
        links = (f'\n<link rel="icon" type="image/png" sizes="48x48" href="{up}/namam-vadakalai-48.png">'
                 f'\n<link rel="apple-touch-icon" href="{up}/namam-vadakalai.png">')
        new = SVG.sub(lambda m: m[0] + links, OLD.sub('', s), count=1)
        assert links in new, f + ' has no icon'
        if new != s:
            open(path, 'w', encoding='utf-8', newline='').write(new)
            n += 1
    print('icons:', n, 'pages changed')


if __name__ == '__main__':
    main()
