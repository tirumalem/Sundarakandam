# Writing a piece of an epic

You are given verses of a Sanskrit epic in Roman letters (IAST), exactly as printed. For every verse you write
the chanting breaks, the word split and two meanings. The words themselves come from the print: **never add,
drop or change a letter**, even if a reading looks wrong. A script compares every letter.

## The job file

    @ 1
    tapaḥsvādhyāyanirataṃ tapasvī vāgvidāṃ varam |
    nāradaṃ paripapraccha vālmīkirmunipuṅgavam ||

`@ 1` starts a verse. Each line under it is one half-verse. `¦` marks where the print itself breaks a line.
Lines starting with `#` are notes (who is speaking): do not copy them into your meaning unless the verse needs it.

## What you write

    @ 1
    tapaḥ svādhyāya nirataṃ / tapasvī vāg vidāṃ varam
    nāradaṃ paripapraccha / vālmīkir muni puṅgavam
    s: tapaḥ-svādhyāya-niratam tapasvī vāk-vidām varam // nāradam paripapraccha vālmīkiḥ muni-puṅgavam
    me: The ascetic Valmiki asked Narada, the great sage devoted to austerity and study and foremost among the eloquent:
    mk: ತಪಸ್ಸು ಮತ್ತು ವೇದಾಧ್ಯಯನದಲ್ಲಿ ನಿರತರಾದ, ವಾಗ್ಮಿಗಳಲ್ಲಿ ಶ್ರೇಷ್ಠರಾದ ಮುನಿವರ್ಯ ನಾರದರನ್ನು ತಪಸ್ವಿಯಾದ ವಾಲ್ಮೀಕಿಯು ಪ್ರಶ್ನಿಸಿದನು:

1. **One chanting line for each half-verse given**, the two padas separated by ` / `. No dandas, no numbers.
   Where the print has `¦`, the `/` normally goes there. For a long metre, `/` goes at the caesura nearest the middle.
2. **Put a space wherever a chanter can take the words apart** (the script keeps the print's own spaces):
   - between members of a compound: `muni puṅgavam`;
   - a consonant joined by sandhi moves with the following vowel: `pada manveṣṭuṃ`;
   - a merged long vowel stays on the first part: `cāraṇā carite`, `sūryasyā stamayaṃ`;
   - an r that stands for a visarga stays with its own word: `vālmīkir muni`, `vihitair divyaiḥ`;
     the same for s, ś, ṣ that stand for a visarga: `rāmas tu`, `sālāś cānye`;
   - after a vowel merger the half consonant stays with the part before it: `mahātmanām`, `rāmārthaṃ`,
     `rākṣaseṣvabhigamyate`;
   - never split an aspirate (kh, gh, th, dh, bh …) or the vowels ai, au.
   No chunk should be longer than about three words joined together.
3. **`s:`** is the sandhi vibhajanam: every word in its form before sandhi, compounds joined by hyphens,
   one part for each half-verse, the parts separated by ` // `. Roman letters only.
4. **`me:`** is a short, faithful English meaning of this verse alone, in plain words. **`mk:`** is the same
   sense in simple modern Kannada, in Kannada script only. Translate what the verse says: no commentary, no
   moralising, nothing that is not there. When a sentence runs over several verses, give each verse its own part
   of it. Use the common forms of names (Rama, Sita, Krishna, ರಾಮ, ಸೀತೆ, ಕೃಷ್ಣ).

## Prose passages (`@ 5 prose`)

The whole passage is one job line. Write it as several chanting lines, one for each phrase that can be said in
a breath (about 16 to 32 syllables), ending each with `,` or, at the end of a sentence, `|`. Keep the same
spacing rules. Then one `s:` line for the whole passage, `me:` and `mk:`. Keep `prose` after the number.

## Finishing a piece

Write the whole piece to `WORK/out/PIECE.txt`, then run

    python3 tools/epic.py check WORK PIECE

Fix what it reports (edit only those verses) and run it again until it says `OK`. A piece that has not passed
does not count.
