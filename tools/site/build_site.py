#!/usr/bin/env python3
"""Build the reorganized site into preview/ from the pages that are already built.

    python3 tools/site/build_site.py

It only reads the current pages; it never changes them. Every text becomes small data files under
preview/texts/, shown by one reader (read.html), so the fonts, styles and script are loaded once:

  index.html      the library: search, collections, continue reading
  read.html       the reader, for every text
  pravachanam.html  summaries, talks and written meanings of all texts, by the groups of the site
  summaries.js    short summaries by groups of verses, for the meaning document, from data/meanings/groups
  talks.js        upanyasams on the 4,000, shown in their place in the texts, from data/meanings/talks.txt
  adhyayana.html  the 4,000 in the 21 days of the Adhyayana Utsavam, from data/festivals/adhyayana.txt
  parayana.html   the 41-day parayana, day by day (only if tools/site/parayana.html is there)
  catalog.js      the list of texts
  texts/ID/N.js   part N (a sarga, a paththu, a decad) of a text

Families of text, after the template the current page was made with:
  sk  tools/template.html (Sanskrit)      tv  tools/tiruppaavai/template.html (word meanings, upanyasam)
  nl  tools/naalayiram/template.html      tx  shown exactly as typed
"""
import ast, atexit, base64, contextlib, functools, glob, hashlib, html, importlib.util, io, json, os, re, shutil, sys, tempfile, unicodedata, urllib.parse
import zlib
import verses as V
from collections import Counter
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'preview')
sys.path[:0] = [os.path.join(ROOT, 'tools')]
sys.path.append(os.path.join(ROOT, 'tools/naalayiram'))   # last: it has a build.py of its own
import build, english_original, epic, icons, joinmerger, prapatti_site, stotra, vedic
from middle import middle
from iast import iast
import bhajan_pages, carried, convert, joints, kinds
from printed import roman_kannada
_spec = importlib.util.spec_from_file_location('prabandham_conv', os.path.join(ROOT, 'tools/prabandham/conv.py'))
prabandham_conv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prabandham_conv)
DEC = json.JSONDecoder()
read = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
squash = lambda s: re.sub(r'\s+', ' ', s).strip()
untag = lambda s: html.unescape(squash(re.sub(r'<[^>]+>', '', s)))


def write(path, text):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(text)


def stamp():
    """Add ?v=... to the addresses of the scripts and styles, from their content, so that a browser that saved the
    files of an earlier version loads the new ones."""
    def v(m):
        data = open(os.path.join(OUT, m.group(2)), 'rb').read()
        return f'{m.group(1)}"{m.group(2)}?v={hashlib.sha256(data).hexdigest()[:8]}"'
    for f in glob.glob(OUT + '/*.html'):
        s = open(f, encoding='utf-8').read()
        write(os.path.basename(f), re.sub(r'(src=|href=)"((?:assets/)?[\w-]+\.(?:js|css))(?:\?v=\w+)?"', v, s))


def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def index_lists():
    out = {}
    for n in ast.parse(read('tools/index_pages.py')).body:
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.List):
            out[n.targets[0].id] = ast.literal_eval(n.value)
    return out


# The stotras by category are the prapatti.com lists in stotras/. The headings its 37 categories stand under here,
# each with the first category of its run, and this site's own texts that prapatti.com does not list:
HEADS = [('Deities', 'hayagriva'), ('Alvars', 'poigai-azhvar'), ('Acharyas, ashrams and poets', 'ramanuja'), ('Kinds of stotra', 'suprabhatam')]
EXTRA = {'rama': 'sankshepa-ramayanam sundarakandam rama-pattabhishekam', 'hanuman': 'hanuman-prarthana sankat-mochan awadhi-sundarakandam-path maaruti-raaya dehi-mangalam', 'mangalam': 'dehi-mangalam vrmahaadesikanmangalam'}
# Texts of data/prapatti that no list of prapatti.com has, and the page they are first listed on
START = 'divya-prabandham-arambham'
MORE = ('more', 'Other stotras', 'vishnu-sahasranamam aditya-hridayam tulasi-stotram')

# The mangalams, by whom they are on: "= part", then name | texts. Decided from the verses themselves, not only the titles.
MANGALAM = """
= Gods
The Lord at several temples | divyadesha-mangalashasanam mangalashasanam muktakamangalam
Venkatesha, Srinivasa | venkateshasuprabhaatam-all venkateshamangalaashaasanam venkateshamangalaashtakam sriinivaasamangalaashaasanam sriinivaasamangalam-ds mayuurapuravenkateshamangalam
Ranganatha | ranganaathamangalam ranganaathamangalaashaasanam toyaadriranganaathamangalaashaasanam
Varadaraja, Kanchi | devaraajamangalam
Narasimha | nrisimhamangalam nrisimhamangalanavaratnamaalikaa nrusimhamangalam lakshmiinrusimhamangalaashaasanam navanaarasimhamangalaashaasanam simhaachalamangalam mattapallimangalaashtakam nangainallurmangalam
Hayagriva | lakshmiihayagriivamangalam lakshmiihayavadanamangalam nangainalluurhayagriivamangalam
Rama | mangalashlokaraamaayanam sriiraamamangalam raamamangalaashaasanam sriiraamabhadramangalaashaasanam raamabhadramangalaashaasanam
Krishna | krishnamangalam krishnamangalam1 krishnamangalaashaasanam raajagopaalasvaamimangalam guruvaayupuriishamangalastava guruvaayupuriishamanimangalastava
The Lord by the name of one temple | aakaashanagariishamangalam aaraavamudanmangalaashaasanam aparyaaptaamrutamangalaashaasanam viiraraaghavamangalam vanjulavalliivaasudevasuprabhaatam-all tiruttolaivillimangalampaasurangal muktinaathamangalam
Lakshmi | mahaalakshmiimangalam saubhaagyalakshmiimangalam
Sudarshana | cakraraajamangalam
Hanuman | anjaneya-mangalashtakam aanjaneyamangalaashtakam1 yantroddhaarakamangalaashtakam dehi-mangalam
= Acharyas
The line of acharyas | aacaaryamangalam
Sri Ramanuja | yatiraajamangalam
Swami Vedanta Desika | desika-mangalam deshikamangalaashaasanakrama vedantadesikasstotramaala
Ahobila Matham | aadivanshatakopamangalam
Andavan Ashramam | gopaalaaryamahaadesikamangalam vrmahaadesikanmangalam periyaandavanmangalam chinnaandavanmangalam kaadandetimangalam aakuuraandavanmangalam mysoreaandavanmangalam sriimushnamaandavanmangalam sriimushnamaandavanmangalam1
Thathacharyas | ayyaakumaarataatadesikamangalam mangalapanchadashii
"""

# The index of the ashtottarams, by whom they are on: group, then name | Devanagari | the PDFs of data/prapatti/catalog.json
# (without what all their names share), each with =its own label where one of a pair needs it.
ASHTO = """
Vishnu and his avatars
Vishnu | विष्णुः | vishnvashtottarashatanaamastotram
Venkatesha, Srinivasa | वेङ्कटेशः | venkateshvaraashtottaram sriinivaasaashtottarashatanaamastuti=by_Mysore_Andavan venkateshaashtottarashatanaamaavali
Rama | रामः | raamaashtottaram raamaashtottarashatanaamaavali
Krishna | कृष्णः | krishnaashtottaram krishnaashtottarashatanaamaavali
Nrisimha | नृसिंहः | nrisimhaashtottaram nrisimhaashtottarashatanaamaavali
Lakshmi Nrisimha | लक्ष्मीनृसिंहः | lakshmiinrisimhaashtottaram
Hayagriva | हयग्रीवः | hayagriivaashtottaram hayagriivaashtottarashatanaamaavali
Bhuvaraha | भूवराहः | bhuuvaraahaashtottarashatanaamaavali
Dhanvantari | धन्वन्तरिः | dhanvantaryashtottaram dhanvantaryashtottarashatanaamaavali
Ranganatha, Srirangam | रङ्गनाथः | ranganaathaashtottarashatanaamaavali
Varadaraja, Kanchi | वरदराजः | varadaraajaashtottarashatanaamaavali
Parthasarathi, Thiruvallikeni | पार्थसारथिः | paarthasaarathyashtottaram paarthasaarathyashtottarashatanaamaavali
Viraraghava, Thiruvallur | वीरराघवः | viiraraaghavaashtottarashatanaamastotram viiraraaghavaashtottarashatanaamaavali
Sundararaja | सुन्दरराजः | sundararaajaashtottarashatanaamastotram sundararaajaashtottarashatanaamaavali
Anantapadmanabha | अनन्तपद्मनाभः | anantapadmanaabhaashtottarashatanaamaavali
Guruvayurappan | गुरुवायुपुरेश्वरः | guruvaayupureshvaraashtottaram guruvaayupureshvaraashtottarashatanaamaavali
Champakaranya Natha, Mannargudi | चम्पकारण्यनाथः | campakaaranyanaathaashtottarashatanaamaavali
Nambi Narayana | नम्बिनारायणः | nambinaaraayanaashtottarashatanaamaavali
Vasanta Vallabha | वसन्तवल्लभः | vasantavallabhaashtottarashatanaamaavali
Lakshmi and the goddesses
Lakshmi | लक्ष्मीः | lakshmyashtottaram mahaalakshmyaashtottarashatanaamagunastuti=by_Mysore_Andavan lakshmyashtottarashatanaamaavali sriisuuktanaamaavali=from_the_Sri_Sukta
Andal, Goda | गोदा | godaashtottarashatanaamastotram godaashtottarashatanaamaavali
Sita | सीता | siitaashtottaram siitaashtottarashatanaamaavali
Padmavati | पद्मावती | padmaavatyashtottarashatanaamaavali
Ranganayaki, Srirangam | रङ्गनायकी | ranganaayikaashtottarashatanaamaavali
Ambujavalli | अम्बुजवल्ली | ambujavalliiashtottarashatanaamaavali
Hanuman, Garuda and Sudarshana
Hanuman, Anjaneya | आञ्जनेयः | hanumadashtottaram aanjaneyaashtottarashatanaamaavali
Garuda, Vainateya | गरुडः | garudaashtottarashatanaamastotram vainateyaashtottarashatanaamastotram=Vainateya garudaashtottarashatanaamaavali vainateyaashtottarashatanaamaavali=Vainateya
Sudarshana | सुदर्शनः | sudarshanaashtottaram sudarshanaashtottarashatanaamaavali
Azhvars and acharyas
Nammazhvar | शठकोपः | paraankushadashottarashatanaamastotram shatakopaashtottarashatanaamaavali
Ramanuja | रामानुजः | raamaanujaashtottaram raamaanujaashtottarashatanaamaavali
Vedanta Desika | वेदान्तदेशिकः | desikaashtottaram vedaantadesikaashtottarashatanaamaavali
Adivan Satakopa | आदिवण्शठकोपः | aadivanshathakopaashtottarashatanaamastotram1 aadivanshatakopaashtottarashatanaamaavali aadivanshatakopaashtottarashatanaamaavali1=another_version
Srinivasa Mahadesika, Periyandavan | श्रीनिवासमहादेशिकः | sriinivaasamahaadeshikaashtottarashatanaamaavali
Divya Desams and mantras
The 108 Divya Desams | दिव्यदेशाः | divyadeshaashtottarashatanaamaavali nuuttrettuttiruppati=in_Tamil
The mula mantra | मूलमन्त्रः | rts
Dramidopanishad | द्रमिडोपनिषत् | dramidopanisadashtottarashatanaamaavali
"""

# Sanskrit texts with some Tamil verses or words in them
MIXED = {'deshikamangalaashaasanakrama', 'aachaaryavaibhavashatakam'}

DOCS = {}
AGAIN, RULED = [], {True: [], False: []}
UNSURE = []  # verses whose word split does not fit closely enough to tell the kinds of breaks (kinds.py)
PLAIN = []  # verses shown without hyphens, because the split does not match the print letter for letter


def part_file(key, payload):
    """The script of one part. A part with word meanings is several times the size of its text, and a published site
    may hold 1 GB, so it is kept compressed: Z(key, base64 of the zlib stream), which reader.js unpacks."""
    body = js(payload)
    if any('wb' in v or 'in' in v for v in payload.get('verses', ())) or any('blk wm' in x for x in payload.get('items', ())):
        return f'Z({js(key)},"{base64.b64encode(zlib.compress(body.encode(), 9)).decode()}");\n'
    return f'T({js(key)},{body});\n'


def part_data(t):
    """What a part's script holds, packed or not."""
    s = t[t.index(',') + 1:t.rindex(')')]
    return json.loads(zlib.decompress(base64.b64decode(s[1:-1])) if t.startswith('Z(') else s)


def put(id, fam, title, parts, info, sub='', unit='Part', count='verses', **more):
    """parts: [(label, payload, number of verses)]"""
    if fam == 'sk' and not more.get('tamil') and not more.get('words'):
        for _, payload, _ in parts:
            for v in payload.get('verses', ()):
                if v.get('s') and v.get('d') and not v.get('kt') and not TAMIL.search(''.join(v['d'])) and not kinds.fix(v, iast): UNSURE.append(id)
    for i, (_, payload, _) in enumerate(parts, 1):
        write(f'texts/{id}/{i}.js', part_file(f'{id}/{i}', dict(payload, info=info)))
    DOCS[id] = dict(f=fam, title=title, sub=sub, unit=unit, count=count,
                    parts=[[l, n] for l, _, n in parts], **more)
    # numbered straight through its parts (1-66, 67-127 …): the last number, for "67 of 405"
    ks = [[str(v.get('vn', i + 1)) for i, v in enumerate(b['verses'])] for _, b, _ in parts] if fam == 'sk' and len(parts) > 1 else []
    ks = [p for p in ([int(k) if k.isdigit() else -1 for k in p if k] for p in ks) if p]
    flat = [k for p in ks for k in p]
    if len(ks) > 1 and ks[1][0] > ks[0][-1] and -1 not in flat and flat == sorted(flat):
        DOCS[id]['max'] = flat[-1]


def note_foot(h):
    n = re.search(r'<p class="note">(.*?)</p>', h, re.S)
    f = re.search(r'<footer class="band">(.*?)</footer>', h, re.S)
    return squash(n.group(1)) if n else '', squash(f.group(1)) if f else ''


# The split lines show a hyphen where the printed text has no space ("say it together")
MARKS = re.compile(r'[।॥|०-९0-9,]')
VOWEL = dict(zip('आइईउऊऋॠएऐओऔ', 'ािीुूृॄेैोौ'), अ='', ऎ='ॆ', ऒ='ॊ')


def together(v):
    """For each pada, one mark per gap of the split: '1' if the printed verse has no space there, else '0'."""
    clean = lambda t: squash(MARKS.sub('', t).replace('.', ''))
    # the star is a breath in the gadyams; (ka), (kha) number the dohas of the Ramacharitamanasa
    printed = clean(re.sub(r'\([a-zṅñ]+\)', '', ' '.join(v['o']).replace('⋆', ' ')))
    spaces, x = set(), 0
    for ch in printed:
        if ch == ' ': spaces.add(x)
        else: x += 1
    letters, out, joined = printed.replace(' ', ''), [], ''
    for p in map(clean, v['d']):
        marks, gap = '', False
        for ch in p:
            if ch == ' ':
                marks, gap = marks + ('0' if len(joined) in spaces else '1'), True
                continue
            # the print may write a final consonant and the next vowel as one letter: ...ैर् + आ... is ...ैरा...
            if ch in VOWEL and joined.endswith('्') and letters[len(joined) - 1:len(joined)] != '्':
                joined, ch = joined[:-1], VOWEL[ch]
                if gap: marks = marks[:-1] + '1'
            joined, gap = joined + ch, False
        out.append(marks)
    assert joined == letters, (joined, letters)
    return out


def tidy(v):
    """The split rules for a Sanskrit verse (carried.py): ऽ and a carried consonant stay with their word, and there is no
    break inside one word."""
    carried.avagraha(v)    # भूयो / ऽप्यध्या is chanted भूयोऽप्यध्या
    carried.fix(v, iast)
    try: joined = together(v)
    except AssertionError: joined = None
    carried.inside(v, iast, joined, TIDY)
    if carried.ACCENT.search(''.join(v['d'])): return
    n = joints.fix(v, iast, JOINTS)      # every other break goes to a joint of the word split: पक्षिभिर् आवृताम्, स्वात्म मायाया
    if v.get('k') and (n or re.search('् [अ-औॠ]', '\n'.join(v['d']))):
        v['k'] = [''.join('1' if c == ' ' else '0' for c in build.mask(a, b)) for a, b in zip(v['d'], middle(v, apart=False))]


