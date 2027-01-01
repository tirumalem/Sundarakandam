/* One reader for every text. Address: #TEXT/PART/VERSE, e.g. #sundarakandam/19/5 */
{
/* ---- text to HTML: the same rules as tools/template.html and tools/tiruppaavai/template.html ---- */
const knBase=t=>[...t].map(c=>{const o=c.codePointAt(0);return (o>=0x0901&&o<=0x094D)||(o>=0x0966&&o<=0x096F)?String.fromCodePoint(o+0x380):c}).join('');
/* the printed Devanagari line in Kannada, as the prapatti.com Kannada PDFs write it: ಂ for a final म् and for a nasal
   before a consonant of its own class, except after र् and ऴ् (ಶಾರ್ಙ್ಗ, ವಾೞ್ನ್ದ) */
const korig=(t,d)=>{t=t.replace(/([रऴ]्)?(?<!\))(?<![\s(]|^)(म्(?=[^\u0900-\u0963]|$)|ङ्(?=[क-घ])|ञ्(?=[च-झ])|ण्(?=[ट-ढ])|न्(?=[त-ध])|म्(?=[प-भ]))/g,(m,r)=>r?m:'ं').replace(/ॐ/g,'ओं').replace(/\((k|kh|g|gh|ṅ|c|ch)a\)/g,(m,c)=>`(${{k:'क',kh:'ख',g:'ग',gh:'घ','ṅ':'ङ',c:'च',ch:'छ'}[c]})`).replace(/ऩ/g,'न');
  if(d.nasal)t=t.replace(/([िीेैोौई])ं(?=[\s,]|$)/g,'$1ँ');
  return knBase(t.replace(/ऴ/g,'ೞ')).replace(/[\u0960-\u0963]/g,c=>String.fromCodePoint(c.codePointAt(0)+0x380))};
/* the word split in Kannada letters: ಂ as in the printed Kannada, but ಮ್ before a word that starts with a vowel */
const sandhi=t=>t.replace(/(?<!\))म्(?=[^\u0900-\u0963]|$)(?![\s+-]+[\u0905-\u0914])|([रऴ]्)?(?<!\))(?<!\(|^)(ङ्(?=[क-घ])|ञ्(?=[च-झ])|ण्(?=[ट-ढ])|न्(?=[त-ध])|म्(?=[प-भ]))/g,(m,r)=>r?m:'ं').replace(/ॐ/g,'ओं').replace(/([॒॑᳚]+)ं/g,'ं$1');
const ECHO={ai:'i',au:'u','ā':'a','ī':'i','ū':'u',a:'a',i:'i',u:'u','ē':'e','ō':'o','ṛ':'i'};
const simple=(t,d)=>{
  /* e and o are always long in Sanskrit */
  t=t.replace(/e/g,'ē').replace(/o/g,'ō').replace(d.dot?/(ai|au|ā|ī|ū|a|i|u|ē|ō|ṛ)([॒॑᳚]?)ḥ(,?\s*\|*\s*)$/:/(ai|au|ā|ī|ū|a|i|u|ē|ō|ṛ)([॒॑᳚]?)ḥ(\s*\|*\s*)$/,(m,v,a,s)=>v+a+'ḥ'+(prefs.vh==='c'?'':ECHO[v])+s).replace(/ch|c/g,m=>m==='ch'?'chh':'ch').replace(/ā/g,'aa').replace(/ī/g,'ee').replace(/ū/g,'oo').replace(/ṛ/g,'ru').replace(/ṣ/g,'Sh').replace(/ś/g,'sh').replace(/ṃ/g,'m').replace(/ḥ/g,prefs.vh==='c'?':':'h').replace(/ṭ/g,'T');
  t=d.nasal?t.replace(/ḍ\u0323?/g,'D').replace(/\u0310/g,'n'):t.replace(/ḍ/g,'D');
  return t.replace(/ṇ/g,'N').replace(/[ñṅ]/g,'n')};
const num=(n,z)=>String(n).replace(/\d/g,d=>String.fromCodePoint(z+ +d));
const nb=s=>s.replace(/ ([।॥|]+)/g,'\u00a0$1').replace(/([॥|]+) ([०-९0-9]+) ([॥|]+)/g,'$1\u00a0$2\u00a0$3');
/* m: '0' where the Middle way closes the gap. h: '1' where the printed verse has no space, so the parts are said together */
/* jn: a box round what is said together (prefs.jo); its two values: the first word is joined to the half line before, the last one to the next */
const padaRow=(t,m,h,jn)=>{const W=esc(t).split(' '),word=w=>!!w&&!/^[।॥|\d०-९()\[\]]+$/.test(w),tied=i=>i>0&&(h&&h[i-1]==='1'||W[i]?.[0]==='+')&&word(W[i-1])&&word(W[i]),end=W.findLastIndex(word);
  const inn=i=>i===0?jn[0]:tied(i),out=i=>i===end&&jn[1]||tied(i+1);
  return nb(W.reduce((a,w,i)=>{const box=x=>!jn?x:(!inn(i)&&out(i)||i===0&&jn[0]&&word(w)?'<span class="tg">':'')+x+((inn(i)||out(i))&&!tied(i+1)&&word(w)?'</span>':'');
    if(!i)return box(w);const gap=h&&h[i-1]==='1'?'<span class="hy">-</span><span class="ns"> </span>':' ';return w[0]==='+'?a+'<span class="hy">-</span><span class="ns"> </span>'+box(w.slice(1)):a+(m&&m[i-1]==='0'?`<span class="g">${gap}</span>`:gap)+box(w)},''))};
/* पक्षिभिर् आवृताम्: the Middle way writes the two together again, पक्षिभिरावृताम् */
const INDEP='अआइईउऊऋॠऌएऐओऔ',MATRA=['','ा','ि','ी','ु','ू','ृ','ॄ','ॢ','े','ै','ो','ौ'],knd=c=>c&&String.fromCharCode(c.charCodeAt(0)+0x380);
const FUSE={};[...INDEP].forEach((c,i)=>{FUSE[c]=MATRA[i];FUSE[knd(c)]=knd(MATRA[i])||''});
/* z: what each gap is, from kinds.py: 2 between two words, 3 inside a compound, 1 inside a compound or before च where the sound changes, 0 inside a merged vowel (वेदान्ता चार्य),
   4 as 1 and 5 as 2 where there was no gap before. Full split leaves out 0, the Middle way 0, 1 and 4. Without it, or with prefs.brs 'old', the gaps are those of before */
const fuse=(a,b)=>/[्್]$/.test(a)&&b[0] in FUSE?a.slice(0,-1)+FUSE[b[0]]+b.slice(1):a+b;
/* the words with the sandhi undone: + where a sound changes, parts of a word with no sandhi written together (v.p, kinds.py) */
/* the kinds of sandhi, in the order of the letters A to Y of kinds.py: of vowels (8), of the visarga (4), of consonants */
const SANDHI='सवर्णदीर्घ गुण वृद्धि यण् पूर्वरूप पररूप अयवायाव यलोप विसर्ग·ओ विसर्ग·र् विसर्ग·स् विसर्ग·लोप जश्त्व श्चुत्व ष्टुत्व अनुनासिक ङमुट् परसवर्ण चर्त्व पूर्वसवर्ण षत्व णत्व छत्व तुगागम न्·स्'.split(' ');
const named=h=>h.replace(/<div class="blk (k?)vib"[\s\S]*?<\/div>/g,(b,k)=>b.replace(/\ue000([A-Y])/g,(m,c)=>{const i=c.charCodeAt()-65,t=SANDHI[i].replace('·',' → '),n=k?knBase(t):t;return `<span class="sn ${i<8?'sv1':i<12?'sv2':'sv3'}"><b>+</b><i>${n}</i></span>`}));
const undone=(v,d)=>!v.p||d.words||prefs.vs==='hy'?v.s:v.s.map((l,i)=>{let n=0;return l.split(/([ -])/).reduce((a,x,j)=>{if(!(j%2))return j&&a.j?{t:fuse(a.t,x)}:{t:a.t+x};const c=v.p[i][n++];return c==='j'?{t:a.t,j:1}:{t:a.t+(c==='.'?x:prefs.st==='off'||c==='+'?' + ':` \ue000${c} `)}},{t:''}).t});
/* The visarga while chanting (prefs.vg): marks are put into the split lines here, as single letters of the private range, and drawn last of all by
   breath(). \ue021 the letter before has come from a visarga, (from v.b, kinds.py; its L, a visarga that is not said, is not shown, since the print has none there), \ue030 and on: how a written one sounds */
const VSOUND=['s','sh','h·k','h·f','ha','hi','hu','he','ho','h'],VAFTER={'ि':5,'ी':5,'ृ':5,'ै':5,'ु':6,'ू':6,'ौ':6,'े':7,'ो':8,'इ':5,'ई':5,'ऋ':5,'ऐ':5,'उ':6,'ऊ':6,'औ':6,'ए':7,'ओ':8};
const visarga=v=>{const said=(l,i,n)=>{
    /* the next letter, also of the next line where no danda stands between: s before स, and so on; at a pause the vowel before it is heard again */
    const rest=l.slice(n+1).replace(/[॒॑᳚\u200c]/g,''),x=(/^\s*$/.test(rest)?(v.d[i+1]||''):rest).replace(/^\s+/,'');
    if(x[0]==='स')return 0;if(/^[शष]/.test(x))return 1;if(x.startsWith('क्ष'))return 9;if(/^[कख]/.test(x))return 2;if(/^[पफ]/.test(x))return 3;
    return VAFTER[l.slice(0,n).replace(/[॒॑᳚\u200c]/g,'').at(-1)]??4};
  return {...v,d:v.d.map((l,i)=>{const at={};for(const [,n,c] of (v.b?.[i]||'').matchAll(/(\d+)([I-L])/g))if(c!=='L')at[n]='\ue021';
    let o='';for(let n=0;n<=l.length;n++){o+=at[n]||'';if(l[n]==='ः'){let e=n+1;while(/[॒॑᳚]/.test(l[e]||''))e++;o+=l.slice(n,e)+String.fromCharCode(0xe030+said(l,i,n));n=e-1}else o+=l[n]||''}return o})}};
const VLET=/((?:[ಕ-ಹೞक-हऴळ][್्]\u200c?)*(?:[ಕ-ಹೞक-हऴळ][ಾ-ೌा-ौ]?|[ಅ-ಔअ-औ])[॒॑᳚]*|[ಕ-ಹೞक-हऴळ][್्]\u200c?)((?:<span class="hint"[^>]*>[^<]*<\/span>|<\/?[^>]*>|\([^()<]*\))*)\ue021/g;
const breath=h=>prefs.vg!=='on'?h:h.replace(VLET,'<span class="vb">$1</span>$2').replace(/\ue021/g,'').replace(/[\ue030-\ue039]/g,c=>`<span class="vs" lang="sa-Latn">(${VSOUND[c.charCodeAt()-0xe030]})</span>`);
/* a letter that is joined to the next one after all has no colour of its own */
const unmark=w=>w.replace(/([्್])\ue021$/,'$1');
/* how far the words are split, for the headings */
const learns=d=>d.f==='sk'&&!d.tamil&&!d.words,chants=()=>prefs.split!=='mid'&&prefs.ch!=='off';
const longer=()=>Math.min(20,Math.max(2,+prefs.len||4));
const way=()=>prefs.split==='mid'?'middle way':!learns(DOCS[cur.id])?'full':prefs.ch==='a'?'full chant':prefs.ch==='c'?'full chant, as printed':prefs.ch==='long'?`long words only, about ${longer()} syllables${{a:', as in full chant',c:', as printed'}[prefs.lb]||', as in full learn'}`:'full learn';
/* Full chant (prefs.ch): the breaks of the Full split, written the way they are said. Where the print has two words together, a last consonant goes to
   the vowel after it: आपम्-आपाम्-अपः, आप-मापा-मपः. With 'c' an स् श् ष् goes to a consonant too, चतु-ष्कल, विनीत-श्च, for a word can begin with those.
   र् and every other consonant stay with their own word, ददर्शतुर्-मृग, अस्मद्-गुरोर्-भगवतः: no word begins with र्म or द्ग, nor with one letter doubled, ऋचस्-सामानि.
   A single short letter left over is said with the piece after it: यद्-आस्ते, यदास्ते. The Devanagari and the IAST are changed alike, before
   anything is made from them; on: the half lines whose last word the print writes together with the next line */
const CV=/((?:[क-हळ]़?्)+)\ue021?$/,LV=/((?:[kgcjṭḍtdpb]h?|[ṅñṇnmyrlḷvśṣsh])+)$/,LEFT=/^[ऽ]?(?:[क-हळ]्)*(?:[क-हळ][िुृ]?|[अइउऋ])[॒॑᳚]*$/;
/* Long words only (prefs.ch 'long'): a word as the print has it stays whole up to prefs.len syllables; a longer one is cut at some of the breaks of the Full split,
   never elsewhere: as few pieces as will do, near the same size, none of one syllable. Of two ways as good, the later cut: कपिवरस्-तत्र. A piece is longer where no word ends in it.
   prefs.lb: how the cuts are written, as in Full learn ('off'), Full chant ('a') or As printed ('c') */
const SYL=/[\u0904-\u0914\u0960\u0961]|[\u0915-\u0939\u0958-\u095f]\u093c?(?![\u094d\u093c])/g,syls=w=>(w.match(SYL)||[]).length;
const longOnly=(D,L,G,H)=>{const max=longer();D.forEach((w,i)=>{if(L[i].length!==w.length||!G[i])return;const a=[],b=[];let g='',h='';
  for(let s=0;s<w.length;){let e=s;while(e+1<w.length&&H[i][e]==='1')e++;
    const n=w.slice(s,e+1).map(syls),sum=(x,y)=>n.slice(x,y).reduce((p,q)=>p+q,0),N=n.length,best=Array(N+1).fill(0),cut=Array(N).fill(N);
    if(sum(0,N)>max)for(let x=N-1;x>=0;x--){best[x]=1/0;for(let y=x+1;y<=N;y++){const k=sum(x,y),c=1e3*Math.max(0,k-max)+k*k+(k<2&&!(x===0&&y===N)?1500:0)+(y<N?50:0)+best[y];if(c<=best[x]&&!(y===N&&c===best[x])){best[x]=c;cut[x]=y}}}
    for(let x=0;x<N;x=cut[x]){const y=cut[x];a.push(w.slice(s+x,s+y).reduce((p,q)=>fuse(unmark(p),q)));b.push(L[i].slice(s+x,s+y).join(''));if(s+y<w.length){g+=G[i][s+y-1]||'2';h+=H[i][s+y-1]||'0'}}
    s=e+1}
  D[i]=a;L[i]=b;G[i]=g;H[i]=h})};
const chanted=(v,on)=>{if(!v.g||!v.h2)return v;const D=v.d.map(l=>l.split(' ')),L=v.e.map(l=>l.split(' ')),G=[...v.g],H=[...v.h2];
  /* what the Full split writes together is put together first */
  D.forEach((w,i)=>{const z=G[i],h=H[i];if(!z||L[i].length!==w.length||!z.includes('0'))return;const a=[w[0]],b=[L[i][0]];let g='',k='';
    for(let j=1;j<w.length;j++)if(z[j-1]==='0'){a.push(fuse(unmark(a.pop()),w[j]));b.push(b.pop()+L[i][j])}else{a.push(w[j]);b.push(L[i][j]);g+=z[j-1]||'';k+=h[j-1]||''}D[i]=a;L[i]=b;G[i]=g;H[i]=k});
  const how=prefs.ch==='long'?prefs.lb:prefs.ch;if(prefs.ch==='long')longOnly(D,L,G,H);if(how!=='a'&&how!=='c'){return {...v,d:D.map(w=>w.join(' ')),e:L.map(w=>w.join(' ')),h2:H,g:G}}
  const move=(i,j,x,y)=>{const A=D[i],B=D[x],m=CV.exec(A[j]),q=LV.exec(L[i][j]);if(!m||!q)return false;
    const vow=B[y][0] in FUSE,cons=/^[क-हळ]/.test(B[y]),run=m[1].match(/[क-हळ]़?्/g),lat=q[1].match(/[kgcjṭḍtdpb]h?|./g);if(!vow&&(how!=='c'||!cons)||run.length!==lat.length)return false;
    /* before a vowel the last one only; before a consonant the स् श् ष् at the end */
    let k=1;if(!vow){k=0;while(k<run.length&&/^[शषस]/.test(run.at(-1-k)))k++;if(!k||run.at(-1)[0]===B[y][0])return false}
    const a=A[j].slice(0,m.index)+run.slice(0,-k).join('');if(!/[क-हळअ-औ]/.test(a))return false;
    const c=run.slice(-k).join('');A[j]=a;B[y]=vow?fuse(c,B[y]):c+B[y];const t=lat.slice(-k).join('');L[i][j]=L[i][j].slice(0,-t.length);L[x][y]=t+L[x][y];return true};
  D.forEach((w,i)=>{if(L[i].length!==w.length)return;const z=[...(G[i]||'')];
    for(let j=0;j<w.length-1;j++)if(z[j]&&z[j]!=='0'&&H[i][j]==='1'&&move(i,j,i,j+1)&&LEFT.test(w[j])&&(!j||z[j-1]!=='0'))z[j]='0';
    if(on[i]&&D[i+1]&&L[i+1].length===D[i+1].length)move(i,w.length-1,i+1,0);G[i]=z.join('')});
  return {...v,d:D.map(w=>w.join(' ')),e:L.map(w=>w.join(' ')),h2:H,g:G}};
const pada=(t,m,h,z,zz,jn)=>{const w=t.split(' '),W=[w[0]],M=[],H=[];let hit=false;
  if(z&&(prefs.brs!=='old'||zz)){const no=prefs.split==='mid'?'014':'0';
    for(let i=1;i<w.length;i++){const a=W[W.length-1];if(!z[i-1]||!no.includes(z[i-1])){W.push(w[i]);H.push(h?h[i-1]||'0':'0')}else W[W.length-1]=fuse(unmark(a),w[i])}
    return padaRow(W.join(' '),null,H,jn)}
  if(z&&/[45]/.test(z)){const keep=x=>x&&[...x].filter((_,i)=>!'45'.includes(z[i]||0)).join('');return pada(w.reduce((a,x,i)=>'45'.includes(z[i-1]||0)?fuse(unmark(a),x):a+' '+x),m,keep(h),'',false,jn)}
  if(m&&prefs.vg==='on'){w.forEach((x,i)=>{if(m[i]==='0')w[i]=unmark(x)});W[0]=w[0];t=w.join(' ')}
  for(let i=1;i<w.length;i++){const a=W[W.length-1];if(m&&m[i-1]==='0'&&/[्್]$/.test(a)&&w[i][0] in FUSE){W[W.length-1]=a.slice(0,-1)+FUSE[w[i][0]]+w[i].slice(1);hit=true}else{W.push(w[i]);M.push(m?m[i-1]||'1':'1');H.push(h?h[i-1]||'0':'0')}}
  return hit?`<span class="sf">${padaRow(t,m,h,jn)}</span><span class="sm">${padaRow(W.join(' '),M,H,jn)}</span>`:padaRow(t,m,h,jn)};
const more='<button class="more" aria-expanded="false">Show all</button>';
/* the owner's sound rules, marked by build_site.py: <z> ழ, <r> ற, <j> joined to the word before */
const SOUND={z:'zh',r:'r',j:'j'},sound=h=>h.replace(/&lt;([zrj])&gt;/g,(m,c)=>`<span class="${SOUND[c]}">`).replace(/&lt;\/[zrj]&gt;/g,'</span>');
/* Vedic svaras: Devanagari and Kannada use the font's own marks; under and over Latin letters they are drawn by the page */
const latin=h=>h.replace(/(ai|au|aa|ee|oo|[^\s<>&;])([॒॑᳚])/g,(m,c,a)=>`<span class="${{'॒':'sa','॑':'ss','᳚':'sd'}[a]}">${c}</span>`);
const bare=v=>{const f=a=>a.map(x=>x.replace(/[॒॑᳚]/g,''));return {...v,o:f(v.o),ko:f(v.ko),d:f(v.d),e:f(v.e)}};
/* the English originals of a Tamil verse, as each site prints it: * and ⋆ in grey */
const engs=v=>[['aen','acharya.org'],['pen','prapatti.com']].map(([k,s])=>v[k]?`<div class="blk ${k}" lang="ta-Latn"><p class="lbl">English (original, ${s})</p>${v[k].map(l=>`<p class="ln">${nb(esc(l)).replace(/\*+|⋆/g,m=>`<span class="bm">${m}</span>`)}</p>`).join('')}</div>`:'').join('');
/* The original text has a first and a second script (prefs.ot), chosen from what this text has, and the second stands below each line of the
   first or after the whole verse (prefs.olow). ORT: every block that is an original */
const ORT=['orig','korig','ata','akn','pta','pkn','aen','pen'],oall=()=>all().filter(k=>ORT.includes(k)&&DOCS[cur.id].f!=='tx');
/* one choice for all texts: a print that this text does not have gives way to the nearest one */
const ONEAR={ata:'orig',akn:'korig',aen:'pen'};
/* the third original is in prefs.l2 or l3 ('o:' and its name), the third split language in l3 or l2 ('s:' and its name) */
const extra=c=>[prefs.l2,prefs.l3].filter(x=>x&&x[0]===c).map(x=>x.slice(2));
const ori3=()=>{const h=oall(),at=r=>r&&(h.find(k=>role(k)===r)||h.find(k=>role(k)===ONEAR[r]))||'',p=[...new Set([...prefs.ot,...extra('o')].map(at).filter(Boolean))];return[p[0]||'',p[1]||'',p[2]||'']};
const ori=()=>ori3().slice(0,2);
const engToo=()=>/^[ap]en$/.test(ori()[1]);
/* syllables, to break the lines of one print where the other breaks */
const syl=t=>{let n=0;for(const c of t){const u=c.codePointAt(0),o=u&127;if(u>=0x900&&u<0xd00){if(o>=5&&o<=0x39||o===0x5e)n++;else if(o===0x4d)n--}}return n+(t.match(/ai|au|[aeiouāīūēōAIUEO]/g)||[]).length};
/* three ways to do it: the lines as they are, the same number of words in each, or by counting syllables; the one that fits best is used */
const refit=(A,B)=>{const a=A.map(syl),w=B.join(' ').split(/[\s\u00a0]+/).filter(Boolean),n=A.map(x=>x.split(/[\s\u00a0]+/).filter(Boolean).length),off=l=>l.reduce((t,x,i)=>t+Math.abs(syl(x)-a[i]),0);
  const at=[0];w.forEach(x=>at.push(at.at(-1)+syl(x)));const k=at.at(-1)/a.reduce((x,y)=>x+y,0);let from=0,sum=0;
  const cut=f=>{from=0;return a.map((x,i)=>{const to=i===a.length-1?w.length:f(x,i),l=w.slice(from,to).join(' ');from=to;return l})};
  const ways=[...(A.length===B.length?[B]:[]),...(n.reduce((x,y)=>x+y,0)===w.length?[cut((x,i)=>from+n[i])]:[]),cut(x=>{sum+=x*k;let to=from;for(let j=from;j<=w.length;j++)if(Math.abs(at[j]-sum)<=Math.abs(at[to]-sum))to=j;return to})];
  const best=ways.reduce((x,y)=>off(y)<off(x)?y:x);return best===B?null:best};
