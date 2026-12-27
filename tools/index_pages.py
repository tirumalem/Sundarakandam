"""Write dhanur-masam.html (the Dhanur Masam index, in the order of the printed book) and hanuman.html
(the Hanuman index) and desika.html (the Swami Vedanta Desika index) and sundarakandam-index.html (the Sundarakandam index), and put the same texts on the start page, between the <!--dm:NAME--> and <!--/dm:NAME--> marks of index.html.

    python3 tools/index_pages.py

DHANUR is the list: number in the book, page, title (Sanskrit or Tamil script), Kannada, English, one line
about it, group on the start page ('p' Divya Prabandham, 's' stotras, 'h' Hanuman, '' already has its own
card there). HANUMAN, DESIKA and SUNDARA are the same for the Hanuman, Desika and Sundarakandam indexes ('d': the Desika section).
It also writes maaruti-raaya.html and dehi-mangalam.html, which show data/stotras/NAME.txt exactly as it is (no split, no meanings).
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
HANUMAN = [
    (1, 'hanuman-ashtottara.html', 'श्रीआञ्जनेयाष्टोत्तरशतनामावलिः', 'ಶ್ರೀಆಂಜನೇಯಾಷ್ಟೋತ್ತರಶತನಾಮಾವಲಿಃ', 'Hanuman Ashtottara Shata Namavali', 'The 108 names of Hanuman, each with its meaning.', 'h'),
    (2, 'hanuman-prarthana.html', 'असाध्यसाधक स्वामिन्', 'ಅಸಾಧ್ಯಸಾಧಕ ಸ್ವಾಮಿನ್', 'Asadhya Sadhaka and prayers', 'The karya siddhi sloka, Manojavam, Buddhir Balam and 5 more, and the Hanumat Smaranam.', 'h'),
    (3, 'anjaneya-mangalashtakam.html', 'श्रीआञ्जनेयमङ्गळाष्टकम्', 'ಶ್ರೀಆಂಜನೇಯಮಂಗಳಾಷ್ಟಕಮ್', 'Anjaneya Mangalashtakam', 'Two hymns of mangalam to Hanuman, 9 verses each.', 'h'),
    (4, 'hanuman-dvadasha-nama.html', 'श्रीहनुमद्द्वादशनामस्तोत्रम्', 'ಶ್ರೀಹನುಮದ್ದ್ವಾದಶನಾಮಸ್ತೋತ್ರಮ್', 'Hanuman Dvadasha Nama', 'The twelve names, for bedtime, waking and journeys. 4 verses.', 'h'),
    (5, 'hanumat-pancharatnam.html', 'पवनसुत पञ्चरत्नम्', 'ಪವನಸುತ ಪಂಚರತ್ನಮ್', 'Hanumat Pancharatnam', 'Five gems in praise of the son of the Wind.', 'h'),
    (6, 'apaduddharana-hanumat-stotram.html', 'श्रीआपदुद्धारण हनूमत्स्तोत्रम्', 'ಶ್ರೀಆಪದುದ್ಧಾರಣ ಹನೂಮತ್ಸ್ತೋತ್ರಮ್', 'Apaduddharana Hanumat Stotram', "Vibhishana's 15 verses to Hanuman who rescues from danger.", 'h'),
    (7, 'hanuman-chalisa.html', 'श्री हनुमान चालीसा', 'ಶ್ರೀ ಹನುಮಾನ ಚಾಲೀಸಾ', 'Hanuman Chalisa', 'The 40 chaupais of Goswami Tulasidasa.', ''),
    (8, 'sundarakandam.html', 'सुन्दरकाण्डम्', 'ಸುಂದರಕಾಂಡಮ್', 'Sundara Kandam', "Hanuman's journey to Lanka and his finding of Sita, all 68 sargas.", ''),
    (9, 'maaruti-raaya.html', 'मारुतिराया', 'ಮಾರುತಿರಾಯಾ', 'Maaruti Raaya', 'A bhajan to Maaruti and Rama, 6 lines in English letters.', 'h'),
    (10, 'dehi-mangalam.html', 'देहि मङ्गलम्', 'ದೇಹಿ ಮಂಗಳಮ್', 'Dehi Mangalam', 'A closing song of mangalam, 5 lines in English letters.', 'h'),
    (11, 'stotras/hanumaanabajarangabaana.html', 'श्री हनुमान बजरंग बाण', 'ಶ್ರೀ ಹನುಮಾನ ಬಜರಂಗ ಬಾಣ', 'Bajrang Baan', 'In Awadhi, by Goswami Tulasidasa, 33 verses.', ''),
    (12, 'sankat-mochan.html', 'संकटमोचन हनुमानाष्टक', 'ಸಂಕಟಮೋಚನ ಹನುಮಾನಾಷ್ಟಕ', 'Sankat Mochan Hanumanashtak', 'In Awadhi and Braj, by Goswami Tulasidasa, 8 verses and a doha.', 'h'),
    (13, 'awadhi-sundarakandam-path.html', 'श्री सुंदरकांड पाठ', 'ಶ್ರೀ ಸುಂದರಕಾಂಡ ಪಾಠ', 'Awadhi Sundarakandam path', 'The Sundarakandam of the Ramcharitmanas as Guruji Ashwinkumar Pathak recites it, with the refrain, Chalisa and aarti.', 'h'),
]
DESIKA = [
    (1, 'hayagriva-stotram.html', 'श्रीहयग्रीवस्तोत्रम्', 'ಶ್ರೀಹಯಗ್ರೀವಸ್ತೋತ್ರಮ್', 'Hayagriva Stotram', '33 verses to Hayagriva, the Lord of learning.', ''),
    (2, 'daya-shatakam.html', 'श्रीदयाशतकम्', 'ಶ್ರೀದಯಾಶತಕಮ್', 'Daya Shatakam', '108 verses on the compassion (daya) of Srinivasa.', 'd'),
    (3, 'sri-stuti.html', 'श्रीस्तुतिः', 'ಶ್ರೀಸ್ತುತಿಃ', 'Sri Stuti', '25 verses in praise of Mahalakshmi.', 'd'),
    (4, 'bhu-stuti.html', 'श्रीभूस्तुतिः', 'ಶ್ರೀಭೂಸ್ತುತಿಃ', 'Bhu Stuti', '33 verses in praise of Bhudevi, the Earth.', 'd'),
    (5, 'goda-stuti.html', 'श्रीगोदास्तुतिः', 'ಶ್ರೀಗೋದಾಸ್ತುತಿಃ', 'Goda Stuti', '29 verses in praise of Goda (Andal).', ''),
    (6, 'nyasa-dashakam.html', 'श्रीन्यासदशकम्', 'ಶ್ರೀನ್ಯಾಸದಶಕಮ್', 'Nyasa Dashakam', 'Ten verses of saranagati to Varadaraja.', 'd'),
    (7, 'nyasa-vimshati.html', 'श्रीन्यासविंशतिः', 'ಶ್ರೀನ್ಯಾಸವಿಂಶತಿಃ', 'Nyasa Vimshati', 'Twenty verses on the meaning and practice of saranagati.', 'd'),
    (8, 'nyasa-tilakam.html', 'श्रीन्यासतिलकम्', 'ಶ್ರೀನ್ಯಾಸತಿಲಕಮ್', 'Nyasa Tilakam', 'Saranagati to Sri Ranganatha, 32 verses.', 'd'),
    (9, 'saranagati-dipika.html', 'श्रीशरणागतिदीपिका', 'ಶ್ರೀಶರಣಾಗತಿದೀಪಿಕಾ', 'Saranagati Dipika', 'The lamp of surrender, to the Lord of Thiruthangaa (Tuppul).', 'd'),
    (10, 'varadaraja-panchashat.html', 'श्रीवरदराजपञ्चाशत्', 'ಶ್ರೀವರದರಾಜಪಂಚಾಶತ್', 'Varadaraja Panchashat', 'Fifty verses to Lord Varadaraja of Kanchi.', 'd'),
    (11, 'devanayaka-panchashat.html', 'श्रीदेवनायकपञ्चाशत्', 'ಶ್ರೀದೇವನಾಯಕಪಂಚಾಶತ್', 'Devanayaka Panchashat', 'Fifty verses to Devanatha of Thiruvahindrapuram.', 'd'),
    (12, 'achyuta-shatakam.html', 'श्रीअच्युतशतकम्', 'ಶ್ರೀಅಚ್ಯುತಶತಕಮ್', 'Achyuta Shatakam', 'In Prakrit, to Devanatha of Thiruvahindrapuram, with the Sanskrit chaaya.', 'd'),
    (13, 'garuda-panchashat.html', 'श्रीगरुडपञ्चाशत्', 'ಶ್ರೀಗರುಡಪಂಚಾಶತ್', 'Garuda Panchashat', 'Fifty verses in praise of Garuda.', 'd'),
    (14, 'garuda-dandakam.html', 'श्रीगरुडदण्डकः', 'ಶ್ರೀಗರುಡದಂಡಕಃ', 'Garuda Dandakam', 'A long-metre (dandaka) hymn to Garuda.', 'd'),
    (15, 'sudarshanashtakam.html', 'श्रीसुदर्शनाष्टकम्', 'ಶ್ರೀಸುದರ್ಶನಾಷ್ಟಕಮ್', 'Sudarshanashtakam', '8 verses and a phalashruti on the discus of Vishnu.', ''),
    (16, 'shodashayudha-stotram.html', 'श्रीषोडशायुधस्तोत्रम्', 'ಶ್ರೀಷೋಡಶಾಯುಧಸ್ತೋತ್ರಮ್', 'Shodashayudha Stotram', 'The sixteen weapons of Sudarshana.', 'd'),
    (17, 'yatiraja-saptati.html', 'श्रीयतिराजसप्ततिः', 'ಶ್ರೀಯತಿರಾಜಸಪ್ತತಿಃ', 'Yatiraja Saptati', 'Seventy verses in praise of Ramanuja and the teachers.', 'd'),
    (18, 'abhiti-stavam.html', 'श्रीअभीतिस्तवः', 'ಶ್ರೀಅಭೀತಿಸ್ತವಃ', 'Abhiti Stavam', 'A prayer to Ranganatha for freedom from fear, 29 verses.', 'd'),
    (19, 'raghuvira-gadyam.html', 'श्रीरघुवीरगद्यम्', 'ಶ್ರೀರಘುವೀರಗದ್ಯಮ್', 'Raghuvira Gadyam', 'The whole Ramayana in prose (Mahavira Vaibhavam).', ''),
    (20, 'dashavatara-stotram.html', 'श्रीदशावतारस्तोत्रम्', 'ಶ್ರೀದಶಾವತಾರಸ್ತೋತ್ರಮ್', 'Dashavatara Stotram', 'The ten avataras of the Lord, 13 verses.', 'd'),
    (21, 'gopala-vimshati.html', 'श्रीगोपालविंशतिः', 'ಶ್ರೀಗೋಪಾಲವಿಂಶತಿಃ', 'Gopala Vimshati', 'Twenty verses to Krishna the cowherd.', 'd'),
    (22, 'dehalisha-stuti.html', 'श्रीदेहलीशस्तुतिः', 'ಶ್ರೀದೇಹಲೀಶಸ್ತುತಿಃ', 'Dehalisha Stuti', 'To Trivikrama of Thirukkovalur, Lord of the narrow passage.', 'd'),
    (23, 'bhagavad-dhyana-sopanam.html', 'श्रीभगवद्ध्यानसोपानम्', 'ಶ್ರೀಭಗವದ್ಧ್ಯಾನಸೋಪಾನಮ್', 'Bhagavad Dhyana Sopanam', 'Steps of meditation on Ranganatha, from feet to crown.', 'd'),
    (24, 'ashtabhuja-ashtakam.html', 'श्रीअष्टभुजाष्टकम्', 'ಶ್ರೀಅಷ್ಟಭುಜಾಷ್ಟಕಮ್', 'Ashtabhuja Ashtakam', 'To the eight-armed Lord of Kanchi.', 'd'),
    (25, 'kamasika-ashtakam.html', 'श्रीकामासिकाष्टकम्', 'ಶ್ರೀಕಾಮಾಸಿಕಾಷ್ಟಕಮ್', 'Kamasika Ashtakam', 'To Narasimha of Thiruvelukkai, Kanchi.', 'd'),
    (26, 'vegasetu-stotram.html', 'श्रीवेगासेतुस्तोत्रम्', 'ಶ್ರೀವೇಗಾಸೇತುಸ್ತೋತ್ರಮ್', 'Vegasetu Stotram', 'To Yathoktakari, who lay across the Vegavati as a dam.', 'd'),
    (27, 'paramartha-stuti.html', 'श्रीपरमार्थस्तुतिः', 'ಶ್ರೀಪರಮಾರ್ಥಸ್ತುತಿಃ', 'Paramartha Stuti', 'To Vijayaraghava (Rama) of Thiruputkuzhi.', 'd'),
    (28, 'vairagya-panchakam.html', 'श्रीवैराग्यपञ्चकम्', 'ಶ್ರೀವೈರಾಗ್ಯಪಂಚಕಮ್', 'Vairagya Panchakam', 'Five verses on detachment from wealth.', 'd'),
    (29, 'divyadesha-mangalashasanam.html', 'श्रीदिव्यदेशमङ्गळाशासनश्लोकाः', 'ಶ್ರೀದಿವ್ಯದೇಶಮಂಗಳಾಶಾಸನಶ್ಲೋಕಾಃ', 'Divyadesha Mangalashasanam', 'Five verses of mangalam to Srirangam, Tirumala, Kanchi and others.', 'd'),
    (30, 'desika-mangalam.html', 'श्रीदेशिकमङ्गळम्', 'ಶ್ರೀದೇಶಿಕಮಂಗಳಮ್', 'Desika Mangalam', 'Verses of mangalam to Swami Vedanta Desika.', 'd'),
]
SUNDARA = [
    (1, 'sankshepa-ramayanam.html', 'सङ्क्षेप रामायणम्', 'ಸಂಕ್ಷೇಪ ರಾಮಾಯಣಮ್', 'Sankshepa Ramayanam', 'Bala Kanda, Sarga 1 · 100 verses. Narada tells Valmiki the whole story of Rama in brief.', ''),
    (2, 'sundarakandam.html', 'सुन्दरकाण्डम्', 'ಸುಂದರಕಾಂಡಮ್', 'Sundara Kandam', "68 sargas · 2,865 verses. Hanuman's journey to Lanka and his finding of Sita.", ''),
    (3, 'sankshepa-sundarakandam.html', 'सङ्क्षेप सुन्दरकाण्डम्', 'ಸಂಕ್ಷೇಪ ಸುಂದರಕಾಂಡಮ್', 'Sankshepa Sundarakandam', "The Sundara Kandam in brief: 41 verses, from Hanuman's leap to his return to Rama, and the coronation.", ''),
    (4, 'rama-pattabhishekam.html', 'श्रीराम पट्टाभिषेकः', 'ಶ್ರೀರಾಮ ಪಟ್ಟಾಭಿಷೇಕಃ', 'Rama Pattabhishekam', "Yuddha Kanda, Sarga 128 · 125 verses. Rama's return to Ayodhya, his coronation and his reign.", ''),
    (5, 'ramayana-parayana-slokas.html', 'रामायण पारायण उपक्रम श्लोकाः', 'ರಾಮಾಯಣ ಪಾರಾಯಣ ಉಪಕ್ರಮ ಶ್ಲೋಕಾಃ', 'Ramayana Parayana: upakrama slokas', 'The slokas recited before the parayana: 30 slokas, and one on what remembering Hanuman grants.', ''),
    (6, 'ramayana-parayana-samapana.html', 'रामायण पारायण समापन श्लोकाः', 'ರಾಮಾಯಣ ಪಾರಾಯಣ ಸಮಾಪನ ಶ್ಲೋಕಾಃ', 'Ramayana Parayana: samapana slokas', 'The slokas recited after the parayana: 18 slokas, and one on what remembering Hanuman grants.', ''),
    (7, 'awadhi-sundarakandam-path.html', 'श्री सुंदरकांड पाठ', 'ಶ್ರೀ ಸುಂದರಕಾಂಡ ಪಾಠ', 'Awadhi Sundarakandam path', 'The Sundarakandam of the Ramcharitmanas as Guruji Ashwinkumar Pathak recites it.', ''),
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
    style = s[s.index('<style>'):s.index('</style>') + 8]
    script = s[s.rindex('<script>'):s.rindex('</script>') + 9]
    plain('data/stotras/maaruti-raaya.txt', 'maaruti-raaya.html', 'Maaruti Raaya', 'मारुतिराया · ಮಾರುತಿರಾಯಾ', style, script)
    plain('data/stotras/dehi-mangalam.txt', 'dehi-mangalam.html', 'Dehi Mangalam', 'देहि मङ्गलम् · ದೇಹಿ ಮಂಗಳಮ್', style, script)
    for g in 'pshd':
        a, b = f'<!--dm:{g}-->\n', f'    <!--/dm:{g}-->'
        i, j = s.index(a) + len(a), s.index(b)
        s = s[:i] + ''.join(card(r) for r in DHANUR + HANUMAN + DESIKA if r[6] == g) + s[j:]
    total = len(re.findall(r'<a class="card"', s)) - 6            # the Sundarakandam, Dhanur Masam, Hanuman, Desika, Naalaayiram and Stotras cards are lists
    s = re.sub(r'(<b id="count">)\d+', rf'\g<1>{total}', s)
    open(p, 'w', encoding='utf-8').write(s)
    listing('dhanur-masam.html', DHANUR, style, script, 'Dhanur Masam chanting texts',
            'The texts chanted in Dhanur Masam (Margazhi), in order, as large-print pages split for chanting, with meanings in English and Kannada.',
            'धनुर्मासः · ಧನುರ್ಮಾಸ', 'Dhanur Masam: the texts chanted in the month of Margazhi, in order',
            'The order follows a printed Dhanur Masam index. The taniyans and the Saatumurai follow the Thenkalai sampradaya. Texts from prapatti.com (Sunder Kidāmbi).')
    listing('hanuman.html', HANUMAN, style, script, 'Hanuman chanting texts',
            'Names, prayers and stotras of Hanuman as large-print pages split for chanting, with meanings in English and Kannada.',
            'श्रीहनुमान् · ಶ್ರೀಹನುಮಾನ್', 'Hanuman: names, prayers and stotras',
            'Texts from prapatti.com (Sunder Kidāmbi). Asadhya Sadhaka and Buddhir Balam are widely chanted slokas from other sources. The Hanuman Chalisa, Bajrang Baan and Sankat Mochan have the words Rasraj Ji Maharaj gives with his recordings (Sankat Mochan first from sanskritdocuments.org); the order of the Awadhi Sundarakandam path is from jayshreeramsundarkandparivar.org. Maaruti Raaya and Dehi Mangalam are songs, shown as they were given.')
    listing('desika.html', DESIKA, style, script, 'Swami Vedanta Desika chanting texts',
            'The stotras of Swami Vedanta Desika as large-print pages split for chanting, with meanings in English and Kannada.',
            'श्रीवेदान्तदेशिकस्तोत्राणि · ಶ್ರೀವೇದಾಂತದೇಶಿಕಸ್ತೋತ್ರಾಣಿ', 'Swami Vedanta Desika: the stotramaala',
            'Texts from prapatti.com (Sunder Kidāmbi), the Desika Stotramaala. The Achyuta Shatakam is in Prakrit, with the Sanskrit chaaya under each verse. Meanings written by Claude; not yet reviewed by a scholar.')
    listing('sundarakandam-index.html', SUNDARA, style, script, 'Sundarakandam parayana texts',
            'The Sundara Kandam and the texts recited with it, as large-print pages split for chanting, with meanings in English and Kannada.',
            'सुन्दरकाण्डम् · ಸುಂದರಕಾಂಡಮ್', 'Sundarakandam: the kandam and the texts recited with it',
            "The upakrama slokas are recited before the parayana and the samapana slokas after it.")
    print(f'index.html: {total} texts')


def plain(src, out, title, h1, style, script):
    """A text shown exactly as its source file has it: first line the heading, blank lines between stanzas."""
    head, body = open(os.path.join(ROOT, src), encoding='utf-8').read().strip().split('\n', 1)
    e = lambda t: html.escape(t, False)
    stanzas = ''.join('    <p class="st">' + '<br>\n'.join(e(l) for l in st.split('\n')) + '</p>\n' for st in body.strip().split('\n\n'))
    style = style.replace('</style>', """.st{margin:0 0 28px;padding:0 0 28px;border-bottom:1.5px solid var(--gold);font-size:23px;font-size:clamp(23px,3vw,30px);line-height:1.6;font-weight:500;overflow-wrap:break-word}
