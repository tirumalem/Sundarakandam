# Task: every page in the language of the site

The start page has one choice of language: English, ಕನ್ನಡ or संस्कृतम्. Today it changes the texts, the sankalpam and the panchangam.
Everything else is still in English. This task takes the choice to the rest of the start page and to the other pages.

Nothing is built yet. Merging this file changes nothing on the site.

## How it works today

- `tools/site/back.js`: `LANGUAGE.now()` gives `en`, `kn` or `sa`; `LANGUAGE.set()` changes it. It is the first script of every page.
- `tools/site/pan-kn.js`: the panchangam. The page is made in English; then each piece of text is looked up and put into Kannada or Sanskrit.
  A piece that is not known whole stays in English. The English is kept, so changing back gives exactly the old page.
- `tools/site/steps-kn.js`: the steps of the tarpanam pages in Kannada, with a button of its own.
- `tools/site/home.js`: `speak()` is called when a language is chosen.

## Proposal

1. One shared file, for example `tools/site/words-kn.js`, used by every page in the way of `pan-kn.js`: a list of English phrases with their
   Kannada and, where it is sure, Sanskrit; patterns for numbers and dates ("14 texts", "Day 20: sargas 39 and 40", "in 2 days").
   It also covers the hints in empty boxes and the labels read out by screen readers.
2. It looks again when a part of the page is redrawn. It leaves alone the texts, the mantras, names typed by the user, links, and the
   pages' own Kannada.
3. Other scripts look up English words in the page's data (for example `reader.js`, `home.js` and `achara.html` with `UT.practice`).
   So change only what is shown, never the data.
4. Sanskrit: headings, names, days and times. Long explanations stay in English unless someone who knows Sanskrit writes them.

## Order of work, and the size of each page

Counted in the browser on 2027-01-01, each different piece of text once. Lists of names and choices are in the count, so the true work is smaller.

| Step | Page | Pieces | Words |
|---|---|---|---|
| 1. Sample for the owner | `index.html`, the first view without the panchangam | about 125 | about 450 |
| 2. Small pages | `suggestions.html` | 16 | 100 |
| | `videos.html` | 14 | 100 |
| | `space.html` | 27 | 280 |
| 3. Pages used often | `settings.html` | 249 | 1,000 |
| | `sankalpam.html` | 284 | 970 |
| | `birthdays.html` | 201 | 620 |
| | `utsava.html`, its first view; each rite has more | 241 | 930 |
| | `parayana.html` | 644 | 2,400 |
| | `adhyayana.html` | 558 | 1,600 |
| 4. Reading page | `read.html`: the bar, Text options, buttons and messages only | to be counted | |
| 5. Long writing | `achara.html` | 292 | 2,800 |
| | `dinachari.html` | 362 | 3,600 |
| | `learn.html` | 263 | 2,800 |
| | `pravachanam.html`: headings; names of talks stay as they are | 570 | 2,700 |

Show the owner step 1 before going on. Each step can be its own pull request.

Step 5 is real translation, of rules and meanings. Put the Kannada in the data files beside the English
(`data/achara/`, `data/learn/`), so that it can be corrected there. Do not put it in the script.

The inner views of the start page (festivals, tarpanam, stotras, Divya Prabandham) come with step 1 or right after it. Many names there have Kannada already.

## Rules

- All the rules in the guide of the project hold: plain wording, sources named, Vadakalai sampradaya, nothing private.
- Kannada written by AI is marked so on the page, as not checked by a scholar. The panchangam has such a note.
- Use one Kannada word for one thing on all pages. Begin from the words in `pan-kn.js`, `steps-kn.js` and `utsava.js`.
- English stays exactly as it is now, and is what new visitors see.
- Do not change the letters of any text or mantra.

## Done when

- Each page follows the choice, and keeps it when one goes from page to page.
- Changing to English gives the same page as before, letter for letter.
- No line is half in one language and half in another, except names and web addresses.
- Looked at in Chrome and Safari, light and dark, and at a phone width: Kannada words are longer, so buttons and tiles must still fit.
- Searching, printing and saving as PDF work as before.

## Questions for the owner

1. The title "Srivaishnava Documents": keep it in English, or ಶ್ರೀವೈಷ್ಣವ ಗ್ರಂಥಗಳು?
2. For Sanskrit, should explanations stay in English, or be shown in Kannada?
3. Should the tarpanam pages drop their own Kannada button and follow this choice?
4. Who can read through the Kannada?
