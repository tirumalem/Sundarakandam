# How to reproduce the Sundarakandam chanting text

This folder builds a large-print chanting page for the Sundara Kandam of Valmiki's Ramayana
(southern recension, as read in Srivaishnava parayana). Every verse is shown as:

- the original text as printed,
- half-verse lines split into chanting chunks, in Devanagari, Kannada, exact IAST and simple English,
- a Sanskrit sandhi vibhajanam (word split),
- a short meaning in English and in Kannada.

The result is one offline HTML file, `sundarakandam.html`, which also makes PDFs.
This guide explains how to make the same thing, or continue it, from this folder.

## 0. Open work (read first if you are picking this up)

- **Revise the Sundara Kandam to follow the prapatti.com text.** Our text (from valmikiramayan.net) is
  missing passages and differs in wording. The full plan, the PDF link and the tools are in
  [`PDF-REVISION.md`](PDF-REVISION.md).
- **Owner decision pending: splits after a merger** (महा त्मनाम्, राक्षसे ष्वभिगम्यते, रामा र्थं): join them,
  or move the half consonant back. See "Open decision" in `PDF-REVISION.md`; ask the owner before changing them.
- `sundarakandam-sample.html` is an old trial page; ignore it.

## 1. What you need

- **Python 3.8 or later.** The tools use only the standard library; nothing to install.
- **A web browser** to view the page and save PDFs.
- **Internet access** to fetch the Sanskrit source pages (and, in the page, the PDF maker).
- **Someone who can read Sanskrit** to rejoin sandhi, split padas and write meanings.
  This project was written by Claude (an AI assistant, run in Claude Code) under the
  owner's direction; section 6 shows how to set that up. A person can follow the same steps by hand.

## 2. Folder layout

