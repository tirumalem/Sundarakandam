# How to reproduce the Naalaayiram reading pages

This guide explains how the Naalaayira Divya Prabandham pages are made, and how to add the next work.
Python rules in `tools/naalayiram/` do all the work. Only two things are typed by hand: the list of
two readings (`naalayiram/variants.json`) and a few fixes to typos in the source (`AC_FIXES` in
`extract.py`). **All 24 works, 4,000 pāsurams, are converted, each with a verse meaning in English and Kannada** (section 9).

Also read [`TIRUPPAAVAI-RULES.md`](TIRUPPAAVAI-RULES.md). The easy Kannada and easy English follow it.

## 1. What you get

Each work gets two pages in the Sundarakandam reading format. The three big works (Periyaazhvaar
Thirumozhi, Periya Thirumozhi, Thiruvaaymozhi) get one page per paththu, with links between the parts. Both have the red header, the Go to bar, text size, light or dark, colours on or off, Print and Download page.

| Page | Text | Scripts |
|---|---|---|
| `naalayiram/<work>-acharya.html` (big works: `<work>-acharya-<paththu>.html`) | acharya.org (TCA Venkatesan) | Devanagari, Kannada, English (IAST, hidden at first), English (simple) |
| `naalayiram/<work>-prapatti.html` (big works: `<work>-prapatti-<paththu>.html`) | prapatti.com (Sunder Kidāmbi) | Tamil, Kannada, English. No Devanagari. |

There is also `naalayiram/index.html`. It lists every work in `naalayiram/works.json` under its
Aayiram, with the range of Naalaayiram numbers and links to both versions (to each paththu for the
big works). The start page (`index.html`) has a card that links to it.

Works with decads (Thirumozhi, Thiruvaaymozhi) have a heading for each decad (`1.1 · Tamil ·
Kannada · English`) and number each pāsuram as decad and verse (`1.1.1`), with the Naalaayiram
number beside it. The Go to menu lists the decads.

Each page has a **Full split / Middle way** switch, as on the Sundarakandam page:

- **Full split** (the default): long words are cut into chunks so they are easy to read. The cuts
  fall where acharya.org has a word break.
- **Middle way**: the words as the site writes them. A word that starts with a doubled consonant
  (kk, cc, tt, pp…) is joined to the word before, with the joined letters in green.

Both pages take the chanting lines and the half-verse gap from acharya.org (its `*` and `**`
marks). Where acharya.org breaks a line in two and prapatti.com does not, prapatti.com's line is cut
at the same place (section 6). The **chanted-twice** mark is each site's own: the acharya.org page
uses acharya.org's `**`, the prapatti.com page uses prapatti.com's `‡`. The two sites disagree on
some pāsurams, so check.py notes these.

Each page shows its own site's taniyans. The counts agree except in Periya Thirumozhi (4 on
acharya.org, 5 on prapatti.com) and Raamaanusa Nootrandhaadhi (3 and 4).

Under each pāsuram there is its verse meaning in English and in Kannada, with switches to hide them (section 9).

## 2. The rules

`tools/naalayiram/convert.py` holds all of them. Every script on a page is made from one **sound
form** of the line, so Kannada, English, Devanagari and Tamil always say the same sounds.

**Reading the sources**

| Source | Letters | Sound form |
|---|---|---|
| prapatti.com Roman | z = ழ, ḻ = ள, ṟ = ற, ṭr = ற்ற | ḻ, ḷ, ṟ, ṟṟ |
| acharya.org English | Long vowels A I U E O; zh, L, R, T, D, N; soft th dh; ch, s, sh; ngg/ngk = ṅ; nj = ñ; RR = ற்ற | Same letters as above |

**Easy Kannada** (from TIRUPPAAVAI-RULES.md):

- ழ → ಯ in red.
- ற → ರ in blue; ன்ற → ನ್ರ; ற்ற → ಟ್ರ.
- ள → ಳ.
- A nasal before a stop of its own class, and an m at the end of a word, become ಂ.
- A colour covers the whole written letter (ಪೇ**ಯ್ವಾ**ಯ್).

**Easy English**:

- Vowels: aa ee oo, e o.
- Consonants: th dh for soft t d; t d for hard ṭ ḍ; ch (cc → cch, tt → tth); s, n, l.
- zh in red, r in blue; ṟṟ → tr.