const OHID=new RegExp(`class="blk (?=(?:${ORT.join('|')})[ "])`,'g');
/* the words of a line without its marks and second readings */
const lineOf1=p=>{const c=p.cloneNode(true);c.querySelectorAll('.bm,.mk,.star,.rep,.vend,.end,.va,.uj,.vk,.hint,.sm').forEach(x=>x.remove());return c.textContent.trim()},lineOf=b=>[...b.querySelectorAll('p:not(.lbl)')].map(lineOf1);
const duo=html=>{if(DOCS[cur.id].f==='tx')return html;/* these have no first and second original */const [a,b]=ori();if(!a)return html.replace(OHID,'class="blk oh ');
  const t=document.createElement('template');t.innerHTML=html;const bl=[...t.content.querySelectorAll('.blk')].filter(e=>ORT.some(k=>e.classList.contains(k)));if(!bl.length)return html;
  /* a taniyan has no Tamil print here: its Kannada stands in */
  const get=k=>k&&(bl.find(e=>e.classList.contains(k))||bl.find(e=>e.matches('.pkn,.korig'))),A=get(a);let B=get(b);if(!A)return html;
  if(B===A||B&&B.matches('.same,.pkn')&&A.matches('.same,.pkn')&&bl.some(e=>e.matches('.same')))B=null;
  bl.forEach(e=>{if(e!==A&&e!==B)e.classList.add('oh')});bl[0].before(A);
  /* the split to stand below each line: a pasuram print that breaks its lines elsewhere is broken where the split is */
  const K=prefs.slow==='line'&&DOCS[cur.id].f!=='sk'&&!A.matches('.same')&&t.content.querySelector('.blk.kan');
  if(K){const ps=[...A.querySelectorAll('p:not(.lbl)')],w=lineOf(K),T=ps.length&&w.length&&refit(w,ps.map(lineOf1));if(T){ps.slice(1).forEach(p=>p.remove());const q=ps[0];T.filter(Boolean).reverse().forEach(x=>{const n=q.cloneNode(false);n.textContent=x;q.after(n)});q.remove()}}
  if(B&&prefs.olow==='verse')A.after(B);
  else if(B){const ps=e=>[...e.querySelectorAll('p:not(.lbl)')],clean=p=>{const c=p.cloneNode(true);c.querySelectorAll('.bm,.mk,.star,.rep,.vend,.end').forEach(x=>x.remove());return c},P=ps(A),Q=ps(B).map(clean),T=refit(P.map(p=>clean(p).textContent),Q.map(p=>p.textContent));
    P.forEach((p,i)=>{const n=document.createElement('p');n.className='oe';n.lang=B.lang;if(T)n.textContent=T[i];else n.append(...Q[i].childNodes);if(n.textContent.trim())p.after(n)});
    const l=A.querySelector('.lbl'),m=B.querySelector('.lbl');if(l&&m)l.textContent+=' · '+m.textContent;B.classList.add('oh')}
  return t.innerHTML};
const sk=(v,i,data,d)=>{
  if(prefs.vg==='on'&&!d.words&&!d.tamil&&!v.kt)v=visarga(v);
  if(d.svara&&prefs.sv==='off')v=bare(v);
  const kn=d.tamil?t=>knBase(t.replace(/ऴ/g,'य').replace(/ऱ/g,'र').replace(/ऩ/g,'न')):d.nasal?t=>knBase(t.replace(/([िीेैोौई])ं(?=[\s,]|$)/g,'$1ँ')):knBase;
  /* (the first vowel of the last word and the last ् of the next may be written into their own neighbours: रामं यथातत्त्वमाख्यातुमुप-) */
  /* the end of a half line: a hyphen where the print writes its last word together with the next one (सान्त्वमिदं), else a comma, or nothing in prose */
  const on=v.d.map((l,i)=>{const w=x=>x.replace(/[\ue021-\ue039]/g,''),a=w(l).split(' ').at(-1).replace(/^[अ-औ](?=.)/,''),b=w(v.d[i+1]||'').split(' ')[0].replace(/(.)्$/,'$1');return !d.tamil&&!v.kt&&!!a&&!!b&&!/[।॥|,;]/.test(a)&&v.o.some(o=>o.includes(fuse(a,b)))}),
    ch=chants()&&learns(d)&&!v.kt&&!!v.g,tie=(i,c)=>on[i]?`<span class="hy">-</span><span class="ns">${c}</span>`:c;
  const jn=i=>prefs.jo==='on'&&learns(d)&&!v.kt?[!!on[i-1],!!on[i]]:undefined;
  if(ch)v=chanted(v,on);
  const lines=(p,f,k)=>d.prose||v.pr?p.map((l,i)=>`<p class="ln">${pada(f(l),k&&k[i],v.h2&&v.h2[i],v.g&&v.g[i],ch,jn(i))}${tie(i,'')}</p>`).join(''):Array.from({length:p.length>>1},(_,x)=>2*x).map(i=>`<p class="ln"><span class="pd">${pada(f(p[i]),k&&k[i],v.h2&&v.h2[i],v.g&&v.g[i],ch,jn(i))}${tie(i,',')}</span>${on[i]?'<wbr><span class="ns"> </span>':' '}<span class="pd">${pada(f(p[i+1]),k&&k[i+1],v.h2&&v.h2[i+1],v.g&&v.g[i+1],ch,jn(i+1))}</span></p>`).join('');
  /* the Kannada split writes the nasals as the Kannada original does; म् stays before a vowel, also at the start of the next line */
  const split=a=>d.tamil?a.map(kn):a.map((x,i)=>/^[\u0905-\u0914]/.test(a[i+1]||'')&&/म्$/.test(x)?kn(sandhi(x.slice(0,-2))+'म्'):kn(sandhi(x)));
  const plain=a=>a.map(l=>`<p>${nb(esc(l))}</p>`).join(''),same=x=>x;
  /* where English has no print of its own it is made from the original, in the spelling of the split */
  const EN=v.pen||!origs().includes('pen')?'':`<div class="blk pen" lang="sa-Latn"><p class="lbl">English</p>${v.o.map(l=>`<p class="ln">${latin(nb(esc(simple(LETTERS.line(d.nasal?l.replace(/([िीेैोौई])ं(?=[\s,]|$)/g,'$1ँ'):l),d).replace(/\|\|\s*\d+\s*\|\|\s*$/,'||'))))}</p>`).join('')}</div>`,printed=a=>a.map(l=>`<p>${nb(esc(l))}</p>`).join('');
  const k=v.vn===undefined?i+1:v.vn,label=k===''?(d.numbered?`Part ${data.n}`:''):`${d.verse} ${d.numbered&&!d.bare&&data.n?data.n+'.':''}${k}`;
  return {tm:!!v.kt&&v.kt.every(Boolean),k:k===''?'':String(k),html:`<div class="num">${k===''?'':num(k,0x966)}<span>${label}${v.m?' · '+esc(v.m):''}</span>${more}</div><div>
${v.h?`<p class="spk" lang="sa">${esc(v.h)} · <span lang="sa-Knda">${kn(v.h)}</span></p>`:''}
<div class="blk orig" lang="sa"><p class="lbl">Devanagari (${d.pen?'original, prapatti.com':'as printed'})</p>${printed(v.o)}</div>
<div class="blk korig" lang="sa-Knda"><p class="lbl">Kannada (original${d.pen?', prapatti.com':''})</p>${printed(v.ko||v.o.map(x=>korig(x,d)))}</div>
${EN||engs(v)}
<div class="blk dev" lang="sa"><p class="lbl">Devanagari (chanting split: ${way()})</p>${lines(v.d,same,v.k)}</div>
<div class="blk kan" lang="sa-Knda"><p class="lbl">Kannada (chanting split: ${way()})</p>${v.kt?sound(lines(v.d.map((x,i)=>v.kt[i]||kn(x)),same,v.k)):lines(split(v.d),same,v.k)}</div>
<div class="blk iast" lang="sa-Latn"><p class="lbl">English (IAST, exact)</p>${latin(lines(v.e,same,v.k))}</div>
<div class="blk simp" lang="sa-Latn"><p class="lbl">English (simple, split: ${way()})</p>${v.et?sound(lines(v.e.map((x,i)=>v.et[i]||simple(x,d)),same,v.k)):latin(lines(v.e,x=>simple(x,d),v.k))}</div>
${d.prose&&!d.svara?'':`<div class="blk vib" lang="sa"><p class="lbl">${d.words?'Word split':'Sandhi vibhajanam'}</p>${plain(undone(v,d))}</div>
<div class="blk kvib" lang="sa-Knda"><p class="lbl">Kannada (${d.words?'word split':'sandhi vibhajanam'})</p>${plain(undone(v,d).map(x=>kn(sandhi(x))))}</div>`}
${v.wb||''}<div class="blk mean${v.wb?' vx':''}">${v.wb?'<p class="lbl">Verse meaning</p>':''}<p class="me"><b>English</b>${esc(v.me)}</p><p class="mk" lang="kn"><b>ಕನ್ನಡ</b>${esc(v.mk)}</p></div>${v.in||''}</div>`}};
const yt=s=>'https://www.youtube.com/results?search_query='+encodeURIComponent(s).replace(/%20/g,'+');
const UPA=(p,W)=>{const fill=t=>String(t).replace(/\{n\}/g,p.n).replace(/\{i\}/g,p.acharya_idx);
  return W.links?W.links.map(([t,l,s,u])=>[t,fill(l),s,u==='koyil'?p.koyil:u.startsWith('yt:')?yt(fill(u.slice(3))):fill(u)]).filter(x=>x[3]):[
  ['Text','Commentary on this pāsuram (English, from vyākhyānams and upanyāsams)','Raghuram Srinivasa Dāsan · divyaprabandham.koyil.org',p.koyil],
  ['PDF',`Thiruppāvai commentary by Poundarikapuram Srīmad Āṇḍavan (whole book; find pāsuram ${p.n} in its contents)`,'English by Sri C.G. Balaji · sadagopan.org','https://www.sadagopan.org/ebook/pdf/Thiruppavai%20-%20CGB.pdf'],
  ['PDF',`Thiruppāvai lectures by Sri U.Ve. Anbil Rāmaswāmy (whole book; find pāsuram ${p.n} in its contents)`,'sadagopan.org','https://sadagopan.org/ebook/pdf/Thiruppavai%20-%20AR%20Swamy.pdf'],
  ['Video',`Velukkudi Krishnan upanyāsam, pāsuram ${p.n} (Tamil)`,'YouTube search, not one checked video',yt(`Velukkudi Krishnan Thiruppavai pasuram ${p.n}`)],
  ['Video',`Dushyanth Sridhar upanyāsam, pāsuram ${p.n}`,'YouTube search, not one checked video',yt(`Dushyanth Sridhar Thiruppavai pasuram ${p.n}`)]]};
const tv=(p,W)=>{
  const mk=(a,b)=>`<span class="ac">${a}</span><span class="pp">${b}</span>`;
  const marked=(cls,text)=>p.lines.map((l,i)=>{const last=i===p.lines.length-1,half=i+1===p.half;
    const start=i===0&&p.twice?`<span class="rep">${mk('**','‡')}</span>`:'';
    const end=last?` <span class="end">${mk(String(p.n),`‖ ${p.n} ‖`)}</span>`:` <span class="star">${half?mk('**','⋆'):mk('*','⋆')}</span>`;
    return `<p class="${cls}${i%2?' ev':''}">${start}${text(l)}${end}</p>`+(half?'<div class="half"></div>':'')}).join('');
  /* a word that begins with a doubled sound has its hyphen in the Middle way too: ಮಾರ್ಗಯಿ-ತ್ತಿಂಗಳ್ */
  const chant=k=>marked('ln',l=>l[k].trim().replace(/<span class="g"><span class="hy">-<\/span><span class="ns"> <\/span><\/span>(?=<span class="j">)/g,'<span class="hy">-</span><span class="ns"> </span>')),plain=k=>marked('pl',l=>esc(l[k]));
  
  const w=!p.lines[0].w?'':p.lines.map((l,i)=>`<div class="row"><span class="n">${i+1}</span><div>${l.w.map(([e,k,ge,gk])=>`<span class="w"><span class="k">${esc(k)}</span><span class="e">${esc(e)}</span><span class="ge">${esc(ge)}</span><span class="gk">${esc(gk)}</span></span>`).join('')}</div></div>`).join('');
  const m=!p.lines[0].le?'':p.lines.map((l,i)=>`<div class="row"><span class="n">${i+1}</span><div><span class="mle">${esc(l.le)}</span><span class="mlk" lang="kn">${esc(l.lk)}</span></div></div>`).join('');
  return {tm:!p.sa,k:String(p.n),html:`<div class="num">${num(p.n,0xCE6)}<span>Pāsuram ${p.n}${p.twice?' · chanted twice':''}</span>${more}</div><div>
<div class="blk orig ta" lang="ta"><p class="lbl">${p.sa?'Sanskrit':'Tamil'} (original, prapatti.com)</p>${plain('ta')}</div>
<div class="blk korig" lang="kn"><p class="lbl">Kannada (original, prapatti.com)</p>${plain('ko')}</div>
${p.sa?'':engs({aen:p.aen,pen:p.lines.map(l=>l.iast)})}
<div class="blk kan" lang="kn"><p class="lbl">Kannada (chanting split: ${way()})</p>${chant('kn')}</div>
<div class="blk simp" lang="ta-Latn"><p class="lbl">English (chanting split: ${way()})</p>${chant('en')}</div>
<div class="blk iast" lang="ta-Latn"><p class="lbl">English (IAST, as printed)</p>${plain('iast')}</div>
${w&&`<div class="blk wm"><p class="lbl">Word by word meaning</p>${w}</div>`}
${m&&`<div class="blk lm"><p class="lbl">Line by line meaning</p>${m}</div>`}
<div class="blk mean${w?' vx':''}"><p class="lbl">Verse meaning</p><p class="me"><b>English</b>${esc(p.me)}</p><p class="mk" lang="kn"><b>ಕನ್ನಡ</b>${esc(p.mk)}</p></div>
<div class="blk upa"><p class="lbl">Upanyāsam</p><ul>${UPA(p,W).map(([t,l,s,u])=>`<li><span class="typ">${t}</span><a href="${esc(u)}" target="_blank" rel="noopener">${esc(l)}</a><span class="src">${esc(s)}</span></li>`).join('')}</ul></div>${p.inner||''}</div>`}};
/* the numbers each source gives a pasuram, under its place; g is its number in the 4,000 */
const srcNos=(id,g)=>{const n=pnos(id,g),o=[...new Set([n.last,n.one])].filter(x=>x&&x!==g&&x!==n.pm);
  return `<span class="nos">acharya.org <b>${n.ac?n.k:'none'}</b></span><span class="nos">prapatti.com <b>${n.pp}${n.run?` · ${n.run}`:''}</b></span>${n.pm===g?'':`<span class="nos">Project Madurai <b>${n.pm}</b></span>`}${o.length?`<span class="nos">Other counts <b>${o.join(', ')}</b></span>`:''}`};
const workOf=id=>Object.keys(WORKS).find(i=>WORKS[i].docs.some(d=>d[0]===id)),inPrab=id=>typeof PRAB!=='undefined'&&PRAB[id];
const gOf=(id,k)=>{const p=PRAB[id],a=String(k).split('.'),n=+a.pop(),d=p.dec.find(x=>x[0]===a.join('.'));return d?d[5]+n-1:p.nos[0]+n-1};
/* the split lines of the Prabandham carry the ⋆ of the print at their end (all but the last), so that a line which runs over
   to the next row is not taken for two lines. The mark itself is drawn by .le in app.css */
