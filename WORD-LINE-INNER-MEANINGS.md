# Task: inner meanings, summaries and a check by a scholar

The word by word and line by line meanings are **written and live** (pull request 1, merged December 31, 2026). This file is what is left.

## What is wanted

For every verse of every text on the site, in English and Kannada:

1. **Word by word** meaning
2. **Line by line** meaning
3. **Inner meaning**, with two separate choices under Display > Meaning:
   - **Written by AI**: in our own words, and marked as such
   - **From pravachanam**: one text for each pasuram, telling in short what a chosen speaker says, with the source and its link below it. The videos are not repeated there; they stand under Upanyasam at the pasuram. It is not cut up by minutes; the minutes stay in the data file, for checking

Every section names its source or author, and every extract keeps its link.

## Already live

- **Word and line meanings** in English and Kannada for all 4,000 pasurams, Sundara Kandam, the rest of the Ramayana, the Gita, Bhagavatam, Narayaneeyam, and the Desika and other stotras. They are in Text options > Meaning. Sources: `data/meanings/words/`. Each had one reading, by its writer (Claude), with a check that the words spell the printed lines. No scholar or Kannada speaker has read them.
- Display > Meaning has the two inner meanings. Both are off until ticked.
- `data/meanings/inner/tiruppaavai.txt`: an AI-written inner meaning for each of the 30 pasurams, and text from pravachanam for 1, 2, 3 and 5, from the English talks of Dushyanth Sridhar.
- Talks play inside the text, in YouTube's own player. A talk on several pasurams stands before the first of them; a talk on one pasuram stands after its lines. They are set out by language. Display > Meaning > Upanyasam videos in the text hides them. The list is `data/meanings/talks.txt` (455 entries), built into `preview/talks.js`. Each language has its own row, with two talks shown and the others under "more".
- `pravachanam.html`, on the main page under Every day: talks, summaries and written meanings of all texts, by the groups of the site, with a choice of language. Thiruppaavai has summaries of its six groups of pasurams, in `data/meanings/groups/tiruppaavai.txt`; the other texts have only their links so far.
- The series of the chosen speakers are added in `data/links/links.txt`.

## What is left

Each line can be its own commit, and can go live by itself when the owner says yes.

Inner meanings, written by AI and checked against commentaries:

- [x] Thiruppaavai
- [x] The other texts of Dhanur Masam: 213 verses done. 52 are left out, no commentary on them was found: all 19 of Srinivasa Gadyam, 7 of Saattumurai, 7 of Mangalasasanam, 13 of Goda Chatusloki and the like
- [x] The rest of the Divya Prabandham: 3,865 of 3,917 pasurams have one; the others have no commentary that was found. Where only one school's commentary exists, the page says so
- [ ] Sundara Kandam, sarga by sarga, 2,865 verses
- [ ] Desika stotras and the other stotras (done, January 1, 2027: 2,802 verses of Swami Desikan's, Kuresha's and Bhattar's stotras, Mukunda Mala, Paduka Sahasram and the Vishnu Sahasranamam, where a commentary was found. The other stotras remain)
- [ ] Bhagavad Gita, then Narayaneeyam, the rest of the Ramayana, Bhagavatam (the Gita is done, January 1, 2027, from Ramanuja's Bhashya, a Vadakalai presentation; where the plain meaning on the site reads differently from Ramanuja, `data/meanings/to-check.md` says so)

Inner meanings from pravachanam:

- [ ] Thiruppaavai 4 and 6 to 30 (1, 2, 3 and 5 are there)
- [ ] The other texts, where there is a good talk

Summaries and talks:

- [x] A short summary of each group (thirumozhi, sarga or chapter) for `pravachanam.html`, in `data/meanings/groups/ID.txt` (done, January 1, 2027: the thirumozhis, the 68 sargas of Sundara Kandam and the 18 chapters of the Gita, written by AI from the meanings on this site)
- [ ] Talks in Kannada and Tamil beside the English ones, where there are any. All 30 of Thiruppaavai have them; there are few for the other prabandhams

Texts without word and line meanings:

- [x] Ramcharitmanas, Hanuman Chalisa and the other Awadhi texts
- [ ] The Vedic texts: **only after an acharya has given guidance.** Do not start them alone (the owner, January 1, 2027: there is guidance; give literal translations, and teachers give the rest. Then: a literal translation for now, without commentaries. Word and line meanings are done so, marked on the page; no inner meanings)

Checking:

- [ ] A scholar reads the doubtful places in `data/meanings/to-check.md` and the words marked "(?)" on the pages
- [x] Older verse meanings that `to-check.md` reports as wrong are looked at and corrected, each with its source (750, listed in `data/meanings/corrections.md`; disputed readings left. The doubts the stotra writers raised afterwards were checked too: 108 more corrected)
- [ ] The Kannada is read by someone who speaks it

## Speakers chosen

| Texts | Speakers |
|---|---|
| All, where they have talks | Dushyanth Sridhar (first choice), Velukkudi Krishnan Swami, Chinna Jeeyar Swami |
| Thiruppaavai and the 4,000 | Speakers of the series Divyaprabandha Dhaaraa (Sri Yadugiri Yathiraja Mutt), Dr. M.A. Venkatakrishnan, Dr. Venkatesh, Karunakarachariar |
| Desika stotras and gadyams | Navalpakkam Dr. Vasudevachariar, Dr. Venkatesh, Madhavakkannan, Dr. Sreeram Jagannathan |
| Ramayana, Bhagavatam, Gita | Akkarakkani Srinidhi, Kandadai Ramanujacharya (Telugu), Dr. M.V. Ananthapadmanabhachariar, Dr. M.A. Venkatakrishnan |
| In Kannada | Dr. K.S. Narayanacharya, Elayavilli Sriram, Yamuna Ramapriya, Krishna Tapasvini |

Written sources to check against: the commentaries on koyil.org and the books of V. Sadagopan on sadagopan.org. Both are linked at the texts.

## What was found out about the videos (December 27, 2026)

- **Best source: Dushyanth Sridhar's English talks on Thiruppaavai**, 9 to 16 minutes, one for each pasuram. A new one came each day; 1 to 15 were there, and 15 had no captions yet. Look for 16 to 30.
- Velukkudi Krishnan Swami, in Tamil, about an hour and a half for each pasuram: 27 of the 30 found (not 10, 20 and 30). The two checked (2 and 12) have no captions.
- Of the talks checked, most have captions made by YouTube, none written by hand. In a Tamil talk they are in Tamil. For some Kannada talks YouTube took the wrong language (English or Indonesian), so those captions cannot be used and someone has to listen.
- Automatic captions **leave out the Tamil and Sanskrit that is quoted and spell names wrongly** ("Rahana" for Ravana). Never take a name or a quotation from them without checking it against the text.
- The videos of Chinna Jeeyar Swami found for single pasurams are 2 minutes long and seem to be recitation, not explanation. `RE7X86G0XM4` (day 14, in English, 56 minutes, not on the Swami's own channel) is a talk. More have to be found.
- Another Kannada series on single pasurams is on the channel TATVANVESHANE. Its speaker is not named in the titles, so it is not used yet.

### Talks found for the 4,000

| Text | Pasurams | With a talk |
|---|---|---|
| Thiruppallaandu | 12 | 12 |
| Periyaazhvaar Thirumozhi | 461 | 167 |
| Thiruppaavai | 30 | 30 |
| Naachchiyaar Thirumozhi | 143 | 143 |
| Perumaal Thirumozhi | 105 | 105 |
| Thiruchchandha Viruththam | 120 | 120 |
| Thirumaalai | 45 | 27 |
| Thiruppalliyezhuchi | 10 | 10 |
| Amalanaadhipiraan | 10 | 0 |
| Kanninun Siruththambu | 11 | 11 |
| Periya Thirumozhi | 1084 | 1054 |
| Thirukkurundhaandagam | 20 | 20 |
| Thirunedundhaandagam | 30 | 30 |
| Mudhal Thiruvandhaadhi | 100 | 100 |
| Irandaam Thiruvandhaadhi | 100 | 80 |
| Moonraam Thiruvandhaadhi | 100 | 70 |
| Naanmugan Thiruvandhaadhi | 96 | 46 |
| Thiruviruththam | 100 | 75 |
| Thiruvaasiriyam | 7 | 7 |
| Periya Thiruvandhaadhi | 87 | 60 |
| Thiruvezhukootrirukkai | 1 | 1 |
| Siriya Thirumadal | 40 | 0 |
| Periya Thirumadal | 78 | 78 |
| Raamaanusa Nootrandhaadhi | 108 | 73 |
| Thiruvaaymozhi | 1102 | 871 |
| **All** | **4,000** | **3,190** |

The series has more episodes than were found. Those missing show as "No talk found yet" on the page.

## Rules for the inner meanings

For the videos of each verse:

- Every good talk found goes into the list under Upanyasam (`data/meanings/talks.txt`), in the row of its language. Good means: by a chosen speaker or another known Sri Vaishnava speaker, on this very verse, and it opens and plays.
- Pick one of them for the text from pravachanam, the clearest and fullest on the inner meaning that can be followed in full. Write the text from that one only, and name it as the source below.
- The picked talk must also be in the list. The other talks are for listening, and nothing from them goes into the text.

Then:

1. Say only what the speaker says at that minute. Nothing is added, and nothing is put in a speaker's mouth.
2. Short summaries in our own words. Never copy a transcript, a caption or a commentary.
3. No audio or video is copied or extracted. The talks belong to the speakers and channels, and play in YouTube's player.
4. Listen again where the captions are broken, or leave that part out.
5. The AI-written meaning is always labelled as AI-written and not checked by a scholar. For each verse:
   - Read the commentaries first: for the Prabandham at least one Thenkalai (koyil.org) and one Vadakalai (Sadagopan); for other texts the commentary of the tradition, such as Desika's or Ramanuja's own.
   - Write in our own words, then check every sentence against them. What has no source is left out.
   - Add a part in the light of Vishishtadvaita (`va`): what the verse shows of the Lord, the soul and the world as his body, the way, the goal. Name an Upanishad, sutra or Gita verse only after looking it up.
   - Name each source with its link (`ref`). The build stops if a meaning has none.
6. Where schools or speakers differ, say whose view it is.
7. Follow the Sri Vaishnava commentaries for word meanings. If a word is unsure, mark it and leave it for the owner.
8. If a speaker or channel asks for a talk or summary to be removed, remove it.

## Formats

Word and line meanings, for each line of a verse in the text's data:

```
"w":  [["roman", "ಕನ್ನಡ", "English meaning", "ಕನ್ನಡ ಅರ್ಥ"], ...]
"le": "the line in English"
"lk": "ಸಾಲಿನ ಅರ್ಥ"
```

Inner meanings, in `data/meanings/inner/TEXT.txt`:

```
verse 5
ai en ...
ai kn ...
va en the verse in the light of Vishishtadvaita
va kn ...
ref NAME | address of the commentary it was checked against
talk VIDEO | speaker | language
at 1:24
en what is said there, in short
kn ...
```

`verse` is the number shown beside the verse (1.1.1 in texts with thirumozhis). A verse may have several `talk` lines.

Talks, in `data/meanings/talks.txt`: `from-to | video | speaker | language | what`, with the numbers of the 4,000.

## Before each stage goes live

- [ ] Every video opens, and is by the speaker named
- [ ] Every extract was compared with the talk at its minute
- [ ] Kannada read through by someone who speaks it
- [ ] The notes under Display > Meaning say how far the work has come
- [ ] `python3 tools/site/build_site.py` runs through
- [ ] Looked at on a phone and a computer, light and dark
- [ ] The owner says yes to publishing
