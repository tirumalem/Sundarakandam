# Revising the Sundara Kandam to follow the prapatti.com text

**Status (13 Dec 2026): planned, not started.** Read this file, then `RUN.md`, before doing any of it.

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

## Plan (owner's choice: change only what differs)

Work one sarga at a time; finish a sarga before starting the next.

1. **Missing and moved verses first** (about 120 verses): Sargas 56, 60, 63, 64, 67 and the 59/60 boundary,
   then the other sargas whose counts differ.
2. **Then word variants in every sarga**: read each page image and compare it verse by verse with `o`.

For each sarga:

- Render its pages and read them. Make `o` match the PDF exactly, with the PDF's verse grouping and numbering.
- For a changed or new verse, rewrite `d`, `e` (regenerate with `tools/iast.py`), `s`, `me`, `mk` under
  the rules in `RUN.md` (chanting split rules 1–5, including the r/स्/श् rule). An unchanged verse keeps its fields.
- Set `"source"` to `"https://www.prapatti.com/slokas/sanskrit/Raamaayanam/sundarakaandam.pdf (Sunder Kidambi), pages P–Q"`.
- Run `python3 tools/check.py data/sarga-NN.json` (0 errors), then `python3 tools/build.py`.
- Add a line to `progress.md`: sarga, what changed (added, removed, moved verses; each word variant), usage at the end.

## Usage estimate

Measured on the first build: Sargas 1–32 (about 1,500 verses) used about 38% of a weekly allowance.

- Step 1 (missing and moved verses): about 5–8% of a week.
- Step 2 (read all pages, fix word variants): about 15–25% of a week, depending on how many verses differ.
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