const lineEnds=h=>h.replace(/<div class="blk (?:tam|dev|kan|simp|iast)"[\s\S]*?<\/div>(?=<div class="blk|<\/div>|$)/g,b=>b.replace(/<p class="ln">(?=[\s\S]*<p class="ln">)/g,'<p class="ln le">'));
/* talks on YouTube (talks.js) in their place: one on several pasurams before the first of them, one on a single pasuram after its lines */
const talk=(t,w)=>`<a data-tk="${w}/${t[0]}/${t[2]}" href="https://www.youtube.com/watch?v=${esc(t[2])}" target="_blank" rel="noopener">▶ ${esc(t[3])}<small>${esc(t[5]||'')}</small></a>`;
const talked=(x,id)=>{const w=typeof TALKS!=='undefined'&&x.html&&workOf(id),g=w&&TALKS[w]&&+(/Naalaayiram (\d+)</.exec(x.html)||[])[1];if(!g)return x;
  const T=byLang(TALKS[w].filter(t=>t[0]===g)),k=x.k.split('.'),n=+k.pop(),chips=a=>a.map(t=>talk(t,w)).join(''),
    box=(l,a)=>`<div class="tk"><p class="lbl">${l}</p>${[...new Set(a.map(t=>t[4]))].map(g=>{const b=a.filter(t=>t[4]===g);return `<div class="tbn"><b>${esc(g||'Other')}</b>${chips(b.slice(0,2))}${b.length>2?`<details><summary>${b.length-2} more</summary>${chips(b.slice(2))}</details>`:''}</div>`}).join('')}</div>`;
  let h=x.html;const one=T.filter(t=>t[1]===g),many=T.filter(t=>t[1]>g);
  if(one.length)h=h.replace(/(?=<div class="blk (?:wm|lm|mean|mng|upa|ia|ip)\b)|(?=<\/div>\s*$)/,()=>box('Upanyasam on this pāsuram',one));
  for(const e of [...new Set(many.map(t=>t[1]))].sort((a,b)=>a-b))h=h.replace(/^\s*<div class="num">[\s\S]*?<\/div>\s*<div>/,m=>m+box(`Upanyasam on pāsurams ${x.k} to ${[...k,n+e-g].join('.')}`,many.filter(t=>t[1]===e)));
  return {...x,html:h}};
/* a part as a list: {head} or {k, html} */
const texts_=(id,n,data)=>{const d=DOCS[id];
  if(d.f==='sk')return data.verses.map((v,i)=>sk(v,i,data,d));
  if(d.f==='tv'){const w=inPrab(workOf(id))&&workOf(id),W=data.info.work,few=d.parts.length===1&&data.heads.length>1;
    return data.verses.flatMap((p,i)=>[...(few&&(i===0||data.verses[i-1].part!==p.part)?[{head:`<h3 class="sh">${esc(data.heads[p.part])}</h3>`,name:data.heads[p.part]}]:[]),tv(p,W)]).map(x=>w&&x.k?{...x,html:x.html.replace(/(<div class="num">.*?<span>Pāsuram )[^<]*?((?: · chanted twice)?)<\/span>/,(_,a,b)=>`<div class="num">${/>([^<]*)</.exec(a)[1]}<span>Naalaayiram ${gOf(w,x.k)}</span>${srcNos(w,gOf(w,x.k))}${b?'<span class="tw">chanted twice</span>':''}`)}:x)}
  if(d.f==='nl')return data.items.filter(x=>!x.includes('id="pasurams"')).map(x=>{
    if(!x.startsWith('<section')){const t=x.replace(/<[^>]+>/g,'');return {head:x.replace(/ id="[^"]*"/,''),name:t}}
    const k=/<div class="num">([^<]*)/.exec(x)[1].trim();
    return {tm:!/<div class="num">[^<]*<span>taniyan · Sanskrit/.test(x),k,html:lineEnds(x).replace(/<span>Naalaayiram (\d+)<\/span>/,(s,g)=>s+srcNos(workOf(id),+g)).replace(/^<section[^>]*>/,'').replace(/<\/section>$/,'').replace('</div>',more+'</div>').replace(/<span class="mk">/g,'<span class="bm">').replace(/class="blk mng men( vx)?"/g,'class="blk mng me$1"').replace(/class="blk mng mkn( vx)?"/g,'class="blk mng mk$1"')}});
  return [{k:'',html:`<div></div><div>${data.html}</div>`}]};
/* each verse as "1 of 54": its place in the part that is open; in a text numbered straight through its parts (d.max), in the whole text.
   Taniyans and lines without a number are not counted. The number as printed (15.1) stays beside it */
/* the Sundara Kandam itself has the lines before and after a sarga too, if chosen (sargaLine); the 41-day parayana adds its own */
const items=(id,n,data)=>{const l=items_(id,n,data);return id===SK&&cur.id===SK?[...sargaLine('before',n),...l,...sargaLine('after',n)]:l};
const SK='sundarakandam';
const items_=(id,n,data)=>{if(id===DAY)return dayItems(n);if(isShort(id))return shortItems(id,n);const l=texts_(id,n,data).map(x=>talked(x,id)),d=DOCS[id],own=x=>x.html!==undefined&&x.k&&(d.f==='sk'||!/^T/.test(x.k)),all=l.filter(own).length;let i=0;
  return l.map(x=>{if(!own(x))return x;
    const at=d.max?+x.k:++i,of=`${at} of ${d.max||all}`,word=d.f==='sk'?d.verse:'Pāsuram',same=x.k===String(at)||x.k.endsWith('.'+at);
    return {...x,of,same,html:x.html.replace(/^\s*<div class="num">([^<]*)(?:<span>([^<]*)<\/span>)?/,(_,a,b='')=>{
      if(same&&b.startsWith(word+' '))b=b.slice(word.length+1).replace(new RegExp(`^${at}(?: · |$)`),'');
      return `<div class="num">${a}<span class="of">${same?word+' ':''}${of}</span>${b?`<span>${b}</span>`:''}`})}})};
/* Tamil sounds said in more than one way: the other way in parentheses after the syllable, in the split lines only.
   ச alone: ś or s · ற்ற: tr or a doubled soft t (the first choice: it is chanted so) · ன்ற: nr or ndr. ழ has one right sound (zh). A rule is [letters, what it becomes,
   the colour the last letter must have, if the letters alone do not tell; the choice (prefs.v1 …) it belongs to].
   A choice is both, a (ಶ sh · ಟ್ರ tr · ನ್ರ nr) or b (ಸ s · ತ್ತ tth · ನ್ಡ್ರ ndr): then the line has that sound alone.
   ನ್ರ has a third, c, as in everyday Tamil: ನ್ನ nn after a short vowel (ಒನ್ನು), one ನ n after a long one (ಮೂನು). */
const signs=(a,b)=>`((?:[${a}]|)${b}?)(?![${a}\u0ccd\u094d])`,KS=signs('\u0cbe-\u0cc8\u0cca-\u0ccc\u0cd5\u0cd6','\u0c82'),DS=signs('\u093e-\u094c','\u0902'),EV='(aa|ee|oo|ai|au|[aeiouēō])';
const VARY={
  kan:[['ಶ'+KS,'ಸ$1','','v1'],['(?<!್)ಟ್ರ'+KS,'ತ್ತ$1','','v2'],['ನ್ರ'+KS,'ನ್ಡ್ರ$1','r','v3']],
  dev:[['श'+DS,'स$1','','v1'],['(?<!्)ट्र'+DS,'त्त$1','','v2'],['न्[रऱ]'+DS,'न्ड्र$1','r','v3']],
  simp:[['s'+EV,'sh$1','','v1'],['(?<![b-df-hj-np-tv-zṭḍṇḷ])tr'+EV,'tth$1','','v2'],['nr'+EV,'ndr$1','r','v3']]};
for(const k in VARY)VARY[k]=VARY[k].map(([a,...b])=>[new RegExp(a,'g'),...b]);
const NN={kan:['ನ್ನ','ನ',/[ಆಈಊಏಐಓಔಾೀೂೇೈೋೌ]$/],dev:['न्न','न',/[आईऊएऐओऔाीूेैोौ]$/],simp:['nn','n',/(aa|ee|oo|ai|au|ē|ō)$/]};
const VS=['v1','v2','v3'];if(prefs.va!==undefined){if(prefs.va==='off')VS.forEach(k=>prefs[k]='a');delete prefs.va}
const vary=html=>{const t=document.createElement('template'),sib={},longs={};t.innerHTML=html;
  for(const k in VARY)t.content.querySelectorAll(`.blk.${k}>p:not(.lbl)`).forEach((p,pi)=>{
    const both=p.querySelectorAll('.sf,.sm');
    (both.length?both:[p]).forEach((root,ri)=>{
      const at=[],w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let s='';
      while(w.nextNode()){const n=w.currentNode;at.push([s.length,n]);s+=n.data}
      const node=i=>{let r=at[0];for(const x of at)if(x[0]<=i)r=x;return r},puts=[];
      /* simple English writes s for ಶ and for the ಸ of Sanskrit words (ಸಮೇತ): the Kannada line tells which it is */
      const at_=pi+'/'+ri,es=[...s.matchAll(/s(?=[aeiouēō])/g)].map(m=>m.index);
      if(k==='kan')sib[at_]=s.match(/[ಶಸ](?!್)/g)||[];
      const real=k==='simp'&&sib[at_]&&sib[at_].length===es.length?es.filter((x,i)=>sib[at_][i]==='ಸ'):[];
      const third=[];
      VARY[k].forEach(([re,to,col,id])=>{const pick=prefs[id];
        /* the line has this sound already (simple English writes s, the others ಶ) */
        if(pick===(k==='simp'&&id==='v1'?'b':'a'))return;
        for(const m of s.matchAll(re)){
        if(real.includes(m.index))continue;
        /* the coloured letter: the last one that is not a vowel */
        const uj=node(m.index)[1].parentElement.closest('.uj');   /* the whole word at a join: one way only */
        if(uj&&pick==='both')continue;
        if(col&&!uj){const j=m.index+(col==='r'?Math.max(m[0].search(/[ರरऱ]/),m[0].indexOf('r')):0);if(!node(j)[1].parentElement.closest('.'+col))continue}
        if(id==='v3')third.push([m,NN[k][2].test(s.slice(0,m.index))]);if(id==='v3'&&pick==='c')continue;
        puts.push([m.index+m[0].length,to.replace('$1',m[1]||''),pick==='both'?'':m[0]])}});
      /* simple English does not tell a long e or o: the Kannada line does */
      if(k==='kan')longs[at_]=third.map(x=>x[1]);
      if(prefs.v3==='c'){const L=k==='simp'&&longs[at_]?.length===third.length?longs[at_]:third.map(x=>x[1]);third.forEach(([m,],i)=>puts.push([m.index+m[0].length,NN[k][L[i]?1:0]+(m[1]||''),m[0]]))}
      puts.sort((a,b)=>b[0]-a[0]).forEach(([e,x,was])=>{
        if(was){   /* change only the letters that differ, so that the colours stay */
          let p=0,q=0;while(p<was.length&&was[p]===x[p])p++;while(q<Math.min(was.length,x.length)-p&&was[was.length-1-q]===x[x.length-1-q])q++;
          const from=e-was.length+p,to=e-q,[b,n]=node(to>from?from:from-1);n.replaceData(from-b,to-from,x.slice(p,x.length-q));return}
        const [b,n]=node(e-1),v=document.createElement('span');v.className='va';v.textContent=`(${x})`;
        if(e-b<n.data.length)n.splitText(e-b);
        let y=n;while(y.parentElement!==root&&y.parentElement&&!y.nextSibling&&y.parentElement.matches('.zh,.r,.j,.pd'))y=y.parentElement;
        y.after(v)})})});
  return t.innerHTML};
/* easy reading: ra 'easy' writes ರ್ where it is said (ಹರ್‌ಮ್ಯ for ಹರ್ಮ್ಯ, हर्‌म्य for हर्म्य); 'all' does so for the first consonant of
   every ottu that follows a vowel (ಸಿದ್‌ಧ, सिद्‌ध), as it is said with that vowel. ಕ್ಷ and ಜ್ಞ stay letters of their own. */
const OTTU=[['ಅ-ಔಕ-ಹೞಽಾ-ೌ','ಕ-ಹೞ','್','ರ','ಕ್ಷ|ಜ್ಞ'],['अ-औक-हऴळऽा-ौ','क-हऴळ','्','र','क्ष|ज्ञ']].map(([v,c,x,r,k])=>[new RegExp(`([${v}॒॑᳚])(?!${k})([${c}]${x})(?=[${c}])`,'g'),new RegExp(`${r}${x}(?=[${c}])`,'g'),r+x+'\u200c']);
const ottu=(t,how)=>how!=='easy'&&how!=='all'?t:OTTU.reduce((s,[any,r,to])=>(how==='all'?s.replace(any,'$1$2\u200c'):s).replace(r,to),t);
/* the same across a gap that the Middle way hides: ದಂತರ್ + ನಿಶಾಯಾಃ */
const GAPZ=['[ರर]','[ಕ-ಹೞक-हऴळ]'].map(c=>new RegExp(`(${c}[್्])(<span class="g">(?: |<span class="hy">-</span><span class="ns"> </span>)</span>)(?=[ಕ-ಹೞक-हऴळ])`,'g'));
const easyR=h=>prefs.ra==='std'?h:h.replace(/<div class="blk (?:kan|dev)"[\s\S]*?<\/div>/g,b=>ottu(b,prefs.ra).replace(prefs.ra==='all'?GAPZ[1]:GAPZ[0],'$1$2\u200c'));
/* the letters: ರ್ apart in its colour, and the sound in English after the letters chosen (letters.js) */
const helped=(h,tm)=>easyR(h).replace(/<div class="blk (kan|dev)"[\s\S]*?<\/div>/g,(b,k)=>LETTERS.mark(b,k,prefs,tm));
const ON=/<div class="blk (orig|korig|pkn|akn)[ "][\s\S]*?<\/div>/g;
const helpO=(h,tm)=>{const e=engToo(),r=!tm&&prefs.ra!=='std'&&prefs.ro!=='off',ox=!tm&&(prefs.ox||'off')!=='off';if(!e&&!r&&!ox)return h;
  if(r)h=h.replace(/<p class="spk"[\s\S]*?<\/p>/g,b=>ottu(b,prefs.ra));
  return h.replace(ON,(b,k)=>!e&&!/orig/.test(k)?b:LETTERS.mark(r&&/orig/.test(k)?ottu(b,prefs.ra):b,k==='orig'?'dev':'kan',{...prefs,ra:r?prefs.ra:'std',...e?{}:{ok:'off',od:'off'}},undefined,tm))};
/* simple English: the long vowels as chosen (LETTERS.lv). The lines carry ē and ō for the long ones. Last of all, for the rules above look for ee and oo */
const longV=h=>{const m={ee:LETTERS.lv(prefs,'li'),oo:LETTERS.lv(prefs,'lu'),'ē':LETTERS.lv(prefs,'le'),'ō':LETTERS.lv(prefs,'lo')};
  const R=LETTERS.rra(prefs),rr=b=>R==='r'?b:b.replace(/(<span class="r">)r(?=<)/g,'$1'+R).replace(/(<span class="va">\(nd)r/g,'$1'+R);
  return h.replace(/<div class="blk (?:simp"|pen"[^>]*lang="sa-Latn")(?:<div class="half"><\/div>|(?!<\/div>)[\s\S])*/g,b=>rr(b).replace(/(<p class="lbl">[\s\S]*?<\/p>|<[^>]*>)|ee|oo|[ēōṭḍṇḷ]/g,(x,t)=>t||m[x]||LETTERS.top(prefs,x)))};
const draw=list=>list.map(x=>x.html===undefined?x:{...x,html:breath(named(duo(longV(helpO(helped(x.tm?vary(x.html):x.html,x.tm),x.tm)))))}).map((x,i)=>x.html===undefined?x.head.replace(/^<h(\d)/,`<h$1 id="i${i}"`):`<section class="verse" id="i${i}">${x.html.replace(more,`<button class="mark" data-mk="${esc(x.k||'~'+i)}" aria-pressed="false" aria-label="Bookmark this verse">☆</button>`+more)}</section>`).join('');

/* Top and bottom: each split line in the top language with the same line in the bottom one right below it.
   Where a line has two padas, each pada gets its own pair. Built from the two blocks, so the text is the same. */
const weft=(B,P,i)=>{const g=document.createElement('div'),k=P[0][i];g.className='lg'+(k.nextElementSibling?.className==='half'?' hv':'');
  const cell=(b,kids,cls)=>{const d=document.createElement('div'),p=document.createElement('p');d.className=Object.keys(SPLITS).find(s=>b.classList.contains(s));d.lang=b.lang;p.className=cls;p.append(...kids.map(x=>x.cloneNode(true)));d.append(p);return d};
  /* the comma after the first pada is a text node: keep it with its pada */
  const cut=p=>{const out=[];[...p.childNodes].forEach(n=>{if(n.className==='pd'||!out.length)out.push([n]);else if(n.textContent.trim())out[out.length-1].push(n)});return out};
  const n=k.querySelectorAll('.pd').length,two=k.querySelector(':scope>.pd')&&P.every(p=>p[i].querySelectorAll('.pd').length===n),C=P.map(p=>two?cut(p[i]):[[...p[i].childNodes]]);
  C[0].forEach((_,j)=>{const c=document.createElement('div');c.className='pr';c.append(...B.map((b,x)=>cell(b,C[x][j],P[x][i].className)));g.append(c)});
  if(C[0].length===2)g.classList.add('hh');
  if(C[0].length===2&&C[0][0][0].innerHTML?.endsWith('<span class="ns">,</span>'))g.classList.add('jn');return g};
const paras=b=>[...b.querySelectorAll('p:not(.lbl):not(.oe)')];
const weave=(root,[top,low])=>root.querySelectorAll('.verse').forEach(v=>{
  if(v.querySelector('.inter'))return;
  const A=v.querySelector('.blk.'+top),B=v.querySelector('.blk.'+low);if(!A||!B)return;
  /* the other way: the whole verse in the top language, then the whole verse in the bottom one */
  if(prefs.low==='verse'){A.after(B);return}
  const K=paras(A),E=paras(B);if(K.length!==E.length){A.after(B);return}
  const box=document.createElement('div');box.className='blk inter';box.innerHTML=`<p class="lbl">${SPLITS[top]} and ${SPLITS[low]} (chanting split: ${way()})</p>`;
  K.forEach((_,i)=>box.append(weft([A,B],[K,E],i)));
  A.before(box);A.classList.add('wv');B.classList.add('wv')});

/* The split below each line of the original (prefs.slow). The lines of the two are put together where both of them end, by counting syllables:
   a line of the split may hold two lines of the print. The second languages keep their own places: below their line, or after the verse */
const ends_=(O,S)=>{const run=l=>{let n=0;const a=l.map(t=>n+=syl(t));return a.map(x=>x/(n||1))};
  if(O.length===S.length)return O.map((_,i)=>[i+1,i+1]);
  const a=run(O),b=run(S),near=1/(3*Math.max(O.length,S.length)),out=[];let j=0;
  a.forEach((x,i)=>{for(let k=j;k<b.length;k++)if(Math.abs(b[k]-x)<near){out.push([i+1,k+1]);j=k+1;break}});
  if(!out.length||out.at(-1)[0]!==O.length||out.at(-1)[1]!==S.length){while(out.length&&(out.at(-1)[0]===O.length||out.at(-1)[1]===S.length))out.pop();out.push([O.length,S.length])}
  return out};
const braid=(root,[top])=>root.querySelectorAll('.verse').forEach(v=>{if(v.querySelector('.braid'))return;
  const A=[...v.querySelectorAll('.blk')].find(e=>ORT.some(k=>e.classList.contains(k))&&!e.classList.contains('oh')),I=v.querySelector('.blk.inter'),B=I||v.querySelector('.blk.'+top);if(!A||!B)return;
  const O=[...A.querySelectorAll('p:not(.lbl):not(.oe)')],S=[...B.querySelectorAll(I?':scope>.lg':'p:not(.lbl)')];if(!O.length||!S.length)return;
  const box=document.createElement('div');box.className='blk braid';box.innerHTML=`<p class="lbl">${esc([A,B].map(b=>b.querySelector('.lbl')?.textContent).filter(Boolean).join(' · '))}</p>`;
  let i=0,j=0;for(const [x,y] of ends_(O.map(lineOf1),S.map(e=>I?[...e.querySelectorAll('.pr>:first-child p')].map(lineOf1).join(' '):lineOf1(e)))){const g=document.createElement('div');g.className='bg';
    const put=(b,l)=>{const d=document.createElement('div');d.className=b.className.replace(/\b(blk|wv)\b/g,'').trim();d.lang=b.lang;d.append(...l.map(e=>e.cloneNode(true)));g.append(d)};
    put(A,O.slice(i,x).flatMap(p=>p.nextElementSibling?.className==='oe'?[p,p.nextElementSibling]:[p]));put(B,S.slice(j,y));
    if(S[y-1].matches('.hv')||S[y-1].nextElementSibling?.className==='half')g.classList.add('hv');box.append(g);i=x;j=y}
  A.before(box);A.classList.add('brd');B.classList.add('brd')});
/* the two halves of a line (.hh) stand as one line in each language, with a plain space, or in one piece where a hyphen joins them (.jn), wherever there is room for them side by side; else one under the other */
const joinW=typeof ResizeObserver==='undefined'?null:new ResizeObserver(es=>{const L=[];
  for(const {target:t} of es){const J=[...t.querySelectorAll('.hh')],k=t.clientWidth+'/'+J.map(g=>getComputedStyle(g.querySelector('p')).fontSize)[0];if(!t.clientWidth||t._jw===k)continue;t._jw=k;L.push(...J)}
  L.forEach(g=>{g.classList.remove('one');g.classList.add('mz')});
  const wide=p=>{const r=document.createRange();r.selectNodeContents(p);return r.getBoundingClientRect().width},side=L.map(g=>{const [a,b]=[...g.children].map(c=>[...c.querySelectorAll('p')]);return a.every((p,i)=>wide(p)+wide(b[i])+.4*parseFloat(getComputedStyle(p).fontSize)<=g.clientWidth)});
  L.forEach((g,i)=>{g.classList.remove('mz');g.classList.toggle('one',side[i])})});
/* With a third original or a third split language: up to three of each, one under the other. The originals and the split keep their own choice
   (each line, or the whole verse); with the split below each line of the original (prefs.slow) all of them stand together, line by line */
const triple=()=>!!(ori3()[2]||shown3()[2]);
const trio=(root,by)=>{const O3=ori3().filter(Boolean).map(k=>'o:'+k),S3=shown3().map(k=>'s:'+k),one=prefs.slow==='line'&&O3.length&&S3.length;
  const sets=one?[[[...O3,...S3],by]]:[[O3,by&&prefs.olow!=='verse'],[S3,by&&prefs.low!=='verse']];
  root.querySelectorAll('.verse').forEach(v=>{if(v.querySelector('.trio'))return;for(const[L,by]of sets){
    const find=x=>{const k=x.slice(2);return v.querySelector('.blk.'+k)||(x[0]==='s'?NEAR[k]&&v.querySelector('.blk.'+NEAR[k]):v.querySelector('.blk.pkn,.blk.korig'))};
    const R=[];for(const x of L){const b=find(x);if(b&&!R.some(r=>r.b===b))R.push({b,o:x[0]==='o'})}if(R.length<2)continue;
    const box=document.createElement('div'),as=(b,l)=>{const d=document.createElement('div');d.className=b.className.replace(/\b(blk|wv|brd|oh)\b/g,'').trim();d.lang=b.lang;d.append(...l.map(e=>e.cloneNode(true)));return d};
    const S=R.filter(r=>!r.o),O=R.filter(r=>r.o),P=new Map(R.map(r=>[r,paras(r.b)]));box.className='blk trio';
    if(!by||S.some(r=>P.get(r).length!==P.get(S[0]).length||!P.get(r).length)){box.classList.add('tall');R.forEach(r=>{const c=r.b.cloneNode(true);c.classList.remove('oh','brd','wv');c.querySelectorAll('.oe').forEach(e=>e.remove());box.append(c)})}
    else{const base=S.length?P.get(S[0]):P.get(O[0]),w=base.map(lineOf1);
      /* a pasuram print that breaks its lines elsewhere is broken where the split is */
      if(DOCS[cur.id].f!=='sk')O.forEach(r=>{const l=P.get(r);if(r.b.matches('.same')||!l.length)return;const T=refit(w,l.map(lineOf1));if(T)P.set(r,T.map(x=>{const n=l[0].cloneNode(false);n.textContent=x;return n}))});
      /* where each original and the split end a line together; with two originals, where both do */
      const E=O.map(r=>new Map((l=>l.length===w.length?w.map((_,i)=>[i+1,i+1]):ends_(l.map(lineOf1),w).map(([a,b])=>[b,a]))(P.get(r)))),cuts=w.map((_,i)=>i+1).filter(i=>E.every(m=>m.has(i)));
      box.innerHTML=`<p class="lbl">${esc([...new Set(R.flatMap(r=>(r.b.querySelector('.lbl')?.textContent||'').split(' · ')).filter(Boolean))].join(' · '))}</p>`;
      let j=0;const at=O.map(()=>0);for(const y of cuts){const g=document.createElement('div');g.className='bg';
        for(let q=0;q<R.length;q++){const r=R[q];if(r.o){const n=O.indexOf(r),to=E[n].get(y);g.append(as(r.b,P.get(r).slice(at[n],to)));at[n]=to;continue}
          const run=[r];while(R[q+1]&&!R[q+1].o)run.push(R[++q]);
          if(run.length===1){g.append(as(r.b,P.get(r).slice(j,y)));continue}
          const I=document.createElement('div');I.className='inter';for(let i=j;i<y;i++)I.append(weft(run.map(x=>x.b),run.map(x=>P.get(x)),i));g.append(I)}
        if(base[y-1].nextElementSibling?.className==='half')g.classList.add('hv');box.append(g);j=y}}
    R[0].b.before(box);R.forEach(r=>r.b.classList.add('brd'))}})};
const dress=(root,p,line=prefs.slow==='line',by=true)=>{if(triple())trio(root,by);else{if(p[1])weave(root,p);if(line&&p[0]&&ori().some(Boolean))braid(root,p)}if(joinW)root.querySelectorAll('.inter').forEach(e=>{if(e.querySelector('.hh'))joinW.observe(e)})};

/* ---- loading: each part is one small script, so pages also open straight from a folder ---- */
const DATA=window.OFFLINE||{},wait={},PACK={};
window.T=(k,v)=>{DATA[k]=v};
window.Z=(k,s)=>{PACK[k]=s};
/* a part with word meanings comes compressed (build_site.py part_file) */
const unpack=async s=>{const b=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  return JSON.parse(window.DecompressionStream?await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).text():new TextDecoder().decode(inflate(b.subarray(2))))};
/* for browsers without DecompressionStream (an iPhone before iOS 16.4): RFC 1951 */
function inflate(d){let p=0,bit=0,buf=0,last;const out=[];
  const LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],LE=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],
    DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],DE=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13],ORD=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
  const bits=n=>{while(bit<n){buf|=d[p++]<<bit;bit+=8}const v=buf&((1<<n)-1);buf>>>=n;bit-=n;return v};
  const tree=lens=>{const cnt=new Array(16).fill(0),off=[0,0],sym=[];lens.forEach(l=>cnt[l]++);cnt[0]=0;for(let i=1;i<15;i++)off[i+1]=off[i]+cnt[i];lens.forEach((l,s)=>{if(l)sym[off[l]++]=s});return{cnt,sym}};
  const dec=t=>{let code=0,first=0,index=0;for(let len=1;len<16;len++){code|=bits(1);const c=t.cnt[len];if(code-first<c)return t.sym[index+code-first];index+=c;first=(first+c)<<1;code<<=1}throw new Error('inflate')};
  do{last=bits(1);const type=bits(2);
    if(type===0){buf=bit=0;const n=d[p]|d[p+1]<<8;p+=4;for(let i=0;i<n;i++)out.push(d[p++]);continue}
    let lit,dist;
    if(type===1){lit=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));dist=tree(new Array(30).fill(5))}
    else{const nl=bits(5)+257,nd=bits(5)+1,nc=bits(4)+4,cl=new Array(19).fill(0),lens=[];for(let i=0;i<nc;i++)cl[ORD[i]]=bits(3);const ct=tree(cl);
      while(lens.length<nl+nd){const s=dec(ct);if(s<16){lens.push(s);continue}const v=s===16?lens[lens.length-1]:0;let r=s===16?3+bits(2):s===17?3+bits(3):11+bits(7);while(r--)lens.push(v)}
      lit=tree(lens.slice(0,nl));dist=tree(lens.slice(nl))}
    for(;;){const s=dec(lit);if(s<256){out.push(s);continue}if(s===256)break;const n=LB[s-257]+bits(LE[s-257]),j=dec(dist),back=DB[j]+bits(DE[j]);for(let i=0;i<n;i++)out.push(out[out.length-back])}
  }while(!last);
  return new Uint8Array(out)}
const load=(id,n)=>{const k=`${id}/${n}`;if(DATA[k])return Promise.resolve(DATA[k]);
  if(id===DAY)return Promise.all(dayPlan(n).filter(x=>x[1]).map(x=>load(x[1],x[2]))).then(()=>DATA[k]={n,info:{foot:`<p>The steps, the schedule and the mark for a finished day are also on the <a href="parayana.html#day-${n}">page of day ${n}</a>.</p>`}});
  if(isShort(id)){const [tp,pa]=shortDocs(id);return Promise.all([load(tp,1),load(pa,1)]).then(([a])=>DATA[k]={n,info:{foot:SHORTNOTE+a.info.foot}})}
  return get(k)};
const get=k=>wait[k]||(wait[k]=new Promise((ok,no)=>{const s=document.createElement('script');s.src=`texts/${k}.js?v=${V}`;s.onload=async()=>{s.remove();try{if(PACK[k]){DATA[k]=await unpack(PACK[k]);delete PACK[k]}ok(DATA[k])}catch(e){delete wait[k];no(e)}};s.onerror=()=>{s.remove();delete wait[k];no(new Error('load'))};document.head.append(s)}));

/* ---- one page for each day of the 41-day parayana: opening shlokas, sankalpam, the sargas, Hanuman Chalisa and closing shlokas in one
   text, with one set of choices. The verses are those of the texts themselves, so a bookmark set here is also there.
   The parts that parayana.html writes itself (sankalpam and the steps of the puja) open in place */
/* a 1 at the end: only the first verse of that sarga, the next one, is said after those of the day. Day 41 has none after it and stops at sarga 68 */
const DAY='parayana-day',dayPlan=n=>[['begin'],['open','ramayana-parayana-slokas',1,'Opening shlokas'],['sankalpam'],...(n===1?[['sankshepa','sankshepa-ramayanam',1,'Sankshepa Ramayanam']]:[]),
  ...(n<=27?[2*n-1,2*n]:[27+n]).map(x=>[String(x),'sundarakandam',x,'Sarga '+x]),...(n<41?(x=>[[String(x),'sundarakandam',x,`Sarga ${x}, first verse`,1]])(n<28?2*n+1:28+n):[['last']]),['chalisa','hanuman-chalisa',1,'Hanuman Chalisa'],['food'],['close','ramayana-parayana-samapana',1,'Closing shlokas'],['offer']];
const STEPS={begin:['Before you begin','Achamana, pranayama, waking the Lord (open the samputam) and guru parampara','acha,prana,wake,guru'],sankalpam:['Sankalpam','Sankalpam of the day','sank'],last:['After the last sarga','What to do on day 41','last'],food:['Offering','Offer food, gandham, dhupam, deepam and harati','food,arati'],offer:['Samarpane','Samarpane','offer-s']};
const DAYDOCS=['ramayana-parayana-slokas','sankshepa-ramayanam','sundarakandam','hanuman-chalisa','ramayana-parayana-samapana'];
if(DAYDOCS.every(i=>DOCS[i])){const S=DOCS.sundarakandam;DOCS[DAY]={f:'sk',title:'41-day Sundara Kandam parayana',sub:'',unit:'Day',count:'verses',verse:'Verse',hy:true,first:1,
  parts:Array.from({length:41},(_,i)=>{const P=dayPlan(i+1).filter(x=>x[1]),s=P.filter(x=>x[1]==='sundarakandam'&&!x[4]).map(x=>x[2]);return[`Day ${i+1}: ${s.length>1?'sargas':'sarga'} ${s.join(', ')}`,P.reduce((a,x)=>a+(x[4]||DOCS[x[1]].parts[x[2]-1][1]),0)]})}}
/* if chosen in Text options: two of the opening shlokas, 28 and 29, said again once a day, after the first verse of the next sarga. Not on day 41 */
const AFTER=['ramayana-parayana-slokas',1,['28','29']];
const afterSarga=s=>!DATA[AFTER[0]+'/1']?(load(AFTER[0],1).then(anew,()=>{}),[]):[{k:'after-'+s,name:'To close the reading',sub:true,head:'<h4 class="sh aft">To close the reading</h4>'},...items(AFTER[0],1,DATA[AFTER[0]+'/1']).filter(x=>AFTER[2].includes(x.k)).map(x=>({...x,html:x.html.replace(/(<div class="num">[^<]*<span class="of">)[^<]*/,`$1Opening shloka ${x.k}`),k:`after-${s}.${x.k}`,src:[AFTER[0],1,x.k],opt:`Closing: ${x.k}`,lab:`To close the reading, opening shloka ${x.k}`}))];
/* if chosen in Text options: the lines that name the sarga, before and after it, as said and shown in the recitation of Brahmasri Srirama Ghanapatigal
   (data/links/sundara-recitation.txt). The number words are spelled as on its screen */
const NTH=('प्रथमः द्वितीयः तृतीयः चतुर्थः पञ्चमः षष्ठः सप्तमः अष्टमः नवमः दशमः एकादशः द्वादशः त्रयोदशः चतुर्दशः पञ्चदशः षोडशः सप्तदशः अष्टादशः एकोनविंशः विंशः एकविंशः द्वाविंशः त्रयोविंशः चतुर्विंशः पञ्चविंशः षड्विंशः सप्तविंशः अष्टाविंशः एकोनत्रिंशः त्रिंशः एकत्रिंशः द्वात्रिंशः त्रयस्त्रिंशः चतुस्त्रिंशः पञ्चत्रिंशः षट्त्रिंशः सप्तत्रिंशः अष्टात्रिंशः एकोनचत्वारिंशः चत्वारिंशः एकचत्वारिंशः द्विचत्वारिंशः त्रिचत्वारिंशः चतुश्चत्वारिंशः पञ्चचत्वारिंशः षट्चत्वारिंशः सप्तचत्वारिंशः अष्टचत्वारिंशः एकोनपञ्चाशः पञ्चाशः एकपञ्चाशः द्विपञ्चाशः त्रिपञ्चाशः चतुःपञ्चाशः पञ्चपञ्चाशः षट्पञ्चाशः सप्तपञ्चाशः अष्टपञ्चाशः एकोनषष्टितमः षष्टितमः एकषष्टितमः द्विषष्टितमः त्रिषष्टितमः चतुःषष्टितमः पञ्चषष्टितमः षट्षष्टितमः सप्तषष्टितमः अष्टषष्टितमः').split(' ');
const SAID={before:x=>({o:['श्रीमद्वाल्मीकीयरामायणे सुन्दरकाण्डम् ।',`अथ ${x} सर्गः ॥`],d:['श्रीमद् वाल्मीकीय रामायणे','सुन्दर काण्डम् ।',`अथ ${x} सर्गः ॥`],s:['श्रीमत्-वाल्मीकीय-रामायणे सुन्दर-काण्डम् ।',`अथ ${x} सर्गः ॥`],g:['12','2','22'],h2:['11','1','00'],
    me:n=>`Now sarga ${n} of the Sundara Kandam, in the holy Ramayana of Valmiki.`,mk:n=>`ವಾಲ್ಮೀಕಿಗಳ ಶ್ರೀಮದ್ರಾಮಾಯಣದ ಸುಂದರಕಾಂಡದಲ್ಲಿ ಈಗ ${n}ನೇ ಸರ್ಗ.`}),
  after:x=>({o:['इत्यार्षे श्रीमद्रामायणे वाल्मीकीये आदिकाव्ये ।',`सुन्दरकाण्डे ${x} सर्गः ॥`],d:['इत्यार्षे श्रीमद् रामायणे','वाल्मीकीये आदि काव्ये ।',`सुन्दर काण्डे ${x} सर्गः ॥`],s:['इति आर्षे श्रीमत्-रामायणे वाल्मीकीये आदि-काव्ये ।',`सुन्दर-काण्डे ${x} सर्गः ॥`],g:['21','22','222'],h2:['01','01','100'],
    me:n=>`Thus ends sarga ${n} of the Sundara Kandam, in the holy Ramayana, the first poem, made by the sage Valmiki.`,mk:n=>`ಹೀಗೆ ಋಷಿ ವಾಲ್ಮೀಕಿಗಳು ರಚಿಸಿದ ಆದಿಕಾವ್ಯವಾದ ಶ್ರೀಮದ್ರಾಮಾಯಣದ ಸುಂದರಕಾಂಡದಲ್ಲಿ ${n}ನೇ ಸರ್ಗವು ಮುಗಿಯಿತು.`})};
const sargaLine=(w,s)=>{if(prefs.sl!=='on')return[];const v=SAID[w](NTH[s-1]),name=`${w==='before'?'Before':'After'} sarga ${s}`,x=sk({...v,e:v.d.map(l=>LETTERS.line(l)),me:v.me(s),mk:v.mk(s),vn:'',pr:1},0,{},DOCS.sundarakandam);
  return[{...x,k:`${w}-${s}.line`,opt:name,lab:name,html:x.html.replace(/<div class="num">[^<]*<span>[^<]*/,`<div class="num"><span class="of">${name}`).replace('(as printed)','(as shown in the recitation)').replace(/<p class="ln">(.*?)<\/p>/g,'<p class="ln"><span class="pd">$1</span></p>')}]};
/* drawn again, with the list of verses */
const anew=()=>{redraw();$('verse').innerHTML=vopts(DOCS[cur.id]);mark()};
/* Hanuman Chalisa on the page of the day: the same recording as in parayana.html */
const CHAL='<a class="vid" href="https://www.youtube.com/watch?v=N86zFLRGHVE" target="_blank" rel="noopener">▶ Listen: Rasraj Ji Maharaj</a>';
const dayItems=n=>dayPlan(n).flatMap(([tag,id,p,name,next])=>{
  if(!id){const [h,t,only]=STEPS[tag];return window.OFFLINE?[]:[{k:tag,name:h,head:`<h3 class="sh">${h}</h3><details class="stp" open data-src="parayana.html?only=${only}#day-${n}"><summary>${t}</summary></details>`}]}
  const r=id==='sundarakandam'&&DOCS[id].rec,first=l=>next?l.slice(l.findIndex(x=>x.k)).slice(0,1):l;
  return [{k:id==='sundarakandam'?'sarga-'+tag:tag,name,head:`<h3 class="sh">${name}${next?' <small>only the first verse of the next sarga, to carry on into tomorrow</small>':''}</h3>${r?`<a class="vid" href="https://www.youtube.com/watch?v=${esc(r[p-1])}" target="_blank" rel="noopener">▶ Listen to ${next?`the start of sarga ${p}`:name.toLowerCase()}</a>`:tag==='chalisa'?CHAL:''}`},
    ...(id==='sundarakandam'?sargaLine('before',p):[]),...first(items(id,p,DATA[`${id}/${p}`])).map((x,i)=>x.html===undefined?x:{...x,k:x.k?`${tag}.${x.k}`:'',src:[id,p,x.k||'~'+i],opt:(id==='sundarakandam'?tag+'.':name.replace(/ shlokas| Ramayanam|Hanuman /,'')+' ')+x.k,lab:`${name}, ${x.k?'verse '+x.k:'card '+(i+1)}`}),...(id==='sundarakandam'&&!next?sargaLine('after',p):[]),...(next&&prefs.aft==='on'?afterSarga(p):[])]});
/* ---- Thiruppaavai, short, for each day of Margazhi: Thiruppallaandu 1 and 2, Thiruppaavai 1, the verse before, the verse of the day twice,
   the verse after, Thiruppaavai 29 and 30, the verse of the day again, and Thiruppallaandu 1 and 2 again. A verse that has its place already is not said once more.
   The verses are those of the texts themselves, in the same three versions, so a bookmark set here is also there */
const SHORT='tiruppaavai-short',isShort=id=>/^tiruppaavai-short(\.|$)/.test(id),shortDocs=id=>{const v=id.slice(SHORT.length);return['tiruppaavai'+v,v?'tiruppallaandu'+v:'thiruppallaandu']};
for(const v of['','.acharya','.prapatti']){const S=shortDocs(SHORT+v);if(S.every(i=>DOCS[i])){DOCS[SHORT+v]={...DOCS[S[0]],title:'Thiruppaavai, short: the verse of the day',sub:'',unit:'Day',links:null,
  parts:Array.from({length:30},(_,i)=>['Day '+(i+1),shortPlan(i+1).reduce((a,x)=>a+x[3].length,0)])};
  (WORKS[SHORT]??={h:'',kn:'',en:'Thiruppaavai, short',what:'',docs:[]}).docs.push([SHORT+v,v?v.slice(1)+(v==='.acharya'?'.org':'.com'):'Word by word'])}}
/* each piece: its key, its name in the bar, its heading, the verses, 1 when they are of Thiruppallaandu */
function shortPlan(n){const P=[['open','Opening','Opening: Thiruppallaandu 1 and 2',[1,2],1]];
  if(n>1)P.push(['first','1','Thiruppaavai 1',[1]]);
  if(n>2)P.push(['before',String(n-1),`The verse before: ${n-1}, once`,[n-1]]);
  P.push(['day',`${n} twice`,`The verse of the day: ${n}, twice`,[n]]);
  if(n<28)P.push(['after',String(n+1),`The verse after: ${n+1}, once`,[n+1]]);
  const e=[29,30].filter(x=>x>n);if(e.length)P.push(['last',e.join(', '),e.length>1?'The last two: 29 and 30':'The last: 30',e],['again',`${n} again`,`The verse of the day again: ${n}`,[n]]);
  P.push(['close','Closing','Closing: Thiruppallaandu 1 and 2',[1,2],1]);return P}
const SHORTNOTE='<p><b>The order.</b> Thiruppallaandu 1 and 2; Thiruppaavai 1; the verse before, once; the verse of the day, twice; the verse after, once; Thiruppaavai 29 and 30; the verse of the day once more; Thiruppallaandu 1 and 2. When two of these are the same verse, it is said in one place only: on day 1 the first verse is also the verse of the day, and on days 28 to 30 the last two are also the verses beside it. On day 30 the verse of the day is itself the last, so it is not said again. The day is counted from the first day of Margazhi (Dhanurmasa) at the place chosen under Today on the first page; outside that month this page opens at day 1. The taniyans to say first are at the top of the page, under Taniyans first. All 30 verses are in <a href="read.html#tiruppaavai">Thiruppaavai</a>.</p>';
const shortItems=(id,n)=>shortPlan(n).flatMap(([tag,b,h,l,pal])=>{const src=shortDocs(id)[pal?1:0],A=items(src,1,DATA[src+'/1']);
  return[{k:tag,br:b,name:h,head:`<h3 class="sh">${h}</h3>`},...l.map(v=>{const x=A.find(x=>x.k===String(v)),nm=pal?'Thiruppallaandu':'Thiruppaavai';
    /* how often: by this order for the three verses of the day; by the print for the others */
    const html=/^(before|day|after|again)$/.test(tag)?x.html.replace(/<span class="tw">.*?<\/span>/,'').replace(/<span>Naalaayiram \d+<\/span>/,m=>m+(tag==='day'?'<span class="tw">chanted twice</span>':'')):x.html;
    return{...x,html,k:`${tag}.${v}`,src:[src,1,x.k],opt:`${nm} ${v}`,lab:`${nm} ${v}`}})]});
/* the day of Margazhi today, 0 outside it. A copy saved for use without internet has no almanac: it counts from 16 December */
const margazhi=()=>{if(typeof UT!=='undefined')try{const p=UT.place(),o=UT.now({id:'dhanurmasa',rule:'sank 9'},UT.today(p),p);return o?Math.min(30,o[1]):0}catch{}
  const d=new Date(),n=Math.round((Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())-Date.UTC(d.getFullYear()-(d.getMonth()<6?1:0),11,16))/864e5)+1;return n>0&&n<31?n:0};
