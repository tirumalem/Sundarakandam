#!/usr/bin/env python3
"""Rule-based conversion of the Naalaayiram text into every script on the pages.

Everything goes through one "sound form": Roman letters, one letter per Tamil sound
(ISO 15919 style):
    ḻ = ழ   ḷ = ள   ṟ = ற   ṟṟ = ற்ற   ḵ = ஃ   e/ē, o/ō short/long   c = ச (said ch)   s = ச (said s)

From the sound form, fixed tables give:
    devanagari()  Devanagari, with ऴ for ழ and ऱ for ற
    kannada()     easy Kannada (TIRUPPAAVAI-RULES.md): ழ → ಯ (red), ற → ರ (blue), ள → ಳ
    english()     easy English: aa ee oo, th dh, zh (red), r (blue)
    iast()        the sound form itself, for the IAST line
    tamil_join()  the Tamil text of the prapatti.com PDF, with the same word joins

Two readers turn the sources into the sound form:
    from_acharya()   acharya.org letters: A I U E O long, zh L R T D N, th dh, ch s sh, ngg, nj, q = ஃ
    from_prapatti()  prapatti.com IAST: z = ழ, ḻ = ள, ṟ = ற, ṭr = ற்ற

Sanskrit taniyans use sanskrit_*() instead: IAST to Devanagari, then Kannada letter for letter.

Each renderer returns HTML. Colour spans: <span class="zh"> ழ, <span class="r"> ற,
<span class="j"> joined letters. In Kannada and Devanagari a span covers the whole written
syllable (consonants + vowel sign + ಂ), as in tiruppaavai.html."""
import html
import re
from functools import lru_cache

VOW = ['ai', 'au', 'a', 'ā', 'i', 'ī', 'u', 'ū', 'e', 'ē', 'o', 'ō', 'ṛ', 'ṝ', 'ḹ']
CON = ['kh', 'gh', 'ch', 'jh', 'ṭh', 'ḍh', 'th', 'dh', 'ph', 'bh',
       'k', 'g', 'ṅ', 'c', 'j', 'ñ', 'ṭ', 'ḍ', 'ṇ', 't', 'd', 'n', 'p', 'b', 'm',
       'y', 'r', 'l', 'v', 'ḻ', 'ḷ', 'ṟ', 'ś', 'ṣ', 's', 'h']
MARK = ['ṃ', 'ḥ', 'ḵ']                  # ḵ = ஃ (aaytham): ಃ, ः, h
_TOK = sorted(VOW + CON + MARK, key=len, reverse=True)


def tokens(word, sanskrit=False):
    """Split one word of the sound form into letters. In Tamil text 'ai' is one vowel.
    A list of letters is taken as it is."""
    if not isinstance(word, str):
        return list(word)
    out, i = [], 0
    toks = _TOK if sanskrit else [t for t in _TOK if len(t) == 1 or t in ('ai', 'au')]
    while i < len(word):
        for t in toks:
            if word.startswith(t, i):
                out.append(t)
                i += len(t)
                break
        else:
            out.append(word[i])           # punctuation and anything unknown
            i += 1
    return out


# ---------------------------------------------------------------- readers

_AC = [('ngg', 'ṅg'), ('ngk', 'ṅk'), ('nj', 'ñ'), ('zh', 'ḻ'), ('Sh', 'ṣ'), ('sh', 'ś'), ('ch', 'c'),
       ('th', 't'), ('dh', 'd'), ('RR', 'ṟṟ'), ('aa', 'ā'), ('ii', 'ī'), ('uu', 'ū'),
       ('A', 'ā'), ('I', 'ī'), ('U', 'ū'), ('E', 'ē'), ('O', 'ō'),
       ('R', 'ṟ'), ('L', 'ḷ'), ('T', 'ṭ'), ('D', 'ḍ'), ('N', 'ṇ')]


def from_acharya(s):
    """acharya.org letters -> sound form. Break marks (* ** -) are dropped."""
    s = re.sub(r'(^|\s)(\*\*?|-)(?=\s|$)', ' ', s)
    s = s.replace('(', '').replace(')', '')       # aNanggE(y): an optional y
    for a, b in _AC:
        s = s.replace(a, b)
    s = s.replace('q', 'ḵ').replace('z', 'ḻ')      # q = ஃ; a lone z is a misprint of zh
    # a doubled ச is said chch, so its second half is ch too: sinaththuch serunar -> sinattuc cerunar
    return re.sub(r'c [sś](?=[aāiīuūeēoō])', 'c c', ' '.join(s.split()))