TIDY, JOINTS = [], []
# ---- the owner's sound rules (TIRUPPAAVAI-RULES.md) for the Tamil stotras, drawn by tools/naalayiram/convert.py ----
TA_LETTER = {**{c: r for r, c in convert.DV['con'].items()}, 'ऴ': 'ḻ', 'ऩ': 'n'}
TA_SIGN = {s: r for r, s in convert.DV['sign'].items() if s}
TA_VOWEL = {s: r for r, s in convert.DV['ind'].items()}
TAMIL = re.compile('[ऴऱऩऎऒॆॊ]')
# grantha letters show a Sanskrit verse, but a Tamil verse may have a few, and always these words
SANSKRIT = re.compile('[खघछझठढथधफभषसहृःं]|ज्ञ')
CLOSING = re.compile('तिरुवडिगळ|मुट्रिट्रु|पोट्रि')


def tamil_letters(word):
    out = []
    for i, c in enumerate(word):
        nxt = word[i + 1:i + 2]
        if c in TA_LETTER:
            out.append(TA_LETTER[c])
            if nxt != '्' and nxt not in TA_SIGN: out.append('a')
        elif c in TA_SIGN: out.append(TA_SIGN[c])
        elif c in TA_VOWEL: out.append(TA_VOWEL[c])
        elif c != '्': out.append({'ं': 'ṃ', 'ः': 'ḥ', 'ऽ': '’'}.get(c, c))
    return out


def tamil_line(line, join=True):
    """A split line in Kannada and in simple English by the rules: colours as <z> ழ, <r> ற, <j> joined;
    a word joined to the one before starts with '+'."""
    kn, en, before = [], [], []
    for w in line.split(' '):
        if re.search('[।॥]', w):
            kn.append(w); en.append(w.replace('॥', '||').replace('।', '|')); continue
        t = tamil_letters(w)
        joined = join and len(t) > 2 and t[0] == t[1] and t[0] in ('k', 'c', 't', 'p', 'ṭ', 'ñ') and before and before[-1][-1:].isalpha()
        k, e = convert._indic(t, convert.KN), convert._english_word(t)[0]
        if joined:
            k[0], e = (k[0][0], 'j'), [(e[0][0] + e[1][0], 'j')] + e[2:]
        for out, x in ((kn, k), (en, e)):
            out.append(('+' if joined else '') + ''.join(f'<{c[0]}>{s}</{c[0]}>' if c else s for s, c in convert._merge(x)))
        before = t
    return ' '.join(kn), ' '.join(en)


def no_hanging(padas):
    """A line is followed by a breath: the half of a doubled consonant left at its end, which starts the next line
    again (नीक्किच् / चुऴियाद), is not said."""
    kind = {'क': 'कग', 'च': 'चशसज', 'त': 'तद', 'प': 'पब'}
    out = list(padas)
    for i, (a, b) in enumerate(zip(padas, padas[1:])):
        m = re.search('(?<!्)([कचतप])्[ ,]*$', a)
        if m and b[:1] in tuple(kind[m[1]]): out[i] = a[:m.start()] + a[m.end(1) + 1:]
    # nor is the doubling at the start of the next line: कॊण्डाड / प्पट्टर्बिरान् is said कॊण्डाड / पट्टर्बिरान्
    return out[:1] + [re.sub(r'^([-– ]*)([कचतप])्(?=\2)', r'\1', x) for x in out[1:]]


def broken_words(d, s):
    """The lines i of the split (d) that end in the middle of a word of the word split (s): उन्ऱन्नो / डुट्रोमे."""
    key = lambda t: re.sub('[^\u0905-\u094d]', '', t)
    a, at, b, ends, to, out = '', [], '', set(), {}, []
    for x in d:
        a += key(x)
        at.append(len(a))
    for w in re.split(r'[\s।॥\-]+', ' '.join(s)):
        b += key(w)
        ends.add(len(b))
    for x, y, n in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        to.update((x + k, y + k) for k in range(n))
    for i, p in enumerate(at[:-1]):
        last = next((to[q] + p - q for q in range(p - 1, p - 4, -1) if q in to), None)
        first = next((to[q] + p - q for q in range(p, p + 4) if q in to), None)
        # a word may start with a doubled consonant that the word split writes once
        double = {first + 2} if first is not None and re.match(r'(.)्\1', key(d[i + 1])) else set()
        if None not in (last, first) and not ({last, first} | double) & ends and not d[i + 1].startswith(WHOLE): out.append(i)
    return out


WHOLE = ('पल तीमै', 'मुगत्तिल् आड', 'परियोन्')   # a new word all the same, checked by hand


def whole_words(v):
    """A line does not end in the middle of a word: such a line and the next one become one line."""
    for i in reversed(broken_words(v['d'], v['s'])):
        for k, bar, gap in (('d', r' *[।॥]$', ''), ('e', r' *\|+$', ''), ('k', '$', '')):
            if k in v: v[k][i:i + 2] = [re.sub(bar, '', v[k][i]) + gap + v[k][i + 1]]
        JOINED.append(v['d'][i])


JOINED = []


def tamil_name(t):
    return re.sub(r'</?[zrj]>', '', tamil_line(t, False)[0])


def sound_rules(v, all_tamil):
    """Kannada and simple English (v['kt'], v['et']) for a verse in Tamil. In a text that is mostly Sanskrit
    (all_tamil False) only the verses with a Tamil letter are Tamil."""
    d = ' '.join(v['d'])
    t, s = len(TAMIL.findall(d)), len(SANSKRIT.findall(d))
    if not ((t or not s or CLOSING.search(d)) if all_tamil else t > s / 8):
        if not t: return False
        # a Tamil word inside a Sanskrit verse: only its letters follow the rules
        v['kt'], v['et'] = zip(*(tamil_line(x, False) if TAMIL.search(x) else ('', '') for x in v['d']))
        v['et'] = tuple(long_marks(*x) for x in zip(v['kt'], v['et']))
        return True
    # the Devanagari and the English of the split follow the same rule; the printed text (o) keeps its letters
    d = no_hanging(v['d'])
    if len(v['e']) == len(d):
        for i, (x, y) in enumerate(zip(v['d'], d)):
            if x == y: continue
            if re.match(r'[-– ]*([कचतप])्\1', x): v['e'][i] = re.sub(r'^([-– ]*)([kctp])(?=\2)', r'\1', v['e'][i])
            if re.search(r'्[ ,]*$', x) and not re.search(r'्[ ,]*$', y): v['e'][i] = re.sub(r'[kctp](?=[ ,]*$)', '', v['e'][i])
    v['d'] = d
    v['kt'], v['et'] = zip(*map(tamil_line, d))
    v['et'] = tuple(long_marks(*x) for x in zip(v['kt'], v['et']))
    return True


def letters(t):
    return ''.join(c for c in t.lower() if unicodedata.category(c)[0] in 'LM')


STALE = []   # word meanings left out because their words no longer spell the line
# IAST in plain letters, for the line under each word (as tools/prabandham/build.py writes Sanskrit)
PLAIN_LETTERS = str.maketrans({'ā': 'aa', 'ī': 'ee', 'ū': 'oo', 'ṛ': 'ri', 'ṃ': 'm', 'ḥ': 'h', 'ṅ': 'n', 'ñ': 'n', 'ṇ': 'n',
                               'ṭ': 't', 'ḍ': 'd', 'ś': 'sh', 'ṣ': 'sh', 'ḻ': 'l', 'c': 'ch', 'ē': 'e', 'ō': 'o'})


def read_words(id):
    """data/meanings/words/ID.txt and ID/*.txt: {verse: {line number: {w, le, lk}}}, in the format of the Prabandham meanings
    (tools/prabandham/build.py). The words of a line, together, must spell that line."""
    out = {}
    files = [f'data/meanings/words/{id}.txt'] + sorted(f'data/meanings/words/{id}/{os.path.basename(x)}'
                                                       for x in glob.glob(os.path.join(ROOT, 'data/meanings/words', id, '*.txt')))
    for f in files:
        if not os.path.exists(os.path.join(ROOT, f)):
            continue
        for block in re.split(r'^@ ', read(f), flags=re.M)[1:]:
            n, *rows = block.split('\n')
            lines = out[n.strip()] = {}
            cur = None
            for row in rows:
                k, _, t = row.partition(':')
                if k.isdigit():
                    cur = lines[int(k)] = {'w': [[x.strip() for x in g.split(' = ')] for g in t.split(' ; ')]}
                    assert all(len(g) == 3 for g in cur['w']), (f, n, row)
                elif k in ('le', 'lk'):
                    cur[k] = t.strip()
    return out


def spells(lines, printed):
    """Whether the word lines are complete and spell the printed lines; a chanting correction since then leaves them out."""
    return sorted(lines) == list(range(1, len(printed) + 1)) and all(
        lines[i].get('le') and lines[i].get('lk') and letters(''.join(g[0] for g in lines[i]['w'])) == letters(t)
        for i, t in enumerate(printed, 1))


def word_html(lines, roman, kannada):
    # the words are shown without the pitch marks, as a word alone has its own accent; the printed line keeps them
    return word_blocks({'lines': [dict(lines[i], w=[[roman(SVARA.sub('', k)), kannada(SVARA.sub('', k)), ge, gk] for k, ge, gk in lines[i]['w']])
                                  for i in sorted(lines)]})


@functools.cache
def word_index():
    """{the letters of a verse's lines: its word meanings}: a verse met again in another text takes the same meanings.
    Verses of two lines or more only: a single line such as a name may be meant differently in another place."""
    base = os.path.join(ROOT, 'data/meanings/words')
    ids = sorted({os.path.relpath(f, base).split(os.sep)[0].removesuffix('.txt')
                  for f in glob.glob(os.path.join(base, '**', '*.txt'), recursive=True)})
    out = {}
    for id in ids:
        for lines in read_words(id).values():
            if len(lines) > 1 and sorted(lines) == list(range(1, len(lines) + 1)) and all(x.get('le') and x.get('lk') for x in lines.values()):
                out.setdefault(tuple(letters(''.join(g[0] for g in lines[i]['w'])) for i in sorted(lines)), lines)
    return out


def bare_word(k):
    """A word group without the dandas and other marks a printed line may carry into it."""
    return ''.join(c for c in k if c in "-'’" or unicodedata.category(c)[0] not in 'PS').strip()


SVARA = re.compile(r'[\u0951-\u0954\u1cd0-\u1cff]|\([0-9]\)')   # Vedic pitch marks, and the (4) of a drawn-out Om


def sanskrit_kannada(k):
    """A Sanskrit word in Kannada letters, written as its verse is: ೇ and ೋ for e and o, which are always long, ಽ for
    the avagraha, and an anusvara for a nasal before a stop of its own class."""
    d = stotra.deva(bare_word(k).replace('’', "'").replace('‘', '').lower())
    kn = ''.join(chr(ord(c) + 0x380) if 0x901 <= ord(c) <= 0x963 and c not in '।॥' else c for c in d)
    return re.sub('ಙ್(?=[ಕ-ಘ])|ಞ್(?=[ಚ-ಝ])|ಣ್(?=[ಟ-ಢ])|ನ್(?=[ತ-ಧ])|ಮ್(?=[ಪ-ಭ])', 'ಂ', kn)


@functools.cache
def literal_ids():
    """data/meanings/literal.txt: the texts whose word and line meanings are a literal translation made without a commentary."""
    return {x.strip() for x in read('data/meanings/literal.txt').splitlines() if x.strip() and x[0] != '#'}


def sk_words(id, data):
    """Word and line meanings of a Sanskrit text: "@ N" is the N-th verse, counted through all its parts."""
    verses = [v for s in data for v in s['verses']]
    own, I = read_words(id), inner(id)
    for n, v in enumerate(verses, 1):     # "verse N" of data/meanings/inner: counted like the words
        if str(n) in I:
            v['in'] = I[str(n)]
    for n, v in enumerate(verses, 1):
        lines = str(n) not in own and word_index().get(tuple(letters(x) for x in v['e']))
        if lines:
            v['wb'] = word_html(lines, lambda k: bare_word(k).translate(PLAIN_LETTERS), sanskrit_kannada)
    for n, lines in own.items():
        v = verses[int(n) - 1] if 0 < int(n) <= len(verses) else None
        if not v or not spells(lines, v['e']):
            STALE.append(f'{id} {n}')
            continue
        v['wb'] = word_html(lines, lambda k: bare_word(k).translate(PLAIN_LETTERS), sanskrit_kannada)
    if id in literal_ids():
        for v in verses:
            if 'wb' in v:
                v['wb'] = re.sub(r'(<p class="lbl">(?:Word by word|Line by line) meaning)</p>', r'\1 · literal, without a commentary</p>', v['wb'])


def nl_words(id, name, files):
    """Word and line meanings of a work of the 4,000, under the number the page gives each pasuram."""
    M = read_words(id)
    if not M:
        return {}
    pasurams = json.loads(read(f'naalayiram/data/{name}.json'))['pasurams']
    labels = [x.strip() for f in files for x in re.findall(r'<section class="verse" id="p\d+"><div class="num">([^<]*)', read(f))]
    assert len(labels) == len(pasurams), (id, len(labels), len(pasurams))
    plain = lambda h: re.sub(r'<[^>]+>', '', h)

    def word(k, form):     # as tools/prabandham/build.py word_form: a consonant doubled from the word before is said once
        k = k[1:] if k[:2] in prabandham_conv.DOUBLE_JOIN else k
        try:
            return plain(form(k))
        except ValueError:      # it begins with the nasal of the word before (ndigaz), which cannot be written alone
            return plain(form(k[1:]))
    out = {}
    for label, p in zip(labels, pasurams):
        if label not in M:
            continue
        if not spells(M[label], p['pp']):
            STALE.append(f'{id} {label}')
            continue
        out[label] = word_html(M[label], lambda k: word(k, prabandham_conv.en), lambda k: word(k, prabandham_conv.kn))
    return out


NARAYANIYAM = 'naaraayaniiyam-naaraayaniiyam'


def sk_page(file, id, strict=True, tamil=None):
    h = read(file)
    data, _ = DEC.raw_decode(h[h.index('const SARGAS=') + 13:])
    h1 = untag(re.search(r'<h1>(.*?)<small', h, re.S).group(1))
    m = re.search(r"\$\('range'\)\.textContent=(\"(?:[^\"\\]|\\.)*\");", h)
    sub = json.loads(m.group(1)) if m else ''
    info = dict(zip(('note', 'foot'), note_foot(h)))
    prose = 'p.map((l,i)' in h
    if tamil is not None:  # the Sanskrit word कॢप्त in a text read by the Tamil letters
        for s in data:
            for v in s['verses']:
                for k in 'ods':
                    v[k] = [x.replace('क्ळ्प्त', 'कॢप्त') for x in v[k]]
    for s in data if tamil is not None else ():
        for v in s['verses']: whole_words(v)
    for s in data:
        for v in s['verses']:
            if not tamil: carried.fix(v, iast)   # यस्मि / न्नाश्रमे is chanted यस्मिन् / नाश्रमे
            if not tamil: tidy(v)
            try:
                v['h2'] = together(v)
            except AssertionError:
                if strict: raise
                PLAIN.append(f"{id} {s['n']}.{v.get('vn')}")
                continue
            for d, e, k in zip(v['d'], v['e'], v['h2']):  # the English lines have the same gaps
                assert re.sub(r' [।॥]+$', '', d).count(' ') == re.sub(r' \|+$', '', e).count(' ') == len(k), d
    marked = 0
    if tamil is not None:
        for s in data:
            for v in s['verses']:
                hit = sound_rules(v, tamil)
                marked += hit
                RULED[hit].append((id, v))
    if tamil: english_original.stotra_text(id, data)
    if not os.path.exists(os.path.join(ROOT, 'data/vedic', id, 'text.txt')):   # else vedic_texts() makes its page
        sk_words(id, data)
    verse = re.search(r"\$\{k===''\?[^:]*:`(\w+) \$\{", h).group(1)
    sarga = 't' not in data[0]
    many = {'Name': 'names', 'Passage': 'passages'}.get(verse, 'verses')
    if marked:
        dev, dot, _ = h1.partition(' · ')
        if tamil and dot: h1 = f'{dev} · {tamil_name(dev)}'
        info['note'] += (' In the Tamil lines, Kannada and simple English follow TIRUPPAAVAI-RULES.md: ழ is ಯ · zh in red, ற is ರ · r in blue, '
                         'and a word starting with a doubled sound is joined to the word before, in green.')
    parts = []
    for s in data:
        c = sum(v.get('vn', 1) != '' for v in s['verses'])
        label = f"Sarga {s['n']}" if sarga else s['t']
        parts.append((label, dict(n=s['n'], name=s['name'], verses=s['verses']), c))
    more = dict(aen=any('aen' in v for s in data for v in s['verses']), pen=any('pen' in v for s in data for v in s['verses']),
                bare=f'<span>${{k===\'\'?`Part ${{n}}`:`{verse} ${{k}}`}}' in h)
    unit = 'Sarga' if sarga else 'Part'
    if id == NARAYANIYAM:   # the whole work: its parts are its hundred dashakas, each under its own name
        unit, more = 'Dashaka', dict(epic=True, bare=True)   # its verse numbers already say the dashaka
        parts = [(f'Dashaka {x[1]["n"]}', *x[1:]) for x in parts]
    put(id, 'sk', h1, parts, info, sub, unit=unit, count=many, prose=prose, verse=verse, hy=True,
        numbered=sarga or len(data) > 1, nasal="$1ँ'" in h, tamil='ऴ/g' in h, words='>Word split<' in h, col=marked > 0,
        dot="ḥ(,?" in h, first=data[0]['n'], **more)


