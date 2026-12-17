#!/usr/bin/env python3
"""Build the chanting pages from tools/template.html and the sarga data files.

  data/sarga-NN.json       -> sundarakandam.html        (Sundara Kanda)
  data/bala/sarga-NN.json  -> sankshepa-ramayanam.html  (Bala Kanda, Sarga 1)
  data/parayana/upakrama.json -> ramayana-parayana-slokas.html   (made by tools/stotra.py)
  data/parayana/samapana.json -> ramayana-parayana-samapana.html (made by tools/stotra.py)
  data/pattabhisheka/sarga-128.json -> rama-pattabhishekam.html (made by tools/stotra.py)
  data/stotras/NAME.json   -> NAME.html: hanuman-chalisa, hayagriva-stotram, sudarshanashtakam, aditya-hridayam
                              and the Dhanur Masam texts (see PAGES)
  data/vsn/part-NN.json    -> vishnu-sahasranamam.html  (made by tools/stotra.py)

Usage: python3 tools/build.py"""
import json, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from middle import middle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = open(os.path.join(ROOT, 'tools', 'template.html'), encoding='utf-8').read()

def mask(full, mid):
    # for each space in the full split, ' ' if the Middle way keeps it, else '-'
    out, j = [], 0
    for ch in full:
        if ch == ' ':
            keep = j < len(mid) and mid[j] == ' '
            out.append(' ' if keep else '-')
            if keep:
                j += 1
        else:
            j += 1
    return out


# Prose texts and lists of names: one line at a time instead of pairs of padas, and no sandhi vibhajanam.
PROSE = (
    ("const lines=(p,f,k)=>Array.from({length:p.length>>1},(_,x)=>2*x).map(i=>`<p class=\"ln\"><span class=\"pd\">${pada(f(p[i]),k&&k[i])},</span> <span class=\"pd\">${pada(f(p[i+1]),k&&k[i+1])}</span></p>`).join('');",
     "const lines=(p,f,k)=>p.map((l,i)=>`<p class=\"ln\">${pada(f(l),k&&k[i])}</p>`).join('');"),
    ('\n    <div class="blk vib" lang="sa"><p class="lbl">Sandhi vibhajanam</p>${plain(v.s)}</div>', ''),
    ('["vib","Sandhi vibhajanam"],', ''),
    ('ḥ(\\s*\\|*\\s*)$/', 'ḥ(,?\\s*\\|*\\s*)$/'),
    (' Sandhi vibhajanam is for understanding only; chant from the lines above it.', ''),
    (' Take a short pause at the comma and a full breath at the end of the line.', ''),
)


def unit(one, many):
    """Call the sections of a text something other than verses."""
    return PROSE + (('`Verse ${k}`', f'`{one} ${{k}}`'), ("c+' verses'", f"c+' {many}'"),)


PROSE_NOTE = ('This text is prose, not verse. Each line is one phrase or part of a phrase, split into chanting chunks without '
              'changing any sound. Take a short breath at a comma (a star in the print) and a full breath at the danda. A line '
              'with no mark at its end runs on into the next.')
NAMES_NOTE = 'Each line is one name, split into chanting chunks without changing any sound.'