def from_prapatti(s):
    """prapatti.com IAST -> sound form."""
    s = s.replace('ḻ', 'ḷ').replace('z', 'ḻ').replace('ṭr', 'ṟṟ')
    return ' '.join(s.replace('‡', '').split())


# ---------------------------------------------------------------- joining (TIRUPPAAVAI-RULES §2)

DOUBLE = re.compile(r'^(kk|cc|tt|pp|ṭṭ|ṟṟ|ññ|ṅṅ)')


def join_words(text):
    """[(word, joined)] where joined = this word is said together with the word before it: 'j' where it starts with a
    doubled consonant (mārgaḻi ttiṅgaḷ), 'u' where the u before it drops (maiyiṭṭu +eḻudōm, see join_dropped_u)."""
    out = []
    for w in text.split():
        if w[0] == '+':
            out.append((w[1:], 'u'))
            continue
        joined = bool(out) and bool(DOUBLE.match(w)) and out[-1][0][-1:].isalpha() and 'j'
        out.append((w, joined))
    return out


# ---------------------------------------------------------------- syllables

NASAL_BEFORE = {'ṅ': 'kg', 'ñ': 'cjś', 'ṇ': 'ṭḍ', 'n': 'td', 'm': 'pb'}


def syllables(toks):
    """Group letters into written syllables: [(letters, vowel or None, anusvara?)].
    A nasal before a stop of its own class, and m at the end of a word, become ಂ / ं and
    are kept on the syllable before them (ತಿಂ, ನಂ)."""
    syl, cons, i = [], [], 0
    while i < len(toks):
        t = toks[i]
        nxt = toks[i + 1] if i + 1 < len(toks) else ''
        if t in CON or t == 'RR':
            anus = (t in NASAL_BEFORE and nxt and nxt in NASAL_BEFORE[t] and
                    not (t == 'n' and cons == [] and not syl)) or (t == 'm' and nxt == '' and syl)
            if anus and syl:
                if cons:                      # a cluster before the nasal stays on the last syllable
                    syl.append((cons, None, True))
                    cons = []
                else:
                    c, v, a = syl[-1]
                    syl[-1] = (c, v, True)
                i += 1
                continue
            cons.append(t)
        elif t in VOW:
            syl.append((cons, t, False))
            cons = []
        elif t in MARK:
            syl.append(([], t, False))
        else:
            if cons:
                syl.append((cons, None, False))
                cons = []
            syl.append(([t], 'punct', False))
        i += 1
    if cons:
        syl.append((cons, None, False))
    return syl


# ---------------------------------------------------------------- Indic scripts

KN = {'ind': dict(zip(['a', 'ā', 'i', 'ī', 'u', 'ū', 'e', 'ē', 'ai', 'o', 'ō', 'au', 'ṛ', 'ṝ', 'ḹ'],
                      'ಅ ಆ ಇ ಈ ಉ ಊ ಎ ಏ ಐ ಒ ಓ ಔ ಋ ೠ ಌ'.split())),
      'sign': dict(zip(['a', 'ā', 'i', 'ī', 'u', 'ū', 'e', 'ē', 'ai', 'o', 'ō', 'au', 'ṛ', 'ṝ', 'ḹ'],
                       ['', 'ಾ', 'ಿ', 'ೀ', 'ು', 'ೂ', 'ೆ', 'ೇ', 'ೈ', 'ೊ', 'ೋ', 'ೌ', 'ೃ', 'ೄ', 'ೢ'])),
      'con': dict(zip(CON, 'ಖ ಘ ಛ ಝ ಠ ಢ ಥ ಧ ಫ ಭ ಕ ಗ ಙ ಚ ಜ ಞ ಟ ಡ ಣ ತ ದ ನ ಪ ಬ ಮ ಯ ರ ಲ ವ ಯ ಳ ರ ಶ ಷ ಸ ಹ'.split())),
      'virama': '್', 'anus': 'ಂ', 'visarga': 'ಃ', 'rr': 'ಟ್ರ'}
