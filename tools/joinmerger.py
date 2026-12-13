#!/usr/bin/env python3
"""Join chunks of the full split that start with half a consonant left over from a merger
(owner's decision, 13 Dec 2026: join them).

  महा त्मनाम्      -> महात्मनाम्       (long vowel merger, mahā-ātmanām)
  राक्षसे ष्वभि-   -> राक्षसेष्वभि-     (u/i turned into v/y, rākṣaseṣu abhi-)
  महा र्हाणि       -> महार्हाणि        (r after a merger, mahā-arhāṇi)

A gap in "d" is joined when the chunk after it starts with consonant + virama, the chunk
before it ends in a vowel, the printed original has no space there, the vibhajanam ("s")
shows a vowel merger there (see is_merger), and it does not show the same letters on both
sides of a hyphen or space (so विकृतैः स्वरैः, इव द्विपः, वर स्त्रियः stay apart: the next word
really begins that way). A word-final consonant carried over (रावणा द्विनिवृत्त = रावणात् वि-,
एत न्मे = एतत् मे) is not a merger and is left alone.
Chunks never join across a pada boundary. "e" is regenerated from "d".

Usage: python3 tools/joinmerger.py [--dry] [data/sarga-NN.json ...]   (default: every sarga, both texts)"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import letters
from iast import iast

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONS = set(chr(c) for c in range(0x915, 0x93A)) | {'ळ'}
NOVOWEL_END = ('्', 'ं', 'ः', 'ँ')


def printed_spaces(v):
    o = re.sub(r'॥\s*[०-९0-9]+\s*॥', '', ' '.join(v['o'])).replace('।', ' ')
    spaces, seen = set(), ''
    for w in o.split():
        spaces.add(len(letters(seen)))
        seen += w
    return spaces


VOWEL = 'अआइईउऊऋॠएऐओऔ'
SIGN = 'ािीुूृॄेैोौ'


def is_merger(left, right, s):
    """True if the vibhajanam shows the gap as a vowel merger: the left word ends in a vowel
    and the right word starts with a vowel (महा-आत्मनाम्, बभूव अभ्युत्थितः, वानर-ऋषभः), or a
    final i/u/ṛ became y/v/r before a vowel (राक्षसेषु अभि-, घ्नानि अपि)."""
    left = left.rstrip('ऽ')
    stem = re.escape(left[:-1] if left[-1] in SIGN else left)
    sep = r'[-\s]+'
    pats = [stem + f'[{SIGN}]?' + sep + f'[{VOWEL}]' + re.escape(right[0]),           # महा-आत्म, सीता अपि
            stem + f'[{SIGN}]?' + re.escape(right[0]) + '[िीुूृ]' + sep + f'[{VOWEL}]']  # राक्षसेषु अभि
    k = next((i for i, ch in enumerate(right) if ch in SIGN), None)
    if k:                                                    # विक्रान्त स्यार्य = विक्रान्तस्य आर्य
        pats.append(stem + f'[{SIGN}]?' + re.escape(right[:k]) + sep + f'[{VOWEL}]')
    if right.startswith('र्'):
        pats.append(stem + f'[{SIGN}]?' + sep + 'ऋ' + re.escape(right[2:4]))           # वानर-ऋषभ
    if any(re.search(p, s) for p in pats):
        return True
    # The chunk before may carry a consonant of an earlier word (रिवा म्बरम् = इव अम्बरम्):
    # then match the right word alone, by its first three letters, unless the vibhajanam
    # shows the left word ending in a consonant (कस्मा त्त्वं = कस्मात् त्वं, दभू न्मह = अभूत् महत्).
    if re.search(re.escape(left[-2:]) + '[क-हळ]्' + sep, s):
        return False
    loose =[r'(?:^|[-\s])' + f'[{VOWEL}]' + re.escape(right[:3]),
             re.escape(right[0]) + '[िीुूृ]' + sep + f'[{VOWEL}]' + re.escape(right[3:4])]
    if right.startswith('र्'):
        loose.append(r'(?:^|[-\s])ऋ' + re.escape(right[2:4]))
    m = re.match(r'((?:[क-हळ]्)+)[यव]', right)          # वद न्त्यन्ये = वदन्ति अन्ये
    if m:
        loose.append(re.escape(m.group(1)[:-1]) + '[िीुू]' + sep + f'[{VOWEL}]')
    return any(re.search(p, s) for p in loose)


def fix_verse(v, log):
    spaces = printed_spaces(v)
    s = ' '.join(v['s'])
    done, newd, changed = '', [], False
    for p in v['d']:
        body = p.rstrip(' ।॥')
        suf = p[len(body):]
        parts = []
        for c in body.split(' '):
            if parts:
                left = parts[-1]
                n = len(letters(done))
                half = len(c) > 1 and c[0] in CONS and c[1] == '्'
                clean = any((left[-3:] + sep + c[:2]) in s for sep in '- ')
                if (half and not left.endswith(NOVOWEL_END) and n not in spaces and not clean
                        and is_merger(left, c, s)):
                    log.append(f'{left} {c}')
                    parts[-1] = left + c
                    changed = True
                    done += c
                    continue
            parts.append(c)
            done += c
        newd.append(' '.join(parts) + suf)
    if changed:
        v['d'] = newd
        v['e'] = [iast(x) for x in newd]
    return changed


def main():
    args = [a for a in sys.argv[1:] if a != '--dry']
    dry = '--dry' in sys.argv
    files = args or sorted(glob.glob(os.path.join(ROOT, 'data', 'sarga-*.json')) +
                           glob.glob(os.path.join(ROOT, 'data', 'bala', 'sarga-*.json')))
    total = 0
    for f in files:
        sg = json.load(open(f, encoding='utf-8'))
        log = []
        for v in sg['verses']:
            fix_verse(v, log)
        total += len(log)
        if log:
            print(f'{os.path.relpath(f, ROOT)}: {len(log)} joined, e.g. ' + '; '.join(log[:3]))
            if not dry:
                with open(f, 'w', encoding='utf-8') as fh:
                    json.dump(sg, fh, ensure_ascii=False, indent=1)
    print(f'{"Would join" if dry else "Joined"} {total} gaps.')


if __name__ == '__main__':
    main()