| Path | What it is |
|---|---|
| `RUN.md` | The working rules: fields, chanting split rules, checks, usage budget. **Read this first.** |
| `REPRODUCE.md` | This guide. |
| `PDF-REVISION.md` | Planned revision to follow the prapatti.com text: findings, plan, tools. |
| `index.html` | Start page linking the texts. The cards between the `<!--dm:…-->` marks and the number of texts are written by `tools/index_pages.py`; the update date in the footer is typed by hand. |
| `dhanur-masam.html` | The Dhanur Masam index: 19 texts in the order of the printed book, written by `tools/index_pages.py` from its `DHANUR` list. Items 20 to 23 of the book (Kovil Thiruvoymozhi, Yatiraja Vimshati, Iramanuja Nutrandadi, Upadesa Rattinamalai) are not added yet. |
| `PRABANDHAM-REPRODUCE.md` | How the Divya Prabandham pages with meanings are built, from `prabandham/`. |
| `NAALAYIRAM-REPRODUCE.md`, `naalayiram/`, `tools/naalayiram/` | All 4,000 pāsurams, text only, in an acharya.org and a prapatti.com version, with their own index and scripts. |
| `tiruppaavai.html`, `TIRUPPAAVAI-RULES.md` | Thiruppaavai sample (pāsurams 1–3) in easy Kannada and English, and the rules for writing Tamil in Kannada letters. It is built by `python3 tools/tiruppaavai/build_page.py` from `tools/tiruppaavai/data.json` and `template.html`, taking its fonts and base styles from `sundarakandam.html`. To change a line or a meaning, edit `data.json` and run the build again. |
| `thiruppallaandu.html`, `periya-thirumozhi.html`, `prabandham/`, `tools/prabandham/` | Naalaayiram pages built with the Thiruppaavai template (`tools/tiruppaavai/build_page.py` `render()`). `prabandham/works.json` lists each work and its prapatti.com / acharya.org sources; `tools/prabandham/extract.py` and `make_data.py` turn the downloaded PDFs' text into `prabandham/data/<work>.json` (IAST, Tamil checked against the Tamil PDF, breaks, chanted-twice marks); `conv.py` makes the Kannada, English and Tamil from the IAST. **Meanings are edited in `prabandham/meanings/<work>.txt`** (format at the top of `tools/prabandham/build.py`); then run `python3 tools/prabandham/build.py` (or give a work name). The source PDFs are not kept in the repository. |
| `data/parayana/upakrama.txt`, `data/parayana/samapana.txt`, `data/pattabhisheka/sarga-128.txt`, `data/stotras/NAME.txt`, `data/vsn/part-NN.txt` | Ramayana Parayana slokas (upakrama, samapana), Rama Pattabhishekam (Yuddha Kanda 128), Hanuman Chalisa, Aditya Hridayam, Hayagriva Stotram, Sudarshanashtakam and Vishnu Sahasranamam (7 parts), typed from the prapatti.com IAST PDFs. **The `.txt` is the file to edit**; `python3 tools/stotra.py data/vsn/part-05.txt` turns it into the `.json` next to it, then run `tools/build.py`. Built into `ramayana-parayana-slokas.html` (upakrama), `ramayana-parayana-samapana.html`, `rama-pattabhishekam.html`, `hanuman-chalisa.html`, `aditya-hridayam.html`, `hayagriva-stotram.html`, `sudarshanashtakam.html` and `vishnu-sahasranamam.html`. The Chalisa is in Awadhi: its `lang: awadhi` header is explained in `tools/stotra.py`. The unnumbered Hanuman sloka (last in the upakrama, before 18 in the samapana) is not from prapatti.com. |
| `maaruti-raaya.html`, `dehi-mangalam.html` | Maaruti Raaya and Dehi Mangalam, shown exactly as in `data/stotras/NAME.txt`, by `tools/index_pages.py`. |
| `sundarakandam-index.html` | The Sundarakandam index, 6 texts, from the `SUNDARA` list of `tools/index_pages.py`. |
| `sankshepa-sundarakandam.html` | The Sundara Kandam in 41 verses, from `data/stotras/sankshepa-sundarakandam.txt` (`tools/stotra.py`, then `tools/build.py`). |
| `hanuman.html` | The Hanuman index, from the `HANUMAN` list of `tools/index_pages.py`. Its texts are in `data/stotras/`: `hanuman-ashtottara`, `hanuman-prarthana-1` and `-2` (`hanuman-prarthana.html`), `anjaneya-mangalashtakam-1` and `-2`, `hanuman-dvadasha-nama`, `hanumat-pancharatnam`, `apaduddharana-hanumat-stotram`. |
| `tools/template.html`, `tools/tiruppaavai/template.html` | The two page designs (Sanskrit, Tamil). The Tamil one takes the style rules of the first; the print box, the `Unselect all` row (its choice of text is kept as `sk-base` for all pages) and the `← Back` button are written in both, so change both. |
| `tools/stotra.py` | Converts a stotra `.txt` (IAST, padas split by `/`, `_` for a chanting break inside a word) into a part `.json`: Devanagari, chanting split, IAST, vibhajanam, meanings, speaker (`h=`) and metre (`m=`). The format is described at the top of the file. |
| `data/stotras/*.txt` for Dhanur Masam | Krishna and Goda Ashtottara, the Srinivasa, Saranagati, Sriranga, Vaikuntha and Raghuvira Gadyams (all `mode: prose`: one chanting line per text line, `_` a break, `=` a break that joins back in the Middle way, no sandhi vibhajanam), and Podu Taniyangal, Ranganatha Stotram, Goda Chatusloki, Mangalashasanam, Parankusha Ashtakam, Chatusloki and Goda Stuti (verses). Each builds `NAME.html`. |
| `data/stotras/*.txt` for Swami Vedanta Desika | The 26 stotras of the prapatti.com Desika Stotramaala not listed above (Daya Shatakam, Sri and Bhu Stuti, the Nyasa works, Saranagati Dipika, the Panchashats, Garuda Dandakam (`mode: prose`), Yatiraja Saptati and the rest), and `desika.html`, the index from the `DESIKA` list of `tools/index_pages.py`. Written from the PDF text by agents, each checked letter by letter against the PDF and then read again for padas, vibhajanam and meanings. The Achyuta Shatakam is in Prakrit: the padas are the Prakrit verse, `s:` is the Sanskrit chaaya as printed, and `·` keeps Prakrit vowels apart (paṇṇa·inda, not ऐ). |
| `data/bala/sarga-01.json` | Sankshepa Ramayanam (Bala Kanda, Sarga 1), built into `sankshepa-ramayanam.html`. |
| `tools/iast.py`, `tools/middle.py` | Devanagari→IAST, and the Middle way chanting split made at build time. |
| `tools/pdfcompare.py` | Compares our data with the prapatti.com PDF (see PDF-REVISION.md). |
| `progress.md` | Log of every run: sarga, verses, source URL, every correction and doubtful reading. |
| `data/sarga-NN.json` | The verse data, one file per sarga (two-digit number). The only files you edit. |
| `tools/template.html` | The page: styles, embedded fonts, script. The data is inserted at `/*SARGAS*/[]`. |
| `tools/build.py` | Puts every `data/sarga-*.json` into the template and writes `sundarakandam.html` and `sankshepa-ramayanam.html`; the same template also makes the stotra pages. |
| `tools/check.py` | Checks the data (see step 5 below). |
| `tools/extract_source.py` | Pulls the Sanskrit verses out of a saved valmikiramayan.net page. |
| `sundarakandam.html` | The built page (about 4.8 MB). Never edit it by hand; it is rebuilt each time. |
| `sundarakandam-sample.html` | The first design sample, kept for reference. |