DV = {'ind': dict(zip(KN['ind'], 'अ आ इ ई उ ऊ ऎ ए ऐ ऒ ओ औ ऋ ॠ ऌ'.split())),
      'sign': dict(zip(KN['sign'], ['', 'ा', 'ि', 'ी', 'ु', 'ू', 'ॆ', 'े', 'ै', 'ॊ', 'ो', 'ौ', 'ृ', 'ॄ', 'ॢ'])),
      'con': dict(zip(CON, 'ख घ छ झ ठ ढ थ ध फ भ क ग ङ च ज ञ ट ड ण त द न प ब म य र ल व ऴ ळ ऱ श ष स ह'.split())),
      'virama': '्', 'anus': 'ं', 'visarga': 'ः', 'rr': 'ट्र'}
DV_SA = dict(DV, sign=dict(DV['sign'], e='े', o='ो'), ind=dict(DV['ind'], e='ए', o='ओ'))


def _indic(word, T, tamil=True):
    """One word of the sound form -> [(text, colour class or '')] in Kannada or Devanagari."""
    toks = tokens(word, sanskrit=not tamil)
    if tamil:                                   # ற்ற is said "ttr": ಟ್ರ / ट्र, as prapatti.com writes ṭr
        merged, i = [], 0
        while i < len(toks):
            if toks[i] == 'ṟ' and i + 1 < len(toks) and toks[i + 1] == 'ṟ':
                merged.append('RR')
                i += 2
            else:
                merged.append(toks[i])
                i += 1
        toks = merged
    out = []
    for cons, v, anus in syllables([t for t in toks]):
        if v == 'punct':
            out.append((cons[0], ''))
            continue
        if v in MARK:
            out.append((T['anus'] if v == 'ṃ' else T['visarga'], ''))
            continue
        s, colour = '', ''
        for k, c in enumerate(cons):
            s += T['rr'] if c == 'RR' else T['con'][c]
            if k < len(cons) - 1:
                s += T['virama']
            if tamil and c == 'ḻ':
                colour = colour or 'zh'
            if tamil and c == 'ṟ':
                colour = colour or 'r'
        if v is None:
            s += T['virama'] if cons else ''
        elif cons:
            s += T['sign'][v]
        else:
            s += T['ind'][v]
        if anus:
            s += T['anus']
        out.append((s, colour))
    return out


def _wrap(text, cls):
    t = html.escape(text, quote=False)
    return f'<span class="{cls}">{t}</span>' if cls else t


def _chains(words):
    """[(word, joined, said)]: said = the whole word as it is said, at the last word of a row of words joined by dropping
    a u: maiyiṭṭu +eḻudōm, maiyiṭṭeḻudōm."""
    out, whole = [], ''
    for i, (w, joined) in enumerate(words):
        whole = whole[:-1] + w if joined == 'u' else w
        last = joined == 'u' and not (i + 1 < len(words) and words[i + 1][1] == 'u')
        out.append((w, joined, re.sub(r'\W+$', '', whole) if last else ''))
    return out


def _said(x, at=()):
    """The place of the whole word after the words it is made of; build_site.py writes it there in parentheses:
    ಮೈಯಿಟ್ಟು-ಎಯುದೋಂ (ಮೈಯಿಟ್ಟೆಯುದೋಂ). at: where the English word has an r for ற."""
    more = f' data-r="{",".join(map(str, at))}"' if at else ''
    return f'<span class="uj" data-j="{html.escape(x)}"{more}></span>' if x else ''


def _said_english(said):
    x, at = '', []
    for t, c in _english_word(said)[0]:
        if c == 'r': at.append(len(x))
        x += t
    return _said(x, at)


def _render_indic(text, T, join):
    words = join_words(text) if join else [(w, False) for w in text.split()]
    parts = []
    for w, joined, said in _chains(words):
        pieces = _indic(w, T)
        if joined:                               # the first written syllable of a joined word is green
            pieces[0] = (pieces[0][0], 'j' if joined == 'j' else 'sj')
        h = ''.join(_wrap(t, c) for t, c in _merge(pieces)) + _said(''.join(t for t, _ in _indic(said, T)))
        if joined:
            parts[-1] += ' ' + h              # it stays a word of its own, as printed: ಮಾರ್ಗಯಿ ತ್ತಿಂಗಳ್
        else:
            parts.append(h)
    return ' '.join(parts)


def _merge(pieces):
    out = []
    for t, c in pieces:
        if out and out[-1][1] == c:
            out[-1] = (out[-1][0] + t, c)
        else:
            out.append((t, c))
    return out


def kannada(text, join=False):
    return _render_indic(text, KN, join)