WORDS = {}   # {text: {number: (word by word, line by line)}}, for the versions of the same work that have no such meanings


def word_blocks(p):
    """The word by word and line by line meanings of a pasuram, as reader.js draws them."""
    e = lambda t: html.escape(t, quote=False)
    row = lambda i, x: f'<div class="row"><span class="n">{i}</span><div>{x}</div></div>'
    w = ''.join(row(i, ''.join(f'<span class="w"><span class="k">{e(k)}</span><span class="e">{e(en)}</span><span class="ge">{e(ge)}</span><span class="gk">{e(gk)}</span></span>'
                               for en, k, ge, gk in l['w'])) for i, l in enumerate(p['lines'], 1))
    m = ''.join(row(i, f'<span class="mle">{e(l["le"])}</span><span class="mlk" lang="kn">{e(l["lk"])}</span>') for i, l in enumerate(p['lines'], 1))
    return f'<div class="blk wm"><p class="lbl">Word by word meaning</p>{w}</div><div class="blk lm"><p class="lbl">Line by line meaning</p>{m}</div>'


def with_words(x, words):
    """A pasuram of the other versions with the word and line meanings before its verse meaning (vx: a verse meaning that may be hidden)."""
    n = re.match(r'<section class="verse" id="p\d+"><div class="num">([^<]*)', x)
    b = n and words.get(n.group(1).strip())
    if not b: return x
    assert x.count('<div class="blk mng men">') == 1 == x.count('<div class="blk mng mkn">'), n.group(1)
    return x.replace('<div class="blk mng men">', b + '<div class="blk mng men">').replace('blk mng men"', 'blk mng men vx"').replace('blk mng mkn"', 'blk mng mkn vx"')


def prabandham_ids():
    """The works of the 4,000, by the id their meanings are filed under."""
    alias = {'tiruppallaandu': 'thiruppallaandu', 'tiruppalliyezhuchchi': 'thiruppalliyezhuchi', 'kanninun-siruththaambu': 'kanninun-siruththambu'}
    got = re.findall(r'href="([^"]+)-(?:acharya|prapatti)(?:-\d+)?\.html"', read('naalayiram/index.html'))
    return {alias.get(x, x) for x in got} | {'tiruppaavai', 'thiruppaavai'}


def inner(id):
    """data/meanings/inner/ID.txt: {number: the inner meanings as the reader shows them}: ia written by AI, ip from talks. The
    extracts of a talk are shown as one text; their minutes ("at") are kept in the file only, to check them against the talk."""
    f = f'data/meanings/inner/{id}.txt'
    if not os.path.exists(os.path.join(ROOT, f)):
        return {}
    e, V, v = lambda t: html.escape(t, quote=False), {}, None
    for n, l in enumerate(read(f).splitlines(), 1):
        k, _, t = l.partition(' ')
        if not l or l[0] == '#': continue
        if k == 'verse': v = V.setdefault(t, dict(ai={}, va={}, ref=[], ats=[]))
        elif k in ('ai', 'va'): v[k][t[:2]] = t[3:]
        elif k == 'ref': v['ref'].append([x.strip() for x in t.split('|')])
        elif k == 'talk':
            video, who, lang = [x.strip() for x in t.split('|')]
            assert re.fullmatch(r'[\w-]{11}', video), (f, n)
        elif k == 'at': v['ats'].append(dict(at=t, video=video, who=who, lang=lang))
        elif k in ('en', 'kn'): v['ats'][-1][k] = t
        else: raise ValueError((f, n, l))
    both = lambda x: f'<span class="mle">{e(x["en"])}</span><span class="mlk" lang="kn">{e(x["kn"])}</span>'
    out = {}
    for no, v in V.items():
        x = ''
        if v['ai']:
            assert v['va'] and v['ref'], (f, no)      # nothing written by AI without what it was checked against
            schools = {'Vadakalai' if r[0].endswith('(Vadakalai)') else 'Thenkalai' for r in v['ref']
                       if r[0].endswith(('(Vadakalai)', '(Thenkalai)', 'follows Periyavachan Pillai)'))}
            one = schools.pop() if len(schools) == 1 and id in prabandham_ids() else ''      # said for the 4,000 only
            refs = ''.join(f'<br><a href="{e(u)}" target="_blank" rel="noopener">{e(a)} ↗</a>' for a, u in v['ref'])
            x += (f'<div class="blk ia"><p class="lbl">Inner meaning, written by AI</p><div class="in1">{both(v["ai"])}</div>'
                  f'<div class="in1"><p class="from"><b>In the light of Vishishtadvaita</b></p>{both(v["va"])}'
                  + (f'<p class="from">A commentary of one school only was found for this: {one}.</p>' if one else '') +
                  f'<p class="from">Written by AI and checked against these texts. Not checked by a scholar.</p><p class="from"><b>Text sources</b>{refs}</p></div></div>')
        if v['ats']:
            x += '<div class="blk ip"><p class="lbl">Inner meaning, from pravachanam</p>'
            for video in dict.fromkeys(a['video'] for a in v['ats']):      # one text for each talk and its source; the videos are with the upanyasams of the verse
                A = [a for a in v['ats'] if a['video'] == video]
                who, lang, url = e(A[0]['who']), e(A[0]['lang']), f'href="https://www.youtube.com/watch?v={video}" target="_blank" rel="noopener"'
                x += (f'<div class="in1">{both({k: " ".join(a[k] for a in A) for k in ("en", "kn")})}'
                      f'<p class="from">Short summary in our own words. Source: <a {url}>talk of {who} on YouTube, in {lang} ↗</a></p></div>')
            x += '</div>'
        out[no] = x
    return out


def with_inner(x, blocks):
    n = re.match(r'<section class="verse" id="p\d+"><div class="num">([^<]*)', x)
    b = n and blocks.get(n.group(1).strip())
    if not b: return x
    assert x.endswith('</div></div></section>'), n.group(1)
    return x[:-len('</div></section>')] + b + '</div></section>'


def tv_page(file, id):
    h = read(file)
    d, _ = DEC.raw_decode(h[h.index('const DATA=') + 11:])
    w = {k: v for k, v in d.get('work', {}).items() if k in ('en', 'ta', 'kn', 'by', 'links') and v}
    heads = [p['head'] for p in d.get('work', {}).get('parts') or []]
    info = dict(zip(('note', 'foot'), note_foot(h)), work=w)
    # the hyphens of these lines become the ones that can be switched to spaces
    ps = json.loads(json.dumps(d['pasurams'], ensure_ascii=False).replace(json.dumps('<span class="sp">-</span>')[1:-1], json.dumps(f'<span class="g">{HY}</span>')[1:-1]))
    english_original.word_pages(ps)
    title = untag(re.search(r'<h1>(.*?)<small', h, re.S).group(1))
    for p in ps:
        for l in p['lines']: l['en'] = long_marks(l['kn'], l['en'])
        if inner(id).get(str(p['n'])): p['inner'] = inner(id)[str(p['n'])]
    WORDS[id] = {str(p['n']): word_blocks(p) for p in ps if p['lines'][0].get('w')}
    if len(ps) > 150:
        parts = []
        for i, head in enumerate(heads):
            mine = [p for p in ps if p['part'] == i]
            parts.append((head, dict(verses=mine, heads=heads), len(mine)))
    else:
        parts = [(untag(title), dict(verses=ps, heads=heads), len(ps))]
    put(id, 'tv', title, parts, info, w.get('by', 'Āṇḍāḷ'), unit='Decad', count='pāsurams', hy=True, aen=any('aen' in p for p in ps))


SEC = re.compile(r'<h2 class="sh".*?</h2>|<h3 class="dh".*?</h3>|<section class="verse".*?</section>', re.S)


def printed_kannada(roman):
    """A line of the prapatti.com Roman print as their Kannada print writes it: ಂ for a final m and for a nasal
    before a consonant of its own class, except after ರ್ and ೞ್ (ನೇರ್ನ್ದ, ವಾೞ್ನ್ದ)."""
    t = roman_kannada(roman.replace('kḷp', 'kṛp')).replace('ಕೃಪ್ತ', 'ಕೢಪ್ತ') if 'kḷp' in roman else roman_kannada(roman)
    return re.sub('(?<!ರ್)(?<!ೞ್)(?:ಮ್(?=[^\u0c80-\u0cff]|$)|ಙ್(?=[ಕ-ಘ])|ಞ್(?=[ಚ-ಝ])|ಣ್(?=[ಟ-ಢ])|ನ್(?=[ತ-ಧ])|ಮ್(?=[ಪ-ಭ]))', 'ಂ', t)


def original_kannada(items, id):
    """The original Kannada (block pkn) for every verse: prapatti.com prints it for the pasurams; the acharya.org
    text gets the same print, and the taniyans get theirs from the Roman print."""
    work, ver = id.split('.')
    tan = json.loads(read(f'naalayiram/data/{work}.json'))
    pp = tan.get('taniyans_pp') or []
    print_ = {}
    if ver == 'acharya':
        for f in glob.glob(os.path.join(ROOT, f'naalayiram/{work}-prapatti*.html')):
            for n, b in re.findall(r'<section class="verse" id="(p\d+)">.*?(<div class="blk pkn".*?</div>)', open(f, encoding='utf-8').read(), re.S):
                print_[n] = b.replace('(as printed)', '(as printed, prapatti.com)')
    out = []
    for x in items:
        m = re.match(r'<section class="verse" id="([pt])(\d+)"', x)
        if m and m.group(1) == 't':
            i = int(m.group(2)) - 1
            if ver == 'acharya': i = tan['taniyans_ac'][i]['pp']
            b = ''.join(f'<p class="ln">{html.escape(printed_kannada(l))}</p>' for l in pp[i]['pp'])
            x = re.sub(r'(?=<div class="blk (?:tam|dev)")', f'<div class="blk pkn" lang="kn"><p class="lbl">ಕನ್ನಡ (original)</p>{b}</div>', x, count=1)
        elif m and ver == 'acharya':
            x = re.sub(r'(?=<div class="blk dev")', lambda _: print_['p' + m.group(2)], x, count=1)
        elif m:  # their print has ಜೊ here (the Roman print has ñj); it was read as ಶೊ
            x = re.sub(r'<div class="blk pkn".*?</div>', lambda b: re.sub('ಂಶ(?=[ೊೋ])', 'ಂಜ', b.group()), x, count=1, flags=re.S)
        assert not m or x.count('class="blk pkn"') == 1, (id, x[:60])
        out.append(re.sub('ಂಶ(?=[ೊೋ])', 'ಂಜ', x) if m and ver == 'acharya' else x)
    return out


HY = '<span class="hy">-</span><span class="ns"> </span>'
SAME = Counter()     # how the split lines of the Naalaayiram compare with the print


def syllables(t, script):
    """The vowels of a line, one for each syllable, and the syllable counts that have a space after them.
    Tamil, Kannada and Devanagari keep their vowels at the same places of their code blocks."""
    base, out, gaps = {'ta': 0xB80, 'kn': 0xC80}[script], [], set()
    for ch in t:
        o = ord(ch) - base
        if 0x05 <= o <= 0x14: out.append(o - 5)
        elif 0x15 <= o <= 0x39: out.append(0)
        elif 0x3E <= o <= 0x4C and out: out[-1] = o - 0x3E + 1
        elif o == 0x4D and out: out.pop()
        elif ch.isspace(): gaps.add(len(out))
    return out, gaps


def dropped_u(t, script):
    """The syllables of a line that end a word in u before a word that starts with a vowel (ಉಂಡು ಉಮಿೞ್ಂದ)."""
    base, out, n = {'ta': 0xB80, 'kn': 0xC80}[script], set(), 0
    ws = t.split()
    for w, x in zip(ws, ws[1:]):
        n += len(syllables(w, script)[0])
        if ord(w[-1]) - base == 0x41 and 0x05 <= ord(x[0]) - base <= 0x14: out.add(n - 1)
    return out


def line_up(printed, split, drop, kept):
    """{syllable of the split: its syllable in the print} and the syllables of `drop` that the split has left out.
    kept: the syllables of the split that still end a word in u before a vowel."""
    wide = abs(len(printed) - len(split)) + 3
    best, back = {(0, 0): 0}, {}
    for i in range(len(printed) + 1):
        for j in range(max(0, i - wide), min(len(split), i + wide) + 1):
            if not i and not j: continue
            c = []
            if (i - 1, j - 1) in best: c.append((best[i - 1, j - 1] + (0 if printed[i - 1] == split[j - 1] else 4)
                                                + ((i - 1 in drop) != (j - 1 in kept)) / 2, 0))
            if (i - 1, j) in best: c.append((best[i - 1, j] + (1 if i - 1 in drop else 5), 1))
            if (i, j - 1) in best: c.append((best[i, j - 1] + 5, 2))
            if c: best[i, j], back[i, j] = min(c)
    i, j, at, gone = len(printed), len(split), {}, set()
    while i or j:
        k = back[i, j]
        i, j = i - (k != 2), j - (k != 1)
        if k == 0 and printed[i] == split[j]: at[j] = i
        if k == 1 and i in drop: gone.add(i)
    return at, gone


def say_together(x):
    """Put a hyphen between two parts of a pasuram's split line that the print has as one word. The place is found
    by counting syllables, which a split does not change; where the two do not agree the space stays."""
    if not x.startswith('<section'): return x
    blocks = list(re.finditer(r'<div class="blk (\w+)"[^>]*>(?:(?!<div class="blk ).)*', x, re.S))
    get = {m.group(1): m.group() for m in blocks}
    src = next(k for k in ('ata', 'pta', 'pkn') if k in get)
    line = re.compile(r'(<p class="ln[^"]*">)(.*?)(?=</p>)', re.S)
    text = lambda h: html.unescape(re.sub('<[^>]+>', '', h))
    pline, pscript = ' '.join(text(l[1]) for l in line.findall(get[src])), 'kn' if src == 'pkn' else 'ta'
    printed, pgaps = syllables(pline, pscript)
    drop = dropped_u(pline, pscript)
    kan = [l[1] for l in line.findall(get['kan'])]

    def pieces(l):
        """[the split a piece belongs to ('' = both), its html]"""
        kind, out = '', []
        for c in re.split(r'(<span class="s[fm]">)', l):
            if c in ('<span class="sf">', '<span class="sm">'): kind = c[13:15]; out.append([None, c])
            else: out.append([kind, c])
        return out
    flags = {}
    for v in ('sf', 'sm'):       # the full split, then the middle way
        ls = [text(''.join(c for k, c in pieces(l) if k in ('', v))) for l in kan]
        split = syllables(' '.join(ls), 'kn')[0]
        at = {}
        for b in SequenceMatcher(None, printed, split, False).get_matching_blocks():
            at.update((b.b + i, b.a + i) for i in range(b.size))
        gone = set()
        if drop and len(split) < len(printed): at, gone = line_up(printed, split, drop, dropped_u(' '.join(ls), 'kn'))
        SAME['same' if len(split) == len(printed) else 'other'] += 1
        n = 0
        for i, t in enumerate(ls):
            f = []
            for j, w in enumerate(t.split(' ')):
                if j:
                    here = f'{prev[-1:]}{w[:1]}'
                    lo, hi = max((k for k in at if k < n), default=None), min((k for k in at if k >= n), default=None)
                    ok = len(here) == 2 and all(unicodedata.category(c)[0] in 'LM' for c in here) and None not in (lo, hi) and n
                    if ok and hi - lo > 1 and ('class="alt"' in kan[i] or hi - lo > 3): ok = False; SAME['unsure'] += v == 'sf'
                    f.append(bool(ok and not any(at[lo] < g <= at[hi] and g - 1 not in gone for g in pgaps)))
                    if v == 'sf': SAME['hyphen' if f[-1] else 'space'] += 1
                n += len(syllables(w, 'kn')[0]); prev = w
            flags[i, v] = f

    def mark(h, f):
        k = iter(f)
        return ''.join(c if c.startswith('<') else re.sub(' ', lambda _: HY if next(k) else ' ', c) for c in re.split('(<[^>]+>)', h))

    def block(m):
        if m.group(1) not in ('kan', 'tam', 'dev', 'iast', 'simp'): return m.group()
        i = iter(range(10 ** 6))

        def one(l):
            n, out, both = next(i), [], {'sf': 0, 'sm': 0}
            assert n < len(kan), x[:60]
            for kind, c in pieces(l.group(2)):
                if kind is None: out.append(c); continue
                which = [kind] if kind else ['sf', 'sm']
                cnt, fs = text(c).count(' '), [flags[n, v][both[v]:] for v in which]
                if any(len(f) < cnt for f in fs) or len({tuple(f[:cnt]) for f in fs}) > 1: SAME['line left'] += 1; return l.group()
                out.append(mark(c, fs[0][:cnt]))
                for v in which: both[v] += cnt
            if any(both[v] != len(flags[n, v]) for v in both): SAME['line left'] += 1; return l.group()
            return l.group(1) + ''.join(out)
        return line.sub(one, m.group())
    y = re.sub(r'<div class="blk (\w+)"[^>]*>(?:(?!<div class="blk ).)*', block, x, flags=re.S)
    assert y.replace(HY, ' ') == x
    return y


