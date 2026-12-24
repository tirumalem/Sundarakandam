#!/usr/bin/env python3
"""The epics (Valmiki Ramayana, Srimad Bhagavatam, Bhagavad Gita): jobs for the agents, the check of what
they write, and the finished chapter files. The words come from data/epics/<book>/book.json (the print,
cut into verses by tools/epic_extract.py); only the chanting breaks, word splits and meanings are written.

  python3 tools/epic.py jobs WORK                pieces for the chapters not yet in data/epics
  python3 tools/epic.py check WORK PIECE         check WORK/out/PIECE.txt, and keep it in WORK/ok
  python3 tools/epic.py join WORK                data/epics/<book>/NNN.txt for every finished chapter
  python3 tools/epic.py batch WORK K             the pieces of batch K that are still to do
  python3 tools/epic.py status WORK
The rules for writing a piece are in tools/epic_guide.md.
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EPICS = os.path.join(ROOT, 'data', 'epics')
sys.path.insert(0, HERE)
from stotra import deva

MAX_VERSES, MAX_LETTERS, BATCH_LETTERS = 45, 5200, 9500
ASPIRATES = {'kh', 'gh', 'ch', 'jh', 'ṭh', 'ḍh', 'th', 'dh', 'ph', 'bh', 'ai', 'au'}
SKIP = set(' \t_/-–|,.;:!?()[]"“”0123456789')


def clean(t):
    return t.replace('“', '').replace('”', '').replace("'", '’').replace('ē', 'e').replace('ō', 'o').replace('ṁ', 'ṃ')


def letters(t):
    return ''.join(c for c in clean(t) if c not in SKIP)


def printed(half):
    """A half-verse as one line, and its danda."""
    text = ''
    for line in half:
        text = re.sub(r'\s*-$', '', text) if text.endswith('-') else (text + ' ' if text else '')
        text += line
    m = re.search(r'\s*(\|\||\|)$', text)
    return (text[:m.start()], m.group(1)) if m else (text, '')


def books():
    for f in sorted(glob.glob(os.path.join(EPICS, '*', 'book.json'))):
        yield os.path.basename(os.path.dirname(f)), json.load(open(f, encoding='utf-8'))


def size(v):
    return len(v.get('prose') or ''.join(x for h in v['halves'] for x in h))


def pieces(chapter):
    out, cur, n = [], [], 0
    for i, v in enumerate(chapter['verses']):
        if cur and (len(cur) >= MAX_VERSES or n + size(v) > MAX_LETTERS):
            out.append(cur); cur, n = [], 0
        cur.append(i); n += size(v)
    return out + [cur]


def job_text(book, chapter, idx):
    rows = [f'# {book["title"]}: {chapter["title"]}']
    for i in idx:
        v = chapter['verses'][i]
        rows.append(f'@ {i + 1}' + (' prose' if 'prose' in v else ''))
        if v['h']:
            rows.append(f'# said by: {v["h"]}')
        rows += [v['prose']] if 'prose' in v else [' ¦ '.join(h) for h in v['halves']]
    return '\n'.join(rows) + '\n'


def jobs(work):
    os.makedirs(os.path.join(work, 'jobs'), exist_ok=True)
    os.makedirs(os.path.join(work, 'out'), exist_ok=True)
    os.makedirs(os.path.join(work, 'ok'), exist_ok=True)
    batches, index = [], {}
    for name, book in books():
        cur, n = [], 0
        for c, chapter in enumerate(book['chapters'], 1):
            if os.path.exists(os.path.join(EPICS, name, f'{c:03}.txt')):
                continue
            for p, idx in enumerate(pieces(chapter), 1):
                pid = f'{name}.{c:03}.{p}'
                index[pid] = [name, c, idx]
                open(os.path.join(work, 'jobs', pid + '.txt'), 'w', encoding='utf-8').write(job_text(book, chapter, idx))
                if os.path.exists(os.path.join(work, 'ok', pid + '.txt')):
                    continue
                k = sum(size(chapter['verses'][i]) for i in idx)
                if cur and n + k > BATCH_LETTERS:
                    batches.append([name, cur]); cur, n = [], 0
                cur.append(pid); n += k
        if cur:
            batches.append([name, cur])
    json.dump(index, open(os.path.join(work, 'index.json'), 'w'))
    json.dump(batches, open(os.path.join(work, 'batches.json'), 'w'))
    count = {}
    for name, _ in batches:
        count[name] = count.get(name, 0) + 1
    print(len(batches), 'batches', count)


def read_out(path):
    """{verse number: {prose, lines, s, me, mk}} from an annotated file."""
    verses, cur = {}, None
    for raw in open(path, encoding='utf-8'):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        m = re.match(r'@\s*(\d+)(.*)$', line)
        if m:
            cur = verses[int(m.group(1))] = {'lines': [], 'prose': 'prose' in m.group(2)}
            continue
        if cur is None:
            raise ValueError(f'text before the first "@": {line[:50]}')
        key, sep, val = line.partition(':')
        if sep and key in ('s', 'me', 'mk'):
            if key in cur:
                raise ValueError(f'two "{key}:" lines near: {val[:40]}')
            cur[key] = val.strip()
        else:
            cur['lines'].append(line)
    return verses


def rebuild(text, breaks_a, at, start, end):
    """The printed letters start..end of a half, with its printed spaces and "_" for the chanter's other breaks."""
    spaces, breaks = breaks_a
    out, i = '', 0
    for ch in text:
        if ch == ' ':
            continue
        letter = ch not in SKIP
        if start <= i < end or (not letter and start < i <= end):
            if letter and i > start and i in spaces:
                out += ' '
            elif letter and i > start and i in breaks:
                out += '_'
            out += ch
        i += letter
    return out


