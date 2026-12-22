#!/usr/bin/env python3
"""Read the Kannada text of the prapatti.com Kannada PDFs.

The PDFs are set in Noto Serif Kannada. Copying their text gives broken Kannada for two reasons:

1. About 40 glyphs have no Unicode value in the PDF (PyMuPDF shows them as stand-in Latin letters
   such as ĝ ě ă). They are the forms a consonant takes before the ā sign (ರಾ is drawn as one
   glyph for ರ, then ಾ), and the consonant + o-sign glyphs (ಪೊ). Each glyph has one fixed meaning,
   listed in GLYPH by its glyph number in the font. The glyph numbers are the same in every PDF and
   in the Regular and SemiBold fonts.
2. The glyphs are stored in the order they are drawn, not in reading order. A syllable is drawn as
   its base consonant (often joined with its i or e sign), then its vowel signs, then the consonants
   written under it (್ತ, ್ರ…), then the length marks ೕ ೖ, and last the reph (the ರ್ written after
   the letter, glyph 94). The reading order is: reph, base consonant, the consonants under it, the
   vowel signs, ಂ ಃ. The glyph tells a reph (94) from a ರ್ written in full (329), so nothing is
   guessed.

Spaces: the PDFs have almost no space characters, so a gap wider than GAP points between two glyphs
is read as a space, as in pdftext.py, except before a glyph that belongs to the syllable before.

Needs pymupdf. Run with python3 -I, since the PDFs are downloaded files.
Usage: python3 -I tools/naalayiram/knpdf.py <file.pdf>   (prints the lines in reading order)"""
import sys
import unicodedata

GAP = 2.2
WIDE = 40

# Glyphs of Noto Serif Kannada that the PDFs give no Unicode value for, by glyph number.
GLYPH = {
    # consonant forms used before the ā sign ಾ
    259: 'ಕ', 261: 'ಗ', 270: 'ಖ', 271: 'ಡ', 274: 'ತ', 276: 'ದ', 277: 'ಧ', 278: 'ನ', 279: 'ಪ',
    281: 'ಬ', 283: 'ಮ', 284: 'ಯ', 285: 'ರ', 287: 'ಲ', 288: 'ಳ', 289: 'ವ', 290: 'ಶ', 291: 'ಷ',
    292: 'ಸ', 293: 'ಹ', 301: 'ಭ',
    # consonant + o sign (ೊ; with ೕ after it, ೋ)
    194: 'ಶೊ', 197: 'ಪೊ', 199: 'ಮೊ', 200: 'ಯೊ', 201: 'ಱೊ', 202: 'ಳೊ', 203: 'ವೊ', 204: 'ೞೊ',
    # a consonant written under the letter, with the ai length mark
    256: '್ತೖ',
}
REPH = 94
SIGNS = set('ಾಿೀುೂೃೄೆೇೈೊೋೌೢೕೖ')
MODS = set('ಂಃ')
VIRAMA = '್'


def glyphs_of_page(page):
    """The glyphs of a page as (text, glyph number, x0, x1, baseline y), in drawing order."""
    out = []
    for sp in page.get_texttrace():
        kn = 'Kannada' in sp['font']
        ch, i = sp['chars'], 0
        while i < len(ch):
            u, g, origin, bbox = ch[i]
            t = chr(u) if u > 0 else ''
            i += 1
            while i < len(ch) and ch[i][1] == -1:       # one glyph, several letters
                t += chr(ch[i][0])
                bbox = (bbox[0], bbox[1], max(bbox[2], ch[i][3][2]), bbox[3])
                i += 1
            if kn and g in GLYPH:
                t = GLYPH[g]
            elif 'Wikner' in sp['font'] and g == 1:
                t = 'Á'                                    # the daṇḍa, as in the Roman and Tamil PDFs
            elif t == '\ufffd':
                raise ValueError(f'unknown glyph {g} in {sp["font"]}')
            out.append((t, g if kn else None, bbox[0], bbox[2], origin[1]))
    return out


def kind(t, g):
    if g == REPH:
        return 'reph'
    if t[0] == VIRAMA:
        return 'sub'
    if t[0] in SIGNS:
        return 'sign'
    if t[0] in MODS:
        return 'mod'
    return 'base'


def syllables(gl):
    """Put a line's glyphs (text, glyph number) into reading order."""
    out, cur = [], None

    def flush():
        if cur:
            base, subs, signs, mods, reph = cur
            # the base glyph is a consonant (or vowel), maybe with its own vowel sign or virama
            cons = base.rstrip(''.join(SIGNS))
            own = base[len(cons):]
            if cons.endswith(VIRAMA) and subs:      # ಯ್ with ್ನ under it: ಯ್ನ್
                cons, subs = cons[:-1], subs + [VIRAMA]
            out.append(('ರ್' if reph else '') + cons + ''.join(subs) + own + ''.join(signs) + ''.join(mods))
    for t, g in gl:
        if g is None:
            flush()
            cur = None
            out.append(t)
            continue
        k = kind(t, g)
        if k == 'base':
            flush()
            cur = [t, [], [], [], False]
        elif cur is None:
            out.append(t)            # a sign with no letter before it: keep it where it is
        elif k == 'sub':
            cur[1].append(t[:2])
            cur[2].extend(t[2:])
        elif k == 'sign':
            cur[2].append(t)
        elif k == 'mod':
            cur[3].append(t)
        else:
            cur[4] = True
    flush()
    return unicodedata.normalize('NFC', ''.join(out))


def lines(path):
    """The lines of a Kannada PDF, in reading order, with spaces restored."""
    import pymupdf
    res = []
    for page in pymupdf.open(path):
        rows, cur, y, right = [], [], None, None
        for gl in glyphs_of_page(page):
            # a new line: another baseline, or a wide gap (the page foot has three parts on one line)
            if y is None or abs(gl[4] - y) > 2 or (gl[1] is None and gl[2] - right > WIDE):
                if cur:
                    rows.append(cur)
                cur, y, right = [], gl[4], gl[3]
            cur.append(gl)
            right = max(right, gl[3])
        if cur:
            rows.append(cur)
        for row in rows:
            seq, right = [], None
            for t, g, x0, x1, _ in row:
                if t == ' ':
                    seq.append((' ', None))
                    right = None
                    continue
                attached = g is not None and kind(t, g) != 'base'
                if right is not None and not attached and x0 - right > GAP and (not seq or seq[-1][0] != ' '):
                    seq.append((' ', None))
                seq.append((t, g))
                right = x1 if right is None else max(right, x1)
            s = ' '.join(syllables(seq).split())
            if s:
                res.append(s)
    return res


if __name__ == '__main__':
    print('\n'.join(lines(sys.argv[1])))