def devanagari(text, join=False):
    return _render_indic(text, DV, join)


# ---------------------------------------------------------------- easy English (TIRUPPAAVAI-RULES §3)

EN_V = {'a': 'a', 'ā': 'aa', 'i': 'i', 'ī': 'ee', 'u': 'u', 'ū': 'oo', 'e': 'e', 'ē': 'e',
        'ai': 'ai', 'o': 'o', 'ō': 'o', 'au': 'au', 'ṛ': 'ru'}
EN_C = {'k': 'k', 'g': 'g', 'c': 'ch', 'j': 'j', 'ṭ': 't', 'ḍ': 'd', 'ṇ': 'n', 't': 'th', 'd': 'dh',
        'n': 'n', 'p': 'p', 'b': 'b', 'm': 'm', 'y': 'y', 'r': 'r', 'l': 'l', 'v': 'v', 'ḷ': 'l',
        'ś': 's', 'ṣ': 'sh', 's': 's', 'h': 'h', 'ḻ': 'zh', 'ṟ': 'r', 'ch': 'chh', 'ṭh': 'th', 'ḍh': 'dh', 'ṝ': 'ru'}


def _english_word(word):
    toks = tokens(word)
    out = []                                     # [(text, class)]
    i = 0
    while i < len(toks):
        t = toks[i]
        prv = toks[i - 1] if i else ''
        nxt = toks[i + 1] if i + 1 < len(toks) else ''
        if t in EN_V:
            out.append((EN_V[t], ''))
        elif t == 'ṟ' and nxt == 'ṟ':            # ற்ற -> tr
            out.append(('tr', ''))
            i += 2
            continue
        elif t == 't' and nxt in ('t', 'th'):            # tt -> tth (the second t is the soft th)
            out.append(('t', ''))
        elif t == 'c' and nxt in ('c', 'ch'):            # cc -> cch
            out.append(('c', ''))
        elif t == 'ṅ':
            out.append(('n' if nxt in ('k', 'g') else 'ng', ''))
        elif t == 'ñ':
            out.append(('n' if nxt in ('c', 'j') else 'nj', ''))
        elif t in EN_C:
            out.append((EN_C[t], 'zh' if t == 'ḻ' else 'r' if t == 'ṟ' else ''))
        elif t in MARK:
            out.append(('m' if t == 'ṃ' else 'h', ''))
        else:
            out.append((t, ''))
        i += 1
    return out, toks


def english(text, join=False):
    words = join_words(text) if join else [(w, False) for w in text.split()]
    parts = []
    for w, joined, said in _chains(words):
        pieces, toks = _english_word(w)
        if joined:                               # green over the doubled consonant: tth, pp, cch, kk
            n = 2 if joined == 'j' else 1
            pieces = [(''.join(t for t, _ in pieces[:n]), 'j' if joined == 'j' else 'sj')] + pieces[n:]
        h = ''.join(_wrap(t, c) for t, c in _merge(pieces)) + _said_english(said)
        if joined:
            parts[-1] += ' ' + h              # it stays a word of its own, as printed: ಮಾರ್ಗಯಿ ತ್ತಿಂಗಳ್
        else:
            parts.append(h)
    return ' '.join(parts)


def iast(text, join=False):
    if not join:
        return html.escape(text, quote=False)
    parts = []
    for w, joined, said in _chains(join_words(text)):
        if joined:
            d = DOUBLE.match(w).group() if joined == 'j' else tokens(w)[0]
            parts[-1] += ' ' + _wrap(d, 'j' if joined == 'j' else 'sj') + html.escape(w[len(d):]) + _said(said)
        else:
            parts.append(html.escape(w))
    return ' '.join(parts)


# ---------------------------------------------------------------- Tamil (the prapatti.com Tamil text)

TA_CON = 'கஙசஞடணதநபமயரலவழளறனஜஷஸஹஶ'
TA_SIGN = 'ாிீுூெேைொோௌ'


def tamil_join(text, join=True):
    """The two words of a doubled consonant (மார்கழித் திங்கள்) stay apart as printed; its first half is green:
    மார்கழி<த்> திங்கள்."""
    words = []                                   # each: list of (text, class)
    for w in text.split():
        prev = words[-1][-1][0] if words else ''
        if join and len(prev) >= 2 and prev[-1] == '்' and prev[-2] in 'கசதபடற' and w[0] == prev[-2]:
            words[-1][-1] = (prev[:-2], words[-1][-1][1])
            words[-1].append((prev[-2:], 'j'))
        words.append([(w, '')])
    return ' '.join(''.join(_wrap(t, c) for t, c in ws if t) for ws in words)


