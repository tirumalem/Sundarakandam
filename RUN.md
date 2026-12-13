# Sundarakandam: how each automatic run works

Master rules: the "Sundarakandam format instructions" doc
(https://claude.ai/artifact/9w1QsTGoXVtiyPmoWP7H3a). This file is the short working copy of those
rules, so a run does not need to read the doc. If the two disagree, the doc wins.

## Usage budget (check before and during the run)

The owner uses the same Claude Pro plan for other work, so this project may use up to 80% of each 5-hour window (owner's choice, 11 Dec 2026) and keeps a weekly reserve.

1. At the start, call the `get_usage` tool (mcp__ccd_session_mgmt__get_usage).
   - If the **5-hour limit is 80% or more used**, or the **weekly limit is 60% or more used**,
     stop at once with a one-line reply. Do not write a "skipped" line to `progress.md`:
     the task runs every hour so it picks up soon after each reset, and skips are frequent.
2. Work in batches of 10 verses. After every batch, save, then call `get_usage` again.
   Stop when the 5-hour limit reaches 80% or the weekly limit reaches 60%.
3. If `get_usage` is not available, do at most 20 verses and stop.
3a. **One sarga per run (owner's rule, 11 Dec 2026):** when the sarga being worked on is complete,
    run check and build, log it in `progress.md`, send a desktop notification with the
    PushNotification tool (for example "Sundarakandam: Sarga 21 complete, 45 verses, 0 errors"),
    and end the run, even if usage is under 80%. The next hourly run starts the next sarga.
    If the run has to stop at 80% partway through a sarga, it does not notify.
4. Keep the run lean: do not read the whole page or the font-filled HTML; read only this file,
   `progress.md`, and the sarga file being worked on.

## Which verses to do

- **All 68 sargas are complete (12 Dec 2026) and follow the prapatti.com PDF (13 Dec 2026).** If every `data/sarga-NN.json` is `"complete": true`,
  there is nothing to write: stop with a one-line reply, and never create `sarga-69.json`.
  What remains is the owner's review listed at the end of `progress.md`.
- Data lives in `data/sarga-NN.json` (two-digit sarga number). A sarga with `"complete": false`
  is unfinished: continue it from the next verse. Otherwise start the next sarga number.
- The Sundara Kanda (southern recension, as commented on by Govindaraja) has 68 sargas.
  When a sarga is finished, set `"complete": true` and the total verse count.

## Source text

- Use the southern recension (dakshinatya patha), Govindaraja's text; reference edition
  T. R. Krishnamacharya, Kumbakonam 1911.
- **The Sundara Kandam now follows the prapatti.com text** (Sunder Kidambi's Srivaishnava parayana
  edition; see `PDF-REVISION.md`), which the owner chants from: copy verses from its page images, with its
  grouping and numbering. All 68 sargas were revised to it on 13 Dec 2026.
- For other texts, prefer a public online copy of the southern text (for example valmikiramayan.net, which
  gives the Devanagari verses of each sarga). Copy the verses exactly; record the URL in `"source"`.
- If no online text can be reached, write from knowledge and set `"source"` to
  `"memory (unverified)"`. Never guess silently.

## Fields for each verse (same as the page build spec)

- `o`: original, the half-verse lines exactly as printed (usually 2), the last ending `॥ N ॥`.
- `d`: chanting split in Devanagari, 2 padas per half-line (8 syllables each); every even pada
  ends with ` ।` except the last, which ends with ` ॥`.
- `e`: the same padas in exact IAST; `|` and `||` for the dandas.
- `s`: sandhi vibhajanam, one line per half-line of `o`, Devanagari only, compounds joined by
  hyphens, each line ending ` ।` and the last ` ॥`.

### Verses that are not 4 padas

Chant them as printed; never regroup or move half-lines between verses.

- **3 half-lines (6 padas):** `o` has 3 lines, `d`/`e` have 6 padas (` ।` after padas 2 and 4,
  ` ॥` after 6), `s` has 3 lines. Chanted straight through, with the long pause only at the end.
- **1 half-line (2 padas):** `o` has 1 line ending `॥ N ॥`, `d`/`e` have 2 padas (the second
  ends ` ॥`), `s` has 1 line. Chanted as one line, then on to the next verse.
- Keep the grouping and numbering of the source edition. Editions group these floating
  half-lines differently, so note every such verse in `progress.md` for checking against the
  Kumbakonam text. `check.py` prints a warning for each one; that warning is expected.
- `me`: short English meaning. `mk`: Kannada meaning, same sense, simple modern Kannada.
- Kannada lines and simple English are made by the page itself: never write them.
- Visarga (ः / `ḥ`) in simple English follows recitation practice. At the end of a pada,
  where the chanter pauses, the vowel before it is echoed: aḥ → aha, āḥ → aaha, iḥ → ihi,
  īḥ → eehi, uḥ → uhu, eḥ → ehe, oḥ → oho, aiḥ → aihi, auḥ → auhu (रामः → raamaha,
  कपिः → kapihi). Inside a pada it stays a plain h (धीरः सलिल → dheerah salila). The page
  does this itself from `e`; in `e` keep the plain IAST `ḥ`.
- Retroflex letters in simple English are capitals, so they stay apart from the dental ones:
  ट ठ ड ढ ण → T Th D Dh N, ष → Sh, while श → sh and त थ द ध न stay t th d dh n
  (रावण → raavaNa, अन्वेष्टुं → anveShTum, शत्रु → shatru). ञ and ङ stay n, since they almost
  always stand before their own class (काञ्चन → kaanchana, अङ्ग → anga). The page does this
  itself from `e`.

## Chanting split rules (letters are never changed, only spaces added)

1. Break between members of a compound.
2. A consonant joined by sandhi moves with the following vowel: पद मन्वेष्टुं, गवाम्पति रिवा बभौ.
3. A merged long vowel stays on the first chunk: चारणा चरिते.
4. A half-consonant before another consonant may end a chunk.
5. An r that stands for a visarga (or ends a word, as in पुनर्) stays with its own word: वाल्मीकिर् मुनि
   पुङ्गवम्, विहितैर् दिव्यैः, पुनर् लङ्कां (owner's rule, 12 Dec 2026: chant valmikir muni, never valmiki rmuni).
   It never starts a chunk, and at a pada end it stays too. But an r that belongs to the next word after a
   vowel merger stays with that word, per rule 3: महा र्णवः (arṇava), कार्या र्थं (artha), वानर र्षभः (ṛṣabha),
   अथो र्ध्वं (ūrdhva), सागरस्यो र्मि (ūrmi).
   The same holds for a visarga that became स्, श् or ष् before t, c or ṭ (owner's rule, 13 Dec 2026):
   रामस् तु, ततस् तेनैव, विहितैश् चित्रैर्, सालाश् चान्ये. But a word that itself begins with the
   sibilant keeps it: वर स्त्रियः, मणि स्तम्भैः, हि स्यात्, हरि श्रेष्ठ; and a merger keeps the split:
   अतिमात्रा स्य (atimātra-āsya), सूर्यस्या स्तमयं (astamaya). Use the word split (`s`) to tell them apart:
   move the sibilant only when the word before it ends in ः there.
   After a vowel merger, the half consonant joins the chunk before it (owner's decision, 13 Dec 2026):
   महात्मनाम् (not महा त्मनाम्), मारुतात्मजः, राक्षसेष्वभिगम्यते, वदन्त्यन्ये, महार्हाणि, रामार्थं.
   So a chunk never starts with half a consonant left by a merger; it may start that way only when
   the next word itself begins so (विकृतैः स्वरैः, इव द्विपः). A word-final consonant carried over
   (रावणा द्विनिवृत्त = रावणात् वि-, एत न्मे) is not a merger and is not covered by this rule.
   `tools/joinmerger.py` applies it to existing data.
6. Each pada stays whole: chunks never cross a pada boundary.

### Two chanting splits: Full and Middle way

The page has a **Full split / Middle way** switch. Only the Full split is written in the data (`d`, `e`).
The Middle way is made at build time by `tools/middle.py`: words joined by sandhi stay together
(रामस्तु, पदमन्वेष्टुं, वाल्मीकिर्मुनि), while compound members that meet unchanged stay apart
(शोक सन्तप्तो, पुष्प मयो, मुनि पुङ्गवम्). A gap is kept if the printed original has a space there, or if
the vibhajanam shows the same letters on both sides of a hyphen or space; otherwise it is joined. So write
`d` and `s` carefully and the Middle way follows; never write it by hand.

## After each batch

1. `python3 tools/check.py data/sarga-NN.json` — fix every ERROR (changed letters, missing fields,
   wrong line counts, misplaced dandas).
   Metre warnings: re-read the pada; real 9-syllable padas exist, so leave a true one and note it.
2. `python3 tools/build.py` — rebuilds `Sundarakandam.html` (the shareable offline file).
3. Add a line to `progress.md`: date, sarga, verses done, source, usage at the end, any notes.

Do not publish, share, email or upload anything. The owner reviews and publishes.
