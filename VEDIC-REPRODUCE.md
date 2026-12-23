# The Vedic texts

The 58 texts listed at https://www.prapatti.com/categories/vedictexts, as pages in the "Vedic texts" category of the
site (`preview/`, built by `tools/site/build_site.py`). Each mantra shows the print's lines in Devanagari and Kannada,
chanting splits in Devanagari, Kannada and English, the sandhi vibhajanam, and meanings in English and Kannada.

## What is from the source and what is not

- The words and svara marks are read from prapatti.com's English (transliteration) PDFs, prepared by Sunder Kidambi.
  The text layer of their Sanskrit and Kannada PDFs is garbled, so the Devanagari and Kannada lines are written out
  from the transliteration by `tools/vedic.py`. They were compared by eye with the Sanskrit and Kannada PDFs for one
  page of Bhagya Suktam only.
- The chanting breaks, sandhi splits, grouping into mantras and both meanings were written by Claude. Scripts check
  that every printed line is there, letter for letter and svara for svara; they cannot check that a split or a meaning
  is right. A second agent reviewed each piece. No scholar has read them. `data/vedic/REVIEW-NOTES.md` lists what the
  reviewers were still unsure of: a good place for a knowledgeable reader to start.
- Purusha Suktam was made earlier, by the same rules, as the sample.

## Making them again

PDFs are not kept in the repository. Put them in an empty folder of their own as `WORK/pdf/SLUG_english.pdf`, from
`https://www.prapatti.com/slokas/english/SLUG.pdf` (SLUGs: `data/vedic/catalog.json`). Needs `pdfplumber`.

    mkdir -p WORK/lines
    python3 -I tools/vedic_extract.py WORK/pdf/SLUG_english.pdf > WORK/lines/SLUG.json    # each text
    python3 tools/vedic_chunk.py WORK          # pieces of about 120 lines, and annotation jobs in WORK/jobs
    # annotate each piece into WORK/out, and check it:
    python3 tools/vedic_check.py WORK/src/SLUG.N.txt WORK/out/SLUG.N.txt
    python3 tools/vedic_join.py WORK           # data/vedic/SLUG/text.txt
    python3 tools/site/build_site.py

The format of an annotated piece is described at the top of `tools/vedic_check.py`, that of `text.txt` at the top of
`tools/vedic.py`. Edit `data/vedic/SLUG/text.txt` to correct a text, then run the site builder.

Long texts are split into sections at the print's summary lines, labelled by the anuvaka numbers those carry. Bhu
Suktam, Pancha Suktam and Taittiriya Upanishad are also in the stotra lists (without svara marks); the Vedic pages of
these three have the ID `veda-SLUG`.