# ---------------------------------------------------------------- Tamil from the sound form (variants)

TA_V_IND = dict(zip(['a', 'ā', 'i', 'ī', 'u', 'ū', 'e', 'ē', 'ai', 'o', 'ō', 'au'], 'அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ'.split()))
TA_V_SIGN = dict(zip(TA_V_IND, ['', 'ா', 'ி', 'ீ', 'ு', 'ூ', 'ெ', 'ே', 'ை', 'ொ', 'ோ', 'ௌ']))
TA_C = {'k': 'க', 'g': 'க', 'ṅ': 'ங', 'c': 'ச', 's': 'ச', 'ś': 'ச', 'j': 'ஜ', 'ñ': 'ஞ', 'ṭ': 'ட', 'ḍ': 'ட',
        'ṇ': 'ண', 't': 'த', 'd': 'த', 'p': 'ப', 'b': 'ப', 'm': 'ம', 'y': 'ய', 'r': 'ர', 'l': 'ல',
        'v': 'வ', 'ḻ': 'ழ', 'ḷ': 'ள', 'ṟ': 'ற', 'ṣ': 'ஷ', 'h': 'ஹ'}


def tamil_from_sound(text):
    """Sound form -> Tamil letters. ந at the start of a word and before த, else ன."""
    out = []
    for w in text.split():
        toks = tokens(w)
        s = ''
        for i, t in enumerate(toks):
            nxt = toks[i + 1] if i + 1 < len(toks) else ''
            if t in TA_V_IND:
                s += TA_V_IND[t] if i == 0 or toks[i - 1] not in TA_C and toks[i - 1] != 'n' else TA_V_SIGN[t]
            elif t == 'n':
                s += ('ந' if i == 0 or nxt in ('t', 'd') else 'ன')
                s += '' if nxt in TA_V_IND else '்'
            elif t == 'j' and i and toks[i - 1] == 'ñ':
                s += 'ச' + ('' if nxt in TA_V_IND else '்')
            elif t in TA_C:
                s += TA_C[t] + ('' if nxt in TA_V_IND else '்')
            elif t == 'ḵ':
                s += 'ஃ'
            else:
                s += t
        out.append(s)
    return ' '.join(out)


# ---------------------------------------------------------------- Sanskrit taniyans

def sanskrit_devanagari(text):
    """IAST (prapatti.com) -> Devanagari. ē/ō are plain e/o in Sanskrit; ’ is the avagraha. ḻ is ळ (nīḻā), never the
    Tamil ழ, which has no letter at its place in Kannada; ḷ is the vowel of kḷpta, written क्लृप्त as in the stotras."""
    text = text.replace('ḷ', 'lṛ').replace('ḻ', 'ḷ')
    text = text.replace('ē', 'e').replace('ō', 'o').replace('’', 'ऽ')
    out = []
    for w in text.split():
        toks = tokens(w, sanskrit=True)
        s = ''
        for i, t in enumerate(toks):
            nxt = toks[i + 1] if i + 1 < len(toks) else ''
            if t in DV_SA['ind']:
                prev = toks[i - 1] if i else ''
                s += DV_SA['sign'][t] if prev in CON else DV_SA['ind'][t]
            elif t in CON:
                s += DV_SA['con'][t] + ('' if nxt in DV_SA['ind'] else '्')
            elif t == 'ṃ':
                s += 'ं'
            elif t == 'ḥ':
                s += 'ः'
            else:
                s += t
        out.append(s)
    return ' '.join(out)


def sanskrit_kannada(text):
    """Letter for letter from the Devanagari, as on the Sundarakandam page."""
    dv = sanskrit_devanagari(text)
    return ''.join(chr(ord(c) + 0x380) if 0x0901 <= ord(c) <= 0x094D or 0x0966 <= ord(c) <= 0x096F else c
                   for c in dv)