KV = dict(zip('ಅಆಇಈಉಊಋಎಏಐಒಓಔ', ['a', 'aa', 'i', 'ee', 'u', 'oo', 'u', 'e', 'ē', 'ai', 'o', 'ō', 'au']))
KV.update(zip('ಾಿೀುೂೃೄೆೇೈೊೋೌ', ['aa', 'i', 'ee', 'u', 'oo', 'u', 'oo', 'e', 'ē', 'ai', 'o', 'ō', 'au']))
LONG = dict(lines=0, plain=[], tops=0, odd=Counter())
# how the rules write each Kannada consonant in simple English
KC = {'ಕ': 'k', 'ಖ': 'kh', 'ಗ': 'g', 'ಘ': 'gh', 'ಙ': 'ng|n', 'ಚ': 'ch|c', 'ಛ': 'chh|ch', 'ಜ': 'j', 'ಝ': 'jh', 'ಞ': 'nj|n', 'ಟ': '[tT]', 'ಠ': 'Th|th',
      'ಡ': '[dD]', 'ಢ': 'Dh|dh', 'ಣ': '[nN]', 'ತ': 'th|t', 'ಥ': 'th', 'ದ': 'dh|d', 'ಧ': 'dh', 'ನ': 'n', 'ಪ': 'p', 'ಫ': 'ph', 'ಬ': 'b', 'ಭ': 'bh', 'ಮ': 'm',
      'ಯ': 'zh|y', 'ೞ': 'zh', 'ರ': 'r', 'ಱ': 'r', 'ಲ': 'l', 'ವ': 'v', 'ಶ': 'sh|s', 'ಷ': 'Sh|sh', 'ಸ': 's', 'ಹ': 'h', 'ಳ': '[lL]', 'ಂ': 'm|ng|nj|n', 'ಃ': 'h'}
TOPS = {'t': 'ṭ', 'd': 'ḍ', 'n': 'ṇ', 'l': 'ḷ'}


def top_marks(k, en):
    """The same line with ṭ ḍ ṇ ḷ where the Kannada has ಟ ಡ ಣ ಳ (t d n l in the rules). ಟ್ರ for ற்ற is no ṭ and stays tr."""
    groups = ['']
    for m in re.finditer('([ಅ-ಔ])|([ಕ-ಹೞಱ])([ಾ-ೌ್])?|([ಂಃ])', k):
        if m[1]: groups.append('')
        elif m[4]: groups[-1] += m[4]
        else:
            groups[-1] += m[2]
            if m[3] != '್': groups.append('')
    pos, i = [[]], 0
    chars = list(en)
    tags = [(m.start(), m.end()) for m in re.finditer('<[^>]*>', en)]
    skip = {x for a, b in tags for x in range(a, b)}
    while i < len(en):
        if i in skip or not en[i].isalpha(): i += 1; continue
        v = re.compile('aa|ee|oo|ai|au|[aeiouēō]').match(en, i)
        if v: pos.append([]); i = v.end(); continue
        pos[-1].append(i); i += 1
    if len(pos) != len(groups): LONG['odd']['groups'] += 1; return en
    for g, at in zip(groups, pos):
        if not re.search('[ಟಡಣಳ]', g): continue
        m = re.fullmatch(''.join(f'({KC[c]})' for c in g), ''.join(en[x] for x in at))
        if not m: LONG['odd'][g + ' ' + ''.join(en[x] for x in at)] += 1; continue
        for j, c in enumerate(g):
            if (c in 'ಟಡಣಳ' and g[j:j + 2] != 'ಟರ') or c == 'ಂ' and g[j + 1:j + 2] in ('ಟ', 'ಡ') and m[j + 1] == 'n':
                x = at[m.start(j + 1)]
                if chars[x] in TOPS: chars[x] = TOPS[chars[x]]; LONG['tops'] += 1
    return ''.join(chars)


def long_marks(kan, en):
    """A line of simple English with ē and ō where the same line in Kannada has ಏ and ಓ (they are e and o in the rules;
    the reader page writes them as chosen in Text options). A line that does not run side by side is left as it is."""
    k = unicodedata.normalize('NFC', re.sub('<[^>]+>', '', kan))
    want = [KV[m[2]] if m[2] else KV[m[1]] if m[1] in KV else 'a' for m in re.finditer('([ಅ-ಔಕ-ಹೞಱ])([ಾ-ೌ])?(?!್)', k)]
    out, i = [], 0
    for part in re.split('(<[^>]+>)', en):
        if part.startswith('<'): out.append(part); continue
        j = 0
        while j < len(part):
            if part[j] not in 'aeiou': out.append(part[j]); j += 1; continue
            w = want[i] if i < len(want) else ''
            x = part[j:j + len(w)]
            if not w or x != w.replace('ē', 'e').replace('ō', 'o'):
                LONG['plain'].append((k, re.sub('<[^>]+>', '', en))); return en
            out.append(w); j += len(w); i += 1
    if i != len(want): LONG['plain'].append((k, re.sub('<[^>]+>', '', en))); return en
    LONG['lines'] += 1
    return top_marks(k, ''.join(out))


def long_item(x):
    """The same for a verse as the 4,000 has it: the lines of its Kannada and its simple English."""
    b = {k: re.search(rf'<div class="blk {k}"[^>]*>(?:(?!<div class="blk ).)*', x, re.S) for k in ('kan', 'simp')}
    if not all(b.values()): return x
    row = re.compile(r'<p class="ln[^"]*">(.*?)</p>', re.S)
    K, E = (row.findall(b[k].group()) for k in ('kan', 'simp'))
    if len(K) != len(E): LONG['plain'].append((x[:60], len(K), len(E))); return x
    it = iter(zip(K, E))
    def one(m):
        a, e = next(it)
        return m.group().replace(e, long_marks(a, e), 1) if e else m.group()
    return x[:b['simp'].start()] + row.sub(one, b['simp'].group()) + x[b['simp'].end():]


def join_mark(x):
    """The hyphen before a word that is said together with the word before it: ಮಾರ್ಗಯಿ-ತ್ತಿಂಗಳ್, and where a u drops
    also the whole word as it is said, ಮೈಯಿಟ್ಟು-ಎಯುದೋಂ (ಮೈಯಿಟ್ಟೆಯುದೋಂ)."""
    def whole(m):
        w, at = m[1], [int(i) for i in (m[2] or '').split(',') if i]
        assert all(w[i] == 'r' for i in at) and '&' not in w, w
        return '<span class="uj"> (' + ''.join('<span class="r">r</span>' if i in at else c for i, c in enumerate(w)) + ')</span>'
    x = re.sub(r'<span class="uj" data-j="([^"]*)"(?: data-r="([^"]*)")?></span>', whole, x)
    return re.sub(r' (?=<span class="s?j">)', lambda _: HY, x)


def nl_page(files, id, words={}, blocks={}):
    parts, info, title, sub = [], None, '', ''
    for i, f in enumerate(files, 1):
        h = read(f)
        m = h[h.index('<main'):h.index('</main>')]
        if info is None:
            note, foot = note_foot(h)
            note = squash(re.sub(r'<a href="[^"]*">Open the .*?</a>\.?', '', note))
            info = dict(note=note, foot=foot)
            a = re.search(r'<h1>(.*?)<small>(.*?)</small>', h, re.S)
            title, sub = untag(a.group(1)), untag(a.group(2))
        items = [with_inner(with_words(long_item(join_mark(say_together(x))), words), blocks) for x in english_original.naalayiram(original_kannada(SEC.findall(m), id), id)]
        items = english_original.both_prints(items, id)
        # nothing of the text may be left behind
        assert sum(x.startswith('<section') for x in items) == m.count('<section'), f
        n = sum('id="p' in x[:60] for x in items if x.startswith('<section'))
        parts.append((f'Paththu {i}' if len(files) > 1 else title, dict(items=items), n))
    if len(files) > 1:
        title = re.sub(r' · 1$', '', title)
        sub = re.sub(r' · Paththu 1 of .*', f' · {sum(p[2] for p in parts):,} pāsurams', sub)
    put(id, 'nl', title, parts, info, sub, unit='Paththu', count='pāsurams', hy=True, script='dev' if 'acharya' in id else 'tam')


def prabandham_map(works, order):
    """For the Divya Prabandham section: each work with its author, its numbers in the 4,000 and its decads
    [number, Kannada name, Tamil name, English name, part of the text, number in the 4,000 of its first pasuram]."""
    out, after = {}, 1
    for id in order:
        versions = {}
        for doc in [d[0] for d in works[id]['docs'] if d[0].endswith(('.acharya', '.prapatti'))]:
            decads, seen = [], []
            for n in range(1, len(DOCS[doc]['parts']) + 1):
                t = open(os.path.join(OUT, 'texts', doc, f'{n}.js'), encoding='utf-8').read()
                for x in part_data(t)['items']:
                    h = re.match(r'<h3 class="dh" id="d[\d.]+">(.*?)</h3>', x)
                    v = re.match(r'<section class="verse" id="p\d+"><div class="num">([\d.]+)<span>Naalaayiram (\d+)', x)
                    if h:
                        no, ta, kn, en = untag(h.group(1)).split(' · ')
                        decads.append([no, kn, ta, en, n, after + len(seen)])
                    elif v:
                        seen.append(int(v.group(2)))
                        want = f'{decads[-1][0]}.{seen[-1] - decads[-1][5] + 1}' if decads else str(seen[-1] - after + 1)
                        assert v.group(1) == want, (doc, v.group(1), want)   # the start page works the address out this way
            assert seen == list(range(after, after + len(seen))), doc
            versions[doc] = (decads, len(seen))
        a, b = versions.values()
        assert [d[0] + str(d[4:]) for d in a[0]] == [d[0] + str(d[4:]) for d in b[0]] and a[1] == b[1], id
        out[id] = dict(by=works[id]['what'].split(' · ')[0], nos=[after, after + b[1] - 1], dec=b[0])
        after += b[1]
    assert after == 4001, after
    return out


def tx_page(file, id):
    h = read(file)
    body = h[h.index('<main'):h.index('</main>')]
    body = body[body.index('>') + 1:]
    kn = json.loads(read('data/kannada/typed.json'))[id]

    def both(m):
        lines = [untag(l) for l in m.group(1).split('<br>')]
        return (f'<div class="blk eng">{m.group()}</div><div class="blk korig" lang="kn"><p class="lbl">Kannada</p>'
                + ''.join(f'<p>{kn[l]}</p>' for l in lines) + '</div>')
    body = re.sub(r'<p class="st">(.*?)</p>', both, body, flags=re.S)
    f = re.search(r'<footer>(.*?)</footer>', h, re.S)
    title = untag(re.search(r'<h1>(.*?)</h1>', h, re.S).group(1))
    put(id, 'tx', title, [(title, dict(html=body.strip()), 0)], dict(note='', foot=squash(f.group(1)) if f else ''), count='lines')


def page_again(slug):
    """Build the page of one text of data/prapatti in a temporary folder, as tools/prapatti_site.py does."""
    tmp = tempfile.mkdtemp()
    atexit.register(shutil.rmtree, tmp, True)
    d = os.path.join(tmp, 'data/prapatti', slug)
    shutil.copytree(os.path.join(ROOT, 'data/prapatti', slug), d)
    os.makedirs(os.path.join(tmp, 'stotras'))
    P = []
    for t in sorted(glob.glob(d + '/part-*.txt')):
        with contextlib.redirect_stdout(io.StringIO()):
            stotra.convert(t)
        P.append(json.load(open(t[:-4] + '.json', encoding='utf-8')))
    meta = json.load(open(d + '/text.json', encoding='utf-8'))
    meta.update(slug=slug, parts=len(P), verses=sum(v.get('vn') != '' for p in P for v in p['verses']),
                lines=sum(len(p['verses']) for p in P))
    with contextlib.redirect_stdout(io.StringIO()):
        build.build(prapatti_site.page_for(meta), tmp)
    AGAIN.append(slug)
    return os.path.join(tmp, 'stotras', slug + '.html')


def stotra_lists(works, own):
    """The prapatti.com categories and folders: {key: {name, items}}; builds the texts they list.
    An item is a text id, or {to: page} into a text, {list: folder} or {url: PDF}, with en and what."""
    lists, folders = {}, []

    def spot(u):
        """../naalayiram/WORK-prapatti-2.html#p151 is part 2, at the number printed beside that pasuram"""
        f, _, p = u.partition('#')
        if f == '../naalayiram/index.html': return 'index.html#prabandham'
        if f == '../sundarakandam-index.html': return 'index.html#sundara'
        m = re.fullmatch(r'\.\./naalayiram/(.+)-(acharya|prapatti)(?:-(\d+))?\.html', f)
        id, part = f'{m.group(1)}.{m.group(2)}', int(m.group(3) or 1)
        assert part <= len(DOCS[id]['parts']), u
        if not p: return f'read.html#{id}/{part}'
        k = re.search(rf'<section class="verse" id="{p}"><div class="num">([^<]*)', read(f[3:])).group(1).strip()
        return f'read.html#{id}/{part}/{k}'

    def add(key, name):
        h = read(f'stotras/{key}.html')
        m = h[h.index('<main'):h.index('</main>')]
        cards = re.findall(r'<a class="card([^"]*)" href="([^"]+)"[^>]*>(.*?)</a>', m, re.S)
        assert len(cards) == m.count('class="card'), key
        items = []
        for cls, u, c in cards:
            g = lambda k: (lambda x: untag(x.group(1)) if x else '')(re.search(k, c, re.S))
            h2, kn, en, what = g(r'<h2>(.*?)</h2>'), g(r'class="kn">(.*?)</p>'), g(r'class="en">(.*?)</p>'), g(r'class="what">(.*?)</p>')
            if 'folder' in cls:
                items.append(dict(list=u[:-5], en=h2, what=what))
                if u[:-5] not in lists and u[:-5] not in folders: folders.append(u[:-5])
            elif u.startswith('http'):
                items.append(dict(url=u, en=h2, what=what))
            elif u.startswith('../') and u[3:-5] in own:
                items.append(u[3:-5])
            elif u.startswith('../'):
                items.append(dict(to=spot(u), en=h2, what=re.sub(r' · (Naalaayiram|chanting) page$', '', what)))
            else:
                id = u[:-5]
                if id not in works:
                    page = 'stotras/' + u
                    meta = os.path.join(ROOT, 'data/prapatti', id, 'text.json')
                    meta = json.load(open(meta, encoding='utf-8')) if os.path.exists(meta) else {}
                    tamil = True if meta.get('lang') == 'tamil' else False if id in MIXED else None
                    # built again: a list with the same name was written over it, or it was built when tools/stotra.py
                    # still read the prapatti.com ḻ (ள) as ழ
                    if tamil is not None or 'const SARGAS=' not in read(page):
                        page = page_again(id)
                    sk_page(page, id, strict=False, tamil=tamil)
                    if tamil:
                        kn = tamil_name(stotra.deva(meta['name'], 'tamil' + ('-ḻ' if 'zha' in meta else '')))
                    works[id] = dict(h=h2 if en else '', kn=kn, en=en or h2, what=what, group='Stotras', docs=[[id, '']])
                items.append(id)
        lists[key] = dict(name=name or untag(re.search(r'<h1>(.*?)</h1>', h, re.S).group(1)), items=items)

    first = {k: head for head, k in HEADS}
    heads = []
    for f, name in re.findall(r'<a class="card" href="([^"]+)">\s*<h2>(.*?)</h2>', read('stotras/index.html')):
        k = f[:-5]
        if k in first: heads.append([first[k], []])
        heads[-1][1].append(k)
        add(k, html.unescape(name))
    while folders:
        add(folders.pop(0), '')
    for k, t in EXTRA.items():
        lists[k]['items'] += t.split()
    lists[MORE[0]] = dict(name=MORE[1], items=MORE[2].split())
    heads[-1][1].append(MORE[0])
    sk_page(page_again(START), START, strict=False, tamil=True)
    meta = json.loads(read(f'data/prapatti/{START}/text.json'))
    # from other sites, not a text of prapatti.com
    sk_page(page_again('tulasi-stotram'), 'tulasi-stotram', strict=False)
    works['tulasi-stotram'] = dict(h='श्रीतुलसीस्तोत्रम्', kn='ಶ್ರೀತುಲಸೀಸ್ತೋತ್ರಮ್', en='Tulasi Stotram', what='Pundarika · 15 verses', group='Stotras', docs=[['tulasi-stotram', '']])
    works[START] = dict(h='திவ்யப்ரபந்த தொடக்கம்', kn=tamil_name(stotra.deva(meta['name'], 'tamil')), en=meta['en'], what=meta['what'], group='Divya Prabandham', docs=[[START, '']])
    listed = {i for l in lists.values() for i in l['items'] if isinstance(i, str)} | {START}
    built = {f[:-5] for f in os.listdir(os.path.join(ROOT, 'stotras')) if f.endswith('.html')} - {'index'} - set(lists)
    assert built <= listed, built - listed
    # One entry for the Narayaniyam: the whole work. The separate dashaka pages are still built, so old links open.
    lists['naaraayaniiyam']['items'] = [NARAYANIYAM]
    works[NARAYANIYAM].update(en='Nārāyaṇīyam, all 100 dashakas')
    return lists, heads