**Full split** (`full_split`, the same rule as the Sundarakandam page):

1. Line up the prapatti.com letters with the acharya.org words, and cut where acharya.org starts a word.
2. Never change a letter. A cut never falls inside a written letter, so the consonant before a vowel
   goes with that vowel: `van daṇaindān` (like पुन रेव, not पुनर् एव).
3. When several consonants come before a vowel, all but the last stay on the left (`virin doḻugina`).
   A chunk starts with at most one consonant.
4. A doubled consonant is shared half and half: `viḍattinuk kanuṅgi`, `mārgaḻit tiṅgaḷ`.

The Tamil Full split is rebuilt from the sound form and compared letter by letter with the
prapatti.com Tamil. If they differ, the page shows that line's Tamil without splitting it. Over all
4,000 pāsurams, 29,785 of 29,875 lines (99.7%) matched.

**ஃ (aaytham)**: acharya.org writes it `q` and prapatti.com writes it `g` (`agtē`). The sound form
uses `ḵ`, written ಃ in Kannada, ः in Devanagari, h in easy English and ஃ in Tamil. A lone `z` in
acharya.org (a misprint for `zh`) is read as ழ, and brackets (`(y)`, an optional y) are removed.

On the acharya.org page, the Full split is acharya.org's own word split. acharya.org writes back
some vowels that are dropped in chanting (`vandhu aNaindhAn` for `vandaṇaindān`).

**Two readings**: where the two sites have a different word, both are shown in orange, joined by
"or" (ಅಥವಾ, அல்லது, अथवा). Each page shows its own site's word first.

## 3. Sources

Download the source PDFs yourself into a folder **outside** this repository (for example `~/naalayiram-source/`).
They are other people's work, so **never commit them**.

| File name in the folder | What it is | Address |
|---|---|---|
| `ac-dp1-en.pdf` … `ac-dp4-en.pdf` | acharya.org, the four books, in English letters | `https://acharya.org/bk/eb/dp/dp<N>-gr-en.pdf` |
| `pp-english-<file>.pdf` | prapatti.com, one whole work in Roman letters | `https://www.prapatti.com/slokas/english/naalaayiram/<aazhvaar>/<file>.pdf` |
| `pp-tamil-<file>.pdf` | prapatti.com, the same work in Tamil letters | `https://www.prapatti.com/slokas/tamil/naalaayiram/<aazhvaar>/<file>.pdf` |

- Every address is in `naalayiram/works.json` (`sources`). That is 4 acharya.org books and
  2 × 25 prapatti.com files, plus Thiruppallaandu's taniyan file
  `periyaazvaar/periyaazvaartaniyan.pdf` (`pp_taniyan_file`), saved as `pp-english-…` and `pp-tamil-…` too.
- acharya.org's book 3 holds the Iyarpaa without Raamaanusa Nootrandhaadhi. Book 4 holds
  Raamaanusa Nootrandhaadhi and Thiruvaaymozhi. `ac_book` says which book a work is in.
- prapatti.com has one PDF per work, the big works included.
- The prapatti.com Kannada PDFs are not used, because their text copies out scrambled. The Kannada
  is made from the Roman text instead.

Download each file from its direct address, a second or two apart. Don't crawl the sites' folder
pages: acharya.org's are behind a bot check.

## 4. Files

| Path | What it is |
|---|---|
| `naalayiram/works.json` | One entry per work, in Naalaayiram order (section 6). |
| `naalayiram/variants.json` | The two readings: work, pāsuram, line, then the acharya.org, prapatti.com and Tamil words. |
| `naalayiram/data/<work>.json` | The text of one work, taken from the PDFs by `extract.py` (section 7). |
| `naalayiram/*.html` | The built pages and index. Don't edit them by hand; rebuild them. |
| `tools/naalayiram/mkworks.py` | Writes `works.json` from a table at its top. The Tamil and Kannada names come from the prapatti.com title pages. |
| `tools/naalayiram/pdftext.py` | Reads the lines of a PDF. prapatti.com PDFs have no space characters, so a gap wider than 2.2 pt counts as a space. |
| `tools/naalayiram/tamil.py` | Puts prapatti.com's Tamil letters back in reading order. The PDFs store ெ ே ை before the consonant, ொ ோ in two parts, and ி as other characters. |
| `tools/naalayiram/extract.py` | Turns the PDFs into `data/<work>.json`. |
| `tools/naalayiram/compare.py` | Sound skeletons of the three texts, used to line them up. |
| `tools/naalayiram/convert.py` | All the letter, spelling, joining and split rules. |
| `tools/naalayiram/check.py` | Checks the data before building. |
| `tools/naalayiram/build.py` | Builds the pages and the index from the data, using `template.html`. |
| `tools/naalayiram/sample.py` | Writes a Markdown sample showing how each line becomes Kannada. |
| `samples/tiruppalliyezhuchchi/kannada-sample.md` | That sample for Thiruppalliyezhuchchi 1 and 2. |

