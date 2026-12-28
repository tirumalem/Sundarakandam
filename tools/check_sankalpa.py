"""Every Kannada line of data/festivals/sankalpa.txt (practice) must be the wording of the other pages, but for the hyphens; and every
ending of the festivals must be in it. Run from the repository root."""
import glob, re, sys
read = lambda p: open(p, encoding='utf-8').read()
bare = lambda t: re.sub(r'[^\u0c82-\u0cf2]', '', re.sub(r'<[^>]*>', '', t))
src = read('tools/site/parayana.html') + read('tools/site/utsava.html') + read('tools/site/utsava.js')
for f in glob.glob('data/festivals/*.txt'):
    if not f.endswith('sankalpa.txt'):
        src += '\n' + read(f)
# words put together by the page: ಮಮ + name, the two halves of the ancestors, the yearly rites, the poojas
src = src.replace("'+RV", re.search(r"const RV='([^']*)", src)[1])
# these the pages put together from parts; compared with the finished tarpanam page
src += 'ಅಸ್ಮತ್ ಪಿತೃಪಿತಾಮಹಪ್ರಪಿತಾಮಹಾನಾಂ, ಅಸ್ಮನ್ಮಾತಾಮಹ ಮಾತುಃ ಪಿತಾಮಹ ಮಾತುಃ ಪ್ರಪಿತಾಮಹಾನಾಂ'
all_ = bare(src) + bare(re.sub(r"\$\{[^}]*\}|'\+RV|\\n", '', src))
text = read('data/festivals/sankalpa.txt')
n = bad = 0
for i, l in enumerate(text.splitlines(), 1):
    k, _, v = l.partition(' ')
    if k not in ('ph', 'row'): continue
    kn = v.split(' | ')[k == 'row']
    for piece in re.split(r'\[[^\]]*\]|[(),।॥]| / |  ', kn):
        for w in [piece] if bare(piece) in all_ else piece.split(' '):
            n += 1
            if bare(w) not in all_: bad += 1; print(i, w)
mine = bare(text)
for l in read('data/festivals/festivals.txt').splitlines():
    # the day of Upakarma has a page of its own, with the wording of upakarma.txt
    if l.startswith('sank ') and not re.match('sank (Kamokarshit japa|Kandarishi tarpana) ', l) and bare(l.split(' | ')[1]) not in mine: print('not in the practice list:', l)
print(n, 'pieces compared,', bad, 'not found')
sys.exit(bool(bad))