def mangalams(items):
    """MANGALAM as [[part, [[name, [item of the category, ...]], ...]], ...]. Every item of the category is in it once."""
    at = {i if isinstance(i, str) else i['list']: i for i in items}
    out = []
    for line in MANGALAM.strip().splitlines():
        if line.startswith('= '):
            out.append([line[2:], []])
        else:
            name, ids = line.split(' | ')
            out[-1][1].append([name, [at.pop(i) for i in ids.split()]])
    assert not at, at
    items[:] = [i for _, g in out for _, l in g for i in l]
    return out


def ashtottarams(items):
    """ASHTO as [[group, [[Devanagari, Kannada, name, [[text id or PDF address, kind, label], ...]], ...]], ...].
    Every text of the category is in it once."""
    cat = next(c for c in json.loads(read('data/prapatti/catalog.json'))['categories'] if c['key'] == 'ashtottaram')
    assert len(cat['rows']) == len(items)
    at = {r['pdf'][len('/slokas/english/'):-4]: (i if isinstance(i, str) else i['url'], r['kind']) for r, i in zip(cat['rows'], items)}
    out = []
    for line in ASHTO.strip().splitlines():
        if '|' not in line:
            out.append([line, []])
            continue
        name, sa, pdfs = [t.strip() for t in line.split('|')]
        row = []
        for p in pdfs.split():
            p, _, label = p.partition('=')
            row.append([*at.pop(p), label.replace('_', ' ')])
        out[-1][1].append([sa, prapatti_site.kn(sa), name, row])
    assert not at, at
    return out


KOYIL = 'https://divyaprabandham.koyil.org/index.php/'
KTVM = '1.1 1.2 2.10 3.3 4.1 4.10 5.5 5.7 5.8 6.10 7.2 7.4 8.10 9.10 10.1 10.7 10.8 10.9 10.10'
# The daily recitation. A row: a text id | its own name | its thirumozhis (d) or a page elsewhere (u) for a text not here.
# ten: the order of koyil.org (2020/06/nithyanusandhanam, read 2026-12-25); plus: what the Thenkalai book of T.C.A. Venkatesan
# (svlife.gumroad.com/l/ipkdc) adds. vad: the order of his Vadakalai book. The thirumozhis of Koyil Thiruvaaymozhi are those of koyil.org.
NITYA = {'ten': f"""
@ {START}/1 | How to begin: salutations and common taniyans
thiruppallaandu
periyaazhvaar-thirumozhi | Periyaazhvaar Thirumozhi: bath, flowers, protection, Senniyongu | d 2.4 2.7 2.8 5.4
kanninun-siruththambu
thiruppalliyezhuchi
tiruppaavai
amalanaadhipiraan
thiruvaaymozhi | Koyil Thiruvaaymozhi | d {KTVM}
raamaanusa-nootrandhaadhi
- | Upadesa Raththina Maalai, by Manavaala Maamunigal | u {KOYIL}2020/06/upadhesa-raththina-malai-simple/
- | Stotra Ratnam, by Yaamunaachaarya | u {KOYIL}2020/10/sthothra-rathnam-simple/
yatiraajavimshati
saattumurai
- | Vaazhi Thirunaamams | u {KOYIL}2020/06/nithyanusandhanam/
""", 'plus': """
naachchiyaar-thirumozhi | Vaaranamaayiram, Naachchiyaar Thirumozhi 6 | d 6
""", 'vad': f"""
@ {START}/2 | How to begin: salutations and common taniyans
thiruppallaandu
thiruppalliyezhuchi
tiruppaavai
periyaazhvaar-thirumozhi | Neeraattam, for the Lord's bath | d 2.4
periyaazhvaar-thirumozhi | Poochchoottal, Kaappidal and Senniyongu | d 2.7 2.8 5.4
amalanaadhipiraan
kanninun-siruththambu
thiruvaaymozhi | Koyil Thiruvaaymozhi | d {KTVM}
raamaanusa-nootrandhaadhi
desika-prabandham-adaikkalappattu
desika-prabandham-adhikaarasangraham
desika-prabandham-prabandhasaaram
desika-prabandham-pillaiyandaadi
nyasa-dashakam
desika-mangalam
saattrumurai-vad
"""}


def nitya(works, prab):
    """NITYA as {list: [[text id or '', name, part, thirumozhis, address], ...]}, every id and thirumozhi checked."""
    out = {}
    for k, t in NITYA.items():
        out[k] = []
        for line in t.strip().splitlines():
            id, name, more = (line.split(' | ') + ['', ''])[:3]
            part = ''
            if id.startswith('@ '): id, part = id[2:].split('/')
            if id == '-': id = ''
            assert not id or id in works, id
            decs = more[2:].split() if more.startswith('d ') else []
            assert {*decs} <= {d[0] for d in prab.get(id, {}).get('dec', [])}, line
            out[k].append([id, name, part, decs, more[2:] if more.startswith('u ') else ''])
    return out


def festivals(works, prab):
    """data/festivals/festivals.txt as a list for assets/festivals.js, every text and thirumozhi checked."""
    out = []
    for n, line in enumerate(read('data/festivals/festivals.txt').splitlines(), 1):
        if not line or line.startswith('#'):
            continue
        k, _, v = line.partition(' ')
        c = [x.strip() for x in v.split(' | ')]
        if k == '==':
            f = dict(id=c[0], name=c[1], kn=c[2], also=[], prep=[], step=[], sank=[], say=[], text=[], out=[], food='', note=[], src=[])
            out.append(f)
        elif k in ('rule', 'when', 'why', 'food'): f[k] = v
        elif k in ('prep', 'step', 'note'): f[k].append(v)
        elif k in ('also', 'sank', 'say', 'out'):
            assert len(c) == 2, (n, line)
            f[k].append(c)
        elif k == 'mean': f['say'][-1].append(v)
        elif k == 'text':
            id, _, dec = c[0].partition(' ~')
            assert id in works, (n, id)
            assert not dec or dec in {d[0] for d in prab[id]['dec']}, (n, line)
            f['text'].append([id, c[1] if len(c) > 1 else '', dec])
        elif k == 'src':
            src = {}
            for a, b in re.findall(r'([BKST])(?: (\d+))?', v):
                src.setdefault(a, []).extend([b] if b else [])
            assert set(src.get('B', ['1'])) - {''}, (n, line)
            f['src'] = list(src.items())
        else:
            raise SystemExit(f'festivals.txt line {n}: {line}')
    assert all(f['step'] and f['why'] and f['when'] and f['src'] and f['sank'] and f['text'] for f in out)
    assert len({f['id'] for f in out}) == len(out)
    return out


def shraddham(works):
    """data/festivals/shraddham.txt as a list of [heading, [[kind, ...], ...]]."""
    out = []
    for n, line in enumerate(read('data/festivals/shraddham.txt').splitlines(), 1):
        if not line or line.startswith('#'):
            continue
        k, _, v = line.partition(' ')
        if k == '==': out.append([v, []])
        elif k == 'p': out[-1][1].append([k, v])
        elif k == 'say':
            c = [x.strip() for x in v.split(' |')]
            assert len(c) == 3 and c[1], (n, line)
            assert set(re.findall(r'{(.*?)}', c[1])) <= set('G ACC WHO 3GEN 3ACC 3DAT g f1 f2 f3 m1 m2 m3'.split()), (n, line)
            out[-1][1].append([k, *c])
        elif k == 'texts':
            t = [x.strip() for x in v.split(',')]
            assert all(x in works for x in t), (n, line)
            out[-1][1].append([k, t])
        elif k in ('fig', 'pic'):   # a drawing of FIG or a picture of PIC in utsava.html
            assert re.search(rf'^ ?{v}:|{{{v}:', read('tools/site/utsava.html'), re.M), (n, line)
            out[-1][1].append([k, v])
        elif k in ('sankalpam', 'offering', 'next'): out[-1][1].append([k])
        else:
            raise SystemExit(f'shraddham.txt line {n}: {line}')
    return out


def rite(works, name):
    """data/festivals/upakarma.txt, samidadhanam.txt, brahmayajna.txt, homam.txt, darbha.txt, aradhanam.txt, pratishtha.txt, sandhya.txt or sankalpa.txt as a list of [heading, for whom, [[kind, for whom, ...], ...]]."""
    out, who = [], 'all'
    for n, line in enumerate(read(f'data/festivals/{name}.txt').splitlines(), 1):
        if not line or line.startswith('#'):
            continue
        k, _, v = line.partition(' ')
        c = [x.strip() for x in v.split(' | ')]
        if k == 'only':
            assert v == 'all' or set(v) <= set('hbnmde'), (n, line)
            who = v
        elif k == '==': out.append([v, who, []])
        elif k in ('p', 'wear', 'tyaga', 'done', 'before', 'offering', 'fig', 'greet', 'main', 'purna', 'table'):
            assert k != 'fig' or re.search(rf'^ ?{v}:', read('tools/site/utsava.html'), re.M), (n, line)
            out[-1][2].append([k, who, v])
        elif k in ('item', 'go', 'ph', 'why'):
            assert len(c) == 2, (n, line)
            out[-1][2].append([k, who, *c])
        elif k in ('say', 'sank', 'row', 'alt', 'more'):
            assert len(c) == 3 and (k != 'sank' or c[1] in 'yg'), (n, line)
            out[-1][2].append([k, who, *c])
        elif k == 'texts':
            assert all(x.strip() in works for x in v.split(',')), (n, line)
            out[-1][2].append([k, who, [x.strip() for x in v.split(',')]])
        else:
            raise SystemExit(f'{name}.txt line {n}: {line}')
    assert who == 'all'
    return out


def parayana_days():
    """[day, sargas, the word of the day, the words of its sargas] for days 2 to 41, from the sankalpams in parayana.html."""
    s = read('tools/site/parayana.html')
    days = json.loads(s[s.index('const D=[') + 8:s.index('];\n', s.index('const D=[')) + 1])
    out = []
    for d in days[1:]:
        vow = re.sub(r'<[^>]+>', '', d['k'][0]['b'].split('<p class="vow">')[1])
        out.append([d['n'], d['s'], *re.search(r'ಅದ್ಯ (\S+) ದಿನೇ .*?ಸುಂದರಕಾಂಡೇ (\S+) \(', vow).groups()])
    assert [x[0] for x in out] == list(range(2, 42))
    return out


def text_part(doc, n):
    return part_data(read(f'preview/texts/{doc}/{n}.js'))


# the headings of the opening verses in the three scripts of that page
OPENING = {'वणक्कम्': ['ವಣಕ್ಕಂ', 'வணக்கம்', 'Vanakkam'], 'पॊदु त्तनियन्गळ्': ['ಪೊದು ತನಿಯನ್ಗಳ್', 'பொதுத் தனியன்கள்', 'Podu taniyans'],
         'तिरुप्पल्लाण्डु तनियन्गळ्': ['ತಿರುಪ್ಪಲ್ಲಾಂಡು ತನಿಯನ್ಗಳ್', 'திருப்பல்லாண்டு தனியன்கள்', 'Thiruppallaandu taniyans'],
         'तिरुप्पल्लाण्डु': ['ತಿರುಪ್ಪಲ್ಲಾಂಡು', 'திருப்பல்லாண்டு', 'Thiruppallaandu']}


def adhyayana(works, prab):
    """data/festivals/adhyayana.txt: {days, verses, begin, close, tan} for the pages of the 21 days. A verse is [label, chanted twice,
    [Kannada lines, Tamil lines, English lines]]. After each text come its first verse and its last two, and the second
    where the print marks it to be said twice as well."""
    doc = {i: next(d[0] for d in works[i]['docs'] if d[0].endswith('.prapatti')) for i in prab}
    verse, tan, days, upa = {}, {}, [], []
    line = lambda x: re.sub(r'<span class="sm">.*?</span>(?=</p>|\s*<span class="vend">)', '', x)
    blocks = lambda x: [''.join('<p>' + m + '</p>' if m else '<i></i>' for m in
                        (a.replace('<span class="sf">', '<span>').strip() for a in re.findall(r'<p class="ln">(.*?)</p>|<div class="half"></div>', line(b))))
                        for b in (re.search(rf'<div class="blk {c}">(.*?</p>)</div>(?=<div class="blk|</div>|<p|$)', x, re.S).group(1) for c in ('kan', 'tam', 'simp'))]
    def joined(L):
        # the doubled letter of the next word is written at the end of the line before: எங்களைக் / கொள்ளாமல்
        for i, x in enumerate(L):
            m = re.match(r'([கசதப])்(?=\1)', x)
            if m:
                L[i] = x[2:]
                if i: L[i - 1] += m[1] + '்'
        return L
    tamil = lambda r: re.sub(r' ([கசதப])்(?=\1)', r'\1் ', convert.tamil_from_sound(convert.from_prapatti(r)))
    colour = lambda t: re.sub(r'<(/?)([zrj])>', lambda m: '</span>' if m[1] else f'<span class="{dict(z="zh").get(m[2], m[2])}">', t).replace(' +', HY)
    for id in prab:
        for n in range(1, len(DOCS[doc[id]]['parts']) + 1):
            for x in text_part(doc[id], n)['items']:
                m = re.match(r'<section class="verse" id="([pt])\d+"><div class="num">([^<]+)<span>(?:Naalaayiram (\d+))?', x)
                if m and m[1] == 't': tan.setdefault(id, []).append(['', 0, blocks(x)])
                elif m: verse[int(m[3])] = [m[2], int('class="tw"' in x), x]
    for n, l in enumerate(read('data/festivals/adhyayana.txt').splitlines(), 1):
        k, _, v = l.partition(' ')
        if k == 'day':
            d, t, also = [x.strip() for x in (v + ' ').split('|')]
            days.append(dict(date=d, time=t, also=also, note='', text=[]))
        elif k == 'note': days[-1]['note'] = v
        elif k == 'upadesa':
            no, t = v.split(' | ')
            t = t.split(' / ')
            K, E = zip(*(tamil_line(x) for x in no_hanging([stotra.deva(x, 'tamil') for x in t])))
            E = [long_marks(*x) for x in zip(K, E)]
            P = lambda a: ''.join(f'<p>{colour(x)}</p>' for x in a)
            upa.append([no, 1, [P(K), P(joined([*map(tamil, t)])), P(E)]])
        elif k == 'text':
            id, _, h = v.partition(' ')
            if id == 'upadesa':
                days[-1]['text'].append(dict(id=''))
                continue
            a, b = prab[id]['nos']
            dec = prab[id]['dec']
            if h:
                lo, _, hi = h.partition('-')
                mine = [i for i, x in enumerate(dec) if int(lo) <= int(x[0].split('.')[0]) <= int(hi or lo)]
                assert mine, (n, l)
                a = dec[mine[0]][5]
                b = dec[mine[-1] + 1][5] - 1 if mine[-1] + 1 < len(dec) else b
                dec = [dec[i] for i in mine]
            close = sorted({a, *([a + 1] if verse[a + 1][1] else []), b - 1, b} if b > a else {a})
            days[-1]['text'].append(dict(id=id, h=h, nos=[a, b], dec=[[x[0], x[1], x[2], x[3], x[4]] for x in dec], close=close, first=verse[a][0]))
        else: assert not l or l[0] == '#', (n, l)
    said = [n for d in days for t in d['text'] if t['id'] for n in range(t['nos'][0], t['nos'][1] + 1)]
    assert {*said} == {*range(1, 4001)} and len(days) == 21, 'the 4,000 are not all there'
    used = {n for d in days for t in d['text'] if t['id'] for n in t['close']}

    def stotra_verses(id, n):
        out = []
        for v in text_part(id, n)['verses']:
            if 'lines' in v:     # a text with word meanings
                out.append([v.get('h', ''), 0, [''.join(f'<p>{x[k]}</p>' for x in v['lines']) for k in ('kn', 'ta', 'en')]])
                continue
            if all(v.get('kt') or [0]):
                T = [re.sub(r'\s*\|+\s*$', '', x) for x in v['e']]
                rows = [map(colour, v['kt']), joined([tamil(re.sub('[-_]', '', x)).replace('ச்ரீ', 'ஸ்ரீ').replace('ப்ஹாஷிய', 'பாஷ்ய') for x in T]), map(colour, v['et'])]
            else:                # Sanskrit: in its own letters where the page is in Tamil
                rows = [[re.sub(r'\|', '।', convert.sanskrit_kannada(x.replace('||', '॥'))) for x in v['pen']], v['o'],
                        [convert.sanskrit_english(x) for x in v['pen']]]
                rows[2] = [long_marks(*x) for x in zip(rows[0], rows[2])]
            out.append([v.get('h', ''), 0, [''.join(f'<p>{x}</p>' for x in r) for r in rows]])
        for x in out: x[0] = x[0] and OPENING[x[0]]
        return out

    return dict(days=days, tan=tan, verse={n: verse[n][:2] + [blocks(verse[n][2])] for n in sorted(used)}, upa=upa,
                doc={i: d[:-9] for i, d in doc.items()}, name={i: [works[i]['h'], works[i]['kn'], works[i]['en']] for i in prab},
                begin=dict(vad=stotra_verses(START, 2), ten=stotra_verses(START, 1)),
                end=dict(vad=stotra_verses('saattrumurai-vad', 1), ten=stotra_verses('saattumurai', 1)))