def sanskrit_english(text):
    """The Sundarakandam page's simple English, for IAST."""
    t = text.replace('ē', 'e').replace('ō', 'o').replace('’', "'")
    t = re.sub(r'ch|c', lambda m: 'chh' if m.group() == 'ch' else 'ch', t)
    for a, b in [('ā', 'aa'), ('ī', 'ee'), ('ū', 'oo'), ('ṛ', 'ru'), ('ṣ', 'Sh'), ('ś', 'sh'), ('ṃ', 'm'),
                 ('ḥ', 'h'), ('ṭ', 'T'), ('ḍ', 'D'), ('ṇ', 'N'), ('ñ', 'n'), ('ṅ', 'n'), ('ḷ', 'lu'), ('ḻ', 'L')]:
        t = t.replace(a, b)
    return html.escape(t, quote=False)


# ---------------------------------------------------------------- chanting split (Full split)
#
# The Sundarakandam rule: cut long words into chunks without changing any sound; after a vowel
# merger the half consonant stays with the chunk before (वाल्मीकिर् मुनि). Where to cut comes from
# acharya.org, which writes the words apart (vandhu aNaindhAn) while prapatti.com writes them as
# sounded (vandaṇaindān). The two are lined up letter by letter on a rough key (voicing and
# length dropped) and prapatti.com's word is cut where acharya.org starts a new word:
#   vandaṇaindān  -> van daṇaindān        (acharya: vandhu aNaindhAn)
#   nambikkāḷ     -> nambik kāḷ           (acharya: nambikku AL)
#   araṅgattammān -> araṅgat tammān       (acharya: aranggaththu ammAn)
# A cut never falls between a consonant and its vowel, so every script keeps the same letters
# (Sundarakandam: पुन रेव, not पुनर् एव); of a cluster before the vowel, all but the last consonant
# stay with the chunk before.
#   kālaiyam      -> kālai yam            (a glide y / v goes with the chunk after it)
#   mārgaḻi ttiṅgaḷ -> mārgaḻit tiṅgaḷ    (doubled consonant: one half on each side)

_KEY = {'ā': 'a', 'ī': 'i', 'ū': 'u', 'ē': 'e', 'ō': 'o', 'g': 'k', 's': 'c', 'ś': 'c', 'j': 'c', 'ṣ': 'c',
        'ḍ': 'ṭ', 'd': 't', 'b': 'p', 'ñ': 'n', 'ṅ': 'n', 'ṇ': 'n', 'ḷ': 'l', 'ṟ': 'l', 'm': 'n', 'v': 'p'}


def _letters(text):
    """[(token, starts_a_word)] for the letters of a line (punctuation dropped)."""
    out = []
    for w in text.split():
        first = True
        for t in tokens(w):
            if t in VOW or t in CON:
                out.append((t, first))
                first = False
    return out


def full_split(pp, ac):
    """Chunks of the prapatti.com line `pp` (sound form), cut where acharya.org's `ac` (sound form)
    has word breaks. Returns the line with spaces at the chunk breaks; letters are unchanged."""
    import difflib
    words = pp.split()
    # own breaks, with a doubled consonant at a word start split between the two words
    toks, brk = [], set()
    for w in words:
        t = tokens(w)
        start = len(toks)
        if len(t) > 2 and t[0] == t[1] and t[0] in CON and toks:
            toks.append(t[0])                      # first half goes onto the word before
            start = len(toks)
            t = t[1:]
        if toks:
            brk.add(start)
        toks += t
    letter_ix = [i for i, t in enumerate(toks) if t in VOW or t in CON]
    P = [toks[i] for i in letter_ix]
    A = _letters(ac)
    sm = difflib.SequenceMatcher(None, [_KEY.get(t, t) for t in P], [_KEY.get(t, t) for t, _ in A], autojunk=False)
    amap = {}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal' or (op == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                amap[i1 + k] = j1 + k
    a_start = {j for j, (_, s) in enumerate(A) if s}
    prev = None                                     # last P letter that lined up
    for i in range(len(P)):
        if i not in amap:
            continue
        j = amap[i]
        starts = [x for x in range(amap[prev] + 1, j + 1) if x in a_start] if prev is not None else []
        # a final u that the original drops before a vowel (kīśenṟu + eṅgum, kīśenṟeṅgum): one word, no break inside it
        st = starts[0] if starts and i == prev + 1 else 0
        if st and A[st - 1][0] == 'u' and A[st][0] in VOW and P[prev if amap[prev] == st - 1 else i][0] in VOW \
                and (amap[prev], j) in ((st - 2, st), (st - 1, st + 1)):
            starts = starts[1:]
        if starts:
            cut = letter_ix[prev + 1]               # inserted letters (a glide) go with the next chunk
            if toks[cut] in VOW:                    # never cut inside a written letter (पुन रेव):
                k = cut                             # go back over the consonants before the vowel,
                while k > 0 and toks[k - 1] in CON:
                    k -= 1
                if cut - k >= 1:
                    cut = cut - 1                   # and leave all but the last one on the left
            elif cut + 1 < len(toks) and toks[cut + 1] in CON:
                while cut + 1 < len(toks) and toks[cut + 1] in CON:
                    cut += 1                        # a chunk starts with one consonant only (koṇ ḍannam)
            left = [t for t in toks[_last_break(brk, cut):cut]]
            right_has_vowel = any(t in VOW for t in toks[cut:_next_break(brk, cut, len(toks))])
            if any(t in VOW for t in left) and right_has_vowel and toks[cut] != 'ṟ':     # no Tamil word starts with ṟ: ninṟ-
                brk.add(cut)
        prev = i
    out, cur = [], ''
    for i, t in enumerate(toks):
        if i in brk:
            out.append(cur)
            cur = ''
        cur += t
    out.append(cur)
    # punctuation (!, ?) was kept in the tokens, so the chunks carry it
    return ' '.join(x for x in out if x)


