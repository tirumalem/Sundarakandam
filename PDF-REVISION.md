# Revising the Sundara Kandam to follow the prapatti.com text

**Status (13 Dec 2026): done.** All 68 sargas follow the PDF: 2,865 verses, every sarga's count matches
(`tools/pdfcompare.py counts` shows no differences), check.py 0 errors. Each sarga's changes are logged in
`progress.md`; readings marked **CHECK** there are for the owner to confirm against the page images.
The merger-split decision is made (join them; see below).

## Why

The current text (`data/sarga-NN.json`) came from valmikiramayan.net. Compared with the Srivaishnava
parayana text prepared by Sunder Kidambi ([prapatti.com Sanskrit PDF](https://www.prapatti.com/slokas/sanskrit/Raamaayanam/sundarakaandam.pdf)), it is short
and differs in wording. The owner chants from the prapatti.com text, so it becomes the reference.

- The PDF has **2,865 verses**; ours has **2,808**. Counts differ in 32 of 68 sargas (table below).
- **Whole passages are missing from ours**, confirmed on the page images:
  - Sarga 56: PDF verses 3–10 and 15–19 (Sita's worries about crossing the ocean; Hanuman's reassurance about Sugriva's army).
  - Sarga 60: ours has 6 verses, the PDF 20 (Angada's boast, the Ashvini twins).
  - Sargas 63, 64 and 67: 4–7 more verses each in the PDF.
- **Verses in a different sarga:** our 59.18–23 (the Ashvini twins) are PDF 60.2–7, in a slightly different order.
- **About 40 of our verses are not in the PDF**, mostly in Sargas 38, 54, 59 and 62. This is rough matching; check each one.
- **Word variants inside matching verses**, e.g. Sarga 56: शरैस्तु → बलैस्तु, बलोदयः → फलोदयः, हनुमांस्तस्या → हनुमान् वीरो, भर्तृस्नेहान्वितं → भर्तुः स्नेहान्विता.
- **Grouping:** Sarga 1 has 213 verses in the PDF and 207 in ours; the PDF splits some passages differently.

## The PDF

- Download it from https://www.prapatti.com/slokas/sanskrit/Raamaayanam/sundarakaandam.pdf
  and save it in this folder as
  `sundarakaandam-prap-sans.pdf` (349 pages). It is **not kept in git**: it is the editor's work.
- Each verse has its sarga number and a running number (1–2865) in the right margin.
- **Its text layer is scrambled** (conjuncts copy out as stray symbols). Read the verses from the
  page images only. The text layer is good for counting and rough matching, nothing more.

## Tools

`tools/pdfcompare.py` (needs PyMuPDF: `python3 -m venv .venv && .venv/bin/pip install pymupdf`):

```bash
.venv/bin/python tools/pdfcompare.py counts        # verse counts per sarga, PDF vs ours
.venv/bin/python tools/pdfcompare.py pages 56      # PDF page range of a sarga
.venv/bin/python tools/pdfcompare.py render 285 289  # page images into pdfpages/ (not in git)
.venv/bin/python tools/pdfcompare.py compare 56    # verses only in the PDF / only in ours (rough)
```

## Plan: copy each sarga from the PDF, keep work where a verse is unchanged

The word differences turned out to be common (Sarga 56: 5 of the first 9 shared verses differ), and some
sargas group verses differently. So do not patch verse by verse. Work one sarga at a time, in this order:
first the sargas with missing or moved verses (56, 60, 63, 64, 67, the 59/60 boundary, then the others in
the table below), then every other sarga.

For each sarga:

1. Render its pages (`tools/pdfcompare.py pages N`, then `render P Q`) and read them.
2. Copy the whole sarga into `o` exactly as the PDF prints it, with the PDF's verse grouping and numbering.
3. Compare the new `o` with the old one. **Where a verse is word for word the same, keep its `d`, `s`, `me`,
   `mk`.** Write those fields fresh only for verses that are new or changed (`e` is regenerated with
   `tools/iast.py`). Follow the chanting split rules in `RUN.md`, including the merger rule below once decided.
4. Set `"source"` to `"https://www.prapatti.com/slokas/sanskrit/Raamaayanam/sundarakaandam.pdf (Sunder Kidambi), pages P–Q"`.
5. Run `python3 tools/check.py data/sarga-NN.json` (0 errors), then `python3 tools/build.py`.
6. Add a line to `progress.md`: sarga, verses added, removed or moved, each word variant, usage at the end.

## Decided: splits after a merger are joined (13 Dec 2026)

The owner chose **Join them**. `tools/joinmerger.py` joined 567 gaps in both texts (the vibhajanam
confirms each as a vowel merger); RUN.md rule 5 now says so. About 520 other chunks that start with half
a consonant are word-final consonants carried over (रावणा द्विनिवृत्त = रावणात् वि-, एत न्मे = एतत् मे),
not mergers, and were left as they are. The original notes follow.

### Original notes

The r and स्/श् splits are fixed (वाल्मीकिर् मुनि, रामस् तु). But in the Full split view about 1,150
chunks still start with half a consonant after two words merge, which breaks a syllable the same way:

| Kind | Count | Example now |
|---|---|---|
| Long vowel merger | ~820 | महा त्मनाम्, मारुता त्मजः, पवनाया त्म |
| u/i turned into v/y | ~280 | राक्षसे ष्वभिगम्यते, बभूवा भ्युत्थितस्, घ्ना न्यपि |
| r after a merger | 50 | महा र्हाणि, रामा र्थं, वानरा र्थं |

Two ways to fix them; the owner has not chosen yet:

- **Join them** (recommended): महात्मनाम्, मारुतात्मजः, राक्षसेष्वभिगम्यते, रामार्थं. The Full split then breaks
  only at clean syllable boundaries (पुन रालक्ष्य). The Middle way view already joins these.
- **Move the half consonant back**, like वाल्मीकिर् मुनि: महात् मनाम्, राक्षसेष् वभिगम्यते, रामार् थं.

Once the owner decides, apply it with a script to every sarga (both texts), regenerate `e`, check and
rebuild, and add the rule to `RUN.md` rule 5. Do it before step 3 above, so new verses follow the same rule.
A chunk that starts with half a consonant is fine when the next word itself begins that way
(विकृतैः स्वरैः, इव द्विपः); use the vibhajanam (`s`) to tell them apart.

## Old files to ignore

- `sundarakandam-sample.html` is an early trial page (11 Dec) and predates every fix; open
  `sundarakandam.html` and `sankshepa-ramayanam.html` instead. It can be deleted once the owner agrees.
- PDFs saved from the pages before 13 Dec afternoon predate the r and स्/श् fixes; save them again.

## Usage estimate

Measured on the first build: Sargas 1–32 (about 1,500 verses) used about 38% of a weekly allowance.

- Reading and copying all 349 pages: about 15–20% of a week.
- Writing fresh fields for new or changed verses: depends on how many differ; if about a third, the
  whole revision is roughly 35–50% of a week.
- The merger-split fix is a script: under 5% of a week.
- Rebuilding everything instead would cost about 85–95% of a week.

Respect the limits in `RUN.md` (stop at 80% of the 5-hour window and 60% of the week).

## Verse counts that differ (PDF vs ours)

| Sarga | PDF | Ours | Difference |
|---|---|---|---|
| 1 | 213 | 207 | +6 |
| 4 | 30 | 29 | +1 |
| 8 | 8 | 7 | +1 |
| 9 | 73 | 74 | -1 |
| 11 | 48 | 47 | +1 |
| 19 | 22 | 23 | -1 |
| 23 | 19 | 21 | -2 |
| 24 | 47 | 48 | -1 |
| 26 | 49 | 51 | -2 |
| 27 | 54 | 51 | +3 |
| 28 | 19 | 20 | -1 |
| 34 | 40 | 41 | -1 |
| 35 | 90 | 89 | +1 |
| 37 | 68 | 66 | +2 |
| 38 | 70 | 73 | -3 |
| 42 | 44 | 43 | +1 |
| 46 | 41 | 39 | +2 |
| 51 | 45 | 46 | -1 |
| 52 | 28 | 27 | +1 |
| 54 | 51 | 50 | +1 |
| 55 | 35 | 34 | +1 |
| 56 | 51 | 34 | +17 |
| 57 | 53 | 51 | +2 |
| 58 | 169 | 166 | +3 |
| 59 | 32 | 36 | -4 |
| 60 | 20 | 6 | +14 |
| 61 | 24 | 23 | +1 |
| 62 | 38 | 40 | -2 |
| 63 | 33 | 29 | +4 |
| 64 | 45 | 39 | +6 |
| 65 | 28 | 27 | +1 |
| 67 | 44 | 37 | +7 |
