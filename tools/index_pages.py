"""Write dhanur-masam.html (the Dhanur Masam index, in the order of the printed book) and put the same
texts on the start page, between the <!--dm:NAME--> and <!--/dm:NAME--> marks of index.html.

    python3 tools/index_pages.py

DHANUR is the list: number in the book, page, title (Sanskrit or Tamil script), Kannada, English, one line
about it, group on the start page ('p' Divya Prabandham, 's' stotras, '' already has its own card there).
"""
import html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DHANUR = [
    (1, 'krishna-ashtottara.html', 'श्रीकृष्णाष्टोत्तरशतनामावलिः', 'ಶ್ರೀಕೃಷ್ಣಾಷ್ಟೋತ್ತರಶತನಾಮಾವಲಿಃ', 'Krishna Ashtottara Shata Namavali', 'The 108 names of Krishna, each with its meaning.', 's'),
    (2, 'goda-ashtottara.html', 'श्रीगोदाष्टोत्तरशतनामावलिः', 'ಶ್ರೀಗೋದಾಷ್ಟೋತ್ತರಶತನಾಮಾವಲಿಃ', 'Goda Ashtottara Shata Namavali', 'The 108 names of Goda Devi (Andal), each with its meaning.', 's'),
    (3, 'srinivasa-gadyam.html', 'श्रीश्रीनिवासगद्यम्', 'ಶ್ರೀಶ್ರೀನಿವಾಸಗದ್ಯಮ್', 'Srinivasa Gadyam', 'Prose praise of the Lord of Tirumala, by Srisaila Srirangacharya.', 's'),
    (4, 'podu-taniyangal.html', 'பொதுத் தனியன்கள்', 'ಪೊದು ತನಿಯನ್‌ಗಳು', 'Podu Taniyangal', 'The 5 common taniyans said before the Divya Prabandham (Thenkalai).', 'p'),
    (5, 'thiruppallaandu.html', 'திருப்பல்லாண்டு', 'ತಿರುಪ್ಪಲ್ಲಾಂಡು', 'Thiruppallaandu', 'All 12 pāsurams of Periyaazhvaar.', ''),
    (6, 'thiruppalliyezhuchi.html', 'திருப்பள்ளியெழுச்சி', 'ತಿರುಪ್ಪಳ್ಳಿಯೆಳುಚ್ಚಿ', 'Thiruppalliyezhuchi', 'All 10 pāsurams of Thondaradippodi Aazhvaar, waking the Lord of Srirangam.', 'p'),
    (7, 'tiruppaavai.html', 'திருப்பாவை', 'ತಿರುಪ್ಪಾವೈ', 'Thiruppaavai', 'All 30 pāsurams of Āṇḍāḷ.', ''),
    (8, 'ranganatha-stotram.html', 'श्रीरङ्गनाथस्तोत्रम्', 'ಶ್ರೀರಂಗನಾಥಸ್ತೋತ್ರಮ್', 'Ranganatha Stotram', '8 verses by Parashara Bhatta.', 's'),
    (9, 'goda-chatusloki.html', 'श्रीगोदाचतुःश्लोकी', 'ಶ್ರೀಗೋದಾಚತುಃಶ್ಲೋಕೀ', 'Goda Chatusloki', 'By Anantarya (Ananthazhvan): 4 verses and 4 of blessing.', 's'),
    (10, 'mangalashasanam.html', 'मङ्गळाशासनम्', 'ಮಂಗಳಾಶಾಸನಮ್', 'Mangalashasanam', '10 verses wishing well to the Lord, the Alvars and the teachers.', 's'),
    (11, 'saattumurai.html', 'சாற்றுமுறை', 'ಸಾತ್ತುಮುರೈ', 'Saatumurai', 'The closing verses of the recitation, Thenkalai sampradaya (24 verses).', 'p'),
    (12, 'parankusha-ashtakam.html', 'श्रीपराङ्कुशाष्टकम्', 'ಶ್ರೀಪರಾಂಕುಶಾಷ್ಟಕಮ್', 'Parankusha Ashtakam', '9 verses in praise of Nammalvar.', 's'),
    (13, 'chatusloki.html', 'श्रीचतुःश्लोकी', 'ಶ್ರೀಚತುಃಶ್ಲೋಕೀ', 'Chatusloki', 'Yamunacharya (Alavandar) in praise of Lakshmi.', 's'),
    (14, 'goda-stuti.html', 'श्रीगोदास्तुतिः', 'ಶ್ರೀಗೋದಾಸ್ತುತಿಃ', 'Goda Stuti', '29 verses by Swami Vedanta Desika in praise of Goda.', 's'),
    (15, 'saranagati-gadyam.html', 'श्रीशरणागतिगद्यम्', 'ಶ್ರೀಶರಣಾಗತಿಗದ್ಯಮ್', 'Saranagati Gadyam', "Ramanuja's prose prayer of surrender.", 's'),
    (16, 'sriranga-gadyam.html', 'श्रीरङ्गगद्यम्', 'ಶ್ರೀರಂಗಗದ್ಯಮ್', 'Sriranga Gadyam', "Ramanuja's prose prayer to the Lord of Srirangam.", 's'),
    (17, 'vaikuntha-gadyam.html', 'श्रीवैकुण्ठगद्यम्', 'ಶ್ರೀವೈಕುಂಠಗದ್ಯಮ್', 'Vaikuntha Gadyam', "Ramanuja's prose vision of Vaikuntha.", 's'),
    (18, 'raghuvira-gadyam.html', 'श्रीरघुवीरगद्यम्', 'ಶ್ರೀರಘುವೀರಗದ್ಯಮ್', 'Raghuvira Gadyam', "The whole Ramayana in prose, by Swami Vedanta Desika.", 's'),
    (19, 'kanninun-siruththambu.html', 'கண்ணிநுண் சிறுத்தாம்பு', 'ಕಣ್ಣಿನುಣ್ ಶಿರುತ್ತಾಂಬು', 'Kanninun Siruththambu', 'All 11 pāsurams of Madhurakavi Aazhvaar in praise of Nammalvar.', 'p'),
]
tamil = lambda t: any('஀' <= c <= '௿' for c in t)