## 5. The steps

```bash
# Once: a Python environment for reading PDFs, outside the repository
python3 -m venv ~/naalayiram-source/.venv
~/naalayiram-source/.venv/bin/pip install pymupdf
PY="$HOME/naalayiram-source/.venv/bin/python -I"

# 0. Only if you changed the table in mkworks.py
$PY tools/naalayiram/mkworks.py ~/naalayiram-source

# 1. Extract the text (all works, or name some; about a minute for all)
$PY tools/naalayiram/extract.py ~/naalayiram-source
$PY tools/naalayiram/extract.py ~/naalayiram-source thiruvaaymozhi

# 2. Check (exit code 1 if anything is wrong). -v lists every note and "look" line.
python3 tools/naalayiram/check.py
python3 tools/naalayiram/check.py -v periya-thirumadal

# 3. Build all the pages and the index (about 25 seconds)
python3 tools/naalayiram/build.py

# 4. Optional: a Kannada sample for a reader to check
python3 tools/naalayiram/sample.py tiruppalliyezhuchchi 1 2 > samples/tiruppalliyezhuchchi/kannada-sample.md
```

`-I` keeps Python from importing anything from the current folder. Steps 2 to 4 need only the data
files and plain Python 3, not the PDFs. The data is committed, so anyone can rebuild after a rule
change.

## 6. How the extractor works

**works.json.** Each entry has the names (English, Kannada, Tamil), the aazhvaar, `aayiram`,
`count`, `first_number` and `sources`, plus:

| Field | Meaning |
|---|---|
| `ac_book`, `ac_title` | The acharya.org book, and the title line where the work starts in it. |
| `pp_file` | The prapatti.com file, as `<aazhvaar>/<file>`. |
| `decads` | The work is in decads (paththu.thirumozhi). |
| `pages: "paththu"` | One page per paththu. |
| `pp_skip_decads` | prapatti.com decads to leave out. prapatti.com counts Thiruppallaandu as Periyaazhvaar Thirumozhi 1.1. |
| `ac_taniyans_of` | Take the taniyans from another work's place in the acharya.org book. |
| `pp_taniyan_file` | The taniyans are in a separate prapatti.com file. |
| `kind: "single"` | The whole work is one pāsuram (Thiruvezhukootrirukkai). |
| `kind: "madal"` | A madal: acharya.org's text runs on, so it is cut where prapatti.com's kannis end. |

`mkworks.py` checks that the counts add up to 4,000 and that each work starts where the last one ended.

