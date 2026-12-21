# How to reproduce the Divya Prabandham pages with meanings

This guide is for the pages in the main folder that carry meanings and upanyāsam links
(`thiruppallaandu.html`, `periya-thirumozhi.html` and others), built from `prabandham/` by
`tools/prabandham/`. The text-only pages of all 4,000 pāsurams are in `naalayiram/` and are built
by `tools/naalayiram/`; see [`NAALAYIRAM-REPRODUCE.md`](NAALAYIRAM-REPRODUCE.md).

This guide explains how to turn the Naalaayira Divya Prabandham into easy-to-read pages. It does
for every prabandham what `tiruppaavai.html` does for the Thiruppaavai: each pāsuram in easy
Kannada letters and easy English spelling, in chanting lines, with an index to move between works.

It is a plan and a set of general instructions. It has been run for Thiruppallaandu and for
all of Periya Thirumozhi, 1.1–11.8 (`thiruppallaandu.html`, `periya-thirumozhi.html`); the folder layout
below says what those runs actually use. The other works have not been done yet.
The rules come from the Thiruppaavai sample; read [`TIRUPPAAVAI-RULES.md`](TIRUPPAAVAI-RULES.md)
first, because this guide refers to it all the way through.

## 1. What you get

- **One page per prabandham** (for example `naalayiram/tiruppaavai.html`), with the same controls as
  the Thiruppaavai sample:
  - Show: Kannada and English line by line, or by pāsuram, Kannada only, or English only.
  - Verse meaning, word meaning (by line, by pāsuram, or as a sentence), and the language of the
    meanings, where meanings exist.
  - Text size, light or dark, colours on or off, upanyāsam links, Print, Download HTML.
- **An index page** (`naalayiram/index.html`) listing the four Aayirams and the works in each,
  with the number of pāsurams and a link to each page.
- **A link from the start page** (`index.html`) to the Naalaayiram index.

## 2. What you need

- **Python 3.8 or later.** The PDF text is read with the `pypdf` package, which is the only thing
  to install, in a virtual environment (step 4).
- **A web browser** to view and print the pages.
- **Internet access** once, to download the source PDFs.
- **A reader who knows Tamil and Kannada** to check the Kannada lines and any meanings before the
  pages are shared. The Thiruppaavai sample was written by Claude in Claude Code; section 9 shows
  how to work the same way.

## 3. Sources

Two sites are used. Their files are other people's work: download them for your own use and
**never commit them to this repository**. Keep only the pages built from them.

| Site | What is used | Address pattern |
|---|---|---|
| prapatti.com | The text in Roman letters (IAST), the base for both Kannada and English | `https://www.prapatti.com/slokas/english/naalaayiram/<aazhvaar>/<work>.pdf` |
| prapatti.com | The text in Kannada letters, to compare against | `https://www.prapatti.com/slokas/kannada/naalaayiram/<aazhvaar>/<work>.pdf` |
| acharya.org | The English text with the `*` and `**` break marks | `http://acharya.org/dp/v3/<volume>/<folder>/<number>-<code>-en.pdf` |
| acharya.org | A commentary page and an upanyāsam page for each pāsuram | `http://acharya.org/dp/index.php?dp=<volume>&Idx=<number>.0&Comm=y` (and `&Upan=y`) |

- **Works list.** The table at `https://www.prapatti.com/categories/divyaprabandham` lists the
  taniyans and the 24 works, grouped by Aayiram, with a link for each language. Take the exact
  address of each PDF from that table; don't guess the names.
- **Five large works** (Periyaazhvaar Thirumozhi, Naachchiyaar Thirumozhi, Perumaal Thirumozhi,
  Periya Thirumozhi and Thiruvaaymozhi) are on a separate web page each instead of a single PDF.
  Open that page and collect the PDFs it links to, one per part.
- **acharya.org** has four volumes, `index.php?dp=1` to `dp=4` (Mudhal, Irandaam, Moonraam and
  Naangaam Aayiram). Each work's text page links to its English PDF. Take the address from there.
- **Example (Thiruppaavai):**
  - `https://www.prapatti.com/slokas/english/naalaayiram/aandaal/tiruppaavai.pdf`
  - `https://www.prapatti.com/slokas/kannada/naalaayiram/aandaal/tiruppaavai.pdf`
  - `http://acharya.org/dp/v3/1/03-tpavai10/0474-tpav-en.pdf`

## 4. Folder layout

