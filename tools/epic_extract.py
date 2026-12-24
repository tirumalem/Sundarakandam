#!/usr/bin/env python3
"""Chapters and numbered verses of an epic, from the prapatti.com English (IAST) PDF of it.

    python3 -I tools/epic_extract.py OUT.json PDF [PDF ...]        (needs pdftotext)

OUT.json: [{"file", "title", "verses": [{"k": "1", "h": speaker line or "", "halves": [[line, line?], ...], "prose": the whole text of a prose passage, with no halves}],
"colophon"}]. A half is one half-verse as printed: one line, or a line with its indented continuation.
The text is IAST with | and || for the dandas and e, o without the length mark.
Chapters are cut at the print's colophons ("|| iti ... ||"); every oddity is listed on stderr.
"""
import json, os, re, subprocess, sys

END = re.compile(r'Á\s*Á\s*((?:\d+\.)?\d+(?:\s*[a-z½])?)\s*Á\s*Á(?:\s+\d+)?\s*$')   # verse end, maybe a margin count
SPEAKER = re.compile(r'(uvāca|ovāca|ūcuḥ|ūcatuḥ|ūcur)\s*[Á|]?\s*$')


def norm(t):
    # a nasalised l is printed with a mark the text layer reads as "/" or "~m"
    t = re.sub(r'(?:~m|/)(?=l)', '\u0310', t).replace('—', '–')
    t = t.replace('ē', 'e').replace('ō', 'o').replace('Á', '|').replace('’', '’').replace('\u00ad', '-')
    return re.sub(r'\s+', ' ', t.replace('| |', '||')).strip()


def lines_of(pdf):
    text = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True, check=True).stdout
    for page in text.split('\f'):
        rows = [r.rstrip() for r in page.split('\n') if r.strip()]
        if not rows or sum('. . . .' in r for r in rows) > 2:        # contents pages
            continue
        if re.search(r'\S {5,}\S', rows[0]) and not rows[0].startswith(' ') and 'Á' not in rows[0]:
            rows = rows[1:]                                          # the running head
        for r in rows:
            if 'www.prapatti.com' not in r:
                yield r


def chapters(pdf):
    """Cut the book at the colophons. A colophon opens with "Á Á iti" and closes with "Á Á"."""
    body, colo, out = [], None, []
    for r in lines_of(pdf):
        s = r.strip()
        if colo is None and re.match(r'Á\s*Á\s*it[iy]', s):
            colo = [s]
        elif colo is not None:
            colo.append(s)
        else:
            body.append(r)
            continue
        if len(re.findall(r'Á\s*Á', ' '.join(colo))) >= 2:
            out.append((body, norm(' '.join(colo))))
            body, colo = [], None
    if body:
        out.append((body, ''))
    return out


def heading(body):
    """The chapter's printed title, "|| ... sargah ||" or "... adhyayah ||" over one to three lines, and the
    number of the line after it. Only the lines before the first numbered verse are looked at."""
    first = next((i for i, r in enumerate(body) if END.search(r.strip())), len(body))
    for i in range(first - 1, -1, -1):
        if re.search(r'(sargaḥ|dhyāyaḥ)\s*Á\s*Á$', body[i].strip()):
            j = i
            while not re.match(r'Á\s*Á', body[j].strip()) and i - j < 2:
                j -= 1
            if not re.match(r'Á\s*Á', body[j].strip()):
                j = i
            return norm(' '.join(r.strip() for r in body[j:i + 1])).strip('| '), i + 1
    return '', 0


def chapter(body, colophon, file, notes):
    title, at = heading(body)
    verses, cur, speaker, started = [], [], '', False
    for r in body[at:]:
        s, indent = r.strip(), len(r) - len(r.lstrip())
        if not started:
            if SPEAKER.search(s) and indent < 4:
                speaker = norm(s); continue
            # the summary under a title is centred; a verse starts flush left
            if indent >= 4:
                continue
            started = True
        if SPEAKER.search(s) and not END.search(s) and indent < 2 and 'Á' not in s:
            speaker = (speaker + ', ' if speaker else '') + norm(s); continue
        if indent >= 2 and cur:
            cur[-1].append(s)
        else:
            cur.append([s])
        m = END.search(s)
        if m:
            cur[-1][-1] = s[:m.start()].rstrip() + ' Á Á'
            halves = [[norm(x) for x in h if norm(x)] for h in cur]
            halves = [h for h in halves if h]
            if not verses:                       # a chapter's summary (or the cover) has no danda: not part of verse 1
                while len(halves) > 1 and (not halves[0][-1].endswith('|') or halves[0][0].startswith('||') or '. .' in ' '.join(halves[0])):
                    halves.pop(0)
            v = {'k': m.group(1).split('.')[-1].replace(' ', ''), 'h': speaker, 'halves': halves}
            # prose is printed as wrapped lines: broken words, or single lines that stop without a danda
            if any(h[-1].endswith('-') for h in halves) or sum(len(h) == 1 and not h[0].endswith('|') for h in halves) >= 2:
                text = ' '.join(x for h in halves for x in h)
                v['halves'], v['prose'] = [], re.sub(r'\s*-\s+', '', text)
            verses.append(v)
            cur, speaker = [], ''
    if cur:
        notes.append(f'{file}: {title}: {len(cur)} lines after the last number: {cur[0][0][:60]!r}')
    return {'file': os.path.basename(file), 'title': title, 'verses': verses, 'colophon': colophon}


def main():
    out, notes = [], []
    for pdf in sys.argv[2:]:
        for body, colo in chapters(pdf):
            c = chapter(body, colo, pdf, notes)
            if not c['verses']:
                continue
            nums = [v['k'] for v in c['verses']]
            want = list(range(1, len(nums) + 1))
            if [int(re.match(r'\d+', k).group()) for k in nums] != want:
                gaps = [f'{a}->{b}' for a, b in zip(nums, nums[1:]) if int(re.match(r'\d+', b).group()) != int(re.match(r'\d+', a).group()) + 1]
                notes.append(f'{os.path.basename(pdf)}: {c["title"]}: numbers from {nums[0]} to {nums[-1]}, {len(nums)} verses, {gaps[:4]}')
            out.append(c)
    json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(out), 'chapters,', sum(len(c['verses']) for c in out), 'verses', file=sys.stderr)
    print('\n'.join(notes), file=sys.stderr)


if __name__ == '__main__':
    main()