def stotra_page(data, out, title, file, h1, what, rng, src, single=False, also='', note='', swap=()):
    """A page for a text from prapatti.com, made with tools/stotra.py. Parts instead of sargas.
    single: the text has one part, so part numbers are left out. also: added after the source.
    note: replaces how the lines are explained at the top. swap: more template changes for this page."""
    pg = {'data': data, 'out': out, 'swap': [
        ('<title>Sundarakandam chanting text</title>', f'<title>{title} chanting text</title>'),
        ("A large-print chanting page for the Sundara Kandam of Valmiki's Ramayana.",
         f'A large-print chanting page for {what}.'),
        ('<h1>सुन्दरकाण्डम् · ಸುಂದರಕಾಂಡಮ್', f'<h1>{h1}'),
        ('re:\\$\\(\'range\'\\)\\.textContent=[^\\n]*', f"$('range').textContent={json.dumps(rng)};"),
        ('· Sarga ${sg.n}</h2>', '· ${esc(sg.t)}</h2>'),
        ('<option value="${sg.n}">Sarga ${sg.n} · ${sg.verses.length} verses</option>',
         '<option value="${sg.n}">${sg.n}. ${esc(sg.t)} · ${(c=>c?c+\' verses\':sg.verses.length+\' lines\')(sg.verses.filter(v=>v.vn!==\'\').length)}</option>'),
        ('Sundara Kandam, Sarga ${sg.n} · verses 1–${sg.verses.length}',
         f'{title}, part ${{sg.n}} · ${{(c=>c?c+\' verses\':sg.verses.length+\' lines\')(sg.verses.filter(v=>v.vn!==\'\').length)}}'),
        ('Go to sarga', 'Go to part'), ('Print or save a sarga', 'Print or save a part'),
        ('this sarga', 'this part'),
        ('Sundarakandam-Sarga-', f'{file}-Part-'),
        ('Sundarakandam-chanting.html', f'{file}-chanting.html'),
        ('re:<p class="note">.*?</p>',
         '<p class="note">' + (note or 'Each line is half a verse (two padas), split into chanting chunks without changing any sound.') + ' '
         'Take a short pause at the comma and a full breath at the end of the line. Sandhi vibhajanam is for understanding only; '
         'chant from the lines above it. The text follows the prapatti.com edition; the meanings are not yet reviewed by a scholar.</p>'),
        ('Text follows the southern recension (dakshinatya patha) used in Srivaishnava parayana.',
         f'Text from prapatti.com ({src}), prepared by Sunder Kidambi.{also}'),
    ]}
    if single:
        pg['swap'] += [('value="${sg.n}">${sg.n}. ${esc(sg.t)}', 'value="${sg.n}">${esc(sg.t)}'),
                       (f'{title}, part ${{sg.n}} ·', f'{title} ·'),
                       (f"{file}-Part-${{String(n).padStart(2,'0')}}.", f'{file}.'),
                       ('`Part ${n}, unnumbered line`', "'Unnumbered line'"),
                       ('<span>${k===\'\'?`Part ${n}`:', "<span>${k===''?'':"),
                       ('`Verse ${n}.${k}`', '`Verse ${k}`')]
    pg['swap'] += list(swap)
    return pg


