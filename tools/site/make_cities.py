"""Make tools/site/cities.js, the towns for the place of birth, from the GeoNames files (CC BY 4.0).

Run once, by hand: python3 tools/site/make_cities.py FOLDER
FOLDER holds cities5000.txt, admin1CodesASCII.txt and countryInfo.txt from https://download.geonames.org/export/dump/
Towns of over 5,000 people are kept for the lands in LANDS, and of over 100,000 elsewhere.
"""
import json, os, re, sys

LANDS = {'IN', 'US', 'CA', 'GB', 'AU', 'NZ', 'SG', 'AE', 'LK', 'NP', 'MY', 'MU', 'FJ', 'TT', 'GY', 'ZA'}
SHORT = {'United States': 'USA', 'United Kingdom': 'UK', 'United Arab Emirates': 'UAE'}
MORE = {'Tiruchirappalli': 'Trichy Srirangam', 'Visakhapatnam': 'Vizag', 'Udagamandalam': 'Ooty', 'Prayagraj': 'Allahabad', 'New York City': 'NYC Manhattan'}


def main(d):
    rows = lambda f: (l.rstrip('\n').split('\t') for l in open(os.path.join(d, f), encoding='utf-8') if l[0] != '#')
    land = {r[0]: SHORT.get(r[4], r[4]) for r in rows('countryInfo.txt')}
    state = {r[0]: r[2] for r in rows('admin1CodesASCII.txt')}
    areas, zones, out, seen = [], [], [], set()
    at = lambda L, x: L.index(x) if x in L else (L.append(x), len(L) - 1)[1]
    for r in sorted(rows('cities5000.txt'), key=lambda r: -int(r[14]) * (20 if r[8] in ('IN', 'US') else 1)):
        name, c, pop = r[2].strip(), r[8], int(r[14])
        # quarters of a town (PPLX) are kept for India only
        if r[7] in ('PPLH', 'PPLQ', 'PPLW') or r[7] == 'PPLX' and c != 'IN' or c not in LANDS and pop < 100000 or not name or not r[17] or abs(float(r[4])) > 65.5:  # further north some days have no sunrise
            continue
        s = state.get(f'{c}.{r[10]}', '')
        area = '|'.join([s if s != name else '', land[c], r[10] if c == 'US' else ''])
        if (name, area) in seen:
            continue
        seen.add((name, area))
        other = MORE.get(name, '').split()
        if c == 'IN' and pop >= 40000:
            for a in r[3].split(','):
                if re.fullmatch(r'[A-Z][a-z]+(?: [A-Z][a-z]+)?', a) and a != name and a not in other and len(other) < 10:
                    other.append(a)
        out.append('|'.join([name.replace('|', ' '), str(at(areas, area)), str(at(zones, r[17])), f'{float(r[4]):.2f}', f'{float(r[5]):.2f}', ','.join(other)]).rstrip('|'))
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
    t = ('/* Towns from GeoNames (geonames.org), CC BY 4.0, larger first, India and the USA ahead: name|area|time zone|latitude|longitude|other names. Made by make_cities.py */\n'
         f'const CITY={{areas:{dump(areas)},zones:{dump(zones)},rows:{dump(chr(10).join(out))}}};\n')
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cities.js'), 'w', encoding='utf-8').write(t)
    print(len(out), 'towns', len(t.encode()) // 1024, 'KB')


main(sys.argv[1])
