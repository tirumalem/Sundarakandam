"""Make naalayiram/data/saattumurai.json from the text of the prapatti.com Saatrumurai PDFs (Thenkalai).

    python3 tools/naalayiram/saattumurai.py <roman text file> <tamil text file>

The text is not one prabandham but a set of verses, so it has its own reader: a verse starts at a known
first word (STARTS), a chanting line ends at ⋆ or at the dash that sets off a venbaa's extra word, and a
line that only wraps on paper is joined up again. The five Sanskrit verses end their lines at ` ; in SANSKRIT
the chanting breaks (_) were put in by hand and are checked against the PDF.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import conv, extract

STARTS = ['nanṟun tiruvuḍaiyōm', 'vāzi tirukkurugūr', 'tirunāḍu vāzi', 'maṅgai nagar', 'vāziyarō ten kurugai',
          'moziyai kkaḍakkum', 'neñjattirundu', 'ūzidoṟu', 'ippuviyil', 'śiṭram', 'vaṅga kkaḍal', 'pallāṇḍu pallāṇḍu',
          'aḍiyōmōḍum', 'sarvadēśa', 'rāmānujāryadivyājñā prati', 'śrīman', 'namaḥ', 'śrīśailēśa', 'vāzi tiruvāymozippiḻḻai',
          'śeyya tāmarai', 'aḍiyārgaḻ', 'kōdai piṟanda', 'pātagaṅgaḻ', 'tiruvāḍi ppūrattu']
SANSKRIT = {
    14: 'sarvadeśa_daśākāleṣva_vyāhata_parākramā / rāmānujārya_divyājñā vardhatā_mabhivardhatām',
    15: 'rāmānujārya_divyājñā prativāsara_mujjvalā / diganta_vyāpinī bhūyāt_sā hi loka_hitaiṣiṇī',
    16: 'śrīman śrīraṅga_śriya_manupadravā_manudinaṃ saṃvardhaya / śrīman śrīraṅga_śriya_manupadravā_manudinaṃ saṃvardhaya',
    17: 'namaḥ śrīśaila_nāthāya kuntī_nagara janmane / prasāda_labdha parama_prāpya kaiṅkarya_śāline',
    18: 'śrīśaileśa dayā_pātraṃ dhībhaktyādi guṇārṇavam / yatīndra pravaṇam vande ramya jāmātaraṃ munim',
}
PARTS = [(1, 'Opening verses', 'ಆರಂಭದ ಪಾಸುರಗಳು'), (9, 'Vaazhi Thirunaamam of Manavaala Maamunigal', 'ಮಣವಾಳ ಮಾಮುನಿಗಳ ವಾಳಿ ತಿರುನಾಮಂ'),
         (10, 'Thiruppaavai 29, 30 and Thiruppallaandu 1, 2', 'ತಿರುಪ್ಪಾವೈ 29, 30 ಮತ್ತು ತಿರುಪ್ಪಲ್ಲಾಂಡು 1, 2'),
         (14, 'Sanskrit verses', 'ಸಂಸ್ಕೃತ ಶ್ಲೋಕಗಳು'), (19, 'Praise of Manavaala Maamunigal', 'ಮಣವಾಳ ಮಾಮುನಿಗಳ ಸ್ತುತಿ'),
         (22, 'Praise of Andal', 'ಆಂಡಾಳ್ ಸ್ತುತಿ')]
KOYIL = 'https://divyaprabandham.koyil.org/index.php/2020/07/sarrumurai-simple/'


def body(path, title):
    """The text lines, without page furniture; from the first verse to the end."""
    ls = [l.strip() for l in open(path, encoding='utf-8').read().split('\n')]
    ls = [l for l in ls if l and l != title and 'www.prapatti' not in l]
    return ls


def chant_lines(ls, wrap=False):
    """wrap: a printed line with no dash in it also ends a chanting line (verses 6-8, whose lines are long)."""
    if wrap:
        ls = [l if ' - ' in l or l.endswith('⋆') else l + ' ⋆' for l in ls]
    t = re.sub(r'(nnō|ன்ேனா) -\n', r'\1', '\n'.join(ls)).replace('\n', ' ')   # unṟannō-ḍuṭrōmē: one word
    return [re.sub(r'\s+', ' ', x).strip() for x in re.split(r'⋆|(?<= )-(?= )|(?<= )-$', t) if x.strip(' -')]


def main(roman, tamil):
    en, ta = body(roman, 'śāṭrumuṟai'), body(tamil, 'சாற்றுமுைற')
    i = next(k for k, l in enumerate(en) if l.startswith(STARTS[0]))
    j = next(k for k, l in enumerate(ta) if l.startswith('நன்றுந்'))
    en, ta = en[i:en.index('śāṭrumuṟai muṭriṭru')], ta[j:]
    en = [l for l in en if l != 'maṇavāḻamāmunigaḻ vāzittirunāmam']
    ta = [l for l in ta if not l.startswith('மணவாளமாமுனிகள்வாழித்')][:len(en)]
    at, k = [], 0
    for s in STARTS:
        k = next(x for x in range(k, len(en)) if en[x].startswith(s)); at.append(k); k += 1
    at.append(len(en))
    skel = lambda s: re.sub(r'[^a-zāīūṛṝḷēōṃḥṅñṭḍṇśṣ]', '', s.replace('e', 'ē').replace('o', 'ō'))
    P = []
    for n in range(1, len(STARTS) + 1):
        e, t = en[at[n - 1]:at[n]], ta[at[n - 1]:at[n]]
        part = max(q for q, (f, *_) in enumerate(PARTS) if f <= n)
        p = {'n': str(n), 'part': part, 'twice': False, 'half': 0, 'koyil': KOYIL, 'acharya_idx': 0}
        if n in SANSKRIT:
            a, b = skel(SANSKRIT[n]), skel(''.join(e))
            assert a.rstrip('mṃ') == b.rstrip('mṃ'), (n, a, b)
            p['sa'] = True
            p['lines'] = [{'sa': x.strip()} for x in SANSKRIT[n].split('/')]
        else:
            le, lt = chant_lines(e, 6 <= n <= 8), chant_lines(t, 6 <= n <= 8)
            assert len(le) == len(lt), (n, le, lt)
            p['lines'] = [{'iast': x, 'ta': conv.ta_from_pdf(x, extract.tamil_letters(y))[0]} for x, y in zip(le, lt)]
        P.append(p)
    out = {'work': 'saattumurai', 'en': 'Saatumurai', 'kn': 'ಸಾತ್ತುಮುರೈ', 'ta': 'சாற்றுமுறை',
           'by': 'Thenkalai sampradaya', 'aayiram': 1, 'page': 'saattumurai.html', 'file': 'Saatumurai', 'number': 'last',
           'parts': [{'head': f'{a} · {b}'} for _, a, b in PARTS], 'pasurams': P}
    path = os.path.join(ROOT, 'naalayiram', 'data', 'saattumurai.json')
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{path}: {len(P)} verses')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