PAGES = [
    {'data': 'data/sarga-*.json', 'out': 'sundarakandam.html', 'swap': []},
    {'data': 'data/bala/sarga-*.json', 'out': 'sankshepa-ramayanam.html', 'swap': [
        ('<title>Sundarakandam chanting text</title>',
         '<title>Sankshepa Ramayanam chanting text</title>'),
        ("A large-print chanting page for the Sundara Kandam of Valmiki's Ramayana.",
         "A large-print chanting page for the Sankshepa Ramayanam (Bala Kanda, Sarga 1) of Valmiki's Ramayana."),
        ('<h1>सुन्दरकाण्डम् · ಸುಂದರಕಾಂಡಮ್', '<h1>सङ्क्षेप रामायणम् · ಸಂಕ್ಷೇಪ ರಾಮಾಯಣಮ್'),
        ('`Sarga ${SARGAS[0].n}, verses 1–', '`Bala Kanda, Sarga ${SARGAS[0].n}, verses 1–'),
        ('Sundara Kandam, Sarga ${sg.n}', 'Bala Kanda, Sarga ${sg.n}'),
        ('Sundarakandam-Sarga-', 'Sankshepa-Ramayanam-Sarga-'),
        ('Sundarakandam-chanting.html', 'Sankshepa-Ramayanam-chanting.html'),
    ]},
    stotra_page('data/parayana/upakrama.json', 'ramayana-parayana-slokas.html',
                'Ramayana Parayana upakrama slokas',
                'Ramayana-Parayana-Upakrama',
                'रामायण पारायण उपक्रम श्लोकाः · ರಾಮಾಯಣ ಪಾರಾಯಣ ಉಪಕ್ರಮ ಶ್ಲೋಕಾಃ',
                'the slokas recited before Ramayana parayana (upakrama)',
                'Slokas to be recited before Ramayana parayana',
                'https://www.prapatti.com/slokas/english/sk_dhyaanaslokaa.pdf', single=True,
                also=' The unnumbered last sloka, on remembering Hanuman, is added from another source.'),
    stotra_page('data/parayana/samapana.json', 'ramayana-parayana-samapana.html',
                'Ramayana Parayana samapana slokas',
                'Ramayana-Parayana-Samapana',
                'रामायण पारायण समापन श्लोकाः · ರಾಮಾಯಣ ಪಾರಾಯಣ ಸಮಾಪನ ಶ್ಲೋಕಾಃ',
                'the slokas recited after Ramayana parayana (samapana)',
                'Slokas to be recited after Ramayana parayana',
                'https://www.prapatti.com/slokas/english/sk_mangalaslokaa.pdf', single=True,
                also=' The unnumbered sloka before the last, on remembering Hanuman, is added from another source.'),
    stotra_page('data/pattabhisheka/sarga-*.json', 'rama-pattabhishekam.html',
                'Rama Pattabhishekam',
                'Rama-Pattabhishekam',
                'श्रीराम पट्टाभिषेकः · ಶ್ರೀರಾಮ ಪಟ್ಟಾಭಿಷೇಕಃ',
                "the Rama Pattabhishekam, the coronation of Rama (Yuddha Kanda, Sarga 128 of Valmiki's Ramayana)",
                "Valmiki Ramayana, Yuddha Kanda, Sarga 128 · the coronation of Rama",
                'https://www.prapatti.com/slokas/english/Raamaayanam/yuddhakaandam.pdf', single=True),
    stotra_page('data/stotras/hanuman-chalisa.json', 'hanuman-chalisa.html',
                'Hanuman Chalisa', 'Hanuman-Chalisa',
                'श्री हनुमान चालीसा · ಶ್ರೀ ಹನುಮಾನ ಚಾಲೀಸಾ',
                "the Hanuman Chalisa of Goswami Tulasidasa",
                'By Goswami Tulasidasa · 2 dohas, 40 chaupais and a closing doha',
                'https://www.prapatti.com/slokas/english/hanumaanachaaliisaa.pdf', single=True,
                note='The Hanuman Chalisa is in Awadhi, an old form of Hindi. Each line is half a verse. '
                     'In the English lines a small sign over a vowel (or an n after it, in the simple lines) means the vowel is said through the nose.',
                swap=[  # nasal vowels: the Devanagari prints मोहिं, तीनों; the Kannada PDF prints ಁ there
                    ('const kn=t=>[...t]', "const kn=t=>[...t.replace(/([िीेैोौई])ं(?=[\\s,]|$)/g,'$1ँ')]"),
                    (".replace(/ḍ/g,'D')", ".replace(/ḍ\u0323?/g,'D').replace(/\u0310/g,'n')")]),
    stotra_page('data/stotras/hayagriva-stotram.json', 'hayagriva-stotram.html',
                'Hayagriva Stotram', 'Hayagriva-Stotram',
                'श्रीहयग्रीवस्तोत्रम् · ಶ್ರೀಹಯಗ್ರೀವಸ್ತೋತ್ರಮ್',
                "the Hayagriva Stotram of Swami Vedanta Desika",
                'By Swami Vedanta Desika · 33 verses',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/hayagriivastotram.pdf', single=True),
    stotra_page('data/stotras/sudarshanashtakam.json', 'sudarshanashtakam.html',
                'Sudarshanashtakam', 'Sudarshanashtakam',
                'श्रीसुदर्शनाष्टकम् · ಶ್ರೀಸುದರ್ಶನಾಷ್ಟಕಮ್',
                "the Sudarshanashtakam of Swami Vedanta Desika",
                'By Swami Vedanta Desika · 8 verses and a phalashruti',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/sudarshanaashtakam.pdf', single=True),
    stotra_page('data/stotras/aditya-hridayam.json', 'aditya-hridayam.html',
                'Aditya Hridayam', 'Aditya-Hridayam',
                'आदित्यहृदयम् · ಆದಿತ್ಯಹೃದಯಮ್',
                "the Aditya Hridayam, the hymn to the Sun that sage Agastya taught Rama",
                'Taught to Rama by sage Agastya on the battlefield · 31 verses',
                'https://www.prapatti.com/slokas/english/aadityahrudayam.pdf', single=True),
    # the Dhanur Masam set (dhanur-masam.html)
    stotra_page('data/stotras/krishna-ashtottara.json', 'krishna-ashtottara.html', 'Krishna Ashtottara', 'Krishna-Ashtottara-Shata-Namavali',
                'श्रीकृष्णाष्टोत्तरशतनामावलिः · ಶ್ರೀಕೃಷ್ಣಾಷ್ಟೋತ್ತರಶತನಾಮಾವಲಿಃ',
                'the 108 names of Krishna',
                '108 names of Sri Krishna',
                'https://www.prapatti.com/slokas/english/krishnaashtottarashatanaamaavali.pdf', single=True, note=NAMES_NOTE, swap=unit('Name', 'names')),
    stotra_page('data/stotras/goda-ashtottara.json', 'goda-ashtottara.html', 'Goda Ashtottara', 'Goda-Ashtottara-Shata-Namavali',
                'श्रीगोदाष्टोत्तरशतनामावलिः · ಶ್ರೀಗೋದಾಷ್ಟೋತ್ತರಶತನಾಮಾವಲಿಃ',
                'the 108 names of Goda (Andal)',
                '108 names of Goda Devi (Andal)',
                'https://www.prapatti.com/slokas/english/godaashtottarashatanaamaavali.pdf', single=True, note=NAMES_NOTE, swap=unit('Name', 'names')),
    stotra_page('data/stotras/srinivasa-gadyam.json', 'srinivasa-gadyam.html', 'Srinivasa Gadyam', 'Srinivasa-Gadyam',
                'श्रीश्रीनिवासगद्यम् · ಶ್ರೀಶ್ರೀನಿವಾಸಗದ್ಯಮ್',
                'the Srinivasa Gadyam of Srisaila Srirangacharya',
                'By Srisaila Srirangacharya · prose, in 19 passages',
                'https://www.prapatti.com/slokas/english/sriinivaasagadyam.pdf', single=True, note=PROSE_NOTE, swap=unit('Passage', 'passages')),
    stotra_page('data/stotras/podu-taniyangal.json', 'podu-taniyangal.html', 'Podu Taniyangal', 'Podu-Taniyangal',
                'सामान्य तनियन् श्लोकाः · ಸಾಮಾನ್ಯ ತನಿಯನ್ ಶ್ಲೋಕಾಃ',
                'the common taniyans said before the Divya Prabandham',
                'The common taniyans, Thenkalai sampradaya · 5 verses',
                'https://www.prapatti.com/slokas/english/naalaayirattaniyangal_ten.pdf', single=True),
    stotra_page('data/stotras/ranganatha-stotram.json', 'ranganatha-stotram.html', 'Ranganatha Stotram', 'Ranganatha-Stotram',
                'श्रीरङ्गनाथस्तोत्रम् · ಶ್ರೀರಙ್ಗನಾಥಸ್ತೋತ್ರಮ್',
                'the Ranganatha Stotram of Parashara Bhatta',
                'By Parashara Bhatta · 8 verses',
                'https://www.prapatti.com/slokas/english/ranganaathastotram.pdf', single=True),
    stotra_page('data/stotras/goda-chatusloki.json', 'goda-chatusloki.html', 'Goda Chatusloki', 'Goda-Chatusloki',
                'श्रीगोदाचतुःश्लोकी · ಶ್ರೀಗೋದಾಚತುಃಶ್ಲೋಕೀ',
                'the Goda Chatusloki of Anantarya (Ananthazhvan)',
                'By Anantarya (Ananthazhvan) of Tirumalai · 8 verses',
                'https://www.prapatti.com/slokas/english/godaacatusslokii.pdf', single=True),
    stotra_page('data/stotras/mangalashasanam.json', 'mangalashasanam.html', 'Mangalashasanam', 'Mangalashasanam',
                'मङ्गळाशासनम् · ಮಙ್ಗಳಾಶಾಸನಮ್',
                'the Mangalashasanam, verses wishing well to the Lord, the Alvars and the teachers',
                'Wishing well to the Lord, the Alvars and the teachers · 10 verses',
                'https://www.prapatti.com/slokas/english/mangalaashaasanam.pdf', single=True),
    stotra_page('data/stotras/parankusha-ashtakam.json', 'parankusha-ashtakam.html', 'Parankusha Ashtakam', 'Parankusha-Ashtakam',
                'श्रीपराङ्कुशाष्टकम् · ಶ್ರೀಪರಾಙ್ಕುಶಾಷ್ಟಕಮ್',
                'the Parankusha Ashtakam, in praise of Nammalvar',
                'In praise of Nammalvar · 9 verses',
                'https://www.prapatti.com/slokas/english/paraankushaashtakam.pdf', single=True),
    stotra_page('data/stotras/chatusloki.json', 'chatusloki.html', 'Chatusloki', 'Chatusloki',
                'श्रीचतुःश्लोकी · ಶ್ರೀಚತುಃಶ್ಲೋಕೀ',
                'the Chatusloki of Yamunacharya (Alavandar), in praise of Lakshmi',
                'By Yamunacharya (Alavandar) · in praise of Lakshmi',
                'https://www.prapatti.com/slokas/english/chatusslokii.pdf', single=True),
    stotra_page('data/stotras/goda-stuti.json', 'goda-stuti.html', 'Goda Stuti', 'Goda-Stuti',
                'श्रीगोदास्तुतिः · ಶ್ರೀಗೋದಾಸ್ತುತಿಃ',
                'the Goda Stuti of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 29 verses',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/godaastuti.pdf', single=True),
    stotra_page('data/stotras/saranagati-gadyam.json', 'saranagati-gadyam.html', 'Saranagati Gadyam', 'Saranagati-Gadyam',
                'श्रीशरणागतिगद्यम् · ಶ್ರೀಶರಣಾಗತಿಗದ್ಯಮ್',
                'the Saranagati Gadyam of Ramanuja',
                'By Bhagavad Ramanuja · prose, in 32 passages',
                'https://www.prapatti.com/slokas/english/saranaagatigadyam.pdf', single=True, note=PROSE_NOTE, swap=unit('Passage', 'passages')),
    stotra_page('data/stotras/sriranga-gadyam.json', 'sriranga-gadyam.html', 'Sriranga Gadyam', 'Sriranga-Gadyam',
                'श्रीरङ्गगद्यम् · ಶ್ರೀರಙ್ಗಗದ್ಯಮ್',
                'the Sriranga Gadyam of Ramanuja',
                'By Bhagavad Ramanuja · prose, in 9 passages',
                'https://www.prapatti.com/slokas/english/sriirangagadyam.pdf', single=True, note=PROSE_NOTE, swap=unit('Passage', 'passages')),
    stotra_page('data/stotras/vaikuntha-gadyam.json', 'vaikuntha-gadyam.html', 'Vaikuntha Gadyam', 'Vaikuntha-Gadyam',
                'श्रीवैकुण्ठगद्यम् · ಶ್ರೀವೈಕುಣ್ಠಗದ್ಯಮ್',
                'the Vaikuntha Gadyam of Ramanuja',
                'By Bhagavad Ramanuja · prose, in 17 passages',
                'https://www.prapatti.com/slokas/english/vaikunthagadyam.pdf', single=True, note=PROSE_NOTE, swap=unit('Passage', 'passages')),
    stotra_page('data/stotras/raghuvira-gadyam.json', 'raghuvira-gadyam.html', 'Raghuvira Gadyam', 'Raghuvira-Gadyam',
                'श्रीरघुवीरगद्यम् · ಶ್ರೀರಘುವೀರಗದ್ಯಮ್',
                'the Raghuvira Gadyam (Mahavira Vaibhavam) of Swami Vedanta Desika',
                'By Swami Vedanta Desika · prose, in 32 passages',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/raghuviiragadyam.pdf', single=True, note=PROSE_NOTE, swap=unit('Passage', 'passages')),
    # the Hanuman set (hanuman.html)
    stotra_page('data/stotras/hanuman-ashtottara.json', 'hanuman-ashtottara.html', 'Hanuman Ashtottara', 'Hanuman-Ashtottara-Shata-Namavali',
                'श्रीआञ्जनेयाष्टोत्तरशतनामावलिः · ಶ್ರೀಆಂಜನೇಯಾಷ್ಟೋತ್ತರಶತನಾಮಾವಲಿಃ',
                'the 108 names of Hanuman (Anjaneya)',
                '108 names of Hanuman (Anjaneya)',
                'https://www.prapatti.com/slokas/english/aanjaneyaashtottarashatanaamaavali.pdf', single=True, note=NAMES_NOTE, swap=unit('Name', 'names')),
    stotra_page('data/stotras/hanuman-prarthana-*.json', 'hanuman-prarthana.html', 'Asadhya Sadhaka and Hanuman prayers', 'Hanuman-Prarthana',
                'श्रीहनुमत्प्रार्थना · ಶ್ರೀಹನುಮತ್ಪ್ರಾರ್ಥನಾ',
                'Asadhya Sadhaka and other prayers to Hanuman',
                'Asadhya Sadhaka and 7 other prayers, and the Hanumat Smaranam',
                'https://www.prapatti.com/slokas/english/sk_dhyaanaslokaa.pdf and hanumatsmaranam.pdf',
                also=' The first prayer (Asadhya Sadhaka) and the last of the first part (Buddhir Balam) are widely chanted slokas added from other sources.'),
    stotra_page('data/stotras/anjaneya-mangalashtakam-*.json', 'anjaneya-mangalashtakam.html', 'Anjaneya Mangalashtakam', 'Anjaneya-Mangalashtakam',
                'श्रीआञ्जनेयमङ्गळाष्टकम् · ಶ್ರೀಆಂಜನೇಯಮಂಗಳಾಷ್ಟಕಮ್',
                'the two Anjaneya Mangalashtakams',
                'Two hymns of mangalam, 9 verses each',
                'https://www.prapatti.com/slokas/english/aanjaneyamangalaashtakam.pdf and aanjaneyamangalaashtakam1.pdf'),
    stotra_page('data/stotras/hanuman-dvadasha-nama.json', 'hanuman-dvadasha-nama.html', 'Hanuman Dvadasha Nama Stotram', 'Hanuman-Dvadasha-Nama',
                'श्रीहनुमद्द्वादशनामस्तोत्रम् · ಶ್ರೀಹನುಮದ್ದ್ವಾದಶನಾಮಸ್ತೋತ್ರಮ್',
                'the hymn of the twelve names of Hanuman',
                'The twelve names, from the Ananda Ramayana · 4 verses',
                'https://www.prapatti.com/slokas/english/hanumaddvaadashanaamastotram.pdf', single=True),
    stotra_page('data/stotras/hanumat-pancharatnam.json', 'hanumat-pancharatnam.html', 'Hanumat Pancharatnam', 'Hanumat-Pancharatnam',
                'पवनसुत पञ्चरत्नम् · ಪವನಸುತ ಪಂಚರತ್ನಮ್',
                'the Pavanasuta (Hanumat) Pancharatnam',
                'Five gems in praise of the son of the Wind · 6 verses and an opening sloka',
                'https://www.prapatti.com/slokas/english/pavanasutapancharatnam.pdf', single=True),
    stotra_page('data/stotras/apaduddharana-hanumat-stotram.json', 'apaduddharana-hanumat-stotram.html', 'Apaduddharana Hanumat Stotram', 'Apaduddharana-Hanumat-Stotram',
                'श्रीआपदुद्धारण हनूमत्स्तोत्रम् · ಶ್ರೀಆಪದುದ್ಧಾರಣ ಹನೂಮತ್ಸ್ತೋತ್ರಮ್',
                'the Apaduddharana Hanumat Stotram',
                "Vibhishana's hymn to Hanuman who rescues from danger · 15 verses",
                'https://www.prapatti.com/slokas/english/aapaduddhaaranahanuumatstotram.pdf', single=True),
    stotra_page('data/vsn/part-*.json', 'vishnu-sahasranamam.html',
                'Vishnu Sahasranamam',
                'Vishnu-Sahasranamam',
                'श्रीविष्णुसहस्रनामस्तोत्रम् · ಶ್ರೀವಿಷ್ಣುಸಹಸ್ರನಾಮಸ್ತೋತ್ರಮ್',
                "the Vishnu Sahasranama Stotram (from the Mahabharata, Anushasana Parva, as taught by Bhishma)",
                'Opening verses, the thousand names (107 verses), and the phalashruti',
                'https://www.prapatti.com/slokas/english/vishnusahasranaamam.pdf'),
]

for pg in PAGES:
    sargas = []
    for f in sorted(glob.glob(os.path.join(ROOT, pg['data']))):
        sg = json.load(open(f, encoding='utf-8'))
        if sg.get('verses'):
            for v in sg['verses']:
                if 'k' in v:  # prose: tools/stotra.py has marked the Middle way already
                    continue
                # k: per pada, one digit per gap in the full split; 0 = the Middle way joins it
                v['k'] = [''.join('1' if c == ' ' else '0' for c in mask(full, mid))
                          for full, mid in zip(v['d'], middle(v))]
            sargas.append({k: sg[k] for k in ('n', 'name', 't', 'verses') if k in sg})
    sargas.sort(key=lambda s: s['n'])
    tpl = TPL
    for old, new in pg['swap']:
        if old.startswith('re:'):
            tpl, n = re.subn(old[3:], lambda m: new, tpl, flags=re.S)
        else:
            n = tpl.count(old)
            tpl = tpl.replace(old, new)
        assert n >= 1, f'{pg["out"]}: template text not found: {old}'
    data = json.dumps(sargas, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    assert tpl.count('/*SARGAS*/[]') == 1
    out = os.path.join(ROOT, pg['out'])
    open(out, 'w', encoding='utf-8').write(tpl.replace('/*SARGAS*/[]', data))
    print(f'Built {pg["out"]}: {len(sargas)} sargas, {sum(len(s["verses"]) for s in sargas)} verses')