.st:last-child{border:0}
.hd{margin:0 0 24px;font-size:22px;color:var(--red)}
@media print{header{background:#fff;color:#8e1016;padding:0 0 12px}.back{display:none}.st{break-inside:avoid}}
</style>""")
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%238e1016'/%3E%3Cpath d='M5.6 4.6Q7.5 4 9.4 4.6V15.5C9.4 20.4 12 23 16 23S22.6 20.4 22.6 15.5V4.6Q24.5 4 26.4 4.6V16C26.4 23.4 22.4 28 16 28S5.6 23.4 5.6 16Z' fill='%23fff'/%3E%3Cpath d='M16 4.6C17.7 10 18.3 17 17.9 23.4H14.1C13.7 17 14.3 10 16 4.6Z' fill='%23ffc22e'/%3E%3C/svg%3E">
<title>{title}</title>
<meta name="description" content="{title}, in large print.">
{style}
</head>
<body>
<header>
  <div class="wrap">
    <p class="back"><a href="hanuman.html">← Hanuman index</a></p>
    <h1>{h1}</h1>
    <p>{title}</p>
  </div>
</header>
<main>
  <div class="wrap">
    <h2 class="hd">{e(head)}</h2>
{stanzas}  </div>
</main>
{script}
</body>
</html>
'''
    open(os.path.join(ROOT, out), 'w', encoding='utf-8').write(page)


def listing(out, rows, style, script, title, desc, h1, sub, foot):
    """One index page: the rows as numbered cards, in the look of the start page."""
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%238e1016'/%3E%3Cpath d='M5.6 4.6Q7.5 4 9.4 4.6V15.5C9.4 20.4 12 23 16 23S22.6 20.4 22.6 15.5V4.6Q24.5 4 26.4 4.6V16C26.4 23.4 22.4 28 16 28S5.6 23.4 5.6 16Z' fill='%23fff'/%3E%3Cpath d='M16 4.6C17.7 10 18.3 17 17.9 23.4H14.1C13.7 17 14.3 10 16 4.6Z' fill='%23ffc22e'/%3E%3C/svg%3E">
<title>{title}</title>
<meta name="description" content="{desc}">
{style}
</head>
<body>
<header>
  <div class="wrap">
    <p class="back"><a href="index.html">← All texts</a></p>
    <h1>{h1}</h1>
    <p>{sub}</p>
  </div>
</header>
<main>
  <div class="wrap cards">
{''.join(card(r, True) for r in rows)}  </div>
</main>
<footer>
  <div class="wrap">{foot}</div>
</footer>
{script}
</body>
</html>
'''
    open(os.path.join(ROOT, out), 'w', encoding='utf-8').write(page)
    print(f'{out}: {len(rows)} texts')


if __name__ == '__main__':
    main()
