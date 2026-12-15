#!/usr/bin/env python3
"""Build the chanting pages from tools/template.html and the sarga data files.

  data/sarga-NN.json       -> sundarakandam.html        (Sundara Kanda)
  data/bala/sarga-NN.json  -> sankshepa-ramayanam.html  (Bala Kanda, Sarga 1)
  data/parayana/upakrama.json -> ramayana-parayana-slokas.html   (made by tools/stotra.py)
  data/parayana/samapana.json -> ramayana-parayana-samapana.html (made by tools/stotra.py)
  data/pattabhisheka/sarga-128.json -> rama-pattabhishekam.html (made by tools/stotra.py)
  data/stotras/NAME.json   -> NAME.html: hanuman-chalisa, hayagriva-stotram, sudarshanashtakam, aditya-hridayam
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
