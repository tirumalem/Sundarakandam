"""Writes naalayiram/works.json: one entry per work, in Naalaayiram order.

The table W below is typed by hand. The Tamil and Kannada names of each work and aazhvaar are read
from the title page of the work's prapatti.com PDFs. Usage (needs pymupdf):

    python -I tools/naalayiram/mkworks.py ~/naalayiram-source
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from convert import from_prapatti, kannada
from tamil import decode
from pdftext import lines as pdflines
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.expanduser(sys.argv[1]) if len(sys.argv) > 1 else os.path.expanduser('~/naalayiram-source')
PP = 'https://www.prapatti.com/slokas/{}/naalaayiram/{}.pdf'
AC = 'https://acharya.org/bk/eb/dp/dp{}-gr-en.pdf'
# work, English name, English aazhvaar, aayiram, count, first number, acharya book, acharya title, prapatti file, extra
W = [
 ('tiruppallaandu', 'Thiruppallaandu', 'Periyaazhvaar', 1, 12, 1, 1, 'thiruppallANDu', 'periyaazvaar/tiruppallaandu', {'pp_taniyan_file': 'periyaazvaar/periyaazvaartaniyan'}),
 ('periyaazhvaar-thirumozhi', 'Periyaazhvaar Thirumozhi', 'Periyaazhvaar', 1, 461, 13, 1, 'periyAzhvAr thirumozhi', 'periyaazvaar/periyaazvaartirumozi', {'decads': True, 'pages': 'paththu', 'pp_skip_decads': ['1.1'], 'ac_taniyans_of': 'thiruppallANDu'}),
 ('tiruppaavai', 'Thiruppaavai', 'Aandaal', 1, 30, 474, 1, 'thiruppAvai', 'aandaal/tiruppaavai', {}),
 ('naachchiyaar-thirumozhi', 'Naachchiyaar Thirumozhi', 'Aandaal', 1, 143, 504, 1, 'nAchchiyAr thirumozhi', 'aandaal/naachchiyaartirumozi', {'decads': True}),
 ('perumaal-thirumozhi', 'Perumaal Thirumozhi', 'Kulasekhara Aazhvaar', 1, 105, 647, 1, 'perumAL thirumozhi', 'kulashekharaazvaar/perumaaltirumozi', {'decads': True}),
 ('thiruchchandha-viruththam', 'Thiruchchandha Viruththam', 'Thirumazhisai Aazhvaar', 1, 120, 752, 1, 'thiruchchandha viruththam', 'tirumazishaiyaazvaar/tiruchchandaviruttam', {}),
 ('thirumaalai', 'Thirumaalai', 'Thondaradippodi Aazhvaar', 1, 45, 872, 1, 'thirumAlai', 'tondaradippodiyaazvaar/tirumaalai', {}),
 ('tiruppalliyezhuchchi', 'Thiruppalliyezhuchchi', 'Thondaradippodi Aazhvaar', 1, 10, 917, 1, 'thiruppaLLiyezhuchchi', 'tondaradippodiyaazvaar/tiruppalliyezuchchi', {}),
 ('amalanaadhipiraan', 'Amalanaadhipiraan', 'Thiruppaan Aazhvaar', 1, 10, 927, 1, 'amalanAdhipirAn', 'tiruppaanaazvaar/amalanaadipiraan', {}),
 ('kanninun-siruththaambu', 'Kanninun Siruththaambu', 'Madhurakavi Aazhvaar', 1, 11, 937, 1, 'kaNNinuN siRuththAmbu', 'madhurakaviyaazvaar/kanninunshiruttaambu', {}),
 ('periya-thirumozhi', 'Periya Thirumozhi', 'Thirumangai Aazhvaar', 2, 1084, 948, 2, 'periya thirumozhi', 'tirumangaiyaazvaar/periyatirumozi', {'decads': True, 'pages': 'paththu'}),
 ('thirukkurundhaandagam', 'Thirukkurundhaandagam', 'Thirumangai Aazhvaar', 2, 20, 2032, 2, 'thirukkuRunthANDagam', 'tirumangaiyaazvaar/tirukkurundaandagam', {}),
 ('thirunedundhaandagam', 'Thirunedundhaandagam', 'Thirumangai Aazhvaar', 2, 30, 2052, 2, 'thiruneDunthANDagam', 'tirumangaiyaazvaar/tirunedundaandagam', {}),
 ('mudhal-thiruvandhaadhi', 'Mudhal Thiruvandhaadhi', 'Poygai Aazhvaar', 3, 100, 2082, 3, 'mudhal thiruvandhAdhi', 'poygaiyaazvaar/mudaltiruvandaadi', {}),
 ('irandaam-thiruvandhaadhi', 'Irandaam Thiruvandhaadhi', 'Bhoothaththaazhvaar', 3, 100, 2182, 3, 'iraNDAm thiruvandhAdhi', 'bhuudattaazvaar/irandaantiruvandaadi', {}),
 ('moonraam-thiruvandhaadhi', 'Moonraam Thiruvandhaadhi', 'Peyaazhvaar', 3, 100, 2282, 3, 'mUnRAm thiruvandhAdhi', 'peyaazvaar/muunraantiruvandaadi', {}),
 ('naanmugan-thiruvandhaadhi', 'Naanmugan Thiruvandhaadhi', 'Thirumazhisai Aazhvaar', 3, 96, 2382, 3, 'nAnmugan thiruvandhAdhi', 'tirumazishaiyaazvaar/naanmugantiruvandaadi', {}),
 ('thiruviruththam', 'Thiruviruththam', 'Nammaazhvaar', 3, 100, 2478, 3, 'thiruviruththam', 'nammaazvaar/tiruviruttam', {}),
 ('thiruvaasiriyam', 'Thiruvaasiriyam', 'Nammaazhvaar', 3, 7, 2578, 3, 'thiruvAsiriyam', 'nammaazvaar/tiruvaashiriyam', {}),
 ('periya-thiruvandhaadhi', 'Periya Thiruvandhaadhi', 'Nammaazhvaar', 3, 87, 2585, 3, 'periya thiruvandhAdhi', 'nammaazvaar/periyatiruvandaadi', {}),
 ('thiruvezhukootrirukkai', 'Thiruvezhukootrirukkai', 'Thirumangai Aazhvaar', 3, 1, 2672, 3, 'thiruvezhukURRirukkai', 'tirumangaiyaazvaar/tiruvezukuurrirukkai', {'kind': 'single'}),
 ('siriya-thirumadal', 'Siriya Thirumadal', 'Thirumangai Aazhvaar', 3, 40, 2673, 3, 'siRiya thirumaDal', 'tirumangaiyaazvaar/shiriyatirumadal', {'kind': 'madal'}),
 ('periya-thirumadal', 'Periya Thirumadal', 'Thirumangai Aazhvaar', 3, 78, 2713, 3, 'periya thirumaDal', 'tirumangaiyaazvaar/periyatirumadal', {'kind': 'madal'}),
 ('raamaanusa-nootrandhaadhi', 'Raamaanusa Nootrandhaadhi', 'Thiruvarangaththu Amudhanaar', 3, 108, 2791, 4, 'irAmAnusa nURRandhAdhi', 'tamudanaar/iraamaanujanuutandaadi', {}),
 ('thiruvaaymozhi', 'Thiruvaaymozhi', 'Nammaazhvaar', 4, 1102, 2899, 4, 'thiruvAymozhi', 'nammaazvaar/tiruvaaymozi', {'decads': True, 'pages': 'paththu'}),
]
def trad_kn(roman):
    fix = {'kulaśēkharapperumāḻ': 'ಕುಲಶೇಖರಪ್ಪೆರುಮಾಳ್', 'madhurakaviyāzvār': 'ಮಧುರಕವಿಯಾಳ್ವಾರ್',
           'bhūdattāzvār': 'ಭೂದತ್ತಾಳ್ವಾರ್'}     # Sanskrit aspirates, written by hand
    if roman in fix:
        return fix[roman]
    s = from_prapatti(roman).replace('ḻ', 'ḷ')
    return re.sub(r'<[^>]+>', '', kannada(s))
out = []
for work, en, az, ay, cnt, first, book, title, pf, extra in W:
    f = pf.split('/')[-1]
    E = pdflines(os.path.join(SRC, f'pp-english-{f}.pdf'))
    T = [decode(l) for l in pdflines(os.path.join(SRC, f'pp-tamil-{f}.pdf'))]
    if work == 'tiruppallaandu':
        r_t, t_t, r_a, t_a = 'tiruppallāṇḍu', 'திருப்பல்லாண்டு', 'periyāzvār', 'பெரியாழ்வார்'
    else:
        r_a = E[3].replace(' aruḻicceyda', ''); t_a = T[3].replace(' அருளிச்செய்த', '')
        r_t = E[4].strip('Á ').strip(); t_t = T[4].strip('Á ').strip()
    e = {'work': work, 'name_en': en, 'name_kn': trad_kn(r_t), 'name_ta': t_t,
         'aazhvaar_en': az, 'aazhvaar_kn': trad_kn(r_a), 'aazhvaar_ta': t_a,
         'aayiram': ay, 'count': cnt, 'first_number': first,
         'sources': {'acharya': AC.format(book), 'roman': PP.format('english', pf), 'tamil': PP.format('tamil', pf)},
         'ac_book': book, 'ac_title': title, 'pp_file': pf}
    e.update(extra)
    if 'pp_taniyan_file' in e:
        e['sources']['taniyans'] = PP.format('english', e['pp_taniyan_file'])
    out.append(e)
assert sum(e['count'] for e in out) == 4000, sum(e['count'] for e in out)
for a, b in zip(out, out[1:]):
    assert a['first_number'] + a['count'] == b['first_number'], (a['work'], b['work'])
open(os.path.join(ROOT, 'naalayiram', 'works.json'), 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
for e in out: print(e['work'], e['name_kn'], e['name_ta'], e['aazhvaar_kn'], '|', e['aazhvaar_ta'])
