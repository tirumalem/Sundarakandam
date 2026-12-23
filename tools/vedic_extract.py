#!/usr/bin/env python3
"""The printed lines of a Vedic text, from its prapatti.com English (IAST) PDF, in the conventions of tools/vedic.py.

    python3 tools/vedic_extract.py PDF > lines.json        (needs pdfplumber)

Each line: {"t": text, "kind": "v" text, "s" anuvaka summary (brown in the print), "r" other reading (red), "h" heading,
"gap": true when the print leaves space above it}. Text is in IAST with the svara marks of the print (॒ ॑ ᳚), e and o
without the length mark, gṃ for ġ, "r~" for the print's ŗ (r with its own virama), "|" a danda, "||" a double danda and
"|3|" a printed number. The PDF's glyph layer is read, not its plain text: the long svarita ᳚ is lost in the latter.
"""
import json, re, sys, collections

SVARA = '॒॑᳚'
CONTENT = ('Siddhanta', 'Wikner', 'CMSY')
HEADING = ('NotoSerif-MediumItalic', 'NotoSerif-SemiBoldItalic', 'NotoSerif-BoldItalic', 'NotoSerif-Bold')


def norm(t):
    t = t.replace('\uf203', '᳚')
    t = re.sub(r'ṅ?”ṅ?ņ', 'ṅ', t)
    for a, b in (('ŗ', 'r'), ('ļ', 'ḻ')):
        t = re.sub(f'{a}([{SVARA}]*)(?=[^\\s|{SVARA}])', rf'{b}\1~', t)
        t = t.replace(a, b)
    t = t.replace('ņ', 'n').replace('ġ', 'gṃ').replace('ē', 'e').replace('ō', 'o').replace('†', ' ').replace('‡', ' ')
    t = re.sub(f'([ṃḥ])([{SVARA}]+)', r'\2\1', t)
    t = re.sub(r'Á\s*Á\s*(\d+)\s*Á\s*Á', r'|\1|', t)
    t = re.sub(r'Á\s*Á', '||', t).replace('Á', '|')
    t = re.sub(r'\s*(\|\d+\||\|\||\|)\s*', r' \1 ', t)
    return re.sub(r'\s+', ' ', t).strip()


def page_rows(page):
    """(baseline y, left x, font counts, colour, text) for each visual line."""
    rows, row = [], None
    for c in page.chars:                                  # in the order the glyphs are drawn
        y = page.height - c['matrix'][5]
        if row and (c['text'] in SVARA + '\uf203') and abs(row['y'] - y) < 14:
            row['chars'].append(c)                        # a mark can be set low or high: it stays with its letter
            continue
        near = min(rows, key=lambda r: abs(r['y'] - y), default=None)
        if near and abs(near['y'] - y) < 7:
            row = near
        else:
            row = dict(y=y, chars=[])
            rows.append(row)
        row['chars'].append(c)
    for row in sorted(rows, key=lambda r: r['y']):
        text, last, fonts, colours = '', None, collections.Counter(), collections.Counter()
        for c in row['chars']:
            font, ch = c['fontname'].split('+')[-1], c['text']
            if font.startswith('LMRoman') or font.startswith('CM'):      # English notes, footnote marks
                continue
            if 'Wikner' in font and ch.strip():          # its only glyph here is the danda
                ch = 'Á'
            if ch.strip():
                fonts[font] += 1
                if 'Siddhanta' in font:
                    colours[colour_of(c)] += 1
                if ch not in SVARA and ch != '\uf203':
                    if last is not None and c['x0'] - last > c['size'] * 0.16 and not text.endswith(' '):
                        text += ' '
                    last = c['x1']
            text += ch
        yield row['y'], min(c['x0'] for c in row['chars']), fonts, colours, re.sub(r'\s+', ' ', text).strip()


def colour_of(c):
    """The print is CMYK: summaries brown, other readings red."""
    v = c['non_stroking_color']
    if isinstance(v, (tuple, list)) and len(v) == 4 and v[1] > .5:
        return 's' if v[3] > .3 else 'r'
    return 'v'


def extract(path):
    import pdfplumber
    out = []
    for page in pdfplumber.open(path).pages:
        whole = page.extract_text() or ''
        if 'prepared by' in whole and 'blessings' in whole:      # the cover
            continue
        if 'viṣayasūcī' in whole or re.search(r'(\. ){12}', whole):   # a table of contents
            continue
        rows = list(page_rows(page))
        body = [x for _, x, f, _, t in rows if any(k.startswith('Siddhanta') for k in f)]
        if not body:
            continue
        margin = collections.Counter(round(x) for x in body).most_common(1)[0][0]
        last_y = None
        for y, x, fonts, colours, text in rows:
            if not text or y < 72 or y > page.height - 60:     # running head and foot
                continue
            content = sum(n for f, n in fonts.items() if f.startswith(CONTENT))
            head = sum(n for f, n in fonts.items() if f.startswith(HEADING))
            if head > content:
                if re.match(r'(śrīḥ$|śrīmatē )', text):
                    continue
                kind = 'h'
            elif any(f.startswith('Siddhanta') for f in fonts) or (content and re.fullmatch(r'[Á ]*\d*[Á ]*', text)):
                kind = colours.most_common(1)[0][0] if colours else 'v'
            else:
                continue
            t = norm(text)
            if kind == 'v':
                t = re.sub(r'^\|\|\s*', '', t)                 # an opening ॥ is not chanted
            if not t:
                continue
            gap = last_y is not None and y - last_y > 36
            prev = out[-1] if out else None
            indented = margin + 6 < x < margin + 60
            wrapped = prev and prev['kind'] != 'h' and kind != 'h' and (
                prev['t'].endswith('-') or (indented and not prev['t'].endswith(('|', ']', ')'))) or
                (kind == 's' and prev['kind'] == 's' and not prev['t'].endswith('|')))
            if wrapped:
                prev['t'] = prev['t'][:-1] + t if prev['t'].endswith('-') else f'{prev["t"]} {t}'
            else:
                out.append(dict(t=t, kind=kind, gap=gap))
            last_y = y
    return out


if __name__ == '__main__':
    json.dump(extract(sys.argv[1]), sys.stdout, ensure_ascii=False, indent=0)