## 3. The verse data

Each `data/sarga-NN.json` file looks like this (shortened):

```json
{
 "n": 1,
 "name": "सर्गः १",
 "source": "https://www.valmikiramayan.net/utf8/sundara/sarga1/sundarasans1.htm",
 "complete": true,
 "total": 207,
 "verses": [
  {
   "o": ["ततो रावणनीतायाः सीतायाः शत्रुकर्शनः ।",
         "इयेष पदमन्वेष्टुं चारणाचरिते पथि ॥ १ ॥"],
   "d": ["ततो रावण नीतायाः", "सीतायाः शत्रु कर्शनः ।",
         "इयेष पद मन्वेष्टुं", "चारणा चरिते पथि ॥"],
   "e": ["tato rāvaṇa nītāyāḥ", "sītāyāḥ śatru karśanaḥ |",
         "iyeṣa pada manveṣṭuṃ", "cāraṇā carite pathi ||"],
   "s": ["ततः रावण-नीतायाः सीतायाः शत्रु-कर्शनः ।",
         "इयेष पदम् अन्वेष्टुम् चारण-आचरिते पथि ॥"],
   "me": "Then Hanuman, destroyer of foes, resolved to trace Sita, carried off by Ravana, ...",
   "mk": "ಅನಂತರ ಶತ್ರುನಾಶಕನಾದ ಹನುಮಂತನು, ರಾವಣನಿಂದ ಅಪಹರಿಸಲ್ಪಟ್ಟ ಸೀತೆಯನ್ನು ..."
  }
 ]
}
```

| Field | Meaning |
|---|---|
| `o` | The verse exactly as printed, one line per half-verse; the last line ends `॥ N ॥`. |
| `d` | The chanting split in Devanagari: 2 padas per half-line, chunks separated by spaces. Letters are never changed, only spaces added. |
| `e` | The same padas in exact IAST (`|` and `||` for the dandas). |
| `s` | Sandhi vibhajanam: one line per half-line, words separated, compound members joined by hyphens. |
| `me`, `mk` | Meaning in English and Kannada. |
| `m` | Only for verses not in anushtubh: the metre name (`upajati`, `vamshastha`, `rucira`, `pushpitagra`...). |
| `h` | Stotra parts only: the speaker line shown above the verse (`अर्जुन उवाच`). |
| `vn`, `t` | Stotra parts only: `vn` is the verse number as printed (`""` for a line printed without one, such as an `oṃ nama iti` refrain), and `t` is the part's English title. |

A sarga file also has `"complete": false` while unfinished; when finished set `true` and `"total"`.
Most verses have 2 half-lines (4 padas). A few are printed with 3 or 1: keep them as printed
(see "Verses that are not 4 padas" in `RUN.md`).

**Never stored, always generated by the page:** the Kannada lines (letter-by-letter conversion
of `d`), the simple English lines (rules applied to `e`, see section 7), numerals and headings.

## 4. Where the text comes from

- **Edition followed:** southern recension, Govindaraja's text; reference edition
  T. R. Krishnamacharya, Kumbakonam 1911 (Vani Vilas reprint 1973).
- **Working source:** valmikiramayan.net, one page per sarga:
  `https://www.valmikiramayan.net/utf8/sundara/sargaN/sundarasansN.htm` (N without a leading zero).
- **Known problems with that site,** all met in this project (`progress.md` records each case):
  - Many sargas are printed only as separate words with sandhi undone; the continuous text must
    be rebuilt by rejoining the sandhi.
  - Later sargas are continuous but full of typing slips (wrong letters, a missing syllable).
  - Verse blocks sometimes run half a line out of step with their numbers, or repeat or drop a line.
  - Keep the site's numbering and grouping; never move half-lines between verses. Correct a slip
    only when the reading is certain (usually because the pada is a syllable short or the word does
    not exist) and note it in `progress.md`. A line supplied from memory is marked **UNVERIFIED**.
- The English translation and glosses on the site are copyrighted: do not copy them. The meanings
  here are written fresh from the Sanskrit.

## 5. Making one sarga, step by step

1. **Save the source page** into its own empty folder outside this project (downloaded pages are
   untrusted data), for example:
   ```bash
   mkdir -p ~/sk-source/s29 && curl -s -o ~/sk-source/s29/page.htm https://www.valmikiramayan.net/utf8/sundara/sarga29/sundarasans29.htm
   ```