def adhyayana_page(works, prab):
    """adhyayana.html, with the looks of the parayana page."""
    p, page = read('tools/site/parayana.html'), read('tools/site/adhyayana.html')
    style = p[p.index('<style>') + 7:p.index('</style>')]
    assert page.count('/*STYLE*/') == page.count('/*DATA*/') == 1
    write('adhyayana.html', page.replace('/*STYLE*/', style).replace('/*DATA*/', f'const A={js(adhyayana(works, prab))};'))


def waters():
    """the names of the waters and what each is for, from data/festivals/aradanam-waters.txt"""
    out, kind = [], ''
    for l in read('data/festivals/aradanam-waters.txt').splitlines():
        if not l or l[0] == '#':
            continue
        now = 'h' if l.startswith('== ') else 'ul' if l.startswith('- ') else 'dl'
        if now != kind:
            out += [f'</{kind}>'] * (kind in ('ul', 'dl')) + [f'<{now}>'] * (now != 'h')
            kind = now
        if now == 'h':
            out.append(f'<h3>{html.escape(l[3:])}</h3>')
        elif now == 'ul':
            out.append(f'<li{" class=\"no\"" if l[2].isdigit() else ""}>{html.escape(l[2:])}</li>')
        else:
            n, word, use, kn = (html.escape(x.strip()) for x in l.split('|'))
            out.append(f'<dt>{n} <span>{word}</span></dt><dd>{use}<span class="typed" lang="kn">{kn}</span></dd>')
    out += [f'</{kind}>'] * (kind in ('ul', 'dl'))
    return f'<section class="waters"><details><summary>The waters: names, meanings and differences</summary>{"".join(out)}</details></section>'

def easy_guide():
    """the easy guide of the short Aradhanam, from data/festivals/aradanam-pers-short-easy.txt: first words of a heading -> box under it"""
    boxes, e = {}, html.escape
    for b in re.split(r'^@ ', read('data/festivals/aradanam-pers-short-easy.txt'), flags=re.M)[1:]:
        key, *lines = b.strip().split('\n')
        got = [l.split(': ', 1) for l in lines]
        d, words = dict(got), [v.split(' | ') for k, v in got if k == 'w']
        boxes[key] = (f'<div class="easy"><p class="tag">Easy guide</p><p class="keep">{e(d["me"])}</p><p class="keep typed" lang="kn">{e(d["mk"])}</p>'
                      + ('<dl>' + ''.join(f'<dt>{e(w)}</dt><dd>{e(m)}</dd>' for w, m in words) + '</dl>' if words else '') + '</div>')
    return boxes


def pers(name):
    """data/festivals/aradanam-pers.txt or aradanam-pers-short.txt as HTML, word for word: ### parts, === sections, -- headings --, [added step] blocks, (what to do), labels ending in ':' and the verses."""
    esc = lambda t: html.escape(t, quote=True)
    svara = re.compile('[\u0951\u0952\u1cda]')
    out, toc, openers, n = [], [], [], 0
    text = read(f'data/festivals/{name}.txt')
    text = re.sub(r'#{20,}\n(.*)\n#{20,}', r'\n@part \1\n', text)
    text = re.sub(r'={20,}\n(.*)\n={20,}', r'\n@sec \1\n', text)
    text = re.sub(r'^(\[(?:end of )?added step\])$', r'\n\1\n', text, flags=re.M)
    entries, seen, bare = V.words(read('data/festivals/aradanam-pers-words.txt')), {}, []
    padas = V.padas(read('data/festivals/aradanam-pers-pada.txt')) if name.endswith('short') else []
    def verse(lines):
        # a number or the name of a book above the verse is not part of it
        k = 1 if len(lines) > 1 and re.search(r':$', lines[0]) else 0
        e, split, mean = V.find(entries, lines[k:]), '', ''
        if e:
            if e[2]:
                split = V.join('\n'.join(lines[k:]), e[2])
                assert split, f'the split has other letters than the verse: {lines[k:]}'
                split = f' data-s="{esc(chr(10).join(lines[:k] + [split]))}"'
            mean = f'<p class="me" lang="en">{esc(e[3])}</p><p class="mk typed" lang="kn">{esc(e[4])}</p>'
        else:
            bare.append(' / '.join(lines))
        if p := V.pada(padas, lines[k:]):
            split += f' data-p="{esc(chr(10).join(lines[:k] + p).replace("-", chr(0x2011)))}"'
        # the address of a verse for bookmarks: from its letters, so that it stays when other verses are added
        at = f'v{zlib.crc32(V.letters("".join(lines)).encode()):08x}'
        seen[at] = seen.get(at, 0) + 1
        at += f'-{seen[at]}' if seen[at] > 1 else ''
        return f'<div class="say v" id="{at}"><p class="st typed"{split}>' + ''.join(f'<span class="sv" style="display:block" data-t="{esc(x)}"></span>' if svara.search(x) else f'<span style="display:block">{re.sub(" (?=[।॥])", chr(160), esc(x))}</span>' for x in lines) + '</p>' + mean + '</div>'
    for block in re.split(r'\n\s*\n', text.strip()):
        lines, run = [x.strip() for x in block.split('\n') if x.strip()], []
        def flush():
            if run:
                out.append(verse(run))
                run.clear()
        for x in lines:
            if x.startswith(('@part ', '@sec ')):
                k, x = x.split(' ', 1)
                if n:
                    out.append('</section>')
                if k == '@part':
                    out.append(f'<h2 class="pt">{esc(x)}</h2>')
                    toc.append(f'<li><b>{esc(x)}</b></li>')
                    out.append('<section>')
                else:
                    at = m.group(1) if (m := re.match(r'(\d+)\.', x)) else 'notes'
                    out.append(f'<section id="s{at}"><h2>{esc(x)}</h2>')
                    toc.append(f'<li><a href="#s{at}"><strong>{esc(x)}</strong></a></li>')
                n += 1
            elif x == '[added step]':
                out.append('<div class="added"><p class="tag">Added step</p>')
            elif x == '[end of added step]':
                out.append('</div>')
            elif m := re.fullmatch(r'-- (.*) --', x):
                flush(); out.append(f'<h3>{esc(m.group(1))}</h3>')
            elif x[0] == '(' and x[-1] == ')' and re.search('[A-Za-z]', x):
                flush(); out.append(f'<p>{esc(x[1:-1])}</p>')
            elif x.endswith(':') and re.search('[A-Za-z]', x) or re.fullmatch(r'\d+\.', x):
                flush(); out.append(f'<h4>{esc(x)}</h4>')
            else:
                run.append(x)
        flush()
    out.append('</section>')
    assert set(bare) <= {'ಓಂ ಓಂ', 'ನಮಃ', 'ನಾರಾಯಣಾಯ'}, ('no meaning for', bare)
    body = re.sub(r'<section>\s*</section>', '', '\n'.join(out))
    if name.endswith('short'):   # its sections are those of the full copy
        for key, box in easy_guide().items():
            body, k = re.subn(rf'(<h{2 if key[0].isdigit() else 3}>{re.escape(key)}[^<]*</h[23]>)', lambda m: m[1] + box, body)
            assert k == 1, ('easy guide: heading not found once', key, k)
        body = re.sub(r'section (\d+)', r'<a href="aradanam-pers.html#s\1">section \1</a>', body)
    assert body.count('<div class="added">') == text.count('\n[added step]\n') + text.startswith('[added step]') and body.count('<section') == body.count('</section>')
    return f'<section><details><summary>All steps</summary><ul class="links">{"".join(toc)}</ul></details></section>\n{waters()}\n{body}'


def suggestions():
    """data/suggestions/suggestions.txt, as the page wants it. The build stops at a line it does not know, so that nothing is lost silently."""
    out, names = [], {'kind': 'k', 'state': 's', 'date': 'd', 'page': 'p', 'note': 't', 'at': 'at'}
    for line in read('data/suggestions/suggestions.txt').splitlines():
        if not line.strip() or line[0] == '#':
            continue
        if line.startswith('== '):
            out.append({'k': 'other', 'n': line[3:].strip(), 'p': '', 'l': [], 't': '', 's': 'new'})
            continue
        key, _, value = line.partition(': ')
        assert out and value.strip() and (key == 'link' or key in names), ('suggestions.txt', line)
        value = value.strip()
        if key == 'link':
            assert re.match(r'https?://', value), ('suggestions.txt: not a web address', line)
            out[-1]['l'].append(value)
        else:
            assert key != 'kind' or value in ('bhajan', 'text', 'video', 'other'), ('suggestions.txt', line)
            assert key != 'state' or value in ('new', 'yes', 'added', 'no'), ('suggestions.txt', line)
            assert key != 'at' or re.match(r'[\w-]+\.html', value), ('suggestions.txt: at is a page of this site', line)
            out[-1][names[key]] = value
    return out


def suggestion_form():
    """data/suggestions/form.txt: the Google Form of the suggestions, or nothing."""
    f = dict(re.split(r':\s*', x.strip(), maxsplit=1) for x in read('data/suggestions/form.txt').splitlines() if x.strip() and x[0] != '#')
    if not f:
        return None
    assert set(f) == {'id', 'kind', 'name', 'link', 'page', 'note'} and re.fullmatch(r'[\w-]{20,}', f['id']) and all(f[k].isdigit() for k in f if k != 'id'), ('form.txt', f)
    return {'id': f['id'], 'k': f['kind'], 'n': f['name'], 'l': f['link'], 'p': f['page'], 't': f['note']}


def utsava_page():
    """utsava.html with the words and the script changer of the parayana page, so that they are written once."""
    p, page = read('tools/site/parayana.html'), read('tools/site/utsava.html')
    said = {k: re.search(rf'<template id="{k}">(.*?)</template>', p, re.S).group(1) for k in ('acha', 'prana', 'guru', 'guru-more', 'kala')}
    said['guru'] += '\n' + said.pop('guru-more')
    said['kala'] = re.sub(r'<p class="small">.*?</p>\s*', '', said['kala'], flags=re.S)
    code = p[p.index('const deva='):p.index('/* the recitation of each sarga')]
    # the words that are split for chanting on these pages: every split must give back the printed word, letter for letter
    signs, cuts = dict(zip('ಅಆಇಈಉಊಋಏಐಓಔ', ('', *'ಾಿೀುೂೃೇೈೋೌ'))), []
    for line in read('data/festivals/splits.txt').splitlines():
        if not line or line[0] == '#':
            continue
        word, _, cut = line.partition(' = ')
        whole = functools.reduce(lambda a, x: a[:-1] + signs[x[0]] + x[1:] if a.endswith('್') and x[0] in signs else a + x, (cut or word).split('-'))
        plain = lambda s: re.sub('(ಮ್|ಙ್|ಞ್|ಣ್|ನ್)(?=[ಕ-ಹ])', 'ಂ', re.sub('[॒॑᳚]', '', s))
        assert '-' in (cut or word) and (not cut or plain(whole) == plain(word)), ('splits.txt: not the letters of the printed word', line)
        cuts.append(f'{word}={cut}' if cut else word)
    cutter = read('tools/site/cut.js')
    assert cutter.count("const LIST=''") == 1
    write('assets/cut.js', cutter.replace("const LIST=''", f"const LIST='{' '.join(cuts)}'"))
    assert page.count('const SAID={};\n/*SCRIPT*/') == 1
    write('utsava.html', page.replace('const SAID={};\n/*SCRIPT*/', f'const SAID={js(said)};\n{code}'))
    # the sankalpam of the day on the main page: the same words and the same change of letters
    write('assets/sankalpa.js', f'/* Made by the build from parayana.html */\nconst SANK=(()=>{{\n{code}\nreturn{{deva,roman,kala:{js(said["kala"])}}}}})();\n')
    # the settings and the birthdays use the same looks, script changer and small helpers
    between = lambda a, b: page[page.index(a) + len(a):page.index(b)]
    for name in ('settings.html', 'birthdays.html', 'sankalpam.html', 'aradanam-pers.html', 'aradanam-pers-short.html', 'space.html', 'videos.html', 'suggestions.html'):
        s = read('tools/site/' + name)
        if name == 'suggestions.html':
            assert s.count('const SUG=[],FORM=null;') == 1
            s = s.replace('const SUG=[],FORM=null;', f'const SUG={js(suggestions())},FORM={js(suggestion_form())};'.replace('</', '<\\/'))
        if '<!--BODY-->' in s:
            s = s.replace('<!--BODY-->', pers(name[:-5]))
        for mark, text in (('/*STYLE*/', between('<style>', '</style>')), ('/*SCRIPT*/', f'const SAID={js({"kala": said["kala"]})};\n{code}'),
                           ('/*PERS*/', read('tools/site/pers.js')), ('/*SHARED*/', between('/*SHARED*/', '/*END*/')), ('/*ZOOM*/', re.search(r'/\*ZOOM\*/(.*)', page).group(1))):
            assert s.count(mark) <= 1, (name, mark)
            s = s.replace(mark, text)
        write(name, s)
    write('space-sw.js', read('tools/site/space-sw.js'))