def _last_break(brk, i):
    return max([b for b in brk if b < i] or [0])


def _next_break(brk, i, n):
    return min([b for b in brk if b > i] or [n])


def middle_acharya(ac):
    """Middle way for the acharya.org text: acharya.org writes a doubled consonant split across two
    words (mārgaḻit tiṅgaḷ). Write it as prapatti.com does (mārgaḻi ttiṅgaḷ), so that join_words()
    joins it with the green mark, as in TIRUPPAAVAI-RULES §2."""
    ws = ac.split()
    for i in range(1, len(ws)):
        a, b = tokens(ws[i - 1]), tokens(ws[i])
        if len(a) > 1 and a[-1] in 'kcṭtpṟ' and b and b[0] == a[-1] and a[-2] in VOW:
            ws[i - 1], ws[i] = ''.join(a[:-1]), a[-1] + ws[i]
    return ' '.join(ws)


def double_on_second(sound):
    """Full split: a doubled consonant that stands half on each word (tiruk kaṇḍēn, nīrk kaḍal) is written
    whole on the second word, as the printed Kannada has it (tiru kkaṇḍēn, nīr kkaḍal)."""
    ws = sound.split()
    for i in range(1, len(ws)):
        x = ws[i][0]
        first = ws[i - 1].rstrip(x)
        if x in 'kctpṭ' and first != ws[i - 1] and any(t in VOW for t in tokens(first)) and ws[i][1:2] != x:
            ws[i - 1], ws[i] = first, x + ws[i]
    return ' '.join(ws)


@lru_cache(maxsize=None)                       # each line is drawn in four scripts, twice
def like_original(ac, pp):
    """acharya.org's line `ac` with the original's letter for a single ச (ś, s; ch, j) and the original's word spaces (both in
    sound form, `ac` after double_on_second). acharya.org writes s where the original has ś (sinattu, śinattu) and
    joins words the original keeps apart (mākaḍal, mā kaḍal). No other letter changes and no space is taken away."""
    import difflib
    A, P = _letters(ac), _letters(pp)
    key = lambda L: [_KEY.get(t, t) for t, _ in L]
    amap = {}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, key(A), key(P), autojunk=False).get_opcodes():
        if op == 'equal':
            amap.update(zip(range(i1, i2), range(j1, j2)))
    has_vowel = lambda ts: any(t in VOW for t in ts)
    out, n = [], 0
    for w in ac.split():
        toks, parts, cur = tokens(w), [], []
        for k, t in enumerate(toks):
            if t not in VOW and t not in CON:
                cur.append(t)
                continue
            j = amap.get(n)
            if cur and j and P[j][1] and amap.get(n - 1) == j - 1 and has_vowel(cur) and has_vowel(toks[k:]) \
                    and not (t in VOW and cur[-1:] == cur[-2:-1]):     # not inside a doubled letter: ponn āl
                parts.append(''.join(cur))
                cur = []
            lone = t in ('s', 'ś') or t == 'c' and 'c' not in (toks[k - 1] if k else '', *toks[k + 1:k + 2])
            if lone:
                o = P[j][0] if j is not None else ''
                before = j and n and A[n - 1][0] == P[j - 1][0]         # iḷañ jiṅgam, but āśagam śeyyan
                t = o if o in ('s', 'ś') or t != 'c' and o in ('c', 'j') and before else 'c' if t == 'c' else 'ś'
            cur.append(t)
            n += 1
        out += parts + [''.join(cur)]
    return ' '.join(out)