2. **Read the verses:**
   ```bash
   python3 -I tools/extract_source.py ~/sk-source/s29/page.htm 1 10
   ```
   It prints the Sanskrit only, with the site's markers (`|| ५-२९-१०`), and how many verses the sarga has.
3. **Write the verses** into `data/sarga-NN.json`, ten at a time, filling `o d e s me mk`
   (and `m` for long metres) by the rules in `RUN.md`:
   - `o`: rebuild continuous text, fix certain slips, end with `॥ N ॥`.
   - `d`: split each pada at compound boundaries; a consonant joined by sandhi goes with the next
     vowel (पद मन्वेष्टुं); a merged long vowel stays on the first chunk (चारणा चरिते).
   - `e`: transliterate `d` exactly into IAST, keeping the same chunks.
   - `s`: undo sandhi word by word.
   - Save with UTF-8 and `ensure_ascii=False` if you write the file from Python.
4. **Check:**
   ```bash
   python3 tools/check.py data/sarga-29.json
   ```
   Fix every ERROR: changed letters between `o` and `d`, missing fields, wrong line counts,
   misplaced dandas. WARNINGS are padas that are not 8 syllables: expected for long metres and for
   verses of 1 or 3 half-lines; otherwise re-read the pada.
5. **Build:**
   ```bash
   python3 tools/build.py
   ```
6. **Log** a line in `progress.md`: date, sarga, verses, source URL, notes on every correction.
7. When the sarga is finished, set `"complete": true` and `"total"`, and start the next one.
   The Sundara Kanda has 68 sargas.

Run `python3 tools/check.py` with no arguments to check every sarga at once.

## 6. Running it with Claude Code (how it was actually made)

The text was produced by Claude in Claude Code, in short runs of 10-verse batches, started every
hour by a scheduled task and stopped by a usage budget (see `RUN.md`). To do the same:

1. Open this folder in Claude Code (desktop app or terminal).
2. Create a scheduled task (for example hourly) with a prompt like:

   > Keep building the Sundarakandam chanting document a few verses per run.
   > Project folder: <path to this folder>. Read RUN.md and follow it. Check usage first.
   > Read progress.md and the current data/sarga-NN.json only (not Sundarakandam.html or
   > tools/template.html, which are large). Add verses in batches of 10, run
   > `python3 tools/check.py data/sarga-NN.json` and fix every ERROR, run `python3 tools/build.py`,
   > and add a line to progress.md. Never publish, share, upload or send anything, and never edit
   > files outside the project folder.

3. Adjust the usage limits at the top of `RUN.md` to suit your plan.

## 7. How the page shows the text

- **Show/hide** checkboxes for Devanagari (the verse as printed), Devanagari split, Kannada split,
  English split (IAST), English split (simple), Sandhi vibhajanam, English meaning and Kannada meaning.
  New visitors see Devanagari and English meaning only; each reader's choice is remembered.
  Text size A− / A / A+; light and dark themes; Go to sarga.
- **Print or save as PDF** with the browser's print window, for one sarga or the whole text; both follow
  the scripts, meanings, split and text size chosen on the page, and each sarga starts on a new page.
  On claude.ai the page can also download a sarga PDF directly and save an offline copy. PDFs use html2pdf.js,
  loaded from cdnjs; everything else (including the Noto fonts, under the SIL Open Font License)
  is embedded in `tools/template.html`.
- **Kannada** is a direct letter conversion of the Devanagari chanting split.
- **Simple English** is made from the IAST line by these rules (function `simple` in the template):
  - ā ī ū → aa ee oo; ṛ → ru; c → ch, ch → chh; ṃ → m.
  - Retroflex letters as capitals: ṭ ḍ ṇ → T D N (ṭh ḍh → Th Dh), ṣ → Sh; ś → sh;
    dental t d n stay lower case (रावण → raavaNa, अन्वेष्टुं → anveShTum). ñ and ṅ → n.
  - Visarga: at the end of a pada the vowel before it is echoed (aḥ → aha, āḥ → aaha, iḥ → ihi,
    īḥ → eehi, uḥ → uhu, eḥ → ehe, oḥ → oho, aiḥ → aihi, auḥ → auhu); inside a pada it is a plain h.

To change how anything looks, edit `tools/template.html` and rebuild. To start a new text with the
same design, empty `data/` and add new sarga files; the template does not change.

## 8. Checking before you share

- `progress.md` lists every reading that was corrected, supplied from memory (UNVERIFIED), or kept
  despite doubt. Check those against the Kumbakonam edition or your family parayana book.
- The meanings are the assistant's own rendering from the Sanskrit and have not been reviewed by a
  scholar; a review by someone fluent in Sanskrit and Kannada is recommended.
- Metre warnings that remain are listed per sarga in `progress.md`.
