"""The Bhajans (BHAJANS.md): one text for each song, in the reader, from data/bhajans.
  songs.txt   the songs and who wrote them
  videos.txt  the videos to choose from
  words/SONG.txt   the words from a written source, with their meaning; a song without this file yet has its videos only:
      src NAME | address
      part Pallavi                     the heading of a stanza; "ref" after it marks the refrain
      w a line of the song, in Devanagari or in Kannada letters, as the source has it
      en the meaning of the stanza in English
      kn the meaning of the stanza in Kannada
      aen, akn   what the whole song says, in our own words: for a song whose words are not written out (no part or w then)
The other scripts are made here from the line as the source has it."""
import html, json, os, re

GROUPS = [('hanuman', 'Hanuman'), ('rama', 'Rama'), ('krishna', 'Krishna'), ('narayana', 'Narayana, Srinivasa and Lakshmi'), ('chants', 'Short Srivaishnava chants')]
e = lambda s: html.escape(s, quote=False)

# Devanagari and Kannada stand at the same places in their Unicode blocks
to_kn = lambda s: ''.join(chr(ord(c) + 0x380) if 0x901 <= ord(c) <= 0x963 else c for c in s)
to_sa = lambda s: ''.join(chr(ord(c) - 0x380) if 0xC81 <= ord(c) <= 0xCE3 else c for c in s)

VOWEL = dict(zip('अआइईउऊऋॠऌऎएऐऒओऔ', 'a aa i ee u oo ru roo lru e e ai o o au'.split()))
SIGN = dict(zip('ािीुूृॄॢॆेैॊोौ', 'aa i ee u oo ru roo lru e e ai o o au'.split()))
CONS = dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरऱलळऴवशषसह',
                'k kh g gh n ch chh j jh n T Th D Dh N t th d dh n p ph b bh m y r r l L zh v sh Sh s h'.split()))


def plain(s):
    """A Devanagari line in English letters, written as the chanting lines of the site are."""
    s = s.replace('़', '')
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c in CONS:
            out.append(CONS[c])
            n = s[i + 1:i + 2]
            if n == '्':
                i += 1
            elif n in SIGN:
                out.append(SIGN[n]); i += 1
            else:
                out.append('a')
        elif c in VOWEL:
            out.append(VOWEL[c])
        elif c == 'ं':
            nxt = s[i + 1:].lstrip()[:1]
            out.append('n' if nxt in 'कखगघचछजझटठडढतथदधन' and nxt else 'm')
        else:
            out.append({'ः': 'h', 'ँ': 'n', 'ऽ': "'", 'ॐ': 'om', '।': '|', '॥': '||'}.get(c, c))
        i += 1
    return ''.join(out)


def songs(root):
    out = []
    for n, l in enumerate(open(os.path.join(root, 'data/bhajans/songs.txt'), encoding='utf-8').read().splitlines(), 1):
        if not l or l[0] == '#' or l.startswith('hold '):
            continue
        f = [x.strip() for x in l.split('|')]
        assert len(f) == 9 and f[1] in dict(GROUPS), ('songs.txt', n, f)
        out.append(dict(zip(('slug', 'group', 'title', 'kn', 'composer', 'language', 'tradition', 'site', 'note'), f)))
    return out


def videos(root):
    out = {}
    for n, l in enumerate(open(os.path.join(root, 'data/bhajans/videos.txt'), encoding='utf-8').read().splitlines(), 1):
        if l and l[0] != '#':
            song, video, singer, length, chosen = ([x.strip() for x in l.split('|')] + [''])[:5]
            assert re.fullmatch(r'[\w-]{11}', video) and re.fullmatch(r'\d+(:\d\d)+', length) and chosen in ('', '1'), ('videos.txt', n, l)
            out.setdefault(song, []).append([video, singer, length, int(chosen or 0)])
    for v in out.values():      # the chosen ones first; the first of them plays first
        v.sort(key=lambda x: -x[3])
    return out


def words(root, slug):
    f = os.path.join(root, 'data/bhajans/words', slug + '.txt')
    if not os.path.exists(f):
        return None
    src, parts, about = [], [], {}
    for n, l in enumerate(open(f, encoding='utf-8').read().splitlines(), 1):
        k, _, t = l.partition(' ')
        if not l or l[0] == '#':
            continue
        if k == 'src': src.append([x.strip() for x in t.split('|')])
        elif k == 'part':
            ref = t.endswith(' ref')
            parts.append(dict(head=t[:-4] if ref else t, ref=ref, w=[], en='', kn=''))
        elif k == 'w': parts[-1]['w'].append(t)
        elif k in ('en', 'kn'): parts[-1][k] = t
        elif k in ('aen', 'akn'): about[k] = t
        else: raise ValueError((slug, n, l))
    assert src and all(len(s) == 2 and s[1].startswith(('http', 'read.html#')) for s in src), (slug, 'no source')
    assert (parts or len(about) == 2) and all(p['w'] and p['en'] and p['kn'] for p in parts), slug
    return src, parts, about


def page(s, vids, w, has):
    """The page of one song."""
    out = [f'<p class="bhby">{e(" · ".join(x for x in (s["composer"], s["language"], s["tradition"]) if x))}</p>',
           f'<div class="bhv" data-song="{s["slug"]}" data-v="{html.escape(json.dumps(vids, ensure_ascii=False))}"></div>']
    if s['site']:
        assert has(s['site']), (s['slug'], s['site'])
        out.append(f'<p class="bhgo"><a href="read.html#{s["site"]}">Open the words and their meaning</a></p>')
    elif not w:
        out.append('<p class="bhwait">The words and their meaning are not here yet. They will be taken from a written source.</p>')
    else:
        src, parts, about = w
        if about:
            out.append(f'<div class="bhs"><h4>What the song says</h4><div class="blk bme"><p>{e(about["aen"])}</p></div><div class="blk bmk" lang="kn"><p>{e(about["akn"])}</p></div></div>')
        for p in parts:
            deva = [to_sa(x) for x in p['w']]
            ps = lambda L: ''.join(f'<p>{e(x)}</p>' for x in L)
            out.append(f'<div class="bhs{" ref" if p["ref"] else ""}"><h4>{e(p["head"])}{" · sung again after each stanza" if p["ref"] else ""}</h4>'
                       f'<div class="blk korig" lang="kn">{ps(to_kn(x) for x in deva)}</div><div class="blk sdev" lang="sa">{ps(deva)}</div>'
                       f'<div class="blk eng" lang="sa-Latn">{ps(plain(x) for x in deva)}</div>'
                       f'<div class="blk bme"><p>{e(p["en"])}</p></div><div class="blk bmk" lang="kn"><p>{e(p["kn"])}</p></div></div>')
        out.append(f'<p class="bhsrc">{"Words from" if parts else "Source"} ' + '; '.join(f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{e(n)}</a>' for n, u in src)
                   + '. Meaning written by AI in our own words, not checked by a scholar.</p>')
    return ''.join(out)
