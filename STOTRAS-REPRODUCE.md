# How the stotras/ pages were made

`stotras/index.html` follows the list at https://www.prapatti.com/stotrasbycategory: the same 36 categories, and a 37th of our own, Ashtottarams (every 108-name text of the site),
the folders inside them (Paduka Sahasram, Narayaniyam, the Ramayanas, ...) and the texts in the same order.
Each text is a chanting page in the same format as the rest of the site: Devanagari as printed, Kannada and English
lines, chanting splits, sandhi vibhajanam, and English and Kannada meanings.

## The steps

1. `python3 tools/prapatti_catalog.py` reads the prapatti.com category and folder pages and writes
   `data/prapatti/catalog.json` (each row: name, author, PDF or folder link).
2. Each PDF's text layer was cut into pieces of a few hundred lines. A Claude agent wrote each piece in the
   `data/stotras` text format (see the docstring of `tools/stotra.py`), and a second agent checked it.
   A letter check compared every piece with the PDF text: the letters of the chanting lines must equal the letters
   of the PDF, apart from page furniture (running titles, page numbers, the www.prapatti.com watermark).
   The PDF text layer breaks some letters (`. s` for ṣ, `” s` for ś, `j~ n` for jñ); the check undoes those.
3. The pieces of each text were joined into `data/prapatti/<slug>/part-NN.txt` (one file per section of the PDF)
   with `text.json` (name, PDF, author, mode).
4. `python3 tools/prapatti_naal_links.py` matches the Naalaayiram rows to the pages in `naalayiram/` and writes
   `data/prapatti/naalaayiram-links.json`.
5. `python3 tools/prapatti_site.py` converts every `part-NN.txt` to `part-NN.json` (with `tools/stotra.py`; the
   .json files are not kept in git), builds one page per text with `tools/build.py`, and writes the category and
   folder lists. A text that already has a page at the top of the site links to that page instead.
   The pages link one copy of the fonts, `stotras/fonts.css`, instead of each carrying 890 KB of them.

## Known limits

- The meanings were written by Claude and are not reviewed by a scholar.
- Rows in the prapatti.com list that are links to other sites, or audio, are shown as links.
- Two Tamil PDFs (Ranga Ranga, Tirunarasingat Tirumaale) use an old font whose text layer cannot be read
  letter by letter; their text was decoded by the agents and could not be checked mechanically.
- Where the PDF's footnotes give other readings (the second Lakshmi Sahasranama and Namavali), the footnotes are
  kept as `#` comments in the text files and are not shown.
