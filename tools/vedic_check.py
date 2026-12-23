#!/usr/bin/env python3
"""Check an annotated piece of a Vedic text against the printed lines it was made from.

    python3 tools/vedic_check.py SOURCE ANNOTATED

SOURCE: one printed line per line, as tools/vedic_extract.py reads them; "S: " before a summary line, "R: " before
another reading, "H: " before a heading (headings are not annotated), a blank line where the print leaves space.
ANNOTATED: the blocks of a data/vedic text ("@" for a mantra, "@ -" otherwise, lines "chanting ¦ sandhi split",
"me:", "mk:"). Every printed line must appear once, in order, letter for letter and svara for svara; the chanting
line may only add "_", "=" and "~" breaks. Prints OK, or what is wrong.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vedic

SVARA = '॒॑᳚'
KN = re.compile('[\u0c80-\u0cff]')
letters = lambda t: len(re.sub(r'[^a-zāīūṛṝḷṅñṭḍṇśṣḥṃḻ]', '', t))


def source(path):
    out = []
    for raw in open(path, encoding='utf-8'):
        line = raw.strip()
        if not line or line.startswith('H: '):
            continue
        kind = 'v'
        if line[:3] in ('S: ', 'R: '):
            kind, line = line[0].lower(), line[3:].strip()
        out.append((kind, line))
    return out


def blocks(path):
    out = []
    for no, raw in enumerate(open(path, encoding='utf-8'), 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('@'):
            out.append(dict(no=no, n=line[1:].strip(), lines=[], me='', mk=''))
        elif not out:
            raise SystemExit(f'line {no}: text before the first "@"')
        elif line[:3] in ('me:', 'mk:'):
            out[-1][line[:2]] = line[3:].strip()
        else:
            out[-1]['lines'].append((no, line))
    return out


def same(printed, chant):
    """chant is the printed line with only "_", "=" and "~" added"""
    c = re.sub('[_=]', '', chant)
    i = 0
    for ch in c:
        if i < len(printed) and ch == printed[i]:
            i += 1
        elif ch != '~':
            return False
    return i == len(printed)


def check(src_path, out_path):
    src, errors, i = source(src_path), [], 0
    for b in blocks(out_path):
        at = f'block at line {b["no"]}'
        if b['n'] not in ('', '-'):
            errors.append(f'{at}: write "@" or "@ -", without a number')
        if not b['lines']:
            errors.append(f'{at}: no lines')
        if len(b['lines']) > 14:
            errors.append(f'{at}: {len(b["lines"])} lines; a mantra is rarely over 10, so split it at a danda')
        kinds = set()
        for no, line in b['lines']:
            if line.count('¦') != 1:
                errors.append(f'line {no}: needs exactly one "¦" between the chanting line and the split')
                continue
            chant, split = (x.strip() for x in line.split('¦'))
            if i >= len(src):
                errors.append(f'line {no}: there is no printed line left for this: {chant}')
                break
            kind, printed = src[i]
            if not same(printed, chant):
                errors.append(f'line {no}: does not match printed line {i + 1}\n    printed: {printed}\n    yours:   {chant}')
                return errors + ['(stopped at the first line that differs)']
            i += 1
            kinds.add(kind == 's')
            if re.search(f'(^|[_= ~])[{SVARA}]|[_=](?=[_= |]|$)|(^| )[_=]', chant):
                errors.append(f'line {no}: a break is at a word edge, or parts a svara from its letter: {chant}')
            words = re.sub(r'\|\d+\||\|\||\||[\[\]()]', ' ', chant)
            if re.search(f'[{SVARA}_=|~¦]', split):
                errors.append(f'line {no}: the split has no svaras, breaks or dandas: {split}')
            if letters(split) < 0.7 * letters(words):
                errors.append(f'line {no}: the split does not cover the whole line: {split}')
            try:
                for part in re.split(r'\|\d+\||\|\||\|', re.sub('[_=]', ' ', chant)):
                    vedic.dv(part)
                vedic.dv(split)
            except Exception as e:
                errors.append(f'line {no}: cannot be written in Devanagari ({e}): {line}')
        if len(kinds) > 1:
            errors.append(f'{at}: summary lines (S:) need a block of their own')
        if True in kinds and b['n'] != '-':
            errors.append(f'{at}: a block of summary lines is "@ -"')
        if not b['me'] or KN.search(b['me']):
            errors.append(f'{at}: "me:" (English meaning) is missing or has Kannada letters')
        if not b['mk'] or not KN.search(b['mk']) or re.search('[\u0900-\u097f]', b['mk']):
            errors.append(f'{at}: "mk:" (meaning in Kannada script) is missing or has Devanagari')
    if i < len(src):
        errors.append(f'{len(src) - i} printed lines are not there yet; the next is {i + 1}: {src[i][1]}')
    return errors


if __name__ == '__main__':
    errors = check(sys.argv[1], sys.argv[2])
    print('\n'.join(errors[:40]) if errors else 'OK')
    sys.exit(bool(errors))