def practice_pages():
    """achara.html, dinachari.html and learn.html from data/achara/achara.txt, data/achara/day.txt and data/learn/learn.txt. Every heading must name its source: the build stops when one does not."""
    e = lambda s: html.escape(s, quote=False)
    codes = {}
    for line in read('data/achara/sources.txt').splitlines():
        if line and line[0] != '#':
            c, name, url = [x.strip() for x in line.split(' | ')]
            codes[c] = (name, url)
    used = set()
    WHO = {'m': 'Head of the house', 'w': 'Lady of the house', 'b': 'Son with the thread', 'c': 'Children', 'e': 'Elders'}

    def link(url, words):
        return f'<a href="{url}"' + (' target="_blank" rel="noopener"' if url.startswith('http') else '') + f'>{e(words)}</a>'

    def page(name):
        out, nav, open_, sourced, lst, table, card = [], [], None, True, False, False, False
        def shut():
            nonlocal lst, table
            out.append('</ul>' if lst else '</table>' if table else '')
            lst = table = False
        for n, line in enumerate(read(name).splitlines(), 1):
            if not line or line[0] == '#':
                continue
            k, _, v = line.partition(' ')
            c = [x.strip() for x in v.split(' | ')]
            if k != 'li' and lst or k != 'tab' and table:
                shut()
            if k in ('==', 'h', 'alvar', 'do'):
                assert sourced, f'{name} line {n}: no source for "{open_}"'
            if k == '==':
                assert len(c) in (3, 4), (name, n)
                if card:
                    out.append('</div>')
                    card = False
                out.append(('</section>' if nav else '') + f'<section id="{c[0]}"><h2>{e(c[1])} <span class="kh" lang="kn">{c[2]}</span></h2>' + (f'<p class="when" data-when="{c[3]}"></p>' if len(c) == 4 else '') + f'<!--{c[0]}-->')
                nav.append(f'<a class="pill" href="#{c[0]}">{e(c[1])}</a>')
            elif k == 'h':
                open_, sourced = v, False
                out.append(f'<h3>{e(v)}</h3>')
            elif k == 'do':     # one thing done in the day: id, title, Kannada, who
                assert len(c) == 4 and set(c[3]) <= set(WHO), (name, n)
                open_, sourced = c[1], False
                out.append(('</div>' if card else '') + f'<div class="do" id="{c[0]}" data-who="{c[3]}"><h3>{e(c[1])} <span class="kh" lang="kn">{c[2]}</span></h3><p class="who">{"All at home" if len(c[3]) == len(WHO) else ", ".join(WHO[x] for x in c[3])}</p>')
                card = True
            elif k == 'why': out.append(f'<p class="why"><b>Why:</b> {e(v)}</p>')
            elif k == 'for':
                w, _, t = v.partition(' ')
                assert set(w) <= set(WHO), (name, n)
                out.append(f'<p class="for" data-who="{w}"><b>{" and ".join(WHO[x] for x in w)}:</b> {e(t)}</p>')
            elif k == 'p': out.append(f'<p{" class=all" if card else ""}>{e(v)}</p>')
            elif k == 'you':     # the part of one person, in place of the general words when they are chosen
                w, _, t = v.partition(' ')
                assert set(w) <= set(WHO), (name, n)
                out.append(f'<p class="you" data-who="{w}" hidden>{e(t)}</p>')
            elif k == 'say':     # a prayer in the three letters, with its meaning
                assert len(c) == 4, (name, n)
                m = re.match(r'([mwbce]+): ', c[0])
                sa = c[1].replace(' / ', '<br>')
                kan = re.sub(r'ಙ್(?=[ಕ-ಘ])|ಞ್(?=[ಚ-ಝ])|ಣ್(?=[ಟ-ಢ])|ನ್(?=[ತ-ಧ])|ಮ್(?=[ಪ-ಭ])', 'ಂ', prapatti_site.kn(sa))
                rom = iast(sa).replace('oṃ ', 'om ').replace('ॐ', 'om')
                out.append(f'<div class="say" data-who="{m.group(1) if m else "mwbce"}"><h4>{e(c[0][m.end():] if m else c[0])}</h4><p class="v" lang="kn">{kan}</p><p class="v" lang="sa">{sa}</p><p class="v" lang="sa-Latn">{rom}</p>'
                           f'<p class="m">{e(c[2])}</p><p class="m" lang="kn">{c[3]}</p></div>')
            elif k == 'n': out.append(f'<p class="note"><b>Note:</b> {e(v)}</p>')
            elif k == 'kn': out.append(f'<p lang="kn">{e(v)}</p>')
            elif k == 'li':
                out.append(('' if lst else '<ul>') + f'<li>{e(v)}</li>')
                lst = True
            elif k == 'tab':
                c = [x.strip() for x in v.split('|')]
                tag = 'th' if not c[0] else 'td'
                out.append(('' if table else '<table>') + '<tr>' + ''.join(f'<{"th" if not i else tag}>{e(x)}</{"th" if not i else tag}>' for i, x in enumerate(c)) + '</tr>')
                table = True
            elif k == 'go': out.append(f'<p>{link(c[0], c[1])}</p>')
            elif k == 'verse':
                out.append('<div class="learnv">' + ''.join(f'<p lang="{l}">{e(x).replace(" / ", "<br>")}</p>' for l, x in zip(('kn', 'sa', 'sa-Latn'), c)) + '</div>')
            elif k == 'ask': out.append(f'<p class="ask"><b>To think about:</b> {e(c[0])}<br><span lang="kn">{e(c[1])}</span></p>')
            elif k == 'alvar':
                assert len(c) == 8 and os.path.isdir(os.path.join(OUT, 'texts', c[3])), (name, n)
                open_, sourced = c[0], False
                out.append(f'<h3>{e(c[0])}</h3><p class="al"><span data-star="{c[4]}"></span> · {e(c[1])}</p><p>{e(c[5])} {link(c[7], "Pasuram " + c[6])}</p><p class="al">Works: {link("read.html#" + c[3], c[2])}</p>')
            elif k == 'src':
                got = [x.strip().partition(' ') for x in v.split(',') if x.strip()]
                bits = []
                for code, _, place in got:
                    if code in codes:
                        used.add(code)
                        bits.append(link(codes[code][1], codes[code][0]) + (', ' + e(place) if place else ''))
                    else:   # a comma within the place of the one before
                        bits[-1] += ', ' + e((code + ' ' + place).strip())
                out.append('<p class="srcs"><b>Source:</b> ' + '; '.join(bits) + '</p>')
                sourced = True
            else:
                raise SystemExit(f'{name} line {n}: {line}')
        assert sourced, f'{name}: no source for "{open_}"'
        shut()
        return '\n'.join(out) + ('</div>' if card else '') + '</section>', ''.join(nav)

    looks = read('tools/site/utsava.html')
    looks = looks[looks.index('<style>') + 7:looks.index('</style>')]
    for f, data in (('achara.html', 'data/achara/achara.txt'), ('dinachari.html', 'data/achara/day.txt'), ('learn.html', 'data/learn/learn.txt')):
        body, nav = page(data)
        write(f, read('tools/site/' + f).replace('/*STYLE*/', looks).replace('<!--NAV-->', nav).replace('<!--BODY-->', body))
    assert used == set(codes), set(codes) - used
    # links into the texts must open on a verse that is there
    for f in ('achara.html', 'dinachari.html', 'learn.html'):
        for doc in re.findall(r'href="read\.html#([^"/]+)', read('preview/' + f)):
            assert os.path.isdir(os.path.join(OUT, 'texts', doc)), (f, doc)


def bhajans(works, lists):
    """One text for each song of data/bhajans, and their list; the home page groups them by BHAJAN_GROUPS."""
    V, groups = bhajan_pages.videos(ROOT), {}
    for s in bhajan_pages.songs(ROOT):
        id = 'bhajan-' + s['slug']
        w = None if s['site'] else bhajan_pages.words(ROOT, s['slug'])
        body = bhajan_pages.page(s, V.get(s['slug'], []), w, lambda d: d in DOCS)
        put(id, 'tx', s['title'], [(s['title'], dict(html=body), 0)], dict(note='', foot=''), count='lines', bh=1)
        what = ' · '.join(x for x in (s['composer'], s['language']) if x) + '.'
        works[id] = dict(h=s['kn'], kn=s['kn'], en=s['title'], what=what, group='Bhajans', docs=[[id, '']])
        groups.setdefault(s['group'], []).append(id)
    lists['bhajans'] = dict(name='Bhajans', items=[i for g, _ in bhajan_pages.GROUPS for i in groups.get(g, [])])
    return [[name, groups[g]] for g, name in bhajan_pages.GROUPS if g in groups]


def recitation():
    """data/links/sundara-recitation.txt: the address of the series, and one YouTube video for each sarga."""
    lines = read('data/links/sundara-recitation.txt').splitlines()
    ids = ' '.join(l for l in lines if not l.startswith('#')).split()
    assert len(ids) == len(set(ids)) == 68 and all(re.fullmatch(r'[\w-]{11}', i) for i in ids)
    return next(l[2:] for l in lines if l.startswith('# https:')), ids


def talks(prab):
    """data/meanings/talks.txt as {text: [[from, to, video, speaker, language, what, 1 for a speaker's own channel]]}. The reader shows a
    talk in its place in the text. The series of a text as a whole come from its links."""
    out = {}
    for n, l in enumerate(read('data/meanings/talks.txt').splitlines(), 1):
        if l and l[0] != '#':
            nos, video, who, lang, what = ([x.strip() for x in l.split('|')] + [''])[:5]
            a, b = map(int, nos.split('-'))
            assert a <= b and re.fullmatch(r'[\w-]{11}', video), (n, l)
            id, p = next((id, p) for id, p in prab.items() if p['nos'][0] <= a and b <= p['nos'][1])
            ends = [d[5] for d in p['dec']] + [p['nos'][1] + 1]
            assert not p['dec'] or any(x <= a and b < y for x, y in zip(ends, ends[1:])), ('over the end of a thirumozhi', n, l)
            own = id == 'tiruppaavai' and who in ('Dushyanth Sridhar', 'Velukkudi Krishnan Swami')
            out.setdefault(id, []).append([a, b, video, 'Speaker not named' if who == '?' else who, lang, what, int(own)])
    return out


def groups():
    """data/meanings/groups/TEXT.txt: {text: dict(unit, source, refs, rows=[[from, to, English heading, Kannada heading, English, Kannada]])}.
    Without a "unit" line from and to are pasurams of the work; with "unit Thirumozhi" too; with "unit Sarga" or "Chapter" they
    are the number of that sarga or chapter."""
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'data/meanings/groups/*.txt'))):
        d = out[os.path.basename(f)[:-4]] = dict(unit=None, source=None, refs=[], rows=[])
        for l in open(f, encoding='utf-8').read().splitlines():
            k, _, t = l.partition(' ')
            if k == 'ref': d['refs'].append([x.strip() for x in t.split('|')])
            elif k == 'unit': d['unit'] = t
            elif k == 'source': d['source'] = [x.strip() for x in t.split('|')]
            elif k == 'group':
                nos, en, kn = [x.strip() for x in t.split('|')]
                d['rows'].append([*map(int, nos.split('-')), en, kn, '', ''])
            elif k in ('en', 'kn'): d['rows'][-1][4 if k == 'en' else 5] = t
            else: assert k in ('', '#'), l
        assert all(all(x) for x in d['rows']) and all(b[0] == a[1] + 1 for a, b in zip(d['rows'], d['rows'][1:])), f
    return out


def placed_groups(works, prab):
    """(for the meaning document, for pravachanam.html): the groups with their places. In a text a group stands before a
    verse, or at the head of a part ('#n'); on the page it has its name and opens where it begins."""
    sums, page = {}, groups()
    for w, g in page.items():
        unit, rows = g['unit'], []
        for row in g['rows']:
            a, b = row[:2]
            if not unit:
                rows.append([str(a), str(b), *row[2:]])
            elif unit == 'Thirumozhi':
                dec = next(x for x in prab[w]['dec'] if x[5] - prab[w]['nos'][0] + 1 == a)
                doc = next(x[0] for x in works[w]['docs'] if x[0].endswith('.prapatti'))
                rows.append([f'{dec[0]}.1', f'{dec[0]}.{b - a + 1}', *row[2:]])
                row += [f'{unit} {dec[0]}', f'{doc}/{dec[4]}/{dec[0]}.1']
            else:
                n = a + (unit == 'Chapter')       # the Gita has its dhyana verses before chapter 1
                assert DOCS[w]['parts'][n - 1][0] == f'{unit} {a}', (w, a, DOCS[w]['parts'][n - 1][0])
                rows.append([f'#{n}', '', *row[2:]])
                row += [f'{unit} {a}', f'{w}/{n}']
        sums[w] = dict(by='Written by AI in our own words and checked against: ' + '; '.join(r[0] for r in g['refs']) + '. Not checked by a scholar.', rows=rows)
    return sums, page


def pravachanam_page(placed):
    """pravachanam.html: summaries, talks and written meanings by the groups of the site, with the looks of the parayana page."""
    p, page = read('tools/site/parayana.html'), read('tools/site/pravachanam.html')
    assert page.count('/*STYLE*/') == page.count('/*DATA*/') == 1
    write('pravachanam.html', page.replace('/*STYLE*/', p[p.index('<style>') + 7:p.index('</style>')]).replace('/*DATA*/', f'const GROUPS={js(placed)};'))


def text_links(works):
    """data/links: upanyasams and written meanings by Sri Vaishnava speakers and authors, as [kind, title, by, language, address]."""
    src = os.path.join(ROOT, 'data/links')
    books = json.load(open(os.path.join(src, 'sadagopan.json'), encoding='utf-8'))
    at = None
    for line in open(os.path.join(src, 'links.txt'), encoding='utf-8'):
        k, _, rest = line.strip().partition(' ')
        if k in ('', '#'):
            continue
        if k == '@':
            at = [DOCS[d] for d, _ in works[rest]['docs']]
            continue
        if k == 's':
            by, lang = books[rest]
            by = by.replace('V.Sadagopan', 'V. Sadagopan').replace('V.Sridhar', 'V. Sridhar')
            x = ['PDF', re.sub(r' - (VS|KKST|NS|ASR|VVS)$', '', rest) + ', text with meaning', by + ' · sadagopan.org', lang or '',
                 'https://www.sadagopan.org/ebook/pdf/' + urllib.parse.quote(rest) + '.pdf']
        else:
            url, what, by, lang = [t.strip() for t in rest.split('|')]
            url = {'v': 'https://www.youtube.com/watch?v=', 'r': 'https://www.youtube.com/watch?v=', 'p': 'https://www.youtube.com/playlist?list=', 'w': '', 't': ''}[k] + url
            x = [{'v': 'Video', 'r': 'Recitation', 'p': 'Videos', 'w': 'Page', 't': 'Text'}[k], what, by, lang, url]
        for d in at:
            d.setdefault('links', []).append(x)


def vedic_texts(works):
    """The Vedic texts of prapatti.com, in its order: a page for each text in data/vedic, else its PDF. A few are in the
    stotra lists too, without svara marks: the page made here takes that one's place, so every link has the marks."""
    items = []
    for t in json.load(open(os.path.join(ROOT, 'data/vedic/catalog.json'), encoding='utf-8')):
        slug = t['file']
        src = os.path.join(ROOT, 'data/vedic', slug, 'text.txt')
        if not os.path.exists(src):
            items.append(dict(url=f'https://www.prapatti.com/slokas/sanskrit/{slug}.pdf', en=t['name'], what='Devanagari PDF on prapatti.com'))
            continue
        head, verses = vedic.read(src)
        for v in verses:
            tidy(v)
            v['h2'] = together(v)
        name = vedic.dv(head['name'])
        kn = ''.join(chr(ord(c) + 0x380) if 'ँ' <= c <= '्' or '०' <= c <= '९' else c for c in name)
        info = dict(note='The lines are the printed lines of the source, with their svara marks; the Devanagari and Kannada are written out '
                         'from the transliteration in its English PDF. The print numbers groups of about ten lines; here the '
                         'lines are grouped by mantra, and the printed number stays at the end of its line. The sandhi lines show the words '
                         'without svaras, because each word alone has a different accent. ग्ं is the Yajurveda sound said “gum”. '
                         'The meanings were written by Claude and are not reviewed by a scholar; svaras are best learnt from a teacher.',
                    foot=f'Text: <a href="{html.escape(head["pdf"])}" target="_blank" rel="noopener">prapatti.com PDF</a>, prepared by Sunder Kidambi.')
        labels = head['parts'] or [head['title']]
        parts = []
        for i, label in enumerate(labels):
            vs = [{k: x for k, x in v.items() if k != 'pt'} for v in verses if v['pt'] == i]
            parts.append((label, dict(n=i + 1, name=name, verses=vs), sum(v['vn'] != '' for v in vs)))
        sk_words(slug, [s for _, s, _ in parts])
        unit = 'Anuvaka' if any('Anuvaka' in label for label in labels) else 'Part'
        put(slug, 'sk', f'{name} · {kn}', parts, info, head['sub'], unit=unit, count='mantras', prose=True, verse='Mantra', hy=True,
            numbered=False, bare=False, nasal=False, tamil=False, words=False, col=False, dot=False, first=1, svara=True)
        works[slug] = dict(h=name, kn=kn, en=head['title'], what=head['what'], group='Vedic texts', docs=[[slug, '']])
        items.append(slug)
    return dict(name='Vedic texts', items=items)