/* on a day without Veda study, a line over the Vedic texts. The day is that of UT.practice: by the tithi at the reader's place */
const veda=id=>!window.OFFLINE&&(WORKS[workOf(id)]||{}).group==='Vedic texts';
const anadh=()=>{if(typeof UT==='undefined'||!veda(cur.id))return '';try{const p=UT.place(),r=UT.practice(UT.today(p),p).find(x=>x[0]==='Veda'&&x[2]);
  return r?`<p class="anadh"><b>Today is an anadhyayana day</b> (${esc(r[1].replace(/^.*?: |\.$/g,'').replace(/^(.*) tomorrow$/,'the day before $1'))}). The Veda is not studied. For mantras within a rite, ask your acharya. <a href="achara.html#anadhyayana">The rule</a></p>`:''}catch{return ''}};
const isMix=id=>id===DAY||isShort(id),dayOf=id=>id===DAY?(parayana()||{}).n:isShort(id)?margazhi():0;
/* the sections of the day in the bar at the top: a tap goes there, and the one being read is marked */
const BRIEF={begin:'Begin',open:'Opening',sankalpam:'Sankalpam',sankshepa:'Sankshepa',last:'Day 41',chalisa:'Chalisa',food:'Offering',close:'Closing',offer:'Samarpane'};
const secHeads=()=>isShort(cur.id)?cur.list.map((x,i)=>[x,i]).filter(([x])=>x.br):cur.id===DAY?cur.list.map((x,i)=>[x,i]).filter(([x])=>x.html===undefined&&!x.sub&&(x.k in BRIEF||/^sarga-/.test(x.k))):[];
const secs=()=>{const l=secHeads();$('secs').hidden=!l.length;$('secs').innerHTML=l.map(([x])=>`<button data-sec="${x.k}" aria-label="Go to ${esc(x.name)}">${x.br||BRIEF[x.k]||esc(x.name)}</button>`).join('')};
const secNow=()=>{const l=secHeads();if(!l.length)return;/* the end of the page: its last section cannot come up to the bar */
  const end=scrollY>5&&innerHeight+scrollY>=document.documentElement.scrollHeight-4,y=end?innerHeight:nav()+40,at=l.filter(([,i])=>$('i'+i)?.getBoundingClientRect().top<y).pop();
  for(const b of $('secs').children){const on=!!at&&b.dataset.sec===at[0].k;if(on===b.hasAttribute('aria-current'))continue;on?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current');if(on)$('secs').scrollTo({left:b.offsetLeft-($('secs').clientWidth-b.offsetWidth)/2})}};
/* a step is loaded when it is opened, and is as tall as what it holds */
document.addEventListener('toggle',e=>{const t=e.target;if(!t.classList?.contains('stp')||!t.open||t.querySelector('iframe'))return;
  const f=document.createElement('iframe');f.title=t.querySelector('summary').textContent;f.src=t.dataset.src;t.append(f)},true);
addEventListener('message',e=>{if(!e.data||typeof e.data.stepHeight!=='number')return;for(const f of document.querySelectorAll('.stp iframe'))if(f.contentWindow===e.source){
  /* a step above that grows does not push the page being read away */
  const h=Math.min(3e4,Math.ceil(e.data.stepHeight))+'px';if(f.style.height===h)return;const q=scrollY>5&&f.getBoundingClientRect().bottom<$('verses').getBoundingClientRect().bottom?[...document.querySelectorAll('#verses .sh,#verses .verse')].find(x=>x.getBoundingClientRect().top>=0):null,p=held||(q&&f.getBoundingClientRect().bottom<=q.getBoundingClientRect().top&&f.getBoundingClientRect().top<0?[q,q.getBoundingClientRect().top]:null);
  f.style.height=h;if(p)hold(...p)}});

/* ---- what can be shown ---- */
/* the meaning, the same choices in every text: how much of it, and in which language. Only some pasurams have word and line meanings;
   elsewhere the verse meaning (class vx where there is a choice) stands in for them */
const KINDS=['wm','lm','vm'],LANGS=['me','mk'],MEANT=['Meaning',[['wm','Word by word'],['lm','Line by line'],['vm','Whole verse'],['ia','Inner meaning, written by AI'],['ip','Inner meaning, from pravachanam'],['me','English'],['mk','ಕನ್ನಡ']]],
 /* the inner meaning is asked for by itself, and comes after the others */
 INNER=['ia','ip'],WHAT=[...KINDS,...INNER];
if(LANGS.some(k=>prefs.on.includes(k))&&!WHAT.some(k=>prefs.on.includes(k)))prefs.on=[...prefs.on,'vm'];
const FAM={
 sk:{groups:[['Text',[['orig','Devanagari, as printed'],['korig','Kannada, original'],['dev','Devanagari, split'],['kan','Kannada, split'],['simp','English, split'],['iast','English IAST, split']]],['Understand',[['vib','Sandhi vibhajanam, Devanagari'],['kvib','Sandhi vibhajanam, Kannada']]],MEANT]},
 tv:{groups:[['Text',[['orig','Tamil, original (prapatti.com)'],['korig','Kannada, original (prapatti.com)'],['kan','Kannada, split'],['simp','English, split'],['iast','English IAST']]],['Understand',[['upa','Upanyāsam links']]],MEANT]},
 nl:{groups:[]},tx:{groups:[['Text',[['eng','English, as typed'],['korig','Kannada']]]]},
 /* the songs of the Bhajans (bhajan_pages.py) */
 bh:{groups:[['Text',[['korig','Kannada'],['sdev','Devanagari'],['eng','English letters']]],['Meaning',[['bme','English'],['bmk','Kannada']]]]}};
/* the English originals stand after the original Kannada, in the texts that have them */
const ENGS={aen:'English, original (acharya.org)',pen:'English, original (prapatti.com)'};
const PRINTS={acharya:[['ata','Tamil, original (acharya.org)'],['akn','Kannada, generated (acharya.org)'],['aen',ENGS.aen]],prapatti:[['pta','Tamil, original (prapatti.com)'],['pkn','Kannada, original (prapatti.com)'],['pen',ENGS.pen]]};
const fam=()=>{const d=DOCS[cur.id],ac=d.script==='dev';
  /* the Naalaayiram: the originals of both sites in either version, its own site first; then the split lines */
  if(d.f==='nl')return {groups:[['Text',[...(ac?[...PRINTS.acharya,...PRINTS.prapatti]:[...PRINTS.prapatti,...PRINTS.acharya]),ac?['dev','Devanagari, split']:['tam','Tamil, split'],['kan','Kannada, split'],['simp','English, split'],...(ac?[['iast','English IAST']]:[])]],MEANT]};
  if(d.f==='tx')return d.bh?FAM.bh:FAM.tx;
  const F=FAM[d.f],have=Object.entries(ENGS).filter(([k])=>d[k]||(k==='pen'&&d.f==='tv'));if(d.f==='sk'&&!d.pen)have.push(['pen','English']);
  const [[t,l],...rest]=F.groups,at=l.findIndex(x=>x[0]==='korig')+1;return {...F,groups:[[t,[...l.slice(0,at).map(([k,x])=>[k,d.f==='sk'&&d.pen?x.replace(/, (as printed|original)$/,', original (prapatti.com)'):x]),...have,...l.slice(at)]],...rest]}};
const all=()=>fam().groups.flatMap(g=>g[1].map(x=>x[0]));
/* The split lines are chosen as a top and a bottom language; everything else is shown or hidden one by one */
const SPLITS={dev:'Devanagari',tam:'Tamil',kan:'Kannada',simp:'English',iast:'English IAST'};
const OWN={dev:'देवनागरी',tam:'தமிழ்',kan:'ಕನ್ನಡ',simp:'English',iast:'IAST'};
const splits=()=>Object.keys(SPLITS).filter(k=>all().includes(k));
/* [top, bottom], '' for none: one choice for all texts. A script that this text does not have gives way to the nearest one */
const NEAR={dev:'tam',tam:'dev',iast:'simp'};
const origs=()=>ori3().filter(Boolean);
/* is a meaning shown? Then the lines of the text may all be away, and the meaning stands alone */
const meant=()=>all().includes('me')&&[KINDS,LANGS].every(g=>g.some(k=>prefs.on.includes(k)));
/* the split lines can be put away (prefs.sp), but only while the original or a meaning is shown */
const chosen3=()=>{const have=splits(),p=chosen(),x=extra('s')[0],k=!x||have.includes(x)?x||'':have.includes(NEAR[x])?NEAR[x]:'';return[...p,p.includes(k)?'':k]};
const away=()=>prefs.sp==='off'&&(origs().length||meant()),shown3=()=>away()?[]:chosen3().filter(Boolean);
const pair=()=>(p=>[p[0]||'',p[1]||''])(shown3()); /* the second alone stands first */
const chosen=()=>{const have=splits();if(!have.length)return['',''];
  const p=prefs.two.map((k,i)=>!k||have.includes(k)?k:have.includes(NEAR[k])?NEAR[k]:i?'':'kan');if(p[0]===p[1])p[1]='';
  return p[0]||p[1]||origs().length||meant()?p:['kan','']};
/* the printed text has other names in the three kinds of text; the choice is one */
const role=k=>({pta:'orig',pkn:'korig'})[k]||k;
const hidden=()=>DOCS[cur.id].f==='tx'?prefs.tx||[]:all().filter(k=>!(k in SPLITS)&&!ORT.includes(k)&&!prefs.on.includes(role(k)));
const css=document.createElement('style');document.head.append(css);
const rule=()=>{const a=all(),p=pair(),h=[...hidden().filter(k=>!(k in SPLITS)),...splits().filter(k=>!shown3().includes(k))];const off=a.filter(k=>h.includes(k)).map(k=>k==='vm'?'.vx':'.'+k);
  if(a.includes('me')){if(h.includes('me'))off.push('.ge','.mle');if(h.includes('mk'))off.push('.gk','.mlk');
    if(LANGS.every(k=>h.includes(k)))off.push('.ia','.ip');if(LANGS.every(k=>h.includes(k))||KINDS.every(k=>h.includes(k)))off.push('.mean','.mng','.wm','.lm')}
  off.push('.oh');return off};
const apply=()=>{theme();const r=rule();
  css.textContent=r.length?r.map(s=>`#verses .verse:not(.open) ${s}`).join(',')+'{display:none}':'';css.textContent+=tanRule();
  /* the songs of the Bhajans: the words in the language of the site stand first */
  if(DOCS[cur.id].bh)css.textContent+=`#verses .bhs{display:flex;flex-direction:column}#verses .bhs>h4{order:-3}#verses .bhs>.${{en:'eng',kn:'korig',sa:'sdev'}[LANGUAGE.now()]}{order:-2}#verses .bhs>:is(.eng,.korig,.sdev):not(.${{en:'eng',kn:'korig',sa:'sdev'}[LANGUAGE.now()]}){order:-1}${LANGUAGE.now()==='kn'?'#verses .bhs>.bme{order:1}':''}`;
  const c=document.body.classList;c.toggle('mid',prefs.split==='mid');c.toggle('no-an',prefs.an==='off');c.toggle('jo',prefs.jo==='on'&&learns(DOCS[cur.id]));c.toggle('plain',prefs.col==='off');c.toggle('brk-pp',prefs.brk==='pp');c.toggle('no-hy',prefs.hy==='off');c.toggle('no-tk',prefs.tk==='off');c.toggle('no-va',VS.every(k=>prefs[k]!=='both'));c.toggle('svara',!!DOCS[cur.id].svara&&prefs.sv!=='off');const p=pair();c.toggle('lay',triple()||!!p[1]&&prefs.low!=='verse');
  /* the meaning alone on the page needs no heading at every verse */
  const solo=!p.some(Boolean)&&!origs().length&&meant();c.toggle('solo',solo);c.toggle('solo1',solo&&KINDS.every(k=>k==='vm'||!prefs.on.includes(k)));{dress($('verses'),p);const t=$('tan');if(t){t.querySelectorAll('.trio,.inter,.braid').forEach(e=>e.remove());t.querySelectorAll('.wv,.brd').forEach(e=>e.classList.remove('wv','brd'));t.querySelectorAll('.verse').forEach(v=>{const s=v.parentNode;const q=p.map(k=>v.querySelector('.blk.'+k)?k:({dev:'tam',tam:'dev'})[k]||k);dress({querySelectorAll:()=>[v]},q)})}}
  if(DOCS[cur.id].f!=='tx'){const w=away()?['','','']:chosen3();document.querySelectorAll('[data-pos]').forEach(s=>s.value=w[+s.dataset.pos])}
  /* with both printed scripts on, the English stands once, under the Kannada */
  const many={olow:ori3()[1],low:shown3()[1],slow:origs().length&&shown3().length,ra:1,ox:1,len:prefs.ch==='long'&&prefs.split!=='mid'&&shown3().length,lb:prefs.ch==='long'&&prefs.split!=='mid'&&shown3().length,jo:shown3().length,vh:shown3().includes('simp')||origs().includes('pen')},hq=$('tools').offsetHeight;document.querySelectorAll('[data-qp]').forEach(s=>{const k=s.dataset.qp;s.value=prefs[k]||(k==='vh'?'h':'off');s.parentNode.hidden=!many[k]});document.querySelectorAll('[data-ql]').forEach(s=>s.value=LETTERS.shown(prefs)?'on':'off');if($('tools').offsetHeight!==hq)bar();
  const oo=ori3();document.querySelectorAll('[data-opos]').forEach(s=>s.value=oo[+s.dataset.opos]);
  document.querySelectorAll('[data-qm]').forEach(s=>s.value=meant()?LANGS.filter(k=>prefs.on.includes(k)&&all().includes(k)).join(','):'');document.querySelectorAll('[data-qs]').forEach(s=>s.value=prefs.split==='mid'?'mid':learns(DOCS[cur.id])?prefs.ch:'full');
  const h=hidden();
  document.querySelectorAll('[data-k]').forEach(b=>b.type==='checkbox'?b.checked=!h.includes(b.dataset.k):b.setAttribute('aria-pressed',String(!h.includes(b.dataset.k))));
  document.querySelectorAll('.lw').forEach(e=>{e.hidden=prefs.ch!=='long'||prefs.split==='mid';e.querySelector('.lwx').textContent=LONGEX[prefs.len]||''});
  document.querySelectorAll('[data-set]').forEach(b=>{const [k,v]=b.dataset.set.split(':');b.setAttribute('aria-pressed',String((k==='way'?prefs.split==='mid'?'mid':prefs.ch:prefs[k])===v))});document.querySelectorAll('[data-whl]').forEach(b=>{const t='tog' in b.dataset;if(t)b.dataset.whl=prefs.whole==='on'?'off':'on';b.setAttribute('aria-pressed',String(prefs.whole===(t?'on':b.dataset.whl)))});
  document.querySelectorAll('[data-asis]').forEach(b=>b.setAttribute('aria-pressed',String(VS.every(k=>prefs[k]==='a'))));
  LETTERS.paint(prefs);LETTERS.paintLv(prefs);
  if($('fs'))$('fs').textContent=Math.round(prefs.fs*100)+'%';
  sums();
  paint()};

/* ---- keeping your place ---- */
const nav=()=>document.querySelector('.bar').offsetHeight;
const bar=()=>document.documentElement.style.setProperty('--nav',nav()+'px');
let holdId=0,held=null; /* held: the verse being kept in place until the page has settled */
const hold=(el,y)=>{const id=++holdId;let ok=0,k=0;held=[el,y];const step=()=>{if(id!==holdId)return;const d=el.getBoundingClientRect().top-y;if(Math.abs(d)>1){scrollBy(0,d);ok=0}else ok++;if(ok<10&&k++<120)requestAnimationFrame(step);else held=null};step()};
const placed=()=>held&&held[0].isConnected&&held[0].matches('#verses .verse,#verses .pth')?held:(v=>v&&[v,v.getBoundingClientRect().top])(top_());
['wheel','touchstart','mousedown','keydown'].forEach(e=>addEventListener(e,x=>{if(x.target.closest?.('dialog'))return;holdId++;held=null},{passive:true}));
const top_=()=>[...document.querySelectorAll('#verses .verse')].find(v=>v.getBoundingClientRect().bottom>nav()+40);
const still=fn=>{const [v,y]=scrollY>5&&placed()||[];fn();bar();if(v)hold(v,Math.max(y,nav()+8-v.offsetHeight/2))};
const toggle=(k,on)=>still(()=>{const f=DOCS[cur.id].f;
  if(f==='tx')prefs.tx=[...hidden().filter(x=>x!==k),...(on?[]:[k])];
  else{const r=role(k),l=new Set(prefs.on);on?l.add(r):l.delete(r);
    /* a meaning needs a language, and a language needs a meaning to show; without one of the two, both are off */
    const none=g=>!g.some(x=>l.has(x));
    if(WHAT.includes(k)&&none(LANGS)&&on)l.add('me');if(LANGS.includes(k)&&on&&none(WHAT))l.add('vm');if(WHAT.includes(k)&&none(WHAT))LANGS.forEach(x=>l.delete(x));
    prefs.on=[...l];if(!origs().length&&!meant())prefs.sp='on'}
  apply();keep()});

/* the original text: a first and a second script, like the split lines */
const setOri=(pos,val)=>{const p=ori3().map(k=>k&&role(k)),r=val&&role(val),j=r?p.indexOf(r):-1;if(j>=0)p[j]=p[pos];p[pos]=r;
  const o=p.filter(Boolean),s=extra('s')[0];prefs.ot=[o[0]||'',o[1]||''];prefs.l2=o[2]?'o:'+o[2]:'';prefs.l3=s?'s:'+s:'';
  if(!origs().length&&!meant())prefs.sp='on';redraw();if($('tan')?.querySelector('.verse'))tanDraw();keep()};
const opicks=()=>{const T=fam().groups[0][1].filter(([k])=>ORT.includes(k));return [['First original','First'],['Second, below it','Second'],['Third','Third']].map(([l,a],i)=>`<label class="pick"><span>${l}</span><select data-opos="${i}" aria-label="${a} original"><option value="">None</option>${T.map(([k,x])=>`<option value="${k}">${x}</option>`).join('')}</select></label>`).join('')};
const setSplit=v=>{if(v==='off'&&!origs().length&&!meant())prefs.ot=['korig',''];prefs.sp=v;redraw();keep()};
/* the split: three languages. One that has a place already changes places with it */
const setPair=(pos,val)=>{const now=away()?['','','']:chosen3(),j=val?now.indexOf(val):-1,p=away()?now:[...prefs.two,extra('s')[0]||''];
  if(j>=0&&j!==pos){now[j]=now[pos];now[pos]=val;p.splice(0,3,...now)}else p[pos]=val;
  if(!p[0]&&!p[1]&&p[2])p.splice(0,3,p[2],'','');
  const o=extra('o');prefs.sp='on';prefs.two=[p[0],p[1]];prefs.l3=p[2]?'s:'+p[2]:'';prefs.l2=o[0]?'o:'+o[0]:'';
  /* None for all: the meaning stands alone, so it is turned on */
  if(!p.some(Boolean)&&!origs().length&&!meant()&&all().includes('me'))prefs.on=[...new Set([...prefs.on,'vm',LANGS.find(k=>prefs.on.includes(k))||'me'])];
  redraw();keep()};
const oname=k=>({orig:DOCS[cur.id].f==='sk'?OWN.dev:OWN.tam,korig:OWN.kan,ata:OWN.tam,akn:OWN.kan,pta:OWN.tam,pkn:OWN.kan,aen:'English',pen:'English'})[k]+(DOCS[cur.id].f==='sk'||/orig/.test(k)?'':k[0]==='a'?', acharya.org':', prapatti.com');
const picks=()=>['First language','Second, below it','Third'].map((l,i)=>`<label class="pick"><span>${l}</span><select data-pos="${i}" aria-label="${['First','Second','Third'][i]} language"><option value="">None</option>${splits().map(k=>`<option value="${k}">${OWN[k]}</option>`).join('')}</select></label>`).join('');

/* ---- pages ---- */
let cur={id:'',n:0,list:[],whole:false},trail=[];
/* ---- all the parts on one page (prefs.whole). Each part is a section that is filled when it comes near, so that a long text opens as
   quickly as one part; a text of up to 600 verses is filled at once. cur.n and cur.list are always the part being read, so
   bookmarks, lists, meanings and print work as they do with one part on the page. The ids of the verses carry the part: p3i5 */
const asked=id=>prefs.whole==='on'&&DOCS[id].parts.length>1&&!isMix(id);
const pre=(n=cur.n)=>cur.whole?`p${n}i`:'i',idx=v=>+v.id.replace(/^.*i/,'');
const EDGE=1500,size=d=>d.parts.reduce((a,p)=>a+p[1],0),secOf=n=>document.querySelector(`#verses>.pt[data-n="${n}"]`);let near=null;
const listen=(d,n)=>d.rec?`<a class="vid" title="Recitation with the words, Brahmasri Srirama Ghanapatigal, on YouTube" href="https://www.youtube.com/watch?v=${esc(d.rec[n-1])}" target="_blank" rel="noopener">▶ Listen to ${esc(partName(d,n).toLowerCase())}</a>`:'';
const partHead=(d,n,data)=>d.epic?`${data.name} · ${d.parts[n-1][0]}`:d.f==='sk'&&data.name&&d.unit==='Sarga'?`${data.name} · ${num(d.first+n-1,0x966).length?partName(d,n):''}`:d.parts.length>1?d.parts[n-1][0]:d.title;
const vopts=d=>cur.list.map((x,i)=>x.html===undefined?`<option value="~${i}">${esc(x.name)}</option>`:x.k?`<option value="${esc(x.k)}">${esc(x.opt?x.opt:d.f!=='sk'&&/^T/.test(x.k)?'Taniyan '+x.k.slice(1):!x.of?x.k:x.of.startsWith(x.k+' ')?x.of:`${x.k} · ${x.of}`)}</option>`:'').join('');
/* the part being read is now n */
const setPart=n=>{const id=cur.id,d=DOCS[id],data=DATA[`${id}/${n}`];if(!cur.whole||n===cur.n||!data)return;cur={...cur,n,list:items(id,n,data)};
  $('part').value=n;$('verse').innerHTML=vopts(d);$('prev').disabled=n<2;$('next').disabled=n>=d.parts.length;document.title=partName(d,n)+' · '+short(id);document.body.dataset.at=`${id}/${n}`;history.replaceState(null,'',`#${id}/${n}`)};
const follow=()=>{const s=cur.whole&&top_()?.closest('.pt');if(s)setPart(+s.dataset.n)};
const fill=async n=>{const id=cur.id,s=secOf(n),d=DOCS[id];if(!s||s.dataset.full)return;let data;
  try{data=await load(id,n)}catch{if(s.isConnected&&!s.dataset.full){s.querySelector('.pgap').innerHTML='<p>This part did not load. Check your connection.</p><button class="pill" data-again>Load it again</button>'}return}
  if(!s.isConnected||s.dataset.full)return;s.dataset.full=1;
  /* what is on the screen stays where it is when a part above it is filled */
  const v=s.getBoundingClientRect().top<nav()&&!held&&placed(),b=s.querySelector('.pgap'),c=d.parts[n-1][1];
  s.querySelector('.pth').innerHTML=`<h2>${esc(partHead(d,n,data))}</h2>${c?`<p>${c} ${d.count}</p>`:''}${listen(d,n)}`;
  b.outerHTML=draw(items(id,n,data)).replace(/ id="i(\d+)"/g,` id="p${n}i$1"`);
  dress(s,pair());paint();
  if(v){const k=v[0].getBoundingClientRect().top-v[1];if(Math.abs(k)>1)scrollBy(0,k)}};
const lay=async(d,n)=>{near?.disconnect();const w=d.parts.map(p=>p[1]||20),vh=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--vh'))||420;
  $('verses').innerHTML=d.parts.map((p,i)=>`<section class="pt" data-n="${i+1}"><div class="ttl pth" id="p${i+1}h"><h2>${esc(partName(d,i+1))}</h2></div><div class="pgap" style="height:${Math.round(w[i]*vh)}px"><p>Loading…</p></div></section>`).join('');
  if(size(d)<=600)await Promise.all(d.parts.map((_,i)=>fill(i+1)));else await fill(n)};
const watch=()=>{near?.disconnect();if(!cur.whole)return;near=new IntersectionObserver(l=>l.forEach(e=>{if(e.isIntersecting)fill(+e.target.dataset.n)}),{rootMargin:EDGE+'px 0px'});document.querySelectorAll('#verses>.pt:not([data-full])').forEach(s=>near.observe(s))};
const setWhole=v=>{if(prefs.whole===v)return;follow();const t=scrollY>5&&top_(),k=t?(cur.list[idx(t)]||{}).k||'~'+idx(t):'';prefs.whole=v;keep();apply();go(cur.id,cur.n,k,false)};
/* the part that is touched is the part being read; any other tap goes by what is at the top */
document.addEventListener('click',e=>{if(!cur.whole)return;const s=e.target.closest('#verses>.pt');if(s)setPart(+s.dataset.n);else follow();const b=e.target.closest('[data-again]');if(b)fill(+s.dataset.n)},true);
const parse=()=>{let [id,n,v]=decodeURIComponent(location.hash.slice(1)).split('/');if(!DOCS[id])id='sundarakandam';const d=DOCS[id];n=Math.min(d.parts.length,Math.max(1,parseInt(n)||dayOf(id)||1));return {id,n,v:v||''}};
const go=(id,n,v,push=true)=>{const h=`#${id}/${n}${v?'/'+v:''}`;if(location.hash===h)return route();if(push)history.pushState(null,'',h);else history.replaceState(null,'',h);route()};
const short=id=>{const w=Object.values(WORKS).find(w=>w.docs.some(x=>x[0]===id));return w?w.en:DOCS[id].title};
const partName=(d,n)=>{const p=d.parts[n-1];return d.f==='sk'&&d.unit==='Sarga'&&d.first?`Sarga ${d.first+n-1}`:p[0]};
/* d2.1 is the heading of decad 2.1: the heading just before pasuram 2.1.1 */
const place=v=>{if(v[0]==='d'){let i=cur.list.findIndex(x=>x.k===v.slice(1)+'.1');if(i>0&&cur.list[i-1].html===undefined)i--;return i>=0&&$(pre()+i)}const i=v[0]==='~'?+v.slice(1):cur.list.findIndex(x=>x.k===v);return i>=0&&$(pre()+i)};
const NOTE='<p><b>The numbers beside each pāsuram.</b> Naalaayiram: its number in the 4,000. acharya.org names the tens in words and prints only the last figure; it prints no number in the two madals and Thiruvezhukootrirukkai. prapatti.com counts Thiruppallaandu as 1.1, so its Periyaazhvaar Thirumozhi begins at 1.2; the second number is the running count it prints in the margin. Project Madurai puts Thiruvaaymozhi (2791–3892) before Raamaanusa Nootrandhaadhi (3893–4000), and from the 7th pāsuram of Thiruvaaymozhi its printed numbers are 9 too low. Other counts: the same order without that slip (the 4th book of acharya.org also has Thiruvaaymozhi first), and the count that takes each madal as one pāsuram (3,776 in all, without the Nootrandhaadhi). All of them can be searched on the first page.</p>';
let turn=0;
const redraw=()=>{const was=playing();const [at,y]=placed()||[];
  if(cur.whole){/* only the parts near the screen are drawn again now, the others when they come near */
    follow();const d=DOCS[cur.id],on=[];document.querySelectorAll('#verses>.pt[data-full]').forEach(s=>{const n=+s.dataset.n,r=s.getBoundingClientRect(),h=s.querySelector('.pth').outerHTML,data=DATA[`${cur.id}/${n}`],few=size(d)<=600;
      if(few||r.bottom>-EDGE&&r.top<innerHeight+EDGE)on.push([s,h+draw(items(cur.id,n,data)).replace(/ id="i(\d+)"/g,` id="p${n}i$1"`)]);else{on.push([s,`${h}<div class="pgap" style="height:${Math.round(r.height)}px"><p>Loading…</p></div>`]);delete s.dataset.full}});
    on.forEach(([s,h])=>s.innerHTML=h);cur.list=items(cur.id,cur.n,DATA[`${cur.id}/${cur.n}`]);apply();watch();if(was)resume(was);if(at&&scrollY>5&&$(at.id))hold($(at.id),y);return}
  const tall=[...document.querySelectorAll('#verses .verse')].map(v=>[v.id,v.offsetHeight]);cur.list=items(cur.id,cur.n,DATA[`${cur.id}/${cur.n}`]);const open=[...document.querySelectorAll('.stp[open]')].map(e=>e.dataset.src);$('verses').innerHTML=draw(cur.list);tall.forEach(([i,h])=>{const v=$(i);if(v)v.style.containIntrinsicSize=`auto ${h}px`});document.querySelectorAll('.stp').forEach(e=>e.open=open.includes(e.dataset.src));apply();if(was)resume(was);if(at&&scrollY>5)hold($(at.id),y)};
/* upanyasams and written meanings elsewhere, closed until tapped */
const more_=l=>{if(!l)return'';const is=(...k)=>l.filter(x=>k.includes(x[0])),S=[['Recitation',is('Recitation')],['Upanyasam',is('Video','Videos')],['Written meanings',is('PDF','Page')],['Text',is('Text')]].filter(x=>x[1].length),plain=S.every(x=>/^[UW]/.test(x[0])),ul=(h,a)=>a.length?`<h3>${h}</h3><ul>${a.map(([t,w,by,lang,u])=>`<li><a href="${esc(u)}" target="_blank" rel="noopener">${esc(w)}</a><span class="src">${esc([by,lang,t==='Page'||t==='Text'?'':t==='PDF'?t:t==='Recitation'?'Video on YouTube':t+' on YouTube'].filter(Boolean).join(' · '))}</span></li>`).join('')}</ul>`:'';
  return `<details class="upl"><summary>${plain?'Upanyasam and meanings':S.map((x,i)=>i?x[0].toLowerCase():x[0]).join(', ')}<span>${l.length}</span></summary>${S.map(x=>ul(...x)).join('')}</details>`};
/* the versions of this text (acharya.org, prapatti.com, word meanings), beside its title; a switch keeps the pasuram.
   The word-meaning page of Periya Thirumozhi has a part for each decad, the other two a part for each paththu */
const versions=()=>{const w=Object.values(WORKS).find(w=>w.docs.some(x=>x[0]===cur.id));return w&&w.docs.length>1?w.docs:[]};
/* where the text is from: a switch of two; the page with the meaning of every word stands apart from it */
const verSeg=()=>{const v=versions().filter(x=>DOCS[x[0]].f==='nl');return v.length>1?`<div class="sw" role="group" aria-label="Text from">${v.map(([i,l])=>`<button data-ver="${esc(i)}" aria-pressed="${i===cur.id}">${esc(l)}</button>`).join('')}</div>`:''};
/* the choices made most often, in the bar too: three originals, three languages of the split and how far its words are split, then the meaning. The same as in Text options, which has them all */
const LENS=['3','4','5','6','8'],LONGEX={3:'ಚತುಷ್-ಕಲಶ್-ಚತುರ್-ಲೇಖಶ್, ವಿವೃತ್ತ-ವಿಧ್ವಸ್ತ-ವಿಶಾಲ-ಲೋಚನಾ',4:'ಚತುಷ್ಕಲಶ್-ಚತುರ್ಲೇಖಶ್, ವಿವೃತ್ತ-ವಿಧ್ವಸ್ತ-ವಿಶಾಲ-ಲೋಚನಾ',5:'ಕಥಾದರ್ಪ-ಕ್ಷುಭ್ಯತ್ಕಥಕ, ವಿವೃತ್ತ-ವಿಧ್ವಸ್ತ-ವಿಶಾಲ-ಲೋಚನಾ',6:'ಚತುಷ್ಕಲಶ್-ಚತುರ್ಲೇಖಶ್, ವಿವೃತ್ತವಿಧ್ವಸ್ತ-ವಿಶಾಲಲೋಚನಾ',8:'ಚತುಷ್ಕಲಶ್ಚತುರ್ಲೇಖಶ್, ವಿವೃತ್ತವಿಧ್ವಸ್ತ-ವಿಶಾಲಲೋಚನಾ'};
const quick=d=>{if(prefs.qk==='off'||d.f==='tx')return'';const q=(l,at,o)=>`<label class="qk"><span>${l}</span><select ${at}>${o.map(([v,t])=>`<option value="${v}">${t}</option>`).join('')}</select></label>`,L=splits().map(k=>[k,OWN[k]]),mean=cur.list.some(x=>/class="m[ek]"/.test(x.html||''))?all().filter(k=>LANGS.includes(k)):[];
  const three=(l,at,o)=>[0,1,2].map(i=>q(`${l} ${i+1}`,`data-${at}="${i}"`,[['','None'],...o])).join(''),O=oall().map(k=>[k,oname(k)]),
    /* where the next one stands: shown only while there is more than one to place (apply) */
    place=(l,k,t)=>q(l,`data-qp="${k}" title="${t}"`,[['line','Each line'],['verse','Whole verse']]);
  return(O.length?`<div class="qg" role="group" aria-label="Original text">${three('Original','opos',O)}${place('2, 3 below','olow','Where the second and third original stand')}</div>`:'')+
    (L.length?`<div class="qg" role="group" aria-label="Split for chanting">${three('Split','pos',L)}${place('2, 3 below','low','Where the second and third language of the split stand')}${O.length?place('Below original','slow','Where the split stands'):''}${q('How far','data-qs',learns(d)?[['off','Full learn'],['a','Full chant'],['c','As printed'],['long','Long words'],['mid','Middle way']]:[['full','Full'],['mid','Middle way']])}${learns(d)?q('Longer than','data-qp="len" title="Long words only: cut a word that has more syllables than this"',LENS.map(n=>[n,n+' syllables']))+q('Written as','data-qp="lb" title="Long words only: how the letters are written where a word is cut"',[['a','Full chant'],['off','Full learn'],['c','As printed']]):''}${learns(d)?q('Joined words','data-qp="jo" title="The words joined by a hyphen, said in one go"',[['off','Plain'],['on','Green']]):''}</div>`:'')+
    (L.length&&all().includes('kan')?`<div class="qg" role="group" aria-label="Letters">${q('Joined ರ್ (r)','data-qp="ra" title="Joined consonants: as usual, or written apart"',[['std','Usual'],['easy','ರ್ apart'],['all','All apart']])}${['tv','nl'].includes(d.f)||d.col?'':q('ಒತ್ತಕ್ಷರ in English','data-qp="ox" title="Words with many ottaksharas, with the whole word in English under them"',[['off','Hide'],['3','3 joined'],['row','2 in a row'],['two','2 anywhere']])}${learns(d)&&all().includes('simp')?q('Visarga in English','data-qp="vh" title="The visarga in the English lines: as h, or with its sign"',[['h','h: namaha'],['c',': nama:']]):''}${q('English letters','data-ql title="The sound of the letters you chose, in small English"',[['on','Show'],['off','Hide']])}</div>`:'')+
    (mean.length?q('Meaning','data-qm',[['','Off'],...mean.map(k=>[k,k==='me'?'English':'ಕನ್ನಡ']),...(mean.length>1?[['me,mk','Both']]:[])]):'')};
const setMean=v=>still(()=>{const l=v?v.split(','):[];prefs.on=[...prefs.on.filter(k=>!LANGS.includes(k)),...l];if(l.length&&!WHAT.some(k=>prefs.on.includes(k)))prefs.on.push('vm');if(!origs().length&&!meant())prefs.sp='on';apply();keep()});
/* one line under the bar, always on the screen: the version, one part or all, and the meanings */
const tools=()=>{const d=DOCS[cur.id],w=versions().find(x=>DOCS[x[0]].f==='tv'),many=d.parts.length>1&&!isMix(cur.id),t=$('tools'),Q=quick(d),l=[verSeg(),
    w?`<button class="tbn" data-ver="${esc(w[0])}" aria-pressed="${w[0]===cur.id}" title="Each word with its meaning">Word by word</button>`:'',
    many?`<button class="tbn" data-whl="${prefs.whole==='on'?'off':'on'}" data-tog aria-pressed="${prefs.whole==='on'}" title="${esc(plural(d))} on one page">All ${esc(plural(d).toLowerCase())}</button>`:'',
    d.f==='tx'?'':'<button class="tbn" data-allm title="The meanings alone, to save or print">Meaning document</button>'];
  t.hidden=!Q&&!l.slice(0,3).some(Boolean);t.innerHTML=Q+l.join('');return t.hidden};
const toVersion=id=>{if(id===cur.id)return;const v=top_(),x=v&&scrollY>5&&cur.list[idx(v)],a=DOCS[cur.id],b=DOCS[id];let k=x?x.k||(cur.list[idx(v)+1]||{}).k||'':'',n=cur.n;
  const w=Object.keys(WORKS).find(i=>WORKS[i].docs.some(d=>d[0]===id)),dec=typeof PRAB!=='undefined'&&PRAB[w]?PRAB[w].dec:[];
  if(typeof PRAB!=='undefined'&&PRAB[w])store.set('ct-prab',(/\.\w+$/.exec(id)||[id])[0]);
  if(a.parts.length!==b.parts.length){const at=k&&dec.findIndex(d=>k.startsWith(d[0]+'.'));
    if(k&&at>=0)n=b.f==='tv'?at+1:dec[at][4];else n=a.f==='tv'&&dec[n-1]?(k=dec[n-1][0]+'.1',dec[n-1][4]):b.f==='tv'&&dec.length?dec.findIndex(d=>d[4]===n)+1:1}
  go(id,Math.min(n,b.parts.length),k)};
/* the taniyans to say first, at the top of every prabandham: the common ones of the kalai chosen, one's own acharya's, then those of the work.
   They follow the choice of lines of the open text; the printed Tamil, Devanagari and split lines have other names in the other kinds of text */
const TAN='divya-prabandham-arambham',KALS=[['vad','Vadakalai',2],['ten','Thenkalai',1]],SAME=[['dev','tam']];
const tanBox=()=>(inPrab(workOf(cur.id))||isShort(cur.id))&&DOCS[TAN]?'<details class="tan" id="tan"><summary>Taniyans first</summary><div class="tb"></div></details>':'';
const tanRule=()=>{const t=$('tan');if(!t)return'';const off=rule().map(s=>s.slice(1)).flatMap(k=>SAME.find(g=>g.includes(k))||[k]),a=all();
  for(const k of['vib','kvib','iast'])if(!a.includes(k))off.push(k);if(!a.includes('dev')&&!a.includes('tam'))off.push('dev','tam');
  return [...new Set(off)].map(k=>`#tan .verse .${k}`).join(',')+'{display:none}'};
const tanDraw=async()=>{const t=$('tan');if(!t)return;const box=t.querySelector('.tb'),kal=KALS.find(k=>k[0]===store.get('ct-kalai','vad'))||KALS[0],sh=isShort(cur.id),w=workOf(sh?shortDocs(cur.id)[0]:cur.id),nlOf=w=>WORKS[w].docs.map(d=>d[0]).filter(i=>DOCS[i].f==='nl'),docs=nlOf(w),pal=sh&&workOf(shortDocs(cur.id)[1]);
  /* neither source prints any for the two Thaandagams; koyil.org gives the first two of Periya Thirumozhi for Thirunedundhaandagam */
  const own=docs.find(i=>i===(sh?shortDocs(cur.id)[0]:cur.id))||docs[0],pd=pal&&(nlOf(pal).find(i=>i===shortDocs(cur.id)[1])||nlOf(pal)[0]),none=/dhaandagam$/.test(w),from=none?'periya-thirumozhi'+/\.\w+$/.exec(own)[0]:own;
  let a,b,c;try{[a,b,c]=await Promise.all([load(TAN,kal[2]),load(from,1),pd&&load(pd,1)])}catch{box.innerHTML='<p>The taniyans did not load. Check your connection, then open this again.</p>';return}
  if($('tan')!==t)return;
  const cut=a.verses.findIndex(v=>String(v.vn)==='6'),com=texts_(TAN,kal[2],{...a,verses:a.verses.slice(0,cut).map(v=>({...v,h:''}))}),mine=texts_(from,1,b).filter(x=>x.html!==undefined&&(none?/^T[12]$/:/^T/).test(x.k));
  const put=l=>draw(l).replace(/ id="i\d+"/g,'').replace(/<button class="mark"[\s\S]*?<\/button>/g,'').split(more).join('').replace(/<div class="num">[\s\S]*?<\/div>/g,(m,i)=>'<div class="num"></div>');
  box.innerHTML=`<div class="verp" role="group" aria-label="Common taniyans"><span>Common taniyans</span>${KALS.map(([k,l])=>`<button class="pill" data-kal="${k}" aria-pressed="${k===kal[0]}">${l}</button>`).join('')}</div><h3>1. Common taniyans</h3>${put(com)}<h3>2. The taniyan of your own acharya</h3>${c?`<h3>3. Taniyans of ${esc(WORKS[pal].en)}</h3>${put(texts_(pd,1,c).filter(x=>x.html!==undefined&&/^T/.test(x.k)))}`:''}<h3>${c?4:3}. Taniyans of ${esc(WORKS[w].en)}</h3>${none?`<p class="tn">These two are also said before Periya Thirumozhi. ${w==='thirunedundhaandagam'?'koyil.org gives them for this work.':'No book used here prints taniyans for this work; koyil.org gives these for Thirunedundhaandagam.'} Follow your acharya and elders.</p>`:''}${put(mine)}${w==='naachchiyaar-thirumozhi'&&kal[0]==='ten'&&typeof TAN2!=='undefined'?TAN2.note+put(texts_(from,1,{...b,items:[TAN2.item(/acharya$/.test(from))]})):''}<button class="pill" data-tanx>Close the taniyans</button>`;
  apply()};
document.addEventListener('toggle',e=>{if(e.target.id==='tan'&&e.target.open&&!e.target.querySelector('.verse'))tanDraw()},true);
document.addEventListener('click',e=>{const k=e.target.closest('[data-kal]');if(k){store.set('ct-kalai',k.dataset.kal);tanDraw()}
  else if(e.target.closest('[data-tanx]')){const t=$('tan');t.open=false;scrollTo(0,0)}});
const WAYS2=[['off','One at a time'],['on','All together']],wholeSeg=()=>WAYS2.map(([v,l])=>`<button class="pill" data-whl="${v}" aria-pressed="${prefs.whole===v}">${l}</button>`).join('');
const PL={Sarga:'Sargas',Adhyaya:'Adhyayas',Chapter:'Chapters',Anuvaka:'Anuvakas',Dashaka:'Dashakas',Decad:'Decads',Paththu:'Paththus'},plural=d=>PL[d.unit]||'Parts';
async function route(){
  const {id,n,v}=parse(),d=DOCS[id],my=++turn,whole=asked(id);
  if(whole&&cur.whole&&id===cur.id){try{await fill(n)}catch{}if(my!==turn)return;setPart(n)}
  else if(id!==cur.id||n!==cur.n||whole!==cur.whole){
    let data;try{data=await load(id,n)}catch{if(my===turn)$('verses').innerHTML='<p>This part did not load. Check your connection, then choose it again.</p>';return}
    if(my!==turn)return;
    const fresh=id!==cur.id;near?.disconnect();cur={id,n,whole,list:[]};cur.list=items(id,n,data);
    if(fresh)shell(d);
    $('part').value=n;
    if(whole){await lay(d,n);if(my!==turn)return}else $('verses').innerHTML=draw(cur.list);
    const nm=whole?short(id):partHead(d,n,data);
    const c=whole?size(d).toLocaleString('en'):d.parts[n-1][1];
    $('ttl').innerHTML=`<h2>${esc(nm)}</h2><p>${[whole?'All together':d.parts.length>1?esc(d.title):'',c&&c!=='0'?`${c} ${d.count}`:'',esc(d.sub.replace(/ · (?:acharya\.org|prapatti\.com) text(?: · [\d,]+ pāsurams)?/,''))].filter(Boolean).join(' · ')}</p>${tools()?meanRow():''}${isShort(id)?`<p><a href="#${shortDocs(id)[0]}">Whole Thiruppaavai, all 30 verses</a></p>`:''}${anadh()}${tanBox()}${whole?'':listen(d,n)}${more_(d.links)}`;
    const opts=vopts(d);
    $('verse').innerHTML=opts;$('verse').hidden=!opts;
    const step=(m,l)=>m<1||m>d.parts.length?'<span></span>':`<button class="pill" data-go="${m}">${l==='<'?'‹ ':''}${esc(partName(d,m))}${l==='>'?' ›':''}</button>`;
    $('ends').innerHTML=d.parts.length>1?step(n-1,'<')+step(n+1,'>'):'';$('ends').hidden=whole||d.parts.length<2;
    const I=data.info;$('about').innerHTML=(inPrab(workOf(id))?NOTE:'')+(I.note?`<p>${I.note}</p>`:'')+I.foot;
    secs();$('prev').disabled=n<2;$('next').disabled=n>=d.parts.length;
    document.title=(d.parts.length>1?partName(d,n)+' · ':'')+short(id);
    document.body.dataset.at=`${id}/${n}`;
    if(n<d.parts.length)setTimeout(()=>load(id,n+1).catch(()=>{}),800);
  }
  apply();bar();
  const el=v&&place(v)||whole&&n>1&&$(`p${n}h`);if(el&&!v){$('verse').selectedIndex=0;hold(el,nav()+6)}else if(el){$('verse').value=v;hold(el,nav()+6)}else{holdId++;held=null;scrollTo(0,0);$('verse').selectedIndex=0}
  if(whole)watch();
  mark();
}
/* what is chosen now, under the heading of each section: the pressed buttons, ticks and lists in it */
const sums=()=>document.querySelectorAll('#disp details').forEach(d=>{const l=[];if(d.dataset.sec==='prof'){d.querySelector('summary small').textContent=PROFILES.sum();return}
  d.querySelectorAll('select,input:checked,[aria-pressed=true],#fs,#pc').forEach(e=>{if(e.closest('[hidden]')||e.closest('details')!==d||/^(sp|slow|olow|low|qk):/.test(e.dataset.set))return;
    let t=(e.matches('select')?e.value&&e.selectedOptions[0]?.textContent:(e.closest('label')||e).textContent)||'';
    if(/^(Show|Hide)$/.test(t)){t=t==='Show'?e.parentElement.previousElementSibling?.textContent||'':''}t=e.dataset.lv?e.dataset.lv.startsWith('rt')?{n:'n l',cap:'N L',dot:'ṇ ḷ'}[LETTERS.lv(prefs,'rt')]:e.dataset.lv.startsWith('rr')?LETTERS.rra(prefs):LETTERS.lv(prefs,e.dataset.lv.slice(0,2)):t.trim().split(' · ')[0];if(t&&t!=='None')l.push(t)});
  const m=d.dataset.sec==='orig'&&DOCS[cur.id].f!=='tx'&&!origs().length||d.dataset.sec==='mean'&&!d.querySelector('[data-k=me]:checked,[data-k=mk]:checked,[data-k=bme]:checked,[data-k=bmk]:checked')||d.dataset.sec==='split'&&!pair().some(Boolean);d.querySelector('summary small').textContent=d.dataset.sec==='letters'?LETTERS.sum(prefs,['tv','nl'].includes(DOCS[cur.id].f)||DOCS[cur.id].col):m||!l.length?'Off':l.join(' · ')});
/* the sections of Display that are open, until the page is closed */
const opened=new Set();
$('disp').addEventListener('toggle',e=>{const d=e.target;if(d.dataset?.sec&&d.isConnected)opened[d.open?'add':'delete'](d.dataset.sec)},true);
function shell(d){
  $('name').textContent=short(cur.id);
  const many=d.parts.length>1;
  ['part','prev','next'].forEach(i=>$(i).hidden=!many);
  $('part').innerHTML=d.parts.map((p,i)=>`<option value="${i+1}">${esc(partName(d,i+1))}</option>`).join('');
  const F=fam(),split=d.f!=='tx',tamil=d.f==='tv'||d.f==='nl'||d.col;
  const set=(k,o)=>`<div class="seg">${o.map(([v,l])=>`<button class="pill" data-set="${k}:${v}">${l}</button>`).join('')}</div>`;
  const SPLIT=learns(d)?set('way',[['off','Full learn'],['a','Full chant'],['c','Full chant, as printed'],['long','Long words only'],['mid','Middle way']]):set('split',[['full','Full split'],['mid','Middle way']]);
  const h4=(t,x)=>`<h4>${t}</h4>${x}`;
  const WAYS=`<h4>Sounds said in more than one way</h4><div class="seg one"><button class="pill" data-asis>Keep as in the original: ಶಿ, ಟ್ರಿ, ನ್ರಿ</button></div>${set('v1',[['both','ಶಿ(ಸಿ)'],['a','ಶಿ · shi'],['b','ಸಿ · si']])}${set('v2',[['both','ಟ್ರಿ(ತ್ತಿ)'],['a','ಟ್ರಿ · tri'],['b','ತ್ತಿ · tthi']])}${set('v3',[['both','ನ್ರಿ(ನ್ಡ್ರಿ)'],['a','ನ್ರಿ · nri'],['b','ನ್ಡ್ರಿ · ndri'],['c','ನ್ನಿ · nni']])}<p>For the split lines. Keep as in the original: the sounds as they are printed, with no other way beside them. To choose each sound by itself, use the three rows: the first button shows both, the second sound in small letters: say one of the two, never both. The others write only that sound. ನ್ನಿ is as in everyday Tamil: ಒನ್ನು for ಒನ್ರು, and one ನ after a long vowel, ಮೂನು for ಮೂನ್ರು. Follow your teacher.</p>`;
  const some_=splits().length,ticks=(g,o)=>(F.groups.find(x=>x[0]===g)||[0,[]])[1].filter(([k])=>!(k in SPLITS)&&(!o||o.includes(k))).map(([k,t])=>`<label class="ck"><input type="checkbox" data-k="${k}">${t}</label>`).join('');
  /* every choice is here, in the same sections in every text; a section or heading is left out where the text has nothing for it */
  const some=(t,x,n='')=>x&&h4(t,x+(n&&`<p>${n}</p>`));
  const part=(id,t,...x)=>{const b=x.filter(Boolean).join('');return b&&`<details data-sec="${id}"${opened.has(id)?' open':''}><summary><span>${t}</span><small></small></summary><div class="dsb">${b}</div></details>`};
  const group=(h,x)=>x.trim()&&`<h3 class="dg">${h}</h3>${x}`;
  $('disp').innerHTML=`<div class="dh1"><b>Text options</b><button class="pill" data-close>Done</button></div><div class="dp"><p>Tap a heading to open it. These choices stay the same in every text.</p>
${group('What you see',`${some_?part('split','Split text for chanting',set('sp',[['on','Show'],['off','Hide']]),d.f==='nl'?h4('Words and letters from',verSeg()+'<p>The same switch as at the top of the page. acharya.org: its own words and breaks. prapatti.com: its own letters, cut where acharya.org starts a new word. The lines end where the prapatti.com print ends them.</p>'):'',h4('Languages',`<div class="seg two">${picks()}</div><p>The same choices are in the bar at the top. None for all shows the meaning alone.</p>`),h4('Second and third come below',set('low',[['line','Each line'],['verse','The whole verse']])+'<p>Each line: a line, then the same line in the others. The whole verse: all its lines first, then all of them in the next.</p>'),
  h4('Split text comes below the original',set('slow',[['line','Each line'],['verse','The whole verse']])+'<p>Each line: a line of the original, then the same line split for chanting. The whole verse: all of the original first, then all of the split. The compact print always has the whole verse.</p>')):''}
${d.bh?part('orig','Words',ticks('Text'))+part('mean','Meaning',ticks('Meaning')):d.f==='tx'?part('orig','Original text',ticks('Text')):part('orig','Original text',`<div class="seg two one">${opicks()}</div><p>The text as printed, above the split text. None for all: no original.${d.f==='nl'?' acharya.org prints no Kannada: the generated one is made here from its English letters, with ೞ for ழ and ಱ for ற.':''}</p>`,h4('Second and third come below',set('olow',[['line','Each line'],['verse','The whole verse']])))}
${d.f==='tx'?'':part('mean','Meaning',h4('Language of the meaning',ticks('Meaning',LANGS)),h4('How much',ticks('Meaning',KINDS)),h4('Inner meaning',ticks('Meaning',INNER)+'<p>Written by AI, not checked by a scholar. So far for the Divya Prabandham, the Dhanur Masam texts, the stotras of the acharyas and the Bhagavad Gita, where a commentary was found (from pravachanam for Thiruppaavai 1, 2, 3 and 5). From pravachanam: what the speaker says, in short, with the source below. The videos are under Upanyasam at each pāsuram.</p>'),'<p>Tick one or more of each. Word by word and line by line are written by AI, not checked by a scholar, for the 4,000 and for the Sanskrit, Awadhi and Vedic texts (the Vedic ones are a literal translation, without a commentary); everywhere else you see the meaning of the whole verse.</p>',d.f==='tv'?some('To hear and read more',ticks('Understand')):'',typeof TALKS!=='undefined'&&TALKS[workOf(cur.id)]?h4('Upanyasam videos in the text',set('tk',[['on','Show'],['off','Hide']])+'<p>Upanyasams on the pāsurams, played on this page by YouTube.</p>'):'',h4('The meanings by themselves','<button class="pill" data-allm>Make a meaning document</button><p>All the verses, to save as a PDF, print or copy. Choose there what to include: whole verse, word by word, line by line, inner meaning, or a summary by chapter. It begins with what is ticked above.</p>'))}
${many&&!isMix(cur.id)?part('parts',plural(d)+' on the page',`<div class="seg">${wholeSeg()}</div><p>All together: the whole text on one page, one part after the other. Choose a part or a verse in the bar at the top to go to it.</p>`):''}
${cur.id===DAY||cur.id===SK?part('day','Before and after each sarga','<p>Line that names the sarga</p>'+set('sl',[['off','Nothing'],['on','Before and after']])+'<p>Before: <span lang="kn">ಶ್ರೀಮದ್ವಾಲ್ಮೀಕೀಯರಾಮಾಯಣೇ ಸುಂದರಕಾಂಡಂ, ಅಥ ಪ್ರಥಮಃ ಸರ್ಗಃ</span>. After: <span lang="kn">ಇತ್ಯಾರ್ಷೇ ಶ್ರೀಮದ್ರಾಮಾಯಣೇ ವಾಲ್ಮೀಕೀಯೇ ಆದಿಕಾವ್ಯೇ ಸುಂದರಕಾಂಡೇ ಪ್ರಥಮಃ ಸರ್ಗಃ</span>, with the number of each sarga. The line before is also said ahead of the first verse of the next sarga. As said in the <a href="https://www.youtube.com/watch?v=cC7xT5YzerM" target="_blank" rel="noopener">recitation of Brahmasri Srirama Ghanapatigal</a> linked at each sarga. We have not found it in a Srivaishnava source: ask your acharya.</p>'+(cur.id===DAY?'<p>Shlokas to close the reading of the day</p>'+set('aft',[['off','Nothing'],['on','Two shlokas']])+'<p><span lang="kn">ಆಪದಾಮಪಹರ್ತಾರಂ…</span> and <span lang="kn">ಧರ್ಮಾತ್ಮಾ ಸತ್ಯಸಂಧಶ್ಚ…</span>, the opening shlokas 28 and 29, said again once, after the first verse of the next sarga. Not on day 41, which ends with sarga 68. Saying them again after a sarga is the way of <a href="https://saranaagathi-margam.org/sampoorna-navaaham-paarayanam-and-sundara-kandam-parayanamdetails.html" target="_blank" rel="noopener">Saranaagathi Margam</a>, a general guide. We have not found it in a Srivaishnava source: ask your acharya.</p>':'')):''}
`)}
${group('How the words are written',`${part('words','Splitting the words',...some_?[split?h4('How far',SPLIT+(d.f==='sk'&&!tamil&&!d.words?'<p>Full learn: every word apart, also inside long words: ಆಪಮ್-ಆಪಾಮ್-ಅಪಃ, ಚತುಷ್-ಕಲಶ್. Full chant: the same breaks, written the way they are said: ಆಪ-ಮಾಪಾ-ಮಪಃ. As printed: ಸ್ ಶ್ ಷ್ stay with the letter written under them too: ಚತು-ಷ್ಕಲ, ವಿನೀತ-ಶ್ಚ; ರ್ and the others stay with their own word: ದದರ್ಶತುರ್-ಮೃಗ. Long words only: short words whole, long ones cut where a word ends: ಚತುಷ್ಕಲಶ್-ಚತುರ್ಲೇಖಶ್. Middle way: joined where the sound changes: ಚತುಷ್ಕಲಶ್, ವಿನೀತಶ್ಚ.':'<p>Full split: every word apart. Middle way: words joined by sandhi stay together.')+(tamil?' In both, a green word after a hyphen is said together with the word before it. In the Full split of the acharya.org version, violet shows where a u drops, with the whole word as it is said in parentheses.':'')+'</p>'):'',
  learns(d)&&split?`<div class="lw">${h4('Long words only: cut words longer than',set('len',LENS.map(n=>[n,n+' syllables']))+'<p>Example, written as in Full learn: <span class="lwx" lang="kn"></span>. A letter with its vowel is one syllable: ವಿ·ನೀ·ತ·ಶ್ಚ is 4. The number is a guide: a part is longer where no word ends in it, and no cut leaves one syllable alone.</p>')}${h4('Long words only: written as in',set('lb',[['a','Full chant: ಸಾಂತ್ವ-ಮಿದಂ'],['off','Full learn: ಸಾಂತ್ವಮ್-ಇದಂ'],['c','As printed: ಚತುಷ್ಕಲ-ಶ್ಚತುರ್ಲೇಖಶ್']])+'<p>The cuts stay in the same places; only the letters at each cut change.</p>')}</div>`:'',
  d.f==='sk'&&!tamil&&!d.words?h4('Where a vowel is merged',set('brs',[['new','Keep whole: ವೇದಾಂತಾಚಾರ್ಯ'],['old','Break: ವೇದಾಂತಾ-ಚಾರ್ಯ']])+'<p>Keep whole: every piece is a real word. Break: the splits as they were before. Full chant and Long words only always keep them whole.</p>'):'',
  learns(d)&&split?h4('What is said together',set('jo',[['off','Plain'],['on','Green box']])+'<p>Green box: the words and parts joined by a hyphen stand in one box: <span class="tg">ಆಪ-ಮಾಪಾ-ಮಪಃ</span> ಸರ್ವಾಃ. Say each box in one go.</p>'):'',
  d.hy?h4('Parts of one word',set('hy',[['on','Hyphen -'],['off','Space']])+'<p>Say the parts together, with no pause.</p>'):'',d.f==='tv'?h4('Break marks',set('brk',[['ac','acharya.org'],['pp','prapatti.com']])):'']:[],d.f==='sk'?some('Sandhi undone',ticks('Understand'),'The words as they are before sandhi joins them. For learning the meaning, not for chanting.')+(d.words?'':set('vs',[['plus','+ at a sandhi: ಸಹಸ್ರ + ಅಕ್ಷಃ ಸಹಸ್ರಪಾತ್'],['hy','- at every part: ಸಹಸ್ರ-ಅಕ್ಷಃ ಸಹಸ್ರ-ಪಾತ್']])+h4('Kind of sandhi',set('st',[['on','Name and colour'],['off','Only +']])+'<p><span class="sn sv1"><b>+</b></span> two vowels, <span class="sn sv2"><b>+</b></span> a visarga, <span class="sn sv3"><b>+</b></span> a consonant. Found by a program from the sounds, not checked by a scholar.</p>')):'')}
${part('sound','Letters and sounds',...some_?[d.f==='sk'&&!tamil&&!d.words?h4('Visarga (<span lang="kn">ಅಃ</span>) while chanting',set('vg',[['off','As written'],['on','Show how it is said']])+`<p>In the split text. <span class="vb" lang="kn">ಸ್</span> blue: the visarga has become this letter. <span class="vs">(hi)</span> It is written, and this is its sound: s before <span lang="kn">ಸ</span>, sh before <span lang="kn">ಶ ಷ</span>, a breath h·k before <span lang="kn">ಕ</span> and h·f before <span lang="kn">ಪ</span>, and at a pause the vowel before it again. Found by rule: for the Vedic texts above all, go by the way your acharya says it.</p>`):'',all().includes('kan')?h4('<span lang="kn">ಒತ್ತಕ್ಷರ / ಸಂಯುಕ್ತಾಕ್ಷರ</span> · <span lang="sa">संयुक्ताक्षरम्</span>',set('ra',[['std','<span>Usual: ಕರ್ಮ, ಭಕ್ತ · <span lang="sa">कर्म, भक्त</span></span>'],['easy','<span>ರ್ apart: ಕ<b class="rr">ರ್</b>\u200cಮ, ಭಕ್ತ · <span lang="sa">क<b class="rr">र्</b>\u200cम, भक्त</span></span>'],['all','<span>All apart: ಕ<b class="rr">ರ್</b>\u200cಮ, ಭಕ್\u200cತ · <span lang="sa">क<b class="rr">र्</b>\u200cम, भक्\u200cत</span></span>']])+'<p>Joined consonants. Apart is easier to read: each consonant is written where it is said, and <b class="rr">ರ್</b> is bold, in its own colour.</p>'+(tamil?'':set('ro',[['on','Original too'],['off','Original as printed']])+'<p>Whether the original text follows this choice, or stays as the book has it.</p>')):'',
  tamil?WAYS:'']:[],tamil?h4('Sound colours in the lines',set('col',[['on','Colours'],['off','Plain']])):'',some_&&all().includes('simp')?LETTERS.vowels(LETTERS.EX[tamil?'ta':'sa'])+(tamil?LETTERS.tops():''):'',d.svara?h4('Svara marks',set('sv',[['on','Show'],['off','Hide']])+'<p>The marks of the Vedic tones, over and under the letters, in the original and in the split text.</p>'):'')}
${some_&&['kan','dev'].some(k=>all().includes(k))?part('letters',LETTERS.NAME,LETTERS.panel(tamil)):''}
`)}
${group('Page and saved choices',`${part('look','Text size and page',h4('Text size',`<div class="seg"><button class="pill" data-fs="-0.1" aria-label="Smaller text">A−</button><button class="pill" data-fs="0" id="fs" aria-label="Default text size"></button><button class="pill" data-fs="0.1" aria-label="Larger text">A+</button></div>`),h4('Page',set('mode',[['auto','Auto'],['light','Light'],['dark','Dark']])),d.f==='tx'?'':h4('Quick choices in the bar at the top',set('qk',[['on','Show'],['off','Hide']])+'<p>Language, meaning and split, beside the version of the text.</p>'),veda(cur.id)?h4('On days without Veda study',set('an',[['on','Show a line'],['off','Hide']])+'<p>A line at the top of the Vedic texts on Amavasya, on three full moons of the year, and on the day before each. It does not know of eclipses, Upakarma or a death in the family.</p>'):'')}
${part('prof','Profiles',PROFILES.html())}
`)}
${some_?'<button class="pill" id="usual">Back to the usual view: ಕನ್ನಡ, English below</button>':''}</div>`;
  $('key').innerHTML=tamil?`<span class="c"><span class="zh">ಯ · zh</span> = ழ</span><span class="c"><span class="r">ರ · r</span> = ற</span><span class="c"><span class="j">-green</span> = say with the word before; the letters do not change</span>${d.f==='nl'?'<span class="c"><span class="sj">-violet</span> = the u before it drops and the two are one word: say the word in parentheses. ಮೈಯಿಟ್ಟು<span class="sj">-ಎ</span>ಯುದೋಂ<span class="uj"> (ಮೈಯಿಟ್ಟೆಯುದೋಂ)</span></span>':''}<span class="vk">ಶಿ<span class="va">(ಸಿ)</span> = say one or the other</span>${d.f==='sk'?'<span class="hk"><b>-</b> say together, no pause</span>':`<span><b>${d.f==='tv'?'<span class="ac">**</span><span class="pp">‡</span>':'**'}</b> chanted twice</span><span><b>⋆</b> end of the line</span><span class="hk"><b>-</b> say together, no pause</span>`}${d.f==='nl'?'<span>ವಾಶಲ್ (ವಾಯಿಲ್) = a second reading: say one of the two</span>':''}`:d.hy?`${d.svara?'<span class="sv"><b lang="sa">स॒</b> low · <b lang="sa">स॑</b> high · <b lang="sa">स᳚</b> high and long</span>':''}<span class="hk"><b>-</b> say together, no pause (in the split lines)</span>`:'';$('key').hidden=!tamil&&!d.hy;if(tamil)$('key').innerHTML=`<details><summary>What the colours and marks mean</summary><div class="key">${$('key').innerHTML}</div></details>`;
  const unit=d.unit.toLowerCase(),file=location.protocol==='file:';
  $('save').innerHTML=`<div class="dh1"><b>Print or save</b><button class="pill" data-close>Done</button></div><div class="dp">
<h3>How much</h3><div class="stack"><select id="scope" aria-label="How much to print">${many?`<option value="part">This ${unit}</option>`:''}<option value="all">${isShort(cur.id)?'All 30 days':'Whole text'}</option>${d.f==='tx'?'':'<option value="one">Only the verse I am reading</option>'}</select>
<select id="paper" aria-label="Paper size"><option value="A4">A4</option><option value="letter">Letter</option></select></div>
<h3>Layout</h3>${set('pr',[['normal','Normal'],['compact','Compact']])}<p>Compact: smaller text, small gaps and no heading above each block, so more fits on a page.</p>${TOC.pick()}
<p>Both use the scripts, meanings, split and text size now on the page.</p>
<div class="stack"><button class="pill solid" id="doPrint">Print, or save as PDF</button>
<p>To get a PDF, choose “Save as PDF” in the print window. On an iPhone, tap Share there, then Save to Files.</p><button class="pill" id="doHtml"${file?' hidden':''}>Download print-ready page</button><button class="pill" id="doOff"${file||window.OFFLINE?' hidden':''}>Download offline copy</button></div>
<p id="msg" role="status">The offline copy is one file with this whole text and every option. It opens in any browser without internet.</p></div>`;
}

/* ---- the last place read, for the start page ---- */
let mt;
const mark=()=>{secNow();follow();const v=top_();if(!v)return;const x=cur.list[idx(v)],d=DOCS[cur.id];if(!x)return;
  if(x.k&&document.activeElement!==$('verse'))$('verse').value=x.k;
  store.set('ct-last',{hash:`${cur.id}/${cur.n}${x.k&&scrollY>5?'/'+x.k:''}`,name:short(cur.id),at:[d.parts.length>1?partName(d,cur.n):'',x.lab||(x.k?`${d.verse||(d.f==='sk'?'Verse':'Pāsuram')} ${x.k}`:'')].filter(Boolean).join(', ')})};
addEventListener('scroll',()=>{clearTimeout(mt);mt=setTimeout(mark,250)},{passive:true});
const leave=()=>{follow();const v=top_();trail.push([cur.id,cur.n,v&&scrollY>5?cur.list[idx(v)]?.k||'':'']);$('back').hidden=false};

/* ---- bookmarks ---- */
const itemOf=k=>k[0]==='~'?cur.list[+k.slice(1)]:cur.list.find(x=>x.k===k);
const address=(k,n=cur.n)=>{const x=isMix(cur.id)&&itemOf(k);return x&&x.src?x.src.join('/'):`${cur.id}/${n}/${k}`};
/* the whole text (its id) or the part that is open (id/part) can be kept too, beside the title and in the list of bookmarks */
const wholes=()=>{const d=DOCS[cur.id];return [[cur.id,isMix(cur.id)?'Page of today':'Whole text'],...(d.parts.length>1?[[`${cur.id}/${cur.n}`,partName(d,cur.n)]]:[])]};
/* with all the parts on the page, one part is kept from the list of bookmarks */
const keepRow=()=>`<div class="verp" role="group" aria-label="Bookmark the text"><span>Bookmark</span>${wholes().map(([h,l])=>`<button class="pill" data-whole="${esc(h)}">☆ ${esc(l)}</button>`).join('')}</div>`;
const meanRow=()=>DOCS[cur.id].f==='tx'?'':'<div class="verp"><button class="pill" data-allm>Meaning document</button></div>';
const paint=()=>{const on=new Set(marks().map(m=>m[0]));document.querySelectorAll('[data-whole]').forEach(b=>{const y=on.has(b.dataset.whole);b.setAttribute('aria-pressed',String(y));b.textContent=(y?'★':'☆')+b.textContent.slice(1)});document.querySelectorAll('#verses .mark').forEach(b=>{const y=on.has(address(b.dataset.mk,+b.closest('.pt')?.dataset.n||cur.n));b.setAttribute('aria-pressed',String(y));b.textContent=y?'★':'☆'})};
/* the offline copy holds one text, so it lists only the places in that one */
const listMarks=()=>{const l=marks().filter(m=>DOCS[m[0].split('/')[0]]);$('marks').innerHTML=`<div class="dh1"><b>Bookmarks</b><button class="pill" data-close>Done</button></div><div class="dp">${keepRow()}${l.length?markList(l,'#'):'<p>No bookmarks yet. Tap ☆ beside a verse, or keep the whole text with the button above.</p>'}</div>`;paint()};
const flip=k=>{const h=address(k),src=isMix(cur.id)&&itemOf(k).src,id=src?src[0]:cur.id,n=src?src[1]:cur.n,d=DOCS[id];if(src)k=src[2];if(marks().some(m=>m[0]===h))unmark(h);else{
    const x=k[0]==='~'?null:k,ba=/^(before|after)-(\d+)\.(.+)$/.exec(k),own=ba&&`${ba[1]==='before'?'Before':'After'} sarga ${ba[2]}${ba[3]==='line'?'':', opening shloka '+ba[3]}`,at=[d.parts.length>1?partName(d,n):'',own?own:!x?`Card ${+k.slice(1)+1}`:/^T/.test(x)&&d.f!=='sk'?'Taniyan '+x.slice(1):`${d.verse||(d.f==='sk'?'Verse':'Pāsuram')} ${x}`].filter(Boolean).join(', ');
    store.set('ct-marks',[[h,short(id),at],...marks()])}
  paint()};

/* ---- print and save ---- */
let scoped=false;const msg=t=>{$('msg').textContent=t};
const sheet=async scope=>{
  const d=DOCS[cur.id],box=document.createElement('div'),here=top_();
  const ns=scope==='all'?d.parts.map((_,i)=>i+1):[cur.n];
  for(const n of ns){const data=await load(cur.id,n);let l=items(cur.id,n,data);if(scope==='one')l=[l[here?idx(here):0]];
    const p=document.createElement('div');p.className='sheet-part'+(prefs.pr==='compact'?' cp':'');
    p.innerHTML=`<div class="ttl"><h2>${esc(d.title)}</h2><p>${esc([d.parts.length>1?partName(d,n):'',d.sub].filter(Boolean).join(' · '))}</p></div>`+draw(l).replace(/ id="i\d+"/g,'');box.append(p)}
  dress(box,pair(),prefs.slow==='line'&&prefs.pr!=='compact',prefs.pr!=='compact');box.querySelectorAll('.wv,.brd').forEach(e=>e.remove());
  /* on paper the halves joined by a hyphen are one line of text */
  if(prefs.hy!=='off')box.querySelectorAll('.jn').forEach(g=>{const [a,b]=g.children;[...a.children].forEach((c,i)=>c.querySelector('p').append(...b.children[i].querySelector('p').childNodes));b.remove()});
  const off=rule();box.querySelectorAll(off.join(',')).forEach(e=>e.remove());
  box.querySelectorAll('.more,.mark,.upa,.stp,.tk,.tkp').forEach(e=>e.remove());
  if(prefs.pr==='compact')box.querySelectorAll('.lbl,.by,.num span:not(.of),.mean b,.half').forEach(e=>e.remove());
  if(prefs.pr==='compact')box.querySelectorAll('.num').forEach(e=>{const o=e.querySelector('.of'),k=((e.firstChild||{}).data||'').trim();if(k.length>3)e.parentNode.classList.add('wn');if(o)o.textContent=/ (\d+ )?(of \d+)$/.exec(' '+o.textContent)[2]});
  /* the index: the parts and the headings in them, or the verses by number where there are none. One verse needs none */
  if(scope==='one')return box;
  const L=[],P=[...box.children],sub=e=>e.textContent.replace(e.querySelector('small')?.textContent||'\0','').trim();
  P.forEach((p,i)=>{if(P.length>1){p.id='p'+i;L.push({id:p.id,t:partName(d,ns[i])})}
    p.querySelectorAll('.sh:not(.aft),.dh').forEach((h,k)=>{h.id=`p${i}h${k}`;L.push({id:h.id,t:sub(h),sub:P.length>1})})});
  if(L.length<2){L.length=0;P[0].querySelectorAll('.verse').forEach((v,k)=>{const t=(v.querySelector('.num')?.firstChild?.data||'').trim();if(/\d|[०-९೦-೯]/.test(t)){v.id='v'+k;L.push({id:v.id,t:String(cur.list.find(x=>x.k&&v.textContent&&LETTERS&&x.html!==undefined&&(/<div class="num">([^<]*)/.exec(x.html)||[])[1]?.trim()===t)?.k||t),num:1})}})}
  const w=document.createElement('div'),m=document.createElement('div');w.className='tocw';m.className='tocm';w.innerHTML=TOC.nav(L);m.append(...P);w.append(m);box.append(w);return box};
const PAGE=()=>`@page{size:${$('paper').value};margin:${prefs.pr==='compact'?'10mm':'14mm'}}`;
const file=(name,data,type)=>{const a=document.createElement('a');a.href=URL.createObjectURL(data instanceof Blob?data:new Blob([data],{type}));a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),6e4)};
const fname=(scope,ext)=>`${short(cur.id).replace(/[^\w]+/g,'-')}${scope==='all'?'':'-'+partName(DOCS[cur.id],cur.n).replace(/[^\w.]+/g,'-').replace(/^-|-$/g,'')}.${ext}`;
const b64=async u=>{const b=await (await fetch(u)).blob();return new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)})};
const styles=async()=>{let f=await (await fetch('assets/fonts.css')).text();for(const u of new Set([...f.matchAll(/url\((fonts\/[^)]+)\)/g)].map(m=>m[1])))f=f.split(`url(${u})`).join(`url(${await b64('assets/'+u)})`);return `<style>${f}</style><style>${await (await fetch('assets/app.css')).text()}</style>`};
const HEAD=t=>`<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${esc(t)}</title>`;
const jobs={
  async doPrint(scope){const n=DOCS[cur.id].parts.reduce((a,p)=>a+p[1],0);
    if(scope==='all'&&n>300&&!confirm(`The whole text is ${n.toLocaleString('en')} ${DOCS[cur.id].count}, so the PDF will be very long. To make it shorter, turn off the scripts you do not need first. Continue?`))return;
    const s=$('sheet');s.replaceChildren(await sheet(scope));let p=$('page');if(!p){p=document.createElement('style');p.id='page';document.head.append(p)}p.textContent=PAGE()+TOC.css;
    await document.fonts.ready;$('save').close();TOC.fill();window.print()},
  async doHtml(scope){msg('Preparing the page…');const b=await sheet(scope);file(fname(scope,'html'),`${HEAD(short(cur.id))}${await styles()}<style>${PAGE()}:root{--fs:${prefs.fs}}body{margin:0}@media print{body>*:not(#sheet):not(script){display:block!important}body{margin:0;padding:0;max-width:none}}${TOC.css}</style></head><body class="${document.body.className}">${b.outerHTML}<script>${TOC.js}<\/script></body></html>`,'text/html;charset=utf-8');msg('Saved. Open it and choose Print, then Save as PDF.')},
  async doOff(){msg('Preparing the offline copy…');await needSums();const id=cur.id,ids=id===DAY?DAYDOCS:isShort(id)?shortDocs(id):id===SK?[id,AFTER[0]]:[id],o={},D={},W={};
    for(const j of ids){D[j]=DOCS[j];for(let i=1;i<=DOCS[j].parts.length;i++)o[`${j}/${i}`]=await load(j,i);
      const [k,w]=Object.entries(WORKS).find(([,w])=>w.docs.some(x=>x[0]===j));W[k]={...w,docs:w.docs.filter(x=>ids.includes(x[0]))}}
    const J=x=>JSON.stringify(x).replace(/</g,'\\u003c');
    const src=async u=>(await (await fetch(u)).text()).replace(/<\/script/g,'<\\/script');
    const body=await (await fetch('read.html')).text();const part=body.slice(body.indexOf('<body>'),body.indexOf('<script'));
    file(short(id).replace(/[^\w]+/g,'-')+'-offline.html',`${HEAD(short(id))}${await styles()}</head>${part.replace(/<a class="home"[^>]*>.*?<\/a>/,'')}<script>window.OFFLINE=${J(o)};const SUMS=${J(typeof SUMS==='undefined'?{}:SUMS)};const DOCS=${J(D)};const WORKS=${J(W)};if(!location.hash)location.replace('#${id}${isShort(id)?'':'/1'}')<\/script><script>${await src('assets/common.js')}<\/script><script>${await src('assets/letters.js')}<\/script><script>${await src('assets/profiles.js')}<\/script><script>${await src('assets/meanings.js')}<\/script><script>${await src('assets/reader.js')}<\/script></body></html>`,'text/html;charset=utf-8');msg('Saved. Share this one file; it needs no internet.')}};