**acharya.org.** A work's text starts at a line ending "aruLich cheydha" (or a spelling of it).
The heading lines come before the first line with a `*`. A taniyan starts with a "by" line ("…
aruLich cheydhadhu"). A Sanskrit taniyan ends at `||`. A Tamil one ends at a line without `*`, once
it has 4 lines. Decads come from "<ordinal> paththu" lines and the counting units. The text stops
at the aDivaravu.

**prapatti.com.** The text starts after the "His Holiness" line or the contents. Page heads, śrī
lines, taniyan headings and aḍivaravu blocks are dropped. Decad headings (`1.1 – name`) give the
decad names. Lines are cut at `⋆`. A pāsuram ends at `Á Á <number> Á Á`. Once a line starts with `‡`,
the taniyans are over. A word broken by a hyphen across lines is joined back.

**Lining up.** For each pāsuram, `align` groups the acharya.org and prapatti.com lines by sound
(up to 4 to 1).

- Where acharya.org has more lines, prapatti.com's line is cut at the matching sound, at the
  nearest space. Its Tamil line is cut at the same letter. acharya.org's lines are never changed.
- Where prapatti.com has more lines, acharya.org's lines are joined (`ac_joined`). This happens
  in only 3 pāsurams: Thiruviruththam 1, Siriya Thirumadal 40 and Periya Thirumadal 78.
- Taniyans are matched between the sites by sound.

`extract.py` stops with an error if a count disagrees between acharya.org, prapatti.com Roman and
prapatti.com Tamil, or if a decad has a different size on the two sites.

**Checking.** For each "look" line from `check.py`, decide which case it is:

- a sandhi spelling (`enRu orukAl` / `enṟoru kāl`): nothing to do;
- a typo in acharya.org: add it to `AC_FIXES` in `extract.py` and extract again;
- a real second reading: add it to `naalayiram/variants.json`.

Today `check.py` reports 0 errors, 336 notes (cut lines, chanted-twice differences) and 918 "look"
lines. The "look" lines are not yet sorted: most are sandhi spellings, and `variants.json` holds 8
readings so far.

## 7. The data for one work

```json
{
 "work": "thiruvaaymozhi",
 "taniyans_ac": [{"kind": "sa", "by": "…", "ac": ["…"], "pp": 0}],
 "taniyans_pp": [{"kind": "sa", "pp": ["…"], "ta": ["…"]}],
 "decads": {"1.1": {"pp": "uyarvaṟa", "ta": "உயர்வற"}},
 "pasurams": [
  {"n": 1, "twice": true, "twice_pp": true, "half_after": 4,
   "ac": ["uyarvaRa uyar nalam", "uDaiyavan yavan avan", "…"],
   "pp": ["uyarvaṟa uyar nalam", "uḍaiyavan yavan avan", "…"],
   "ta": ["உயர்வற உயர் நலம்", "உடையவன் யவன் அவன்", "…"],
   "pp_id": "1.1.1", "dec": [1, 1], "dn": 1}
 ]
}
```

`ac`, `pp` and `ta` are the source lines as printed, one per chanting line. `n` counts from 1 in
the work; the Naalaayiram number is `first_number + n - 1`. `dec` is the decad (paththu, thirumozhi) and `dn` the place in it. In `taniyans_ac`, `pp` is the
number of the matching prapatti.com taniyan, used to draw the Sanskrit ones in Devanagari. `twice` is acharya.org's chanted-twice mark and `twice_pp` is prapatti.com's.
`pp_joined` and `ac_joined`, when present, record cut or joined lines. The scripts on the pages are
made from these lines each time you build and are never stored, so a rule change needs only a
rebuild.

## 8. Before you share

- Have a reader compare the Kannada of a few pāsurams in each work with a printed book.
- Look at every line that `check.py` reports.
- This repository is public. Credit both sources on each page (the build does this), and keep the
  source PDFs out.
- Don't copy meanings or commentary from the source
  sites; write them yourself, or link to them.

## 9. Meanings

The verse meanings are in `prabandham/meanings/<work>.txt`, the same files as the pages with meanings
(format at the top of `tools/prabandham/build.py`). The two-version pages use only the `me:` (English) and
`mk:` (Kannada) lines. The key is the pāsuram's number as on the page: `1.1.1` in works with decads, else `1`.
Five works keep the file names of their older pages: `thiruppallaandu`, `thiruppaavai` (pāsurams 1-3 are in
`tools/tiruppaavai/data.json`), `thiruppalliyezhuchi`, `kanninun-siruththambu` and `periya-thirumozhi`.

- 283 meanings were there before: Thiruppallaandu, Thiruppaavai, Thiruppalliyezhuchchi, Kanninun
  Siruththaambu, and Periya Thirumozhi 1.1-1.2 (with word and line meanings) and 3.1-4.10.
- The other 3,717 were written by Claude in December 2026, from the Tamil text with the prapatti.com Roman and
  acharya.org word split beside it, about 50 pāsurams at a time. A second pass compared each meaning with the
  Tamil and corrected 524 of them (wrong speaker, a word misread, something added or left out). They were not
  checked against a vyaakhyaanam or koyil.org.
- To correct a meaning, edit its `me:` or `mk:` line and rebuild (`python3 tools/naalayiram/build.py`, and
  `python3 tools/prabandham/build.py periya-thirumozhi` for that page). To add word and line meanings, put
  `1:` / `le:` / `lk:` lines under the pāsuram, as in Periya Thirumozhi 1.1.1.
- Have someone who knows the text read them, the Kannada especially, before relying on them.

