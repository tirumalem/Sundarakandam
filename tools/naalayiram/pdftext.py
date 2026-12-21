#!/usr/bin/env python3
"""Read the text of a prapatti.com or acharya.org PDF, line by line, restoring spaces.

The prapatti.com PDFs often have no space character where the page shows a space (after ḻ and
ṇ in the Roman PDFs, almost everywhere in the Tamil PDFs). The space is still there on the page
as a gap between letters, so a gap wider than GAP points is read as a space.

Needs pymupdf. Run with python3 -I, since the PDFs are downloaded files.
Usage: python3 -I tools/naalayiram/pdftext.py <file.pdf>   (prints the lines)"""
import sys

GAP = 2.2


def lines(path):
    import pymupdf
    out = []
    for page in pymupdf.open(path):
        for b in page.get_text('rawdict')['blocks']:
            for l in b.get('lines', []):
                chars = [c for s in l['spans'] for c in s['chars']]
                t, prev = [], None
                for c in chars:
                    if prev is not None and c['c'] != ' ' and prev['c'] != ' ':
                        gap = c['bbox'][0] - prev['bbox'][2]
                        if gap > GAP:
                            t.append(' ')
                    t.append(c['c'])
                    prev = c
                s = ' '.join(''.join(t).split())
                if s:
                    out.append(s)
    return out


if __name__ == '__main__':
    print('\n'.join(lines(sys.argv[1])))