/* the whole-verse meanings by themselves (meanings.js). The number of a verse is the one beside it on the page */
/* All 41 days, or all 30 of the short Thiruppaavai: what is said every day comes once, before and after the sargas or verses.
   Each piece: its heading, the text, its part, the verses (all where none are named) */
const oncePlan=id=>id===DAY?[['Opening shlokas','ramayana-parayana-slokas',1],['Sankshepa Ramayanam, on day 1','sankshepa-ramayanam',1],...DOCS[SK].parts.map((_,i)=>[`Sarga ${i+1} · day ${i<54?(i>>1)+1:i-26}`,SK,i+1]),['Hanuman Chalisa','hanuman-chalisa',1],['Closing shlokas','ramayana-parayana-samapana',1]]
  :(([t,p])=>[['Opening and closing: Thiruppallaandu 1 and 2',p,1,['1','2']],['Thiruppaavai',t,1,Array.from({length:30},(_,i)=>String(i+1))]])(shortDocs(id));
/* the sarga or chapter a verse is in, for its number: 35.1. From the name of the part, for a part can stand before chapter 1 */
const chap=(d,n)=>(/^(?:Sarga|Adhyaya|Chapter|Dashaka) (\d+)(?![\d–-])/.exec(partName(d,n))||[])[1];
const vno=(x,c)=>{const k=String(x.k||'').replace(/^(?:[a-z]+|after-\d+)\.(?=\d)/,'');return c&&/^\d+(?:[–-]\d+)?$/.test(k)?`${c}.${k}`:k};
/* the summaries are long: fetched only when a document of meanings or an offline copy is made */
const needSums=()=>typeof SUMS!=='undefined'||new Promise(r=>{const s=document.createElement('script');s.src='summaries.js';s.onload=s.onerror=r;document.head.append(s)});
const meaningsOf=async(scope,say)=>{await needSums();const id=cur.id,d=DOCS[id],many=d.parts.length>1,once=isMix(id)&&scope==='all'&&oncePlan(id),ns=once?once.map((_,i)=>i+1):scope==='all'?d.parts.map((_,i)=>i+1):[cur.n],said=new Set(),out=[],T=document.createElement('template');let was=false;
  /* summaries.js: before the verse a group begins with, or at the head of part n when it is written for '#n' */
  const S=typeof SUMS!=='undefined'&&SUMS[workOf(id)],sum=k=>{for(const[a,b,t,tk,en,kn]of S?S.rows:[])if(a===k)out.push({sum:1,t:b?`${t} (${a} to ${b})`:t,tk,en,kn,by:S.by})};
  for(let i=0;i<ns.length;i+=8){if(ns.length>8)say(`Collecting the meanings: ${i} of ${ns.length} parts…`);const G=await Promise.all(ns.slice(i,i+8).map(n=>once?load(once[n-1][1],once[n-1][2]):load(id,n)));
    G.forEach((data,j)=>{const n=ns[i+j];const[oh,oi,op,ok]=once?once[n-1]:[],c=once?oi===SK&&op:chap(d,n);if(once)out.push({h:oh,top:1});else if(many)out.push({h:partName(d,n),top:1});if(!once)sum('#'+n);
      for(const x of once?[...(oi===SK&&op===1?sargaLine('before',1):[]),...items(oi,op,data).filter(x=>!ok||ok.includes(x.k)),...(oi===SK&&op===1?sargaLine('after',1):[])]:items(id,n,data)){if(x.html===undefined){if(x.name)out.push({h:x.name});continue}
        /* in a day, a verse said more than once has its meaning where it is said first; the lines that name the sarga, once too */
        const ln=/^(before|after)-\d+\.line$/.exec(x.k||''),key=ln?ln[1]:x.src&&x.src.join('/');if((isMix(id)||ln)&&key){if(said.has(key))continue;said.add(key)}else if(!once&&/^after-\d+\./.test(x.k||'')){const y=x.src.join('/');if(said.has(y))continue;said.add(y)}
        T.innerHTML=x.html;const more={},Q=(e,q)=>[...e.querySelectorAll(q)],tx=e=>e?e.textContent.replace(/\s+/g,' ').trim():'',C=T.content;
        const W_=Q(C,'.wm .row').map(r=>Q(r,'.w').map(w=>[tx(w.querySelector('.k')),tx(w.querySelector('.e')),tx(w.querySelector('.ge')),tx(w.querySelector('.gk'))]));
        if(W_.length)more.wm=[{en:W_.map(l=>l.map(w=>`${w[1]}: ${w[2]}`).join('; ')).join('\n'),kn:W_.map(l=>l.map(w=>`${w[0]}: ${w[3]}`).join('; ')).join('\n')}];
        const L_=Q(C,'.lm .row');if(L_.length)more.lm=[{en:L_.map(r=>tx(r.querySelector('.mle'))).join('\n'),kn:L_.map(r=>tx(r.querySelector('.mlk'))).join('\n')}];
        for(const k of['ia','ip']){const I=Q(C,`.${k} .in1`).map(e=>({t:tx(e.querySelector('.from>b'))==='In the light of Vishishtadvaita'?'In the light of Vishishtadvaita':'',en:tx(e.querySelector('.mle')),kn:tx(e.querySelector('.mlk')),by:Q(e,'.from').map(f=>[...f.childNodes].map(n=>n.nodeName==='BR'?'; ':n.textContent).join('').replace(/ ↗/g,'').replace('Text sources; ','Text sources: ').trim()).filter(t=>t&&t!=='In the light of Vishishtadvaita').join(' ')}));if(I.length)more[k]=I}
        C.querySelectorAll('.lbl,.ia,.ip,.upa,.tk,.mean b').forEach(e=>e.remove());
        const t=k=>[...T.content.querySelectorAll('.mean .'+k+',.mng.'+k)].map(e=>e.textContent.trim()).filter(Boolean).join(' ');
        const tan=/^T/.test(x.k)&&d.f!=='sk';if(was&&!tan)out.push({h:'Pāsurams'});was=tan;if(!tan&&!once)sum(String(x.k));
        out.push({n:tan?'Taniyan '+x.k.slice(1):ln?'':vno(x,c),w:!x.k&&(oi||x.src?.[0]||id)==='hanuman-chalisa'?'Doha':ln||!isMix(id)?x.lab||'':'',en:t('me'),kn:t('mk'),more})}})}
  return out};