def positions(t):
    out, i = set(), 0
    for ch in t:
        if ch in ' _':
            out.add(i)
        elif ch not in SKIP:
            i += 1
    return out


def differ(want, got):
    i = next((i for i, (a, b) in enumerate(zip(want, got)) if a != b), min(len(want), len(got)))
    return f'print has …{want[max(0, i - 12):i + 12]}… , you wrote …{got[max(0, i - 12):i + 12]}…'


def check_verse(n, src, got):
    """The finished lines of one verse, or a ValueError saying what is wrong."""
    for key in ('s', 'me', 'mk'):
        if not got.get(key):
            raise ValueError(f'@ {n}: "{key}:" is missing')
    if re.search(r'[ऀ-ൿ]', got['me']):
        raise ValueError(f'@ {n}: "me:" must be in English only')
    if len(re.findall(r'[ಀ-೿]', got['mk'])) < 6 or re.search(r'[A-Za-zऀ-ॿ]', got['mk']):
        raise ValueError(f'@ {n}: "mk:" must be written in Kannada only')
    segments = [clean(x.strip()) for x in got['s'].split('//')]
    if re.search(r'[ऀ-ൿ]', got['s']):
        raise ValueError(f'@ {n}: "s:" must be in the same Roman letters as the text')
    for x in segments:
        deva(x)
    out = []
    if 'prose' in src:
        body = ''.join(re.sub(r'\s*(,|\|\||\|)$', '', x) + ' ' for x in got['lines'])
        want, have = letters(src['prose']), letters(body)
        if want != have:
            raise ValueError(f'@ {n}: the letters differ from the print: {differ(want, have)}')
        for k, line in enumerate(got['lines']):
            m = re.match(r'(.*?)\s*(,|\|\||\|)?$', line)
            body, end = clean(m.group(1)), m.group(2) or ''
            if k == len(got['lines']) - 1:
                end = '||'
            if max(map(len, re.split(r'[ _]', body))) > 32:
                raise ValueError(f'@ {n}: add breaks inside: {body[:60]}')
            out.append(f'{body} {end}'.strip())
        out.append('s: ' + ' '.join(segments))
    else:
        halves = src['halves']
        if len(got['lines']) != len(halves):
            raise ValueError(f'@ {n}: write {len(halves)} chanting lines, one for each line given; you wrote {len(got["lines"])}')
        if len(segments) != len(halves):
            raise ValueError(f'@ {n}: "s:" needs {len(halves)} parts separated by " // "; it has {len(segments)}')
        for half, line in zip(halves, got['lines']):
            text, end = printed(half)
            text = clean(text)
            parts = [x.strip() for x in re.sub(r'[\s|]+$', '', line).split('/')]
            if len(parts) != 2 or not all(letters(x) for x in parts):
                raise ValueError(f'@ {n}: each chanting line is two padas with one "/" between them: {line[:60]}')
            a, b = (clean(x) for x in parts)
            want, have = letters(text), letters(a + b)
            if want != have:
                raise ValueError(f'@ {n}: the letters differ from the print: {differ(want, have)}')
            at = len(letters(a))
            spaces = positions(text)
            breaks = positions(a) | {at + i for i in positions(b)}
            for i in breaks - spaces:
                if 0 < i < len(want) and want[i - 1] + want[i] in ASPIRATES:
                    raise ValueError(f'@ {n}: a break cuts the sound "{want[i - 1]}{want[i]}" in two: {line[:60]}')
            chunks = [rebuild(text, (spaces, breaks), at, 0, at), rebuild(text, (spaces, breaks), at, at, len(want))]
            if max(len(w) for c in chunks for w in re.split(r'[ _]', c)) > 30:
                raise ValueError(f'@ {n}: add breaks inside long words: {line[:70]}')
            joined = ' / ' if at in spaces else '/'
            out.append(f'{chunks[0]}{joined}{chunks[1]} {end}'.strip())
        out.append('s: ' + ' // '.join(segments))
    return out + ['me: ' + got['me'], 'mk: ' + got['mk']]