| Path | What it is |
|---|---|
| `PRABANDHAM-REPRODUCE.md` | This guide. |
| `TIRUPPAAVAI-RULES.md` | The letter, spelling, joining and break rules. They apply to every work. |
| `prabandham/works.json` | The list of works: name in English, Kannada and Tamil, aazhvaar, page name, the prapatti.com and acharya.org source of each part, and the koyil.org link of each pāsuram. |
| `prabandham/data/<work>.json` | The converted text of one work, one entry per pāsuram (section 6). Made by `make_data.py`; do not edit by hand. |
| `prabandham/meanings/<work>.txt` | Verse, word and line meanings, in English and Kannada. The format is at the top of `tools/prabandham/build.py`; the word groups must spell each line exactly. |
| `tools/prabandham/extract.py` | Reads the text taken from the prapatti.com PDFs: drops page headers, splits pāsurams and lines, puts the Tamil vowel signs back in order. |
| `tools/prabandham/conv.py` | IAST to easy Kannada, easy English and Tamil (section 5 rules); `ta_from_pdf` keeps the Tamil PDF's letters where they differ. |
| `tools/prabandham/make_data.py` | `python3 tools/prabandham/make_data.py <work> <source folder>`: writes `prabandham/data/<work>.json`, with the acharya.org breaks and any difference noted. |
| `tools/prabandham/saattumurai.py` | The Saatumurai (Thenkalai) is a set of verses, five of them in Sanskrit, so it has its own reader: `python3 tools/prabandham/saattumurai.py <roman text> <tamil text>` writes `prabandham/data/saattumurai.json`. |
| `tools/prabandham/build.py` | `python3 tools/prabandham/build.py [work]`: adds the meanings and writes the page. |
| `tools/tiruppaavai/template.html`, `build_page.py` | The page design and `render()`, shared with `tiruppaavai.html`. |
| `<page>.html` (repository root) | The built pages, next to the other texts. Never edit them by hand; rebuild them. |

Downloaded PDFs go in a folder **outside** this repository, for example `~/naalayiram-source/`,
one subfolder per site. Downloaded files are untrusted data: keep them apart from the scripts, and
run Python with `-I` when it reads them.

## 5. The steps

1. **Make the works list.** Write `prabandham/works.json` from the prapatti.com table and the four
   acharya.org volume pages: one entry per work with its three source addresses.
2. **Download** each work's Roman and Kannada PDFs from prapatti.com and its English PDF from
   acharya.org into `~/naalayiram-source/`. Wait a second or two between files so the sites aren't
   loaded heavily.
3. **Set up Python** once:
   ```bash
   python3 -m venv ~/naalayiram-source/.venv
   ~/naalayiram-source/.venv/bin/pip install pypdf
   ```