const openMeanings=()=>{const d=DOCS[cur.id],on=k=>prefs.on.includes(k);$('disp').close();
  MEANINGS({title:short(cur.id),scopes:d.parts.length>1?[['part',partName(d,cur.n)],['all',cur.id===DAY?'All 41 days':isShort(cur.id)?'All 30 days':'Whole text']][cur.whole?'reverse':'slice']():[['all','Whole text']],lang:on('mk')?on('me')?'both':'kn':'en',kinds:LANGS.some(on)?WHAT.filter(on):['vm'],get:meaningsOf})};

/* ---- a talk, or the recitation of a sarga (.vid), plays where it stands, in YouTube's own player ---- */
const TUBE='https://www.youtube-nocookie.com';let tk=null; /* what is playing: verse, address, seconds */
const shut=()=>{const p=document.querySelector('.tkp');if(p){const v=p.closest('.verse');if(v)v.style.contentVisibility='';p.remove()}document.querySelectorAll('[data-tk][aria-current],.vid[aria-current]').forEach(a=>a.removeAttribute('aria-current'));tk=null};
/* to chant along, the recitation of a sarga starts at three quarters of its speed and the Hanuman Chalisa of the day at 0.95; another speed chosen in the player is kept */
const start=(a,sec,rate)=>{shut();const u=new URL(a.href),id=u.searchParams.get('v'),v=a.closest('.verse'),own=a.dataset.tk&&TALKS[a.dataset.tk.split('/')[0]].find(t=>t[2]===id)?.[6];tk={v:v?.id,h:a.href,s:sec,slow:rate||(DOCS.sundarakandam?.rec?.includes(id)?.75:cur.id===DAY&&CHAL.includes(id)?.95:0)};
  const p=document.createElement('div');p.className='tkp';
  p.innerHTML=`<iframe title="${esc(a.textContent)}" src="${TUBE}/embed/${esc(id)}?autoplay=1&playsinline=1&enablejsapi=1&start=${Math.floor(sec)}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe><p>${a.dataset.tk&&!own?'<a href="https://www.youtube.com/@SriYadugiriYathirajaMutt" target="_blank" rel="noopener">Divyaprabandha Dhaaraa, Sri Yadugiri Yathiraja Mutt</a>':''}<a href="${esc(a.href)}" target="_blank" rel="noopener">Open in YouTube ↗</a><button data-shut>Close</button></p>`;
  const f=p.firstChild;f.onload=()=>f.contentWindow?.postMessage('{"event":"listening","id":1,"channel":"widget"}',TUBE);
  a.setAttribute('aria-current','true');if(!v){a.after(p);return}v.style.contentVisibility='visible';const m=a.closest('details');if(m)m.open=true;a.closest('.tk').append(p)};