@lru_cache(maxsize=None)
def join_dropped_u(ac, pp, apart=False):
    """acharya.org writes words apart that are chanted as one: a final u is dropped before a vowel (kīśenṟu eṅgum is said
    kīśenṟeṅgum). Where the original `pp` has the vowel right after that consonant, inside a word, `ac` is written so
    too. Where the original says both vowels, or starts a new word, the two words stay apart. Both in sound form.
    apart: the two stay two words, the second marked with + (kīśenṟu +eṅgum), for the Full split."""
    import difflib
    A, P = _letters(ac), _letters(pp)
    key = lambda L: [_KEY.get(t, t) for t, _ in L]
    ka, kp = key(A), key(P)
    amap = {}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ka, kp, autojunk=False).get_opcodes():
        if op == 'equal':
            amap.update(zip(range(i1, i2), range(j1, j2)))
    def seen(n):
        """The joined letters stand in the original, the ones with the u do not (for repeated words, uraittu uraittu,
        where the lining up can go astray)."""
        a, b = ka[max(0, n - 4):n - 1], ka[n:n + 3]
        find = lambda s: [i for i in range(len(kp) - len(s) + 1) if kp[i:i + len(s)] == s]
        if len(a) > 1 and len(b) > 1 and not find(a[-2:] + ['u'] + b[:2]) and any(not P[i + len(a)][1] for i in find(a + b)):
            return True
        if len(a) > 2 and len(b) > 1 and not find(a[-2:] + ['u'] + b[:2]) and \
                any(not P[i + 3][1] and not P[i + 4][1] for i in find(a + b[:2])):      # vandu unnaḍi, vandun aḍi
            return True
        a, b = a[-1:], ka[n:n + 4]                  # pārttaṟku aruḷ, pārttarkkaruḷ: the letters before differ in spelling
        return len(b) == 4 and not find(a + ['u'] + b[:3]) and any(not P[i + 1][1] for i in find(a + b))

    out, n = [], 0                                  # n: the letters before this word
    for w in ac.split():
        if out and out[-1][-1:] == 'u' and n > 1 and A[n][0] in VOW and A[n - 2][0] in CON:
            # by the consonant before the u and the letter after the vowel: of two u's either may have been matched
            x, y = amap.get(n - 2), amap.get(n + 1)
            if x is not None and x + 1 < len(P) and kp[x + 1] == ka[n] and not P[x + 1][1] \
                    and (y == x + 2 or y is None and amap.get(n) == x + 1) or seen(n):
                if apart:
                    out.append('+' + w)
                else:
                    out[-1] = out[-1][:-1] + w
                n += len(_letters(w))
                continue
        out.append(w)
        n += len(_letters(w))
    return ' '.join(out)


def tamil_split(sound, ta):
    """Tamil letters for a split line: made from the sound form, then ந/ன, grantha letters and
    anything else that differs taken from prapatti.com's Tamil `ta`. Returns None if the letters do
    not come out exactly the same as `ta` (then the page keeps `ta` as it is)."""
    made = tamil_from_sound(sound)
    want = ta.replace(' ', '')
    # the Tamil prints the first half of a doubled consonant at the end of the line before (பாவைக்குச்)
    if len(want) >= 2 and want[-1] == '்' and not made.endswith(want[-2:]):
        made += want[-2:]
    if made.replace(' ', '') == want:
        return made
    # copy letters across where only the letter differs (ந/ன, ச/ஶ/ஸ/ஜ ...): same length outside spaces
    m = list(made)
    k = 0
    for i, ch in enumerate(m):
        if ch == ' ':
            continue
        if k >= len(want):
            return None
        m[i] = want[k]
        k += 1
    res = ''.join(m)
    return res if k == len(want) and res.replace(' ', '') == want and _close(made, res) else None


def _close(a, b):
    """True if a and b differ only in consonant letters of the same kind (never in vowels or length)."""
    groups = ['நன', 'சஶஸஜஷ', 'கஹ', 'டட']
    for x, y in zip(a, b):
        if x == y:
            continue
        if not any(x in g and y in g for g in groups):
            return False
    return True