def check(work, pid):
    index = json.load(open(os.path.join(work, 'index.json')))
    name, c, idx = index[pid]
    book = json.load(open(os.path.join(EPICS, name, 'book.json'), encoding='utf-8'))
    chapter = book['chapters'][c - 1]
    path = os.path.join(work, 'out', pid + '.txt')
    errors, out, seen = [], [], {}
    try:
        got = read_out(path)
    except (OSError, ValueError) as e:
        print(e); return 1
    for i in idx:
        src, n = chapter['verses'][i], i + 1
        if n not in got:
            errors.append(f'@ {n} is missing'); continue
        try:
            lines = check_verse(n, src, got[n])
        except ValueError as e:
            errors.append(str(e) if str(e).startswith('@') else f'@ {n}: {e}'); continue
        me, words = got[n]['me'], letters(src.get('prose') or ''.join(x for h in src['halves'] for x in h))
        if me in seen and seen[me] != words:
            errors.append(f'@ {n}: the same English meaning as another verse; each verse needs its own')
        seen[me] = words
        out.append(f'@ {n}' + (' prose' if 'prose' in src else ''))
        out += lines
    if errors:
        print('\n'.join(errors[:25])); print(f'{len(errors)} verse(s) to fix')
        return 1
    open(os.path.join(work, 'ok', pid + '.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('OK', len(idx), 'verses')
    return 0


def join(work):
    done = 0
    for name, book in books():
        for c, chapter in enumerate(book['chapters'], 1):
            files = [os.path.join(work, 'ok', f'{name}.{c:03}.{p}.txt') for p in range(1, len(pieces(chapter)) + 1)]
            out = os.path.join(EPICS, name, f'{c:03}.txt')
            if os.path.exists(out) or not all(map(os.path.exists, files)):
                continue
            open(out, 'w', encoding='utf-8').write(''.join(open(f, encoding='utf-8').read() for f in files))
            done += 1
    print(done, 'chapters written')


def status(work):
    for name, book in books():
        total = sum(len(c['verses']) for c in book['chapters'])
        have = 0
        for c, chapter in enumerate(book['chapters'], 1):
            if os.path.exists(os.path.join(EPICS, name, f'{c:03}.txt')):
                have += len(chapter['verses']); continue
            for p, idx in enumerate(pieces(chapter), 1):
                have += len(idx) * os.path.exists(os.path.join(work, 'ok', f'{name}.{c:03}.{p}.txt'))
        print(f'{name}: {have}/{total}')


if __name__ == '__main__':
    cmd, work = sys.argv[1], sys.argv[2]
    if cmd == 'check':
        sys.exit(check(work, sys.argv[3]))
    if cmd == 'batch':
        for pid in json.load(open(os.path.join(work, 'batches.json')))[int(sys.argv[3])][1]:
            if not os.path.exists(os.path.join(work, 'ok', pid + '.txt')):
                print(pid)
        sys.exit()
    {'jobs': jobs, 'join': join, 'status': status}[cmd](work)
