"""Read the text of a prapatti.com Naalaayiram PDF (Roman or Tamil) into pāsurams.

The PDF text itself is read with pypdf in a separate step (see PRABANDHAM-REPRODUCE.md), because
downloaded files stay outside this repository:
    python -I -c "import pypdf,sys; print('\\n'.join(p.extract_text() for p in pypdf.PdfReader(sys.argv[1]).pages))" x.pdf > x.txt

Use:
  pasurams(text)          -> [{'num': '1.1.1', 'twice': bool, 'lines': [...]}, ...]
  tamil_letters(line)     the Tamil PDF line, with the scrambled vowel signs put back in order
"""
import re

HEADER = re.compile(r'^(śrīḥ|śrīmatē .*namaḥ|.*–.*|.*aruḻicceyda.*|.*அருளிச்.*|www\.prapatti\.com.*|This document.*|Sunder Kidāmbi|'
                    r'with the blessings of|śrī raṅgarāmānuja mahādēśikan|His Holiness.*|'
                    r'ஶ்ரீ.*|.*ஸுந்த₃ர.*)$')
NUM = re.compile(r'` ` ([\d.]+) ` `')


def pasurams(text, first_marker=None):
    """Pāsurams in order. A line ends at ⋆; a pāsuram ends with ` ` n ` `; ‡ marks one chanted twice.
    Page headers (the work's name, page numbers) are dropped."""
    if first_marker:
        text = text[text.index(first_marker):]
    body = []
    for ln in text.split('\n'):
        s = ln.strip()
        if not s or HEADER.match(s) and not NUM.search(s) and '⋆' not in s:   # verse lines end in ⋆; headers never do
            continue
        body.append(s)
    joined = '\n'.join(body)
    out = []
    for m in re.finditer(r'(.*?)` ` ([\d.]+) ` `', joined, flags=re.S):
        chunk, num = m.group(1).strip(), m.group(2)
        twice = chunk.startswith('‡')
        chunk = chunk.replace('‡', '')
        lines = [l.strip() for l in re.split(r'⋆', chunk.replace('\n', ' ')) if l.strip()]
        lines = [re.sub(r'\s+', ' ', l) for l in lines]
        out.append({'num': num, 'twice': twice, 'lines': lines})
    return out


PRE = 'ெேை'


def tamil_letters(s):
    """Undo the scrambling of the Tamil PDF text: the vowel signs ெ ே ை come out before their
    consonant, ி is printed as ¦, ¥ or §, and the grantha voicing marks (₃ ...) are extra."""
    s = s.translate(str.maketrans({'¦': 'ி', '¥': 'ி', '§': 'ி', 'Ȋ': 'ி', '₂': None, '₃': None, '₄': None}))
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in PRE and i + 1 < len(s):
            # the consonant (and any pulli + consonant of a cluster) that the sign belongs to
            j = i + 1
            cons = s[j]; j += 1
            while j + 1 < len(s) and s[j] == '்':
                cons += s[j:j + 2]; j += 2
            sign = ch
            if j < len(s) and s[j] == 'ா':
                sign = {'ெ': 'ொ', 'ே': 'ோ'}.get(ch, ch + 'ா'); j += 1
            out.append(cons + sign); i = j; continue
        out.append(ch); i += 1
    return ''.join(out)
