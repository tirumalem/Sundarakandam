# How to reproduce the Naalaayiram reading pages

This guide explains how the Naalaayira Divya Prabandham pages are made, and how to add the next work.
Python rules in `tools/naalayiram/` do all the work. Only two things are typed by hand: the list of
two readings (`naalayiram/variants.json`) and a few fixes to typos in the source (`AC_FIXES` in
`extract.py`). One worked example is built: **Thiruppalliyezhuchchi** (10 pāsurams).

Also read [`TIRUPPAAVAI-RULES.md`](TIRUPPAAVAI-RULES.md). The easy Kannada and easy English follow it.

## 1. What you get

Each work gets two pages in the Sundarakandam reading format. Both have the red header, the Go to bar, text size, light or dark, colours on or off, Print and Download page.

| Page | Text | Scripts |
|---|---|---|
| `naalayiram/<work>-acharya.html` | acharya.org (TCA Venkatesan) | Devanagari, Kannada, English (IAST, hidden at first), English (simple) |
| `naalayiram/<work>-prapatti.html` | prapatti.com (Sunder Kidāmbi) | Tamil, Kannada, English. No Devanagari. |

There is also `naalayiram/index.html`. It lists every work in `naalayiram/works.json` with links to both pages, and marks the rest "Not converted yet". The start page (`index.html`) has a card that links to it.

Each page has a **Full split / Middle way** switch, as on the Sundarakandam page:

- **Full split** (the default): long words are cut into chunks so they are easy to read. The cuts
  fall where acharya.org has a word break.
- **Middle way**: the words as the site writes them. A word that starts with a doubled consonant
  (kk, cc, tt, pp…) is joined to the word before, with the joined letters in green.

Both pages take three things from acharya.org:

- the chanting lines (its `*` marks);
- the half-verse gap (`**` in the middle of a pāsuram);
- the chanted-twice mark (`**` at the start).

prapatti.com's `⋆` and `‡` marks are checked against these. The number shown for each pāsuram is its Naalaayiram number (Thiruppalliyezhuchchi 1 = 917).

Meanings are left for later, after all 4,000 pāsurams are converted.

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
prapatti.com Tamil. If they differ, the page shows that line's Tamil without splitting it. On the
five short works, all 572 lines matched.

On the acharya.org page, the Full split is acharya.org's own word split. acharya.org writes back
some vowels that are dropped in chanting (`vandhu aNaindhAn` for `vandaṇaindān`).

**Two readings**: where the two sites have a different word, both are shown in orange, joined by
"or" (ಅಥವಾ, அல்லது, अथवा). Each page shows its own site's word first.

## 3. Sources

Download the source PDFs yourself into a folder **outside** this repository (for example `~/naalayiram-source/`).
They are other people's work, so **never commit them**.

| File name in the folder | What it is | Address |
|---|---|---|
| `ac-dp1-en.pdf` | acharya.org, the whole Mudhal Aayiram in English letters | `https://acharya.org/bk/eb/dp/dp1-gr-en.pdf` |
| `pp-english-<file>.pdf` | prapatti.com, one work in Roman letters | `https://www.prapatti.com/slokas/english/naalaayiram/<aazhvaar>/<file>.pdf` |
| `pp-tamil-<file>.pdf` | prapatti.com, the same work in Tamil letters | `https://www.prapatti.com/slokas/tamil/naalaayiram/<aazhvaar>/<file>.pdf` |

- `<file>` and `<aazhvaar>` are in `naalayiram/works.json` (`pp_file`, `sources`). For
  Thiruppalliyezhuchchi they are `tondaradippodiyaazvaar/tiruppalliyezuchchi.pdf`.
- Thiruppallaandu's taniyans are in a separate prapatti.com file,
  `periyaazvaar/periyaazvaartaniyan.pdf` (`pp_taniyan_file`).
- The Irandaam Aayiram book is `https://acharya.org/bk/eb/dp/dp2-gr-en.pdf`. Today `extract.py`
  reads only `ac-dp1-en.pdf`. For the other three Aayirams, give each work the name of its book as a
  setting.
- The prapatti.com Kannada PDFs are not used, because their text copies out scrambled. The Kannada
  is made from the Roman text instead.
- The five large works (Periyaazhvaar Thirumozhi, Naachchiyaar Thirumozhi, Perumaal Thirumozhi,
  Periya Thirumozhi, Thiruvaaymozhi) are split across several prapatti.com PDFs. For them,
  `extract.py` needs a list of files per work.

Download each file from its direct address, a second or two apart. Don't crawl the sites' folder pages.

## 4. Files