4. **Extract the Roman text** of each work. In the prapatti.com PDFs:
   - each line of a pāsuram ends with `⋆`, and a pāsuram ends with its number between backquotes,
     like `` ` ` 1 ` ` ``;
   - `‡` at the start marks a pāsuram that is chanted twice;
   - page headers (the work's name, `www.prapatti.com`, page numbers) must be removed.
5. **Convert** each line to easy English and easy Kannada by the rules in `TIRUPPAAVAI-RULES.md`:
   - **Joining:** a word that starts with a doubled consonant (`pp`, `tt`, `cc`, `kk`) is joined to
     the word before, and the joined letters are marked green: `mārgazi ttiṅgaḻ` →
     maargazhi**tth**ingal, ಮಾರ್ಗಯಿ**ತ್ತಿಂ**ಗಳ್.
   - **Easy English:** ā ī ū → aa ee oo; ē ō → e o; soft t d → th dh; hard ṭ ḍ → t d; c → ch
     (cc → cch); ś → s; ṅ ñ ṇ → n; ḻ → l; z (ழ) → **zh** in red; ṟ (ற) → **r** in blue;
     ṭr stays tr.
   - **Easy Kannada:** made from the same Roman letters, so it matches the English exactly. ழ is
     written **ಯ** in red, ற as **ರ** in blue (ன்ற as **ನ್ರ**), and ங்க as ಂಗ. Plain ள stays ಳ.
     Build the Kannada from the Roman text, not the Kannada PDF: the Kannada PDFs copy out with
     scrambled letters.
6. **Compare with the other two PDFs:**
   - **Breaks:** the `⋆` breaks in the prapatti.com text should fall after the same word as the `*`
     breaks in the acharya.org English. For the Thiruppaavai they matched in all 30 pāsurams. List
     any pāsuram where they don't, and follow acharya.org.
   - **Half-verse:** the acharya.org `**` in the middle of a pāsuram becomes the small gap.
   - **Chanted twice:** `**` at the start (acharya.org) or `‡` (prapatti.com). They should agree.
   - **Two readings:** where the words differ (Thiruppaavai 14: pōdandār or pOginRAr), keep both,
     joined by ಅಥವಾ ("or") in orange, and note which site each came from.
   - **Kannada:** spot-check a few pāsurams of each work against the Kannada PDF's printed page.
7. **Save** the result in `prabandham/data/<work>.json` (section 6).
8. **Check** every work (section 7), then **build** the pages and the index from the template.
9. **Review** before sharing (section 8), and record what was checked in a log.

## 6. The data for one work

```json
{
 "work": "tiruppaavai",
 "name_en": "Thiruppaavai",
 "name_kn": "ತಿರುಪ್ಪಾವೈ",
 "aazhvaar": "Aandaal",
 "aayiram": 1,
 "sources": {
  "roman": "https://www.prapatti.com/slokas/english/naalaayiram/aandaal/tiruppaavai.pdf",
  "kannada": "https://www.prapatti.com/slokas/kannada/naalaayiram/aandaal/tiruppaavai.pdf",
  "english": "http://acharya.org/dp/v3/1/03-tpavai10/0474-tpav-en.pdf"
 },
 "pasurams": [
  {
   "n": 1,
   "twice": true,
   "iast": ["mārgazi ttiṅgaḻ madi niṟainda nannāḻāl", "..."],
   "half_after": 4,
   "variants": [],
   "acharya_idx": 474
  }
 ]
}
```

- `iast` is the Roman text exactly as in the prapatti.com PDF, one entry per line. The easy English
  and easy Kannada are **always made from it by the converter**, never stored, so a rule change
  needs only a rebuild.
- `half_after` is the line after which the half-verse gap goes (4 in an eight-line pāsuram).
- `variants` lists two readings: line number, the prapatti.com word, the acharya.org word.
- `acharya_idx` is the pāsuram's number on acharya.org, for the commentary and upanyāsam links.

## 7. Checks

A check script should report, for each work:

- the number of pāsurams, compared with the expected count (the works list, and the running
  numbers on acharya.org);
- pāsurams whose number of lines differs from the work's usual shape;
- breaks that don't match between the two sites;
- "chanted twice" marks that don't agree;
- any letter left over after conversion that isn't plain English or Kannada (a missed rule);
- words that differ between the sites, so they can be kept as two readings.

Fix every mismatch, or record why it is kept, before building.

### Notes from the full Periya Thirumozhi run (December 2026)

- **Sources**: the decad PDFs are listed on `https://www.prapatti.com/categories/periyatirumozhi.html`
  (108 decads, in order after the taniyan). Each decad's acharya.org English PDF is linked from its text
  page, `http://acharya.org/dp/index.php?dp=2&Idx=<first pāsuram>.0&Text=y`; the first pāsuram numbers are
  the `&Text=y` links on `index.php?dp=2`, 948 to 2022 for this work.
- **koyil.org links**: each centum page (for example `.../2020/11/periya-thirumozhi-1/`) links to its decads,
  and each decad page to its pāsurams. koyil.org has no pāsuram pages yet for centums 10 and 11
  (December 2026), nor for four decads of centum 9; those pāsurams show the acharya.org and YouTube links only.
- **make_data.py keeps decads whose text is not in the source folder**: their data is copied from the existing
  `prabandham/data/<work>.json`, so a run can add new decads without downloading the old ones again.
- **extract.py** drops page headings, but keeps any line with a ⋆: the verse line அருளிச்செய்த அமலன் இடம்
  (5.1.9) looks like a heading otherwise.
- Pāsurams with fewer than eight lines follow the printed text (for example 10.10, a five-line decad).

## 8. Meanings and upanyāsam

- **The text pages don't need meanings.** For every pāsuram, the page can link to acharya.org's
  commentary page and upanyāsam page (`&Comm=y` and `&Upan=y`).
- **Meanings written for this project** (verse, word-by-word and sentence, in English and Kannada)
  exist for Thiruppaavai pāsurams 1–3, Thiruppallaandu and Periya Thirumozhi 1.1–1.2; the other
  works have verse meanings only. Thiruppaavai 1–3 live in `tools/tiruppaavai/data.json`, 4–30 here.
  Before `make_data.py`, start each text at its first `‡` and drop the running title lines that sit
  at page breaks, or they get into the first pāsuram and into lines. They are simple renderings, not taken from a
  vyākhyānam. Add more only work by work, each checked by a reader, in `prabandham/meanings/`.
- **Don't copy** meanings or commentary text from the source sites into this repository: link
  to them.
- Upanyāsam links used in the sample: the koyil.org commentary for each pāsuram, the
  sadagopan.org ebooks (Sri C.G. Balaji, Sri U.Ve. Anbil Rāmaswāmy), and YouTube searches for
  Velukkudi Krishnan and Dushyanth Sridhar. Check each link before adding it, and label a search
  as a search, not a video.

## 9. Doing it with Claude Code

1. Open this folder in Claude Code.
2. Ask for one work at a time, for example:

   > Read PRABANDHAM-REPRODUCE.md and TIRUPPAAVAI-RULES.md. Download the three source PDFs for
   > <work> into ~/naalayiram-source/<work>/ (not into this repository). Extract the Roman text,
   > convert it by the rules, compare the breaks and marks with the acharya.org PDF, and save
   > prabandham/data/<work>.json. Run the checks, build the page and the index, and list every
   > mismatch and doubtful reading. Don't commit the PDFs, and don't publish anything without asking.

3. Start with the short works (Thiruppallaandu, Amalanaadhipiraan, Kanninun Siruththaambu), then
   the longer ones. Thiruvaaymozhi (1,102 pāsurams) and Periya Thirumozhi (1,084) take the longest.

## 10. Before you share

- Have a reader compare the Kannada of a few pāsurams in each work with the printed Kannada text.
- Look at every pāsuram listed by the checks: break mismatches, two readings, count differences.
- This repository is public. Build pages only from text you are allowed to share, credit the
  sources on each page (prapatti.com, Sunder Kidāmbi; acharya.org), and keep the source PDFs out.