def card(row, num=False):
    n, page, title, kn, en, what, _ = row
    e = html.escape
    big, small = (kn, title) if tamil(title) else (title, kn)      # as on the older cards: Tamil works lead in Kannada
    assert os.path.exists(os.path.join(ROOT, page)), page
    return (f'    <a class="card" href="{page}">\n      <h2>{big}</h2>\n      <p class="kn">{small}</p>\n'
            f'      <p class="en">{f"{n}. " if num else ""}{e(en, False)}</p>\n      <p class="what">{e(what, False)}</p>\n'
            '      <span class="go">Open →</span>\n    </a>\n')


def main():
    p = os.path.join(ROOT, 'index.html')
    s = open(p, encoding='utf-8').read()
    for g in 'ps':
        a, b = f'<!--dm:{g}-->\n', f'    <!--/dm:{g}-->'
        i, j = s.index(a) + len(a), s.index(b)
        s = s[:i] + ''.join(card(r) for r in DHANUR if r[6] == g) + s[j:]
    total = len(re.findall(r'<a class="card"', s)) - 1            # the Dhanur Masam card is a list, not a text
    s = re.sub(r'(<b id="count">)\d+', rf'\g<1>{total}', s)
    open(p, 'w', encoding='utf-8').write(s)
    style = s[s.index('<style>'):s.index('</style>') + 8]
    script = s[s.rindex('<script>'):s.rindex('</script>') + 9]
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dhanur Masam chanting texts</title>
<meta name="description" content="The texts chanted in Dhanur Masam (Margazhi), in order, as large-print pages split for chanting, with meanings in English and Kannada.">
{style}
</head>
<body>
<header>
  <div class="wrap">
    <p class="back"><a href="index.html">← All texts</a></p>
    <h1>धनुर्मासः · ಧನುರ್ಮಾಸ</h1>
    <p>Dhanur Masam: the texts chanted in the month of Margazhi, in order</p>
  </div>
</header>
<main>
  <div class="wrap cards">
{''.join(card(r, True) for r in DHANUR)}  </div>
</main>
<footer>
  <div class="wrap">The order follows a printed Dhanur Masam index. The taniyans and the Saatumurai follow the Thenkalai sampradaya. Texts from prapatti.com (Sunder Kidāmbi).</div>
</footer>
{script}
</body>
</html>
'''
    open(os.path.join(ROOT, 'dhanur-masam.html'), 'w', encoding='utf-8').write(page)
    print(f'dhanur-masam.html: {len(DHANUR)} texts; index.html: {total} texts')


if __name__ == '__main__':
    main()
