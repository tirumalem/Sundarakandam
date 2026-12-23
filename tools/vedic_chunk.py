"""Cut the extracted lines of the Vedic texts into pieces and annotation jobs.

    python3 tools/vedic_chunk.py WORK

WORK/lines/SLUG.json: from tools/vedic_extract.py. Writes WORK/src/SLUG.N.txt (printed lines), WORK/jobs/NNN.md and
WORK/units.json. Annotations go to WORK/out/SLUG.N.txt (format: tools/vedic_check.py).
"""
import json,os,re,sys,collections
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V=os.path.abspath(sys.argv[1])
for d in ('src','out','jobs'): os.makedirs(f'{V}/{d}',exist_ok=True)
c=json.load(open(f'{R}/data/vedic/catalog.json'))
TAG={'s':'S: ','r':'R: ','h':'H: '}
units=[]
for t in c:
    f=t['file']
    if f=='purushasuuktam': continue          # already made
    L=json.load(open(f'{V}/lines/{f}.json'))
    # places a chunk may end: after a summary block, after a numbered group, else anywhere after a danda
    def good(i):
        a=L[i]; b=L[i+1] if i+1<len(L) else None
        if b is None: return 3
        if a['kind']=='s' and b['kind']!='s': return 3
        if a['kind']!='s' and b['kind']!='s' and re.search(r'\|\d+\|$',a['t']): return 2
        if a['t'].endswith('|') and a['kind']!='s' and b['kind']!='s': return 1
        return 0
    start=0; chunks=[]
    while start<len(L):
        if len(L)-start<=150: chunks.append((start,len(L))); break
        cut=None
        for level,lo,hi in ((3,80,150),(2,80,150),(1,90,150),(0,120,130)):
            cands=[i for i in range(start+lo,min(start+hi,len(L)-1)) if good(i)>=level]
            if cands: cut=min(cands,key=lambda i:abs(i-start-120))+1; break
        chunks.append((start,cut)); start=cut
    for k,(a,b) in enumerate(chunks,1):
        out=[]
        for x in L[a:b]:
            if x['gap'] and out: out.append('')
            out.append(TAG.get(x['kind'],'')+x['t'])
        open(f'{V}/src/{f}.{k}.txt','w').write('\n'.join(out)+'\n')
        units.append(dict(slug=f,name=t['name'],part=k,parts=len(chunks),lines=sum(x['kind']!='h' for x in L[a:b]),a=a,b=b))
# jobs: one large chunk each, or several small ones
jobs=[]; small=[]; size=0
for u in units:
    if u['lines']>=75: jobs.append([u])
    else:
        if size+u['lines']>140 and small: jobs.append(small); small,size=[],0
        small.append(u); size+=u['lines']
if small: jobs.append(small)
for j,js in enumerate(jobs):
    for u in js: u['job']=j
    out=[]
    for u in js:
        s=f"{V}/src/{u['slug']}.{u['part']}.txt"; o=f"{V}/out/{u['slug']}.{u['part']}.txt"
        out.append(f"- {u['name']}, piece {u['part']} of {u['parts']} ({u['lines']} printed lines).\n  Printed lines: {s}\n  Write to: {o}\n  Check with: python3 {R}/tools/vedic_check.py {s} {o}")
    open(f'{V}/jobs/{j:03d}.md','w').write('\n'.join(out)+'\n')
json.dump(units,open(f'{V}/units.json','w'),ensure_ascii=False)
print(len(units),'pieces',len(jobs),'jobs',sum(u['lines'] for u in units),'lines')
print(collections.Counter((u['lines']//25)*25 for u in units))