JOINED = []


def epic_deva(t):
    """stotra.deva for an epic's words, which may have a danda inside a printed line."""
    return '।'.join(stotra.deva(x) for x in t.split('|'))


def epic_verse(n, src, got):
    """One verse of an epic: the print's words (data/epics/*/book.json) with the breaks, split and meanings written for it."""
    danda = {'|': ' ।', '||': ' ॥', '': ''}
    num = f' {str(n).translate(stotra.DIG)} ॥'
    d, e, gaps = [], [], []
    for line in got['lines']:
        body, end = re.match(r'(.*?)\s*(,|\|\||\|)?$', line).groups()
        parts = [body] if 'prose' in src else body.split('/')
        for j, p in enumerate(parts):
            chunk = epic_deva(epic.clean(p.strip().replace('_', ' ')))
            last = j == len(parts) - 1
            mark = end or ''
            d.append(chunk + (danda.get(mark, mark) if last else ''))
            e.append(stotra.iast(chunk) + (('' if mark == ',' else ' ') + mark if last and mark else ''))
            gaps.append('1' * chunk.count(' '))
    if 'prose' in src:
        text = epic.clean(re.sub(r'\s*\|+$', '', src['prose']))
        o, s = [epic_deva(text) + ' ॥' + num], [epic_deva(x.strip()) + ' ॥' for x in got['s'].split('//')]
    else:
        o = []
        for half in src['halves']:
            text, end = epic.printed(half)
            o.append(epic_deva(epic.clean(text)) + (' ॥' + num if end == '||' else danda[end]))
        words = got['s'].split('//')
        s = [epic_deva(x.strip()) + (' ॥' if k == len(words) - 1 else ' ।') for k, x in enumerate(words)]
    v = dict(o=o, d=d, e=e, s=s, me=got['me'], mk=got['mk'], vn=n)
    joinmerger.fix_verse(v, JOINED)   # half a consonant left by a merger stays with the chunk before it
    carried.fix(v, iast)
    tidy(v)
    d = v['d']
    if src['h']:
        v['h'] = epic_deva(epic.clean(re.sub(r'\s*\|+$', '', src['h'])))
    if 'prose' in src:
        v.update(pr=1, k=['1' * x.count(' ') for x in d])
    else:
        v['k'] = [''.join('1' if c == ' ' else '0' for c in build.mask(full, mid)) for full, mid in zip(d, middle(v, apart=False))]
    try:
        v['h2'] = together(v)
    except AssertionError:
        PLAIN.append(f'epic verse {n}: {d[0]}')
    return v


def kannada_of(t):
    return ''.join(chr(ord(c) + 0x380) if 'ँ' <= c <= '्' or '०' <= c <= '९' else c for c in t)


def epic_texts(works):
    """The Bhagavad Gita, the Bhagavatam and the Ramayana: every chapter whose splits and meanings are finished."""
    colls = {'ramayana': ['Ramayana', []], 'bhagavatam': ['Bhagavatam', []], 'gita': ['Bhagavad Gita', []]}
    order = ['bhagavad-gita'] + [f'bhagavatam-{i:02}' for i in range(13)] + [f'ramayana-{k}' for k in ('bala', 'ayodhya', 'aranya', 'kishkindha', 'sundara', 'yuddha', 'uttara')]
    for id in order:
        if id == 'ramayana-sundara':
            colls['ramayana'][1].append('sundarakandam')
            continue
        folder = os.path.join(ROOT, 'data/epics', id)
        book = json.load(open(os.path.join(folder, 'book.json'), encoding='utf-8'))
        name = epic_deva(epic.clean(book['title']))
        info = dict(note='The words are those of the prapatti.com edition, letter for letter; the Devanagari and Kannada are written out from '
                         'the transliteration in its English PDF. The chanting breaks, word splits and meanings were written by Claude and '
                         'are not reviewed by a scholar.',
                    foot='Text: prapatti.com, prepared by Sunder Kidambi.')
        parts, total = [], len(book['chapters'])
        for c, chapter in enumerate(book['chapters'], 1):
            path = os.path.join(folder, f'{c:03}.txt')
            if not os.path.exists(path):
                continue
            got = epic.read_out(path)
            vs = [epic_verse(n, src, got[n]) for n, src in enumerate(chapter['verses'], 1)]
            title = epic_deva(epic.clean(chapter['title'].lower())) if book['collection'] != 'gita' or chapter['title'].endswith('dhyāyaḥ') else name
            # the number its verses are cited by: the Gita's dhyanam and mahatmyam are not chapters of it
            number = c if book['collection'] != 'gita' else c - 1 if 1 < c < total else 0
            parts.append((chapter['label'], dict(n=number, name=title, verses=vs), len(vs)))
        if not parts:
            continue
        sk_words(id, [s for _, s, _ in parts])
        have = len(parts)
        what = f'{total} {book["unit"].lower()}s' if have == total else f'{have} of {total} {book["unit"].lower()}s so far'
        put(id, 'sk', f'{name} · {kannada_of(name)}', parts, info, what, unit=book['unit'], count='verses', prose=False,
            verse=book['verse'], hy=True, numbered=True, bare=False, nasal=False, tamil=False, words=False, col=False, dot=False, epic=True)
        works[id] = dict(h=name, kn=kannada_of(name), en=book['en'], what=what, group=colls[book['collection']][0], docs=[[id, '']])
        colls[book['collection']][1].append(id)
    return [[k, label, items] for k, (label, items) in colls.items() if any(i != 'sundarakandam' for i in items)]


def experimental_view():
    """next.html and next-read.html: the start page and the reader with next.css and next.js on top, a layout being tried out.
    Nothing on the site links to them."""
    # the two files are named with their own version, so that a browser never mixes an old one with a new one
    v = hashlib.sha256(b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('next.css', 'next.js'))).hexdigest()[:8]
    for src, out in (('index.html', 'next.html'), ('read.html', 'next-read.html')):
        page = read('tools/site/' + src)
        for old, new in (('</head>', f'<link rel="stylesheet" href="assets/next.css?v={v}">\n</head>'), ('<body>', '<body class="next">'),
                         ('</body>', f'<script src="assets/next.js?v={v}"></script>\n</body>')):
            assert page.count(old) == 1, (src, old)
            page = page.replace(old, new)
        write(out, page)
    for f in ('next.css', 'next.js'):
        shutil.copy(os.path.join(HERE, f), os.path.join(OUT, 'assets', f))


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    # shared fonts, once
    src = read('sundarakandam.html')
    css, seen = [], 0
    for b in re.findall(r'@font-face\s*\{.*?\}', src, re.S):
        fam = re.search(r"font-family:\s*'([^']+)'", b).group(1)
        seen += 1
        name = f"{fam.lower().replace(' ', '-')}-{seen}.woff2"
        data = re.search(r'base64,([^)]+)\)', b).group(1)
        os.makedirs(os.path.join(OUT, 'assets/fonts'), exist_ok=True)
        own = os.path.join(HERE, 'fonts', re.sub(r'-\d+\.woff2$', '.woff2', name))   # the Kannada letters with a lower svara line: svara_font.py
        open(os.path.join(OUT, 'assets/fonts', name), 'wb').write(open(own, 'rb').read() if os.path.exists(own) else base64.b64decode(data))
        v = hashlib.sha256(open(os.path.join(OUT, 'assets/fonts', name), 'rb').read()).hexdigest()[:8]   # so that a changed font is fetched anew
        css.append(re.sub(r'url\([^)]*\)', f'url(fonts/{name}?v={v})', b))
    write('assets/fonts.css', '\n'.join(css) + '\n')
    shutil.copytree(os.path.join(HERE, 'img'), os.path.join(OUT, 'assets/img'), dirs_exist_ok=True)   # free images; sources are named on the page
    for f in ('app.css', 'mylinks.js', 'pan-kn.js', 'common.js', 'letters.js', 'bar.js', 'steps-kn.js', 'space-doc.js', 'meanings.js', 'reader.js', 'home.js', 'almanac.js', 'eclipse.js', 'utsava.js', 'cities.js', 'back.js', 'find.js', 'panel.js', 'qr.js', 'share.js', 'profiles.js', 'taniyan.js', 'bhajan.js', 'site-qr.svg'):
        shutil.copy(os.path.join(HERE, f), os.path.join(OUT, 'assets', f))
    for f in ('index.html', 'read.html', 'parayana.html'):
        if os.path.exists(os.path.join(HERE, f)):
            shutil.copy(os.path.join(HERE, f), os.path.join(OUT, f))
    if os.path.exists(os.path.join(HERE, 'parayana.html')):
        page, (series, rec) = read('tools/site/parayana.html'), recitation()
        assert page.count("const REC=[],REC_ALL='';") == 1
        write('parayana.html', page.replace("const REC=[],REC_ALL='';", f'const REC={js(rec)},REC_ALL={js(series)};'))

    utsava_page()
    experimental_view()

    # the texts on the start page: file, titles, one line about each, group
    start = read('index.html')
    cards, sec = {}, ''
    for t in re.finditer(r'<h2 class="sec">(.*?)</h2>|<a class="card" href="([^"]+)">(.*?)</a>', start, re.S):
        if t.group(1):
            sec = html.unescape(t.group(1)); continue
        f, c = t.group(2), t.group(3)
        g = lambda k: untag(re.search(k, c, re.S).group(1))
        if sec and f != 'naalayiram/index.html':
            cards[f] = dict(h=g(r'<h2>(.*?)</h2>'), kn=g(r'class="kn">(.*?)</p>'), en=g(r'class="en">(.*?)</p>'),
                            what=g(r'class="what">(.*?)</p>'), group=sec)
    works = {}
    for f, c in cards.items():
        id = f[:-5]
        h = read(f)
        if 'const SARGAS=' in h: sk_page(f, id)
        elif 'const DATA=' in h: tv_page(f, id)
        else: tx_page(f, id)
        works[id] = dict(c, docs=[[id, 'Word by word' if DOCS[id]['f'] == 'tv' else '']])

    # Naalaayiram: join each work's two versions, and the page with word meanings, into one entry
    nl = read('naalayiram/index.html')
    same = {'tiruppallaandu': 'thiruppallaandu', 'tiruppalliyezhuchchi': 'thiruppalliyezhuchi',
            'kanninun-siruththaambu': 'kanninun-siruththambu'}
    used, order, sec = set(), [], ''
    for t in re.finditer(r'<h2>(.*?)</h2>|<li>(.*?)</li>', nl, re.S):
        if t.group(1):
            sec = untag(t.group(1)); continue
        c = t.group(2)
        name = untag(re.search(r'<b>(.*?)</b>', c).group(1))
        line = untag(re.search(r'<span>(.*?)</span>', c, re.S).group(1))
        files = re.findall(r'href="([^"]+)"', c)
        used.update(files)
        base = re.sub(r'-(acharya|prapatti)(-\d+)?\.html$', '', files[0])
        docs = []
        for ver, label in (('acharya', 'acharya.org'), ('prapatti', 'prapatti.com')):
            fs = ['naalayiram/' + f for f in files if f'-{ver}' in f]
            if fs:
                words = WORDS.get(same.get(base, base), {})
                name = re.sub(r'-(acharya|prapatti)(-\d+)?\.html$', '', files[0])
                words = nl_words(same.get(base, base), name, ['naalayiram/' + f for f in files if '-prapatti' in f]) | words
                nl_page(fs, f'{base}.{ver}', words, inner(same.get(base, base)))
                docs.append([f'{base}.{ver}', label])
        id = same.get(base, base)
        kn, _, ta = name.partition(' · ')
        en, _, rest = line.partition(' · ')
        w = works.get(id) or dict(h=ta, kn=kn, en=en, docs=[])
        w['en'] = re.sub(r' \d+\.\d+–\d+\.\d+$', '', w['en'])
        w.update(h=kn, kn=ta, group='Divya Prabandham', sec=sec, what=rest, docs=w['docs'] + docs)
        works.pop(id, None); works[id] = w; order.append(id)
    built = {os.path.basename(p) for p in os.listdir(os.path.join(ROOT, 'naalayiram')) if p.endswith('.html')} - {'index.html'}
    assert used == built, built ^ used

    L = index_lists()
    ids = lambda name: [os.path.basename(r[1])[:-5] for r in L[name]]
    coll = [['sundara', 'Sundara Kandam', ids('SUNDARA')], ['dhanur', 'Dhanur Masam', ids('DHANUR')],
            ['hanuman', 'Hanuman', ids('HANUMAN')], ['desika', 'Swami Desika', ids('DESIKA')],
            ['prabandham', 'Divya Prabandham', order + [i for i, w in works.items() if w['group'] == 'Divya Prabandham' and i not in order]]]
    own = set(works)
    stotras = [i for i, w in works.items() if w['group'] != 'Divya Prabandham' and i not in ids('SUNDARA')]
    lists, heads = stotra_lists(works, own)
    listed = {i for l in lists.values() for i in l['items'] if isinstance(i, str)}
    assert set(stotras) <= listed, set(stotras) - listed
    next(c for c in coll if c[0] == 'prabandham')[2].append(START)
    lists['vedic'] = vedic_texts(works)
    coll += epic_texts(works)
    coll.append(['narayaneeyam', 'Narayaneeyam', [NARAYANIYAM]])
    for c in coll:
        assert all(i in works for i in c[2]), c
    text_links(works)
    bhaj = bhajans(works, lists)
    rec = recitation()[1]
    assert len(DOCS['sundarakandam']['parts']) == len(rec)
    DOCS['sundarakandam']['rec'] = rec
    texts = hashlib.sha256()
    for f in sorted(glob.glob(OUT + '/texts/**/*.js', recursive=True)):
        texts.update(open(f, 'rb').read())
    prab = prabandham_map(works, order)
    adhyayana_page(works, prab)
    write('talks.js', f'const TALKS={js(talks(prab))};\n')
    # the summaries for the meaning document: before the verse a group begins with
    sums, placed = placed_groups(works, prab)
    write('summaries.js', f'const SUMS={js(sums)};\n')
    pravachanam_page(placed)
    write('assets/festivals.js', f'const FEST={js(festivals(works, prab))};\nconst SHR={js(shraddham(works))};\nconst UPA={js(rite(works, "upakarma"))};\nconst SAM={js(rite(works, "samidadhanam"))};\nconst BRY={js(rite(works, "brahmayajna"))};\nconst HOM={js(rite(works, "homam"))};\nconst DAR={js(rite(works, "darbha"))};\nconst ARA={js(rite(works, "aradhanam"))};\nconst PRT={js(rite(works, "pratishtha"))};\nconst SDH={js(rite(works, "sandhya"))};\nconst PRA={js(rite(works, "sankalpa"))};\nconst PDAYS={js(parayana_days())};\n')
    mangalam = mangalams(lists['mangalam']['items'])   # also puts the list itself in this order, each text once
    write('catalog.js', f'const PRAB={js(prab)};\nconst V="{texts.hexdigest()[:8]}";\nconst DOCS={js(DOCS)};\nconst WORKS={js(works)};\nconst COLLECTIONS={js(coll)};\nconst LISTS={js(lists)};\nconst BHAJANS={js(bhaj)};\nconst HEADS={js(heads)};\nconst ASHTO={js(ashtottarams(lists["ashtottaram"]["items"]))};\nconst MANG={js(mangalam)};\nconst NITYA={js(nitya(works, prab))};\n')
    practice_pages()   # after the texts: its links into them are checked
    stamp()
    icons.main()
    size = lambda d: sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(d) for f in fs)
    print(len(works), 'texts,', len(DOCS), 'versions,', sum(len(d['parts']) for d in DOCS.values()), 'parts;',
          round(size(OUT) / 1e6, 1), 'MB; fonts', round(size(os.path.join(OUT, 'assets/fonts')) / 1e6, 2), 'MB')
    print('built again from data/prapatti:', len(AGAIN), 'texts; sound rules in', len(RULED[True]), 'verses, Sanskrit verses in the same texts', len(RULED[False]))
    print('English originals:', dict(english_original.COUNT))
    print('Naalaayiram split lines against the print:', dict(SAME))
    print(f"long e and o in simple English: {LONG['lines']} lines, {len(LONG['plain'])} left plain", LONG['plain'][:4], LONG['tops'], 'letters of the ಟ row; not matched', LONG['odd'].most_common(12))
    print('kinds of breaks not told in', len(UNSURE), 'verses:', ', '.join(sorted(set(UNSURE))))
    print(len(lists), 'lists; no hyphens in', len(PLAIN), 'verses:', ', '.join(PLAIN))
    if STALE: print('word meanings left out, the line has changed:', ', '.join(STALE))


if __name__ == '__main__':
    main()
