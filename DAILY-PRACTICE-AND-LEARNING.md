# Task: Ekadashi, daily practice, learning for children, and sources on every page

**This is a proposal. No page is written yet.** It has a first draft of the rules with their sources, a suggestion for each open choice, and the order of work.
The draft was put together with AI from the sources named and has not been checked by a scholar. Where sources differ, both are given and the owner and their acharya decide.

## What was asked for

1. Ekadashi and Dvadashi: fasting and breaking the fast
2. Practice around the nitya karmas: plucking tulasi, ashaucha, haircut, using the bathroom, and related topics
3. A learning section for children on Srivaishnava philosophy
4. The Alvars and what they teach
5. The parts of prayer explained, and their benefits
6. Adhyayana and anadhyayana rules
7. A source for every section
8. A sweep of the site to add references where they are missing
9. Poojas by day

## Suggestion: where it goes

| Main page section | New card | Page |
|---|---|---|
| Every day | **Today's practice**: what this day asks for and what to avoid | `achara.html#today` |
| Every day | **Daily rules**: tulasi, haircut, bathroom, ashaucha, bath, food | `achara.html#rules` |
| Festivals and rites | **Ekadashi and Dvadashi**, with the next dates for the place | `achara.html#ekadashi` |
| Stotras and Vedas | **When to recite**: adhyayana and anadhyayana | `achara.html#anadhyayana` |
| General | **Learn**: for children, the Alvars, the parts of prayer | `learn.html` |

Two new pages, not one more part of `utsava.html`, which is already long. Text goes in `data/achara/*.txt` and `data/learn/*.txt`, one entry a line, each with a required `src`. **The build should stop when an entry has no source.** That keeps rule 7 true for ever.

**Start small:** Ekadashi and Today's practice first. The site already finds Ekadashi, the tithi, the star and the sankramana for a place (`tools/site/utsava.js`, `almanac.js`), so these need little new reckoning and are of use every day.

## Sources

