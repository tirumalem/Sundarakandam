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
    return PROSE + ((r're:`Verse \$\{(?:n\}\.\$\{)?k\}`', f'`{one} ${{k}}`'),  # one part or several
                    ("c+' verses'", f"c+' {many}'"),)


PROSE_NOTE = ('This text is prose, not verse. Each line is one phrase or part of a phrase, split into chanting chunks without '
              'changing any sound. Take a short breath at a comma (a star in the print) and a full breath at the danda. A line '
              'with no mark at its end runs on into the next.')
NAMES_NOTE = 'Each line is one name, split into chanting chunks without changing any sound.'


def stotra_page(data, out, title, file, h1, what, rng, src, single=False, also='', note='', swap=(), credit=''):
    """A page for a text from prapatti.com, made with tools/stotra.py. Parts instead of sargas.
    single: the text has one part, so part numbers are left out. also: added after the source.
    note: replaces how the lines are explained at the top. credit: the source line, for a text that is not from prapatti.com. swap: more template changes for this page."""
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
         'chant from the lines above it. ' + ('' if credit else 'The text follows the prapatti.com edition; ') + ('The' if credit else 'the') + ' meanings are not yet reviewed by a scholar.</p>'),
        ('Text follows the southern recension (dakshinatya patha) used in Srivaishnava parayana.',
         credit or f'Text from prapatti.com ({src}), prepared by Sunder Kidambi.{also}'),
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
    stotra_page('data/stotras/sankshepa-sundarakandam.json', 'sankshepa-sundarakandam.html',
                'Sankshepa Sundarakandam',
                'Sankshepa-Sundarakandam',
                'सङ्क्षेप सुन्दरकाण्डम् · ಸಂಕ್ಷೇಪ ಸುಂದರಕಾಂಡಮ್',
                "the Sankshepa Sundarakandam, the Sundara Kandam in brief",
                'The Sundara Kandam in brief · 41 verses',
                'https://www.prapatti.com/slokas/english/sankshepasundarakaandam.pdf', single=True,
                also=' Its verses are chosen from Valmiki, some with small changes, so a few differ from the Sundara Kandam page.'),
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
                '', single=True,
                credit='The words are those Rasraj Ji Maharaj gives with his recordings (https://www.youtube.com/watch?v=N86zFLRGHVE and '
                       'https://www.youtube.com/watch?v=BLlTFapgvOo). Where his two texts differ, the older Awadhi spelling is kept. '
                       'Guruji Ashwinkumar Pathak has buddhi, sankara, rachchhaka, pisacha, mahabira for budhi, shankara, rakshaka, pishacha, mahavira; '
                       'his words are in the Awadhi Sundarakandam path.',
                note='The Hanuman Chalisa is in Awadhi, an old form of Hindi. Each line is half a verse. '
                     'In the English lines a small sign over a vowel (or an n after it, in the simple lines) means the vowel is said through the nose.',
                swap=[  # nasal vowels: the Devanagari prints मोहिं, तीनों; the Kannada PDF prints ಁ there
                    ('const kn=t=>[...t]', "const kn=t=>[...t.replace(/([िीेैोौई])ं(?=[\\s,]|$)/g,'$1ँ')]"),
                    (".replace(/ḍ/g,'D')", ".replace(/ḍ\u0323?/g,'D').replace(/\u0310/g,'n')")]),
    stotra_page('data/stotras/sankat-mochan.json', 'sankat-mochan.html',
                'Sankat Mochan Hanumanashtak', 'Sankat-Mochan-Hanumanashtak',
                'संकटमोचन हनुमानाष्टक · ಸಂಕಟಮೋಚನ ಹನುಮಾನಾಷ್ಟಕ',
                'the Sankat Mochan Hanumanashtak of Goswami Tulasidasa',
                'By Goswami Tulasidasa · 8 verses and a doha', '', single=True,
                note='The Sankat Mochan Hanumanashtak is in Awadhi and Braj, old forms of Hindi, in the mattagayanda metre. '
                     'In the English lines a small sign over a vowel (or an n after it, in the simple lines) means the vowel is said through the nose.',
                credit='Not on prapatti.com. Text from sanskritdocuments.org (https://sanskritdocuments.org/doc_z_otherlang_hindi/sankatamochana.html), '
                       'encoded by Girish Beeharry, proofread by Anil Gur and Sunder Hattangadi, corrected to the words given with '
                       'the recording of Rasraj Ji Maharaj (https://www.youtube.com/watch?v=mUbi7EK6fu4).',
                swap=[  # nasal vowels: the Devanagari prints मोहिं, तीनों; the Kannada PDF prints ಁ there
                    ('const kn=t=>[...t]', "const kn=t=>[...t.replace(/([िीेैोौई])ं(?=[\\s,]|$)/g,'$1ँ')]"),
                    (".replace(/ḍ/g,'D')", ".replace(/ḍ\u0323?/g,'D').replace(/\u0310/g,'n')")]),
    stotra_page('data/awadhi-path/part-*.json', 'awadhi-sundarakandam-path.html',
                'Awadhi Sundarakandam path', 'Awadhi-Sundarakandam-Path',
                'श्री सुंदरकांड पाठ · ಶ್ರೀ ಸುಂದರಕಾಂಡ ಪಾಠ',
                'the Awadhi Sundarakandam path in the order of Guruji Ashwinkumar Pathak',
                'Ramcharitmanas of Goswami Tulasidasa, in the order recited by Guruji Ashwinkumar Pathak', '',
                note='The Sundarakandam of the Ramcharitmanas in Awadhi, an old form of Hindi, in the order recited by Guruji Ashwinkumar Pathak: '
                     'opening prayers, Kishkindha Kand from doha 29, the 60 dohas with the refrain Mangala bhavana amangala hari after each, '
                     'the Hanuman Chalisa, the aarti and the closing prayers. Each line is half a verse. '
                     'In the English lines a small sign over a vowel (or an n after it, in the simple lines) means the vowel is said through the nose.',
                credit='Order of the recitation, prayers and aarti from Jay Shree Ram Sundarkand Parivar, Ahmedabad '
                       '(https://jayshreeramsundarkandparivar.org/sundarkand-doha/). The Kishkindha Kand and Sundarakandam are the '
                       'prapatti.com texts (Sunder Kidambi), which agree with his printed path word for word but for its typing slips; the Hanuman Chalisa has his own words. Put together by tools/awadhi_path.py.',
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
    # Swami Vedanta Desika (desika.html)
    stotra_page('data/stotras/daya-shatakam.json', 'daya-shatakam.html', 'Daya Shatakam', 'Daya-Shatakam',
                'श्रीदयाशतकम् · ಶ್ರೀದಯಾಶತಕಮ್',
                'the Daya Shatakam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 108 verses to the compassion of the Lord of Tirumala',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/dayaashatakam.pdf', single=True),
    stotra_page('data/stotras/sri-stuti.json', 'sri-stuti.html', 'Sri Stuti', 'Sri-Stuti',
                'श्रीस्तुतिः · ಶ್ರೀಸ್ತುತಿಃ',
                'the Sri Stuti of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 25 verses in praise of Lakshmi',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/sriistuti.pdf', single=True),
    stotra_page('data/stotras/bhu-stuti.json', 'bhu-stuti.html', 'Bhu Stuti', 'Bhu-Stuti',
                'श्रीभूस्तुतिः · ಶ್ರೀಭೂಸ್ತುತಿಃ',
                'the Bhu Stuti of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 33 verses in praise of Bhudevi',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/bhuustuti.pdf', single=True),
    stotra_page('data/stotras/nyasa-dashakam.json', 'nyasa-dashakam.html', 'Nyasa Dashakam', 'Nyasa-Dashakam',
                'श्रीन्यासदशकम् · ಶ್ರೀನ್ಯಾಸದಶಕಮ್',
                'the Nyasa Dashakam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 10 verses of surrender',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/nyaasadashakam.pdf', single=True),
    stotra_page('data/stotras/nyasa-vimshati.json', 'nyasa-vimshati.html', 'Nyasa Vimshati', 'Nyasa-Vimshati',
                'श्रीन्यासविंशतिः · ಶ್ರೀನ್ಯಾಸವಿಂಶತಿಃ',
                'the Nyasa Vimshati of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 22 verses on surrender',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/nyaasavimshati.pdf', single=True),
    stotra_page('data/stotras/nyasa-tilakam.json', 'nyasa-tilakam.html', 'Nyasa Tilakam', 'Nyasa-Tilakam',
                'श्रीन्यासतिलकम् · ಶ್ರೀನ್ಯಾಸತಿಲಕಮ್',
                'the Nyasa Tilakam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 32 verses of surrender to Ranganatha',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/nyaasatilakam.pdf', single=True),
    stotra_page('data/stotras/saranagati-dipika.json', 'saranagati-dipika.html', 'Saranagati Dipika', 'Saranagati-Dipika',
                'श्रीशरणागतिदीपिका · ಶ್ರೀಶರಣಾಗತಿದೀಪಿಕಾ',
                'the Saranagati Dipika of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 59 verses to Dipaprakasha of Thiruthangaa',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/saranaagatidiipikaa.pdf', single=True),
    stotra_page('data/stotras/varadaraja-panchashat.json', 'varadaraja-panchashat.html', 'Varadaraja Panchashat', 'Varadaraja-Panchashat',
                'श्रीवरदराजपञ्चाशत् · ಶ್ರೀವರದರಾಜಪಞ್ಚಾಶತ್',
                'the Varadaraja Panchashat of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 51 verses to Varadaraja of Kanchi',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/varadaraajapanchaashat.pdf', single=True),
    stotra_page('data/stotras/devanayaka-panchashat.json', 'devanayaka-panchashat.html', 'Devanayaka Panchashat', 'Devanayaka-Panchashat',
                'श्रीदेवनायकपञ्चाशत् · ಶ್ರೀದೇವನಾಯಕಪಞ್ಚಾಶತ್',
                'the Devanayaka Panchashat of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 53 verses to Devanatha of Thiruvahindrapuram',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/devanaayakapanchaashat.pdf', single=True),
    stotra_page('data/stotras/garuda-panchashat.json', 'garuda-panchashat.html', 'Garuda Panchashat', 'Garuda-Panchashat',
                'श्रीगरुडपञ्चाशत् · ಶ್ರೀಗರುಡಪಞ್ಚಾಶತ್',
                'the Garuda Panchashat of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 52 verses in praise of Garuda',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/garudapanchaashat.pdf', single=True),
    stotra_page('data/stotras/garuda-dandakam.json', 'garuda-dandakam.html', 'Garuda Dandakam', 'Garuda-Dandakam',
                'श्रीगरुडदण्डकः · ಶ್ರೀಗರುಡದಣ್ಡಕಃ',
                'the Garuda Dandakam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · A dandaka in praise of Garuda, in 7 passages',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/garudadandaka.pdf', single=True, note=PROSE_NOTE, swap=unit('Passage', 'passages')),
    stotra_page('data/stotras/yatiraja-saptati.json', 'yatiraja-saptati.html', 'Yatiraja Saptati', 'Yatiraja-Saptati',
                'श्रीयतिराजसप्ततिः · ಶ್ರೀಯತಿರಾಜಸಪ್ತತಿಃ',
                'the Yatiraja Saptati of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 74 verses in praise of Ramanuja',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/yatiraajasaptati.pdf', single=True),
    stotra_page('data/stotras/abhiti-stavam.json', 'abhiti-stavam.html', 'Abhiti Stavam', 'Abhiti-Stavam',
                'श्रीअभीतिस्तवः · ಶ್ರೀಅಭೀತಿಸ್ತವಃ',
                'the Abhiti Stavam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 29 verses to Ranganatha for freedom from fear',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/abhiitistava.pdf', single=True),
    stotra_page('data/stotras/dashavatara-stotram.json', 'dashavatara-stotram.html', 'Dashavatara Stotram', 'Dashavatara-Stotram',
                'श्रीदशावतारस्तोत्रम् · ಶ್ರೀದಶಾವತಾರಸ್ತೋತ್ರಮ್',
                'the Dashavatara Stotram of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 13 verses on the ten avataras',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/dashaavataarastotram.pdf', single=True),
    stotra_page('data/stotras/gopala-vimshati.json', 'gopala-vimshati.html', 'Gopala Vimshati', 'Gopala-Vimshati',
                'श्रीगोपालविंशतिः · ಶ್ರೀಗೋಪಾಲವಿಂಶತಿಃ',
                'the Gopala Vimshati of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 21 verses to Krishna the cowherd',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/gopaalavimshati.pdf', single=True),
    stotra_page('data/stotras/dehalisha-stuti.json', 'dehalisha-stuti.html', 'Dehalisha Stuti', 'Dehalisha-Stuti',
                'श्रीदेहलीशस्तुतिः · ಶ್ರೀದೇಹಲೀಶಸ್ತುತಿಃ',
                'the Dehalisha Stuti of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 28 verses to the Lord of Thirukkovalur',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/dehaliishastuti.pdf', single=True),
    stotra_page('data/stotras/bhagavad-dhyana-sopanam.json', 'bhagavad-dhyana-sopanam.html', 'Bhagavad Dhyana Sopanam', 'Bhagavad-Dhyana-Sopanam',
                'श्रीभगवद्ध्यानसोपानम् · ಶ್ರೀಭಗವದ್ಧ್ಯಾನಸೋಪಾನಮ್',
                'the Bhagavad Dhyana Sopanam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 12 verses of meditation on Ranganatha',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/bhagavaddhyaanasopaanam.pdf', single=True),
    stotra_page('data/stotras/ashtabhuja-ashtakam.json', 'ashtabhuja-ashtakam.html', 'Ashtabhuja Ashtakam', 'Ashtabhuja-Ashtakam',
                'श्रीअष्टभुजाष्टकम् · ಶ್ರೀಅಷ್ಟಭುಜಾಷ್ಟಕಮ್',
                'the Ashtabhuja Ashtakam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 10 verses to the eight-armed Lord of Kanchi',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/ashtabhujaashtakam.pdf', single=True),
    stotra_page('data/stotras/kamasika-ashtakam.json', 'kamasika-ashtakam.html', 'Kamasika Ashtakam', 'Kamasika-Ashtakam',
                'श्रीकामासिकाष्टकम् · ಶ್ರೀಕಾಮಾಸಿಕಾಷ್ಟಕಮ್',
                'the Kamasika Ashtakam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 9 verses to Narasimha of Kanchi',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/kaamaasikaashtakam.pdf', single=True),
    stotra_page('data/stotras/vegasetu-stotram.json', 'vegasetu-stotram.html', 'Vegasetu Stotram', 'Vegasetu-Stotram',
                'श्रीवेगासेतुस्तोत्रम् · ಶ್ರೀವೇಗಾಸೇತುಸ್ತೋತ್ರಮ್',
                'the Vegasetu Stotram of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 10 verses to the Lord who lay down as a dam on the Vegavati',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/vegaasetustotram.pdf', single=True),
    stotra_page('data/stotras/paramartha-stuti.json', 'paramartha-stuti.html', 'Paramartha Stuti', 'Paramartha-Stuti',
                'श्रीपरमार्थस्तुतिः · ಶ್ರೀಪರಮಾರ್ಥಸ್ತುತಿಃ',
                'the Paramartha Stuti of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 10 verses to Rama of Thiruputkuzhi',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/paramaarthastuti.pdf', single=True),
    stotra_page('data/stotras/shodashayudha-stotram.json', 'shodashayudha-stotram.html', 'Shodashayudha Stotram', 'Shodashayudha-Stotram',
                'श्रीषोडशायुधस्तोत्रम् · ಶ್ರೀಷೋಡಶಾಯುಧಸ್ತೋತ್ರಮ್',
                'the Shodashayudha Stotram of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 19 verses on the sixteen weapons of Sudarshana',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/shodashaayudhastotram.pdf', single=True),
    stotra_page('data/stotras/vairagya-panchakam.json', 'vairagya-panchakam.html', 'Vairagya Panchakam', 'Vairagya-Panchakam',
                'श्रीवैराग्यपञ्चकम् · ಶ್ರೀವೈರಾಗ್ಯಪಞ್ಚಕಮ್',
                'the Vairagya Panchakam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 6 verses on detachment',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/vairaagyapanchakam.pdf', single=True),
    stotra_page('data/stotras/achyuta-shatakam.json', 'achyuta-shatakam.html', 'Achyuta Shatakam', 'Achyuta-Shatakam',
                'श्रीअच्युतशतकम् · ಶ್ರೀಅಚ್ಯುತಶತಕಮ್',
                'the Achyuta Shatakam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 101 verses in Prakrit to Devanatha, with the Sanskrit chaaya',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/accuasaam.pdf', single=True),
    stotra_page('data/stotras/divyadesha-mangalashasanam.json', 'divyadesha-mangalashasanam.html', 'Divyadesha Mangalashasanam', 'Divyadesha-Mangalashasanam',
                'श्रीदिव्यदेशमङ्गळाशासनश्लोकाः · ಶ್ರೀದಿವ್ಯದೇಶಮಙ್ಗಳಾಶಾಸನಶ್ಲೋಕಾಃ',
                'the Divyadesha Mangalashasanam of Swami Vedanta Desika',
                'By Swami Vedanta Desika · 5 verses of mangalam to the great temples',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/divyadeshamangalaashaasanam.pdf', single=True),
    stotra_page('data/stotras/desika-mangalam.json', 'desika-mangalam.html', 'Desika Mangalam', 'Desika-Mangalam',
                'श्रीदेशिकमङ्गळम् · ಶ್ರೀದೇಶಿಕಮಙ್ಗಳಮ್',
                'the Desika Mangalam, verses of mangalam to Swami Vedanta Desika',
                'In praise of Swami Vedanta Desika · Verses of mangalam to Swami Vedanta Desika',
                'https://www.prapatti.com/slokas/english/desika-stotramaala/desikamangalam.pdf', single=True),
]

def build(pg, root=ROOT):
    """Write one page: pg is a PAGES entry (data glob, out file, template swaps)."""
    sargas = []
    for f in sorted(glob.glob(os.path.join(root, pg['data']))):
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
    out = os.path.join(root, pg['out'])
    open(out, 'w', encoding='utf-8').write(tpl.replace('/*SARGAS*/[]', data))
    print(f'Built {pg["out"]}: {len(sargas)} sargas, {sum(len(s["verses"]) for s in sargas)} verses')


if __name__ == '__main__':
    for pg in PAGES:
        build(pg)