| Path | What it is |
|---|---|
| `naalayiram/works.json` | One entry per work: names in English, Kannada and Tamil, the aazhvaar, count, first Naalaayiram number, sources, and the markers `extract.py` uses to find the work in each PDF. |
| `naalayiram/variants.json` | The two readings: work, pāsuram, line, then the acharya.org, prapatti.com and Tamil words. |
| `naalayiram/data/<work>.json` | The text of one work, taken from the PDFs by `extract.py` (section 7). |
| `naalayiram/*.html` | The built pages and index. Don't edit them by hand; rebuild them. |
| `tools/naalayiram/pdftext.py` | Reads the lines of a PDF. prapatti.com PDFs have no space characters, so a gap wider than 2.2 pt counts as a space. |
| `tools/naalayiram/tamil.py` | Puts prapatti.com's Tamil letters back in reading order. The PDFs store ெ ே ை before the consonant, ொ ோ in two parts, and ி as other characters. |
| `tools/naalayiram/extract.py` | Turns the PDFs into `data/<work>.json`. |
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

# 1. Extract the text (reads the PDFs; -I so nothing in the folder is imported)
~/naalayiram-source/.venv/bin/python -I tools/naalayiram/extract.py ~/naalayiram-source tiruppalliyezhuchchi

# 2. Check (exit code 1 if anything is wrong)
python3 tools/naalayiram/check.py tiruppalliyezhuchchi

# 3. Build the two pages and the index
python3 tools/naalayiram/build.py tiruppalliyezhuchchi

# 4. Optional: a Kannada sample for a reader to check
python3 tools/naalayiram/sample.py tiruppalliyezhuchchi 1 2 > samples/tiruppalliyezhuchchi/kannada-sample.md
```

Steps 2 to 4 need only the data file and plain Python 3, not the PDFs. Once `data/<work>.json` is
committed, anyone can rebuild after a rule change.

## 6. Adding a work

1. Download its two prapatti.com PDFs, and the acharya.org book for its Aayiram.
2. Add an entry to `naalayiram/works.json`. Copy an existing entry and change:
   - `work` (the page name), the names, the aazhvaar, `aayiram`, `count`, `first_number` and `sources`;
   - `ac_taniyan_heading` and `ac_title`: the lines in the acharya.org book where the work's taniyans
     and pāsurams start;
   - `pp_file`;
   - `pp_headers` (page headers to drop);
   - `pp_first` and `ta_first` (the first word of pāsuram 1, in Roman and in Tamil);
   - the taniyan start and stop words.
3. Run `extract.py` for the work.
   - It stops with an error if a count or a mark doesn't agree between the sites.
   - Where acharya.org has fewer, longer lines than prapatti.com, it joins prapatti.com's lines to
     match, and records this as `pp_joined`.
4. Run `check.py`. For each "look" line, decide which case it is:
   - a sandhi spelling (`enRu orukAl` / `enṟoru kāl`): nothing to do;
   - a typo in acharya.org: add it to `AC_FIXES` in `extract.py` and extract again;
   - a real second reading: add it to `naalayiram/variants.json`.
5. Build the pages, open both, and try Full split and Middle way.
6. Have a reader check the Kannada of a few pāsurams. `sample.py` makes this easy.

All five short works pass the checks with 0 errors. Only Thiruppalliyezhuchchi's data is kept, as
the example. To make the other four, run the same extract command without a work name.

## 7. The data for one work

```json
{
 "work": "tiruppalliyezhuchchi",
 "name_en": "Thiruppalliyezhuchchi", "name_kn": "ತಿರುಪ್ಪಳ್ಳಿಯೆಳುಚ್ಚಿ", "name_ta": "திருப்பள்ளியெழுச்சி",
 "first_number": 917,
 "taniyans": [{"kind": "sa", "by": "thirumAlaiyANDAn aruLich cheydhadhu", "ac": ["…"], "pp": ["…"], "ta": ["…"]}],
 "pasurams": [
  {"n": 1, "twice": true, "half_after": 4,
   "ac": ["kadhiravan guNa thisaich sigaram vandhu aNaindhAn", "…"],
   "pp": ["kadiravan kuṇadiśai ccigaram vandaṇaindān", "…"],
   "ta": ["கதிரவன் குணதிசைச் சிகரம் வந்தணைந்தான்", "…"]}
 ]
}
```

`ac`, `pp` and `ta` are the source lines as printed, one per chanting line. The scripts on the pages
are made from them each time you build and are never stored, so a rule change needs only a rebuild.

## 8. Before you share

- Have a reader compare the Kannada of a few pāsurams in each work with a printed book.
- Look at every line that `check.py` reports.
- This repository is public. Credit both sources on each page (the build does this), and keep the
  source PDFs out.
- Meanings come later, after all 4,000 pāsurams. Don't copy meanings or commentary from the source
  sites; write them yourself, or link to them.