| Short | Source | Used for |
|---|---|---|
| SU | [Sudarsanam, answers on acharam and anushthanam](https://sudarsanam.sampradayamanjari.org/acaram-anushtanam/) | Main source for practice |
| DS | [Dharmasindhu, in English](https://www.kamakoti.org/kamakoti/dharmasindhu/bookview.php?chapnum=5) | General dharmashastra, marked as not only Srivaishnava |
| AP | [Apastamba Dharma Sutra, with Haradatta](https://vishvasa.github.io/vedAH_yajuH/taittirIyam/sUtram/ApastambaH/dharma-sUtram/) | Anadhyayana (1.3.9 to 11), daily conduct of a householder (1.11.30 to 32), achamanam (1.5.15), the five great yajnas (1.4.12 to 13) |
| KA | [koyil.org, the Alvars](https://acharyas.koyil.org/index.php/azhwars/) | Lives of the Alvars |
| KE | [koyil.org, education](https://pillai.koyil.org/) | Lessons for children |
| KG | [koyil.org, anadhyayana kalam](https://granthams.koyil.org/2013/11/23/anadhyayana-kalam-and-adhyayana-uthsavam/) | Divya Prabandham in the anadhyayana time |

KA, KE and KG are largely of the Thenkalai tradition. Use them for lives and stories; for practice, SU comes first. Where the two differ, say so. AP is named by chapter from its list of contents; **read the sutras before quoting them.** Look also for the published guides of Ahobila Mutt and Andavan Ashramam.

---

## Draft 1. Ekadashi and Dvadashi

**The fast** (SU)
- Best without water. If that is not possible: water; then fruit and milk; then a light tiffin.
- Cooked rice is avoided by everyone, also rice prasadam such as curd rice or puliyodarai. Wheat, such as chapati, may be eaten.
- It is kept in every fortnight, also during ashaucha, and by women during their period.
- One who fasts takes Perumal's tirtham once, and puts the tulasi behind the ear and does not eat it.

**If a shraddham falls on Ekadashi** (SU): it is done as usual. The one who does it does not eat rice, and smells the last morsel and does not eat it.

**Breaking the fast on Dvadashi** (SU)
1. Aradhanam for Perumal, and for the acharya's padukas where the family has them.
2. Take the tirtham, and offer the food.
3. Do parishechanam to plain rice with ghee.
4. First eat sundakkai fried in ghee, agathi keerai and nellikai, without salt; then the meal. No tamarind (SU, on the parana menu).

**On a short Dvadashi** aradhanam may be done before sunrise, so that the fast is broken in time (SU).

**Suggestions**
- Show the next Ekadashi and the Dvadashi morning for the place, with the time by which to break the fast. The parana time (after Hari Vasara, before Dvadashi ends) needs a source and a check against a printed panchangam for a year.
- Say once that it is the Vaishnava day, which can be a day later than in a general calendar.
- Put health first: children, the old, the sick, those with diabetes and expectant mothers eat what they need.
- Link the existing Vaikuntha Ekadashi and Kaisika Ekadashi pages and do not write them again.

## Draft 2. Daily rules

**Plucking tulasi** (SU)
- Not on Tuesday, Friday, Amavasya, the first day of a solar month, or Dvadashi.
- Better not on Manvadi and Yugadi days either; this is not strictly kept.
- On Ekadashi it may be plucked. Some elders avoid it if Dvadashi begins the same day.
- *Differs:* the person asking also names Saturday and Sunday; the answer does not repeat them.
- Leaves plucked the day before may be used. *Source to find.*

**Haircut and shaving** (SU)
- Best on Monday and Wednesday. Never on Tuesday or Saturday.
- Not on Shashthi, Ashtami, Ekadashi, Dvadashi, Chaturdashi, Purnima, Amavasya or a fasting day; Chaturthi is not favoured. Not under Bharani and Krittika.
- Friday is avoided, above all by one whose mother is living.
- Not on a tarpanam day, nor by a husband while his wife is expecting.
- *Differs:* DS also names Navami.

**Ashaucha** (SU)
- Sandhyavandanam is still done, in the short form: Gayatri ten times, with the mantras in the mind and not aloud.
- Someone without ashaucha, or a child, lights the lamp.
- Ekadashi is still kept, and so is eclipse tarpanam.
- The number of days goes by the relation, for example three days for the mother's brother's wife.
- **Suggestion:** do not make a calculator or a full table. A mistake here matters, and families differ. Give the general rules and send people to their acharya. SU also names a website of its own for the number of days.

**Using the bathroom**
- To read first: AP 1.11.30 to 31, with Haradatta. Likely headings: the sacred thread on the right ear, silence, direction, washing, then achamanam.
- **Suggestion:** a short, plain list, with what can be kept in a flat or an office. Nothing is written until the sutras are read.

**Related topics worth adding:** head bath and oil bath (SU has the days), achamanam, wearing urdhvapundra, what to do on a journey (SU: sandhyavandanam in the mind), food rules and parishechanam, visiting after a death (SU has the days), cooked food left over, lamp and wicks (SU).

## Draft 3. When to recite: adhyayana and anadhyayana

| | At home | In the temple |
|---|---|---|
| Veda, on anadhyayana days | Not recited (SU) | The daily recitation goes on (SU) |
| Veda, at sunset (pradosha) | Not studied (SU) | Goes on where it is the custom (SU) |
| Maha Pradosha | Silence; not the Vishnu Sahasranama (SU) | Goes on in a festival or an arranged recitation (SU) |
| Divya Prabandham, in its anadhyayana time | Not recited, but Thiruppavai and Thiruppalliyezhuchi are in Margazhi (SU) | See the Adhyayana Utsavam page |

- Which days are anadhyayana for the Veda: AP 1.3.9 to 11. Read, then list.
- The two meanings of the word, for the Veda and for the Divya Prabandham, must be told apart at the top of the page.
- **Suggestion:** a small line on the reading pages of those texts, on those days only: "Today is an anadhyayana day". It can be switched off in Text options and does not hide the text.
- To decide: whether mantras inside a rite (sandhya, aradhanam, tarpanam) are free from the rule. *Source to find.*

## Draft 4. Learn, for children

Ten short lessons of about 150 words, each with one picture, one line to learn by heart, one question and its source. English and Kannada.

1. Who is Narayana, and why Lakshmi is always with Him
2. Who am I? The soul, the body and the Lord within (the three tattvas)
3. The world is real, and is His body: Vishishtadvaita in simple words
4. Why we bow and wear the namam
5. Prahlada: He is everywhere
6. Gajendra: call, and He comes
7. Vibhishana: surrender, and the promise He gave at the sea
8. Ramanuja on the tower of Thirukkoshtiyur: sharing what is good
9. Swami Desikan, and what prapatti is
10. What a day of a Srivaishnava child can be like

**Suggestions**
- Link each lesson to a text on the site: 6 to the Gajendra Moksha, 7 to the Ramayana.
- Take the teaching from Swami Desikan's works and Ramanuja's Gita Bhashya and Vedartha Sangraha, and name the place.
- Make lesson 7 first as the sample, and have a parent and a child read it before the others are written.

## Draft 5. The Alvars

Names, birth stars and their texts are already on the site (`STARS` in `tools/site/utsava.js`). Each gets a card: birth star and next date, birthplace, works with links, a short life, the main teaching, one pasuram with its meaning.

The teachings below are a first outline from general knowledge. **Each has to be checked against KA and the pasurams before it is shown.**

| Alvar | Work | Main teaching, in a line |
|---|---|---|
| Poigai | Mudal Thiruvandadi | The world itself is the lamp that shows Him |
| Bhutam | Irandam Thiruvandadi | Love is the lamp |
| Pey | Moonram Thiruvandadi | He is seen, and Sri with Him |
| Thirumazhisai | Naanmugan Thiruvandadi, Thiruchanda Viruttam | Narayana alone is the cause and the refuge |
| Nammalvar | Thiruvaimozhi and three more | The soul belongs to Him; surrender at His feet |
| Madhurakavi | Kanninun Siruttambu | Devotion to the acharya is enough |
| Kulasekhara | Perumal Thirumozhi | Longing for the company of His devotees |
| Periyalvar | Thiruppallandu, Periyalvar Thirumozhi | Wishing Him well; the love of a mother for Krishna |
| Andal | Thiruppavai, Nachiyar Thirumozhi | Seek Him together, and ask only for service |
| Thondaradippodi | Thirumalai, Thiruppalliyezhuchi | The greatness of His name; waking Him with service |
| Thiruppaan | Amalanadipiran | Seeing His beauty from foot to face |
| Thirumangai | Periya Thirumozhi and five more | The divya desams, and the name Narayana |

## Draft 6. The parts of prayer

For each: what is done, why, and the benefit **as a named text gives it**.

Achamanam · pranayamam · sankalpam · urdhvapundra · bath · japam · archana · dhupa and dipa · naivedyam · tirtham and tulasi · pradakshina · namaskaram · sattrumurai · satvika tyaga · reciting stotras (phala shruti)

**Suggestions**
- Begin with satvika tyaga: in this tradition the rite is done as service, to please the Lord, and not for its fruit. Then the benefits are told in the right light.
- Quote a benefit only from the text's own phala shruti or a named shastra. No health claims.
- Link each part to its step on the sandhyavandanam and aradhanam pages.

## Draft 7. Poojas by day

**Suggestion:** go by what the day is in the almanac, not only by the weekday. A list of a god for each weekday is common elsewhere, but it does not fit well with a tradition that worships Narayana alone. SU is also the place to look for the few weekday customs.

| The day | What it asks for | Page |
|---|---|---|
| Every day | Sandhyavandanam, aradhanam, Nityanusandhanam | ready |
| Ekadashi | Fast | new |
| Dvadashi | Parana, paduka aradhanam; no tulasi plucked | new |
| Amavasya, first day of a solar month | Tarpanam; no tulasi, no haircut | ready |
| Shravana star | Shravana vratam, where the family keeps it | source to find |
| Alvar's or acharya's star | Their thaniyan and work | ready |
| Eclipse, Mahalaya, festivals | Their own rules | ready |
| Friday, Saturday and other weekday customs | Lakshmi, Venkatesa | source to find |

"Today" on the main page can show one line from this, such as "Dvadashi: parana before 8:40; do not pluck tulasi".

## Draft 8. The sweep for references

1. A small script lists every page, rite, festival and text, and whether it shows a source.
2. The list goes in `SOURCES-TO-FIND.md`, most used pages first.
3. Fill the gaps. What has no source is marked "Source not known" and is not guessed.
4. Every page gets its sources in the same place, at the foot, in the same form: name, chapter or page, link.
5. Check that every link opens.

Known from a first look: the rites on `utsava.html` have a foot with sources; the festivals keep theirs in `data/festivals/festivals.txt`. The texts, `index.html` and `read.html` are still to be looked at.
**Only published books and sites are named. A private document is never named: ask the owner.**

---

## Order of work

- [x] 1. The build rule for sources, and the list of what lacks one
- [x] 2. Ekadashi and Dvadashi
- [x] 3. Today's practice, and poojas by day
- [x] 4. Daily rules: tulasi, haircut, ashaucha, bathroom, related topics
- [x] 5. Adhyayana and anadhyayana
- [x] 6. The Alvars
- [x] 7. The parts of prayer
- [x] 8. Lessons for children: one sample, then the rest
- [ ] 9. Fill the missing references

Left over on January 1, 2027:
- 8: the lessons have no pictures yet. A parent or acharya should read them, above all 8 and 9.
- 9: two texts (Maaruti Raaya, Dehi Mangalam) and three pages (adhyayana, aradanam-pers-short, parayana) still name no source. Only the owner knows where they came from; see `SOURCES-TO-FIND.md`.

Each can go live by itself, after the owner's yes. Show a sample before each new kind of page.

## For the owner to decide

1. Two new pages as suggested, or everything within the pages there are?
2. Today's practice on the main page: shown to all, or only when switched on in Settings?
3. Ashaucha: general rules only, as suggested?
4. Poojas by day: by the almanac, as suggested, or also a god for each weekday?
5. Lessons: for what age? Suggested: 8 to 12.

## For the acharya

- The parana menu, and whether tulasi is plucked on an Ekadashi with Dvadashi
- Haircut on Friday, and the days where sources differ
- Which recitations are free from the anadhyayana rule

## Rules that apply

`CLAUDE.md`, where it is present, and in any case: ask before anything goes to `main`; the repository is public, so nothing private; do not edit `preview/` by hand; our own words, with the source linked; text by AI is marked so; plain, short wording.