addEventListener('message',e=>{if(e.origin!==TUBE||!tk||typeof e.data!=='string'||e.source!==document.querySelector('.tkp iframe')?.contentWindow)return;try{const i=JSON.parse(e.data).info;if(i?.currentTime)tk.s=i.currentTime;if(!tk.slow||!i)return;if(i.playerState!==undefined)tk.st=i.playerState;
  if(i.playbackRate!==undefined){if(tk.set)tk.slow=i.playbackRate;else if(i.playbackRate===tk.slow)tk.set=1}
  if(!tk.set&&tk.st===1&&(tk.ask=(tk.ask||0)+1)<20)e.source.postMessage(JSON.stringify({event:'command',func:'setPlaybackRate',args:[tk.slow]}),TUBE)}catch{}});
/* a change in Display draws the verses again: the talk goes on from the same second */
const playing=()=>document.querySelector('#verses .tkp')&&{...tk};
const resume=p=>{const a=[...(p.v?$(p.v)?.querySelectorAll('[data-tk]')||[]:document.querySelectorAll('#verses .vid'))].find(a=>a.href===p.h);if(a)start(a,p.s,p.slow);else tk=null};
document.addEventListener('click',e=>{const a=e.target.closest('#verses [data-tk],a.vid');
  if(a&&!a.closest('.tkp')&&!e.metaKey&&!e.ctrlKey&&!e.shiftKey&&location.protocol!=='file:'){e.preventDefault();if(a.matches('.vid[aria-current]'))shut();else start(a,0)}
  else if(e.target.closest('[data-shut]'))shut()});

/* ---- events ---- */
document.addEventListener('click',e=>{
  if(e.target.nodeName==='DIALOG'){e.target.close();return}
  const b=e.target.closest('button,a.pill');if(!b)return;const s=b.dataset;
  if('close' in s)b.closest('dialog').close();
  else if('allm' in s)openMeanings();
  else if(s.whl)setWhole(s.whl);
  else if(s.hint){LETTERS.tap(s.hint,prefs);redraw();keep()}
  else if(s.k)toggle(s.k,b.getAttribute('aria-pressed')!=='true');
  else if('asis' in s){const on=VS.every(k=>prefs[k]==='a');Object.assign(prefs,on?{v1:'both',v2:'b',v3:'both'}:{v1:'a',v2:'a',v3:'a'});redraw();keep()}
  else if(/^v[123]:/.test(s.set||'')){prefs[s.set.slice(0,2)]=s.set.slice(3);redraw();keep()}
  else if(/^sp:/.test(s.set||''))setSplit(s.set.slice(3));
  else if(/^[os]?low:/.test(s.set||'')){const [k,v]=s.set.split(':');prefs[k]=v;redraw();keep()}
  else if(s.set?.startsWith('ra:')){prefs[s.set.slice(0,2)]=s.set.slice(3);redraw();keep()}
  else if(s.lv){LETTERS.setLv(prefs,...s.lv.split(':'));redraw();keep()}
  else if(s.set==='sv:on'||s.set==='sv:off'){prefs.sv=s.set.slice(3);redraw();keep()}
  else if(/^way:/.test(s.set||'')){const v=s.set.slice(4);prefs.split=v==='mid'?'mid':'full';if(v!=='mid')prefs.ch=v;redraw();keep()}
  else if(/^(aft|sl):/.test(s.set||'')){const[k,x]=s.set.split(':');prefs[k]=x;anew();keep()}
  else if(/^(split|brs|vs|st|ro|vg|jo|len|lb):/.test(s.set||'')){const [k,v]=s.set.split(':');prefs[k]=v;redraw();keep()}
  else if(/^qk:/.test(s.set||''))still(()=>{prefs.qk=s.set.slice(3);tools();apply();keep()});
  else if(s.set)still(()=>{const [k,v]=s.set.split(':');prefs[k]=v;apply();keep()});
  else if(s.fs)still(()=>{prefs.fs=+s.fs?Math.min(1.8,Math.max(.7,Math.round((prefs.fs+ +s.fs)*10)/10)):1;apply();keep()});
  else if(b.id==='usual'){prefs.two=LANGUAGE.pair();prefs.l2='';prefs.l3='';prefs.low='line';prefs.ot=['',''];prefs.olow='line';prefs.slow='verse';prefs.sp='on';prefs.on=['vm'];prefs.split='full';prefs.ch='off';prefs.len='4';prefs.lb='a';prefs.jo='off';prefs.brs='new';prefs.vs='plus';prefs.st='on';prefs.ro='on';prefs.vg='off';prefs.aft='off';prefs.sl='off';prefs.qk='on';prefs.hy='on';prefs.ra='std';prefs.li='ee';prefs.lu='oo';prefs.le='e';prefs.lo='o';prefs.rt='n';delete prefs.rr;delete prefs.vh;delete prefs.cut;LETTERS.reset(prefs);delete prefs.tx;redraw();keep()}
  else if(s.go)go(cur.id,+s.go);
  else if(b.classList.contains('more')){const v=b.closest('.verse'),o=v.classList.toggle('open');b.textContent=o?'Show less':'Show all';b.setAttribute('aria-expanded',o);hold(v,Math.max(v.getBoundingClientRect().top,nav()+6))}
  else if(s.sec){leave();go(cur.id,cur.n,s.sec)}
  else if(b.id==='dispBtn')$('disp').showModal();
  else if(b.id==='marksBtn'){listMarks();$('marks').showModal()}
  else if(s.whole){const h=s.whole,[,l]=wholes().find(x=>x[0]===h);marks().some(m=>m[0]===h)?unmark(h):store.set('ct-marks',[[h,short(cur.id),l],...marks()]);if(b.closest('#marks'))listMarks();else paint()}
  else if(b.classList.contains('mark'))flip(b.dataset.mk);
  else if(s.unmark){unmark(s.unmark);listMarks();paint()}
  else if(b.id==='saveBtn'){if(cur.whole!==scoped){scoped=cur.whole;if(cur.whole)$('scope').value='all'}$('save').showModal()}
  else if(b.id==='prev')go(cur.id,cur.n-1);
  else if(b.id==='next')go(cur.id,cur.n+1);
  else if(b.id==='back'){const t=trail.pop();$('back').hidden=!trail.length;if(t)go(...t)}
  else if(jobs[b.id]){b.disabled=true;jobs[b.id]($('scope').value).catch(()=>msg('That did not work. Check your connection and try again.')).finally(()=>b.disabled=false)}
  else if(b.matches('a.pill'))$('disp').close();
});
document.addEventListener('change',e=>{const t=e.target;
  if('qm' in t.dataset)setMean(t.value);
  else if('qs' in t.dataset){const v=t.value;prefs.split=v==='mid'?'mid':'full';if(v!=='mid'&&v!=='full')prefs.ch=v;redraw();keep()}
  else if(t.dataset.pos)setPair(+t.dataset.pos,t.value);else if('ql'in t.dataset){LETTERS.show(t.value,prefs);redraw();keep()}else if(t.dataset.qp){prefs[t.dataset.qp]=t.value;redraw();keep()}else if(t.dataset.opos)setOri(+t.dataset.opos,t.value);
  else if(t.type==='checkbox'&&t.dataset.k)toggle(t.dataset.k,t.checked);
  else if(t.id==='part'){leave();go(cur.id,+t.value)}
  else if(t.id==='verse'){leave();const v=t.value;t.blur();go(cur.id,cur.n,v)}});
addEventListener('keydown',e=>{if(e.target.closest('input,select,dialog')||e.metaKey||e.ctrlKey||e.altKey||document.querySelector('dialog[open]'))return;
  if(e.key==='ArrowRight'&&!$('next').disabled&&!$('next').hidden)go(cur.id,cur.n+1);if(e.key==='ArrowLeft'&&!$('prev').disabled&&!$('prev').hidden)go(cur.id,cur.n-1)});
document.addEventListener('click',e=>{const b=e.target.closest('[data-ver]');if(b){$('disp').close();toVersion(b.dataset.ver)}});
/* a bookmark tapped in the reader: go there, and let Back return */
document.addEventListener('click',e=>{const a=e.target.closest('#marks a');if(!a)return;e.preventDefault();$('marks').close();const [id,n,k]=a.dataset.mark.split('/');leave();go(id,+n||dayOf(id)||1,k)});
addEventListener('popstate',route);addEventListener('hashchange',()=>{const p=parse();if(p.id!==cur.id||p.n!==cur.n)route()});
addEventListener('resize',bar);
if('scrollRestoration' in history)history.scrollRestoration='manual';
route();
}
