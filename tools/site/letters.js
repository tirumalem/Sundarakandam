/* Help with the letters, in the split lines in Kannada and Devanagari. Used by the reader and by the two personal Aradhanam pages.
   1. ರ್ that stands alone is set bold, in a colour of its own (class rr), when ರ್ is written apart (Display > Splitting the words).
   2. The letters chosen in Display have their sound in English under the syllable, or after it: ರಾಘ(gha)ವ. hw: under (usual) or side.
   Each script has a choice of its own in ct-prefs: lk and ld, the letters for Kannada and Devanagari, by the keys below; ok and od, on or off.
   lt is what the buttons in Display change now: both, kan or dev. Both changes the two together; the last change to a script is the one that holds. */
const LETTERS=(()=>{
const FIVE=['gh','G','C','J','Y'];
/* [key, Kannada, Devanagari, sound], five to a row as in the varnamala */
const L=[['k','ಕ','ka'],['kh','ಖ','kha'],['g','ಗ','ga'],['gh','ಘ','gha'],['G','ಙ','ṅa'],
 ['c','ಚ','ca'],['C','ಛ','cha'],['j','ಜ','ja'],['J','ಝ','jha'],['Y','ಞ','ña'],
 ['T','ಟ','ṭa'],['Th','ಠ','ṭha'],['D','ಡ','ḍa'],['Dh','ಢ','ḍha'],['N','ಣ','ṇa'],
 ['t','ತ','ta'],['th','ಥ','tha'],['d','ದ','da'],['dh','ಧ','dha'],['n','ನ','na'],
 ['p','ಪ','pa'],['ph','ಫ','pha'],['b','ಬ','ba'],['bh','ಭ','bha'],['m','ಮ','ma'],
 ['y','ಯ','ya'],['r','ರ','ra'],['l','ಲ','la'],['v','ವ','va'],['z','ಶ','śa'],
 ['S','ಷ','ṣa'],['s','ಸ','sa'],['h','ಹ','ha'],['L','ಳ','ḷa'],['R','ಋ','ṛ']];
/* in Tamil texts, first in the list: [key, Tamil, how the split writes it in Kannada and Devanagari, sound]. ழ is written ಯ and ற is written ರ,
   told from a real ಯ and ರ by their colour (class zh, r); the printed Kannada has ೞ and ಱ. The other three are the letters of the list below */
const TA=[['zh','ழ','ಯ','य','zha'],['rr','ற','ರ','र','ṟa'],['L','ள','ಳ','ळ','ḷa'],['N','ண','ಣ','ण','ṇa'],['Y','ஞ','ಞ','ञ','ña']];
const TK=TA.map(x=>x[0]);   /* tl 'off': these five have no English in Tamil texts; the letters chosen are kept */
const HEAVY=['kh','gh','C','J','Th','Dh','th','dh','ph','bh'];
const dv=t=>[...t].map(c=>String.fromCharCode(c.charCodeAt(0)-0x380)).join('');
const kn=t=>t.replace(/[\u0901-\u0963]/g,c=>c==='ऴ'?'ೞ':c==='ऩ'?'ನ':String.fromCharCode(c.charCodeAt(0)+0x380));
const CON={'ೞ':'ḻ','ಱ':'r'},KEY={};for(const [k,c,s] of L){KEY[k]=c;if(k!=='R')CON[c]=s.slice(0,-1)}
KEY.zh='ೞ';KEY.rr='ಱ';
const VOW={'ಾ':'ā','ಿ':'i','ೀ':'ī','ು':'u','ೂ':'ū','ೃ':'ṛ','ೄ':'ṝ','ೢ':'ḷ','ೆ':'e','ೇ':'e','ೈ':'ai','ೊ':'o','ೋ':'o','ೌ':'au','್':''},END={'ಂ':'ṃ','ಃ':'ḥ','ಁ':'m̐'};
/* one syllable: its consonants, also where a coloured span begins or ends between them, then the vowel sign and what follows it */
const CO='ಕ-ಹೞक-हऴ',TAG='(?:<\\/?span[^>]*>)*',ONE=new RegExp(`((?:[${CO}][್्]${TAG})*[${CO}])([್्]\\u200c?|[ಂಃಁಾ-ೌಂ-ಃँ-ःा-ौॢ॒॑᳚]*)|[ಋऋ]([ಂಃँ-ः॒॑᳚]*)`,'g');
const RR=new RegExp(`(?<![್्])([ರर][್्])(?=\\u200c|(?!${TAG}[${CO}]))`,'g');
const say=(t,long)=>{let o='',a=false;for(const c of kn(t.replace(/<[^>]*>|[\u200c॒॑᳚]/g,''))){
    if(c in CON){o+=(a?'a':'')+(c==='ೞ'?'zh':c==='ಱ'?'ṟ':CON[c]);a=true}else if(c==='ಋ'){o+='ṛ'}else if(c in VOW){o+=long&&c==='ೇ'?'ē':long&&c==='ೋ'?'ō':VOW[c];a=false}else if(c in END){o+=(a?'a':'')+END[c];a=false}}
  return o+(a?'a':'')};
/* a whole printed line in exact English letters (IAST), for Original + English: the words stay joined as they are printed */
const OPEN={'ಅ':'a','ಆ':'ā','ಇ':'i','ಈ':'ī','ಉ':'u','ಊ':'ū','ಋ':'ṛ','ೠ':'ṝ','ಌ':'ḷ','ಎ':'e','ಏ':'e','ಐ':'ai','ಒ':'o','ಓ':'o','ಔ':'au','ಽ':"'"};
const line=t=>{let o='',a=false;const put=x=>{if(a)o+='a';a=false;o+=x};
  for(const c0 of t.replace(/\u200c/g,'')){const c=kn(c0);if(c0==='़'){o=o.replace(/h?$/,h=>'\u0323'+h);continue}if(/[॒॑᳚]/.test(c0)){put(c0);continue}if(c0==='ँ'){put('\u0310');continue}
    if(c in CON){put(CON[c]);a=true}else if(c in VOW){o+=VOW[c];a=false}else put(c in OPEN?OPEN[c]:c in END?END[c]:c==='।'?'|':c==='॥'?'||':c.replace(/[०-९]/,d=>d.charCodeAt(0)-0x966).replace(/[೦-೯]/,d=>d.charCodeAt(0)-0xCE6))}
  put('');
  /* a nasal before a letter of its class, and the svara on the vowel, before ṃ and ḥ: as in the split English */
  return o.replace(/ṃ(?=([kg])|([cj])|([ṭḍ])|([td])|[pb])/g,(m,k,c,T,t)=>k?'ṅ':c?'ñ':T?'ṇ':t?'n':'m').replace(/([ṃḥ])([॒॑᳚]+)/g,'$2$1')};
const OF={kan:['lk','ok'],dev:['ld','od']};
const need=p=>{const old=Array.isArray(p.hk)?p.hk:FIVE;   /* hk, hl, hs: one choice for the two, as it was first saved */
  for(const k in OF){const [l,o]=OF[k];if(!Array.isArray(p[l]))p[l]=[...old];p[o]??=p.hl==='off'||(p.hs&&p.hs!=='both'&&p.hs!==k)?'off':'on'}
  delete p.hk;delete p.hl;delete p.hs;if(!OF[p.lt])p.lt='both';return p};
const aims=p=>p.lt==='both'?['kan','dev']:[p.lt];
/* a syllable m found at i in t, without its tags and with ೞ and ಱ for the coloured ಯ and ರ */
const real=(m,i,t)=>{let c=(/<span class="(\w+)">[^<]*$/.exec(t.slice(Math.max(0,i-80),i))||[])[1];
  return m.split(/(<[^>]*>)/).map((x,n)=>{if(n%2){c=(/class="(\w+)"/.exec(x)||[])[1];return''}return c==='zh'?x.replace(/[ಯय]/g,'ೞ'):c==='r'?x.replace(/[ರर]/g,'ಱ'):x}).join('')};
/* words with several ottaksharas, with the whole word in English under them: ಕಾರ್ತ್ಸ್ನ್ಯಂ, kaartsnyam. p.ox: '3', three or more consonants
   joined together; 'row', also two syllables with an ottakshara one after the other; 'two', also two such syllables anywhere in the word; anything else, off */
const ONEC='[ಕ-ಹೞ]',SY=new RegExp(`(?:${ONEC}್)*${ONEC}(?!್)`,'g'),WORD=/[\u0901-\u0963\u0971-\u097f\u0c80-\u0ce3\u200c॒॑᳚\ue021\ue022\ue030-\ue039]+/g;
const dense=(w,how)=>{w=w.replace(/[\ue021-\ue039]/g,'');const n=(kn(w.replace(/[\u200c॒॑᳚]/g,'')).match(SY)||[]).map(x=>x.split('್').length-1);return n.some((x,i)=>x>1||how==='row'&&x&&n[i+1]>0)||how==='two'&&n.filter(x=>x).length>1};
const easy=(w,p)=>{const m={'ā':'aa','ī':lv(p,'li'),'ū':lv(p,'lu'),e:lv(p,'le'),o:lv(p,'lo'),'ṛ':'ru','ṝ':'roo','ḷ':'lu','ṣ':'Sh','ś':'sh','ṃ':'m','ḥ':lv(p,'vh'),'ṭ':'T','ḍ':'D','ṇ':'N','ñ':'n','ṅ':'n',ch:'chh',c:'ch','\u0310':'n',"'":''};
  return line(w.replace(/[॒॑᳚\ue021-\ue039]/g,'').replace(/[ळಳ]/g,'ल')).replace(/ch|[āīūeoṛṝḷṣśṃḥṭḍṇñṅc'\u0310]/g,x=>m[x])};
/* the English stands under its word, small enough not to push the next word away; a comma or danda stays with the word; the style is here since many pages use this file */
const UNDER='display:inline-grid;justify-items:center;max-width:100%;text-indent:0',TIED=new RegExp(`(${WORD.source})([,;]|(?:\u00a0[^\\s<]+)*)`,'g');
const clumps=(html,p)=>html.split(/(<[^>]*>)/).map((t,i)=>i%2?t:t.replace(TIED,(m,w,end)=>dense(w,p.ox)?`<span class="uw" style="${UNDER}"><span>${w}${end}</span><span class="hint" style="font-size:.5em;line-height:1.2;margin:0" lang="sa-Latn">${easy(w,p)}</span></span>`:m)).join('');
/* the sound of one letter under its syllable. Nothing here is a box of its own, so that a word is never broken in the middle: the English hangs from
   the syllable, and the empty piece before it makes the line deep enough. q may begin with the end of a coloured span: that part stays outside */
/* low: in a text with svaras the English stands below the line of the low svara; ott: below the ottakshara of its letter, or a sign that hangs as low (ವೈ, ವೃ) */
const DEEP=(low,ott)=>`<span class="hint" aria-hidden="true" style="font-size:.5em;line-height:1;vertical-align:-${low?2.7:ott?2:1.75}em;margin:0">\u2060</span>`,
  HANG='position:absolute;top:100%;left:50%;transform:translateX(-50%);font-size:.5em;line-height:1;white-space:nowrap;text-indent:0;word-spacing:0;margin:';
const below=(m,t,low)=>{const ott=/[್्](?:<[^>]*>)*[ಕ-ಹೞक-हऴ]|[ೈೃೄ]/.test(m);const i=m.lastIndexOf('>')+1,pad=Math.max(0,t.length-(/[ṃḥ]/.test(t)?5:4))*.12;
  return `${m.slice(0,i)}<span class="hu" style="position:relative${pad?`;padding:0 ${pad.toFixed(2)}em`:''}">${m.slice(i)}${DEEP(low,ott)}<span class="hint" style="${HANG}${low?'.5em':ott?'-.35em':'-.85em'} 0 0" lang="sa-Latn">${t}</span></span>`};
/* html of split lines in one script (kan or dev). The second sounds in parentheses, (ಸಿ), are left as they are */
const mark=(html,script,p,long,tamil=long)=>{need(p);const apart=p.ra==='easy'||p.ra==='all',[l,o]=OF[script],want=p[o]==='on'?p[l].filter(k=>!tamil||p.tl!=='off'||!TK.includes(k)).map(k=>KEY[k]).filter(Boolean):[];
  if(!tamil&&/^(3|row|two)$/.test(p.ox))html=clumps(html,p);
  if(!apart&&!want.length)return html;
  const under=p.hw!=='side',low=html.includes('॒'),keep=under?/(<span class="(?:va|uj)">[^<]*<\/span>|<span class="uw"[^>]*><span>[^<]*<\/span><span class="hint"[^>]*>[^<]*<\/span><\/span>)/:/(<span class="(?:va|uj)">[^<]*<\/span>)/;
  return html.split(keep).map((t,i)=>{if(i%2&&!t.startsWith('<span class="uw"'))return t;
    /* a word that has its whole English under it needs none for its letters */
    if(want.length&&!(i%2))t=t.replace(ONE,(m,...a)=>{const q=real(m,a.at(-2),a.at(-1)),k=kn(q);return want.some(w=>k.includes(w)||(w==='ಋ'&&k.includes('ೃ')))?under?below(m,say(q,long),low):`${m}<span class="hint" lang="sa-Latn">(${say(q,long)})</span>`:m});
    return apart?t.replace(RR,'<b class="rr">$1</b>'):t}).join('')};
/* the section in Display */
const btn=(a,v,l,x='')=>`<button class="pill"${x} data-hint="${a}:${v}">${l}</button>`,seg=(a,o)=>`<div class="seg">${o.map(([v,l])=>btn(a,v,l)).join('')}</div>`;
const NAME='English letters with the letters';
const panel=tamil=>`${tamil?'':`<h4>Words with many ottaksharas</h4>${seg('ox',[['off','Off'],...[['3','3 joined: ','ಲಕ್ಷ್ಮೀಃ','लक्ष्मीः','lakShmeeh'],['row','Also 2 in a row: ','ಶ್ರದ್ಧಯಾ','श्रद्धया','shraddhayaa'],['two','Also 2 anywhere: ','ಸನ್ನಿಧತ್ತಾಂ','सन्निधत्तां','sannidhattaam']].map(([v,t,k,d,e])=>[v,`<span style="white-space:normal;text-align:left;padding:7px 0;line-height:1.5">${t}<span lang="kn">${k}</span> <span lang="sa">${d}</span> ${e}</span>`])])}<p>Writes the whole word in simple English under it, in the split text and in the original.</p>`}<h4>Choose for</h4>${seg('lt',[['both','Both'],['kan','<span lang="kn">ಕನ್ನಡ</span>'],['dev','<span lang="sa">देवनागरी</span>']])}<p>Both changes the two together. Tap <span lang="kn">ಕನ್ನಡ</span> or <span lang="sa">देवनागरी</span> to change one by itself; the other stays as it was.</p>
<h4>English for the letters</h4>${seg('on',[['on','Show'],['off','Hide']])}<p>The sound of the letters you choose, in small English.</p>
<h4>Where it stands</h4>${seg('hw',[['under','Under the letter'],['side','<span>Beside it: <span lang="kn">ರಾಘ</span>(gha)<span lang="kn">ವ</span> · <span lang="sa">राघ</span>(gha)<span lang="sa">व</span></span>']])}<p> Used in the split text and in Original + English; Original alone stays as printed.</p>
<h4>Which letters</h4><div class="seg">${btn('set','five','<span lang="kn">ಘ ಙ ಛ ಝ ಞ</span><span lang="sa">घ ङ छ झ ञ</span>')}${btn('set','heavy','All with h')}${btn('set','none','Clear')}</div>
${tamil?`<h4>Tamil letters</h4>${seg('tl',[['on','Include English'],['off','Leave it out']])}<p>Tap the letters that should have their English. Leave it out hides it for these five and keeps your choice.</p><div class="ltrs tal">${TA.map(([k,t,c,d,s])=>btn('key',k,`<span lang="ta">${t}</span> <span lang="kn">${c}</span> <span lang="sa">${d}</span><small>${s}</small>`)).join('')}</div><p><span lang="ta">ழ</span> and <span lang="ta">ற</span> are apart from a plain <span lang="kn">ಯ</span> and <span lang="kn">ರ</span>: <span lang="kn">ಮಾರ್ಗಯಿ</span> zhi.</p><p><b>All letters</b></p>`:''}<div class="ltrs">${L.map(([k,c,s])=>btn('key',k,`<span lang="kn">${c}</span> <span lang="sa">${dv(c)}</span><small>${s}</small>`)).join('')}</div>
<p>Tap a letter to turn it on or off. A dashed edge: on in one of the two scripts. The spelling is the exact one (IAST): <span lang="kn">ಚ</span> ca, <span lang="kn">ಛ</span> cha, <span lang="kn">ಟ</span> ṭa, <span lang="kn">ತ</span> ta. The simple English lines write <span lang="kn">ಚ</span> as cha and <span lang="kn">ಛ</span> as chha.</p>`;
const SETS={five:FIVE,heavy:HEAVY,none:[]},same=(a,b)=>a.length===b.length&&a.every(x=>b.includes(x));
/* a tap on one of its buttons, "key:gh": changes the choice of the script, or of both */
const tap=(v,p)=>{need(p);const [a,x]=v.split(':'),A=aims(p);
  if(a==='lt'){p.lt=x;return}
  if(a==='ox'){p.ox=x;return}
  if(a==='hw'){p.hw=x;return}
  if(a==='tl'){p.tl=x;if(x==='on')for(const k of A)if(p[OF[k][0]].some(y=>TK.includes(y)))p[OF[k][1]]='on';return}
  /* a tap on one of the five while they are left out: they are included again, and this one is on */
  if(a==='key'&&TK.includes(x)&&p.tl==='off'&&document.querySelector('.tal')){p.tl='on';if(A.every(k=>p[OF[k][0]].includes(x)&&p[OF[k][1]]==='on'))return}
  if(a==='on'){for(const k of A)p[OF[k][1]]=x;return}
  /* a script hidden by itself stays hidden when a letter is chosen for both */
  const every=A.every(k=>p[OF[k][0]].includes(x)),dark=A.every(k=>p[OF[k][1]]==='off');
  for(const k of A){const [l,o]=OF[k],was=p[l].filter(y=>y!==x);p[l]=a==='set'?[...SETS[x]]:every?was:[...was,x];if(dark&&p[l].length&&!(a==='key'&&every))p[o]='on'}};
const paint=p=>{need(p);const A=aims(p),n=f=>A.filter(f).length;
  for(const b of document.querySelectorAll('[data-hint]')){const [a,x]=b.dataset.hint.split(':'),
      c=a==='lt'?(p.lt===x)*A.length:a==='ox'?((p.ox||'off')===x)*A.length:a==='hw'?((p.hw||'under')===x)*A.length:a==='tl'?((p.tl||'on')===x)*A.length:n(k=>{const [l,o]=OF[k];return a==='on'?p[o]===x:a==='set'?same(p[l],SETS[x]):p[l].includes(x)});
    b.setAttribute('aria-pressed',c===A.length?'true':c&&a==='key'?'mixed':'false')}
  for(const e of document.querySelectorAll('.tal'))e.classList.toggle('off',p.tl==='off');
  for(const e of document.querySelectorAll('.ltrs'))e.closest('.dsb').dataset.lt=p.lt};
const sum=(p,tamil)=>{const s=sum1(p,tamil),x=!tamil&&/^(3|row|two)$/.test(p.ox)?'ಒತ್ತಕ್ಷರ words':'';return x?s==='Off'?x:x+' · '+s:s};
const sum1=(p,tamil)=>{need(p);const [a,b]=['kan','dev'].map(k=>{const [l,o]=OF[k];return p[o]==='on'&&p[l].length?[...(tamil?TA.slice(0,2):[]),...L].filter(x=>p[l].includes(x[0])&&!(tamil&&p.tl==='off'&&TK.includes(x[0]))).map(x=>x[1]>'\u0c00'?k==='kan'?x[1]:dv(x[1]):x[1]).join(' ')||'Off':'Off'});
  return a===(b==='Off'?b:kn(b))?a:`ಕನ್ನಡ: ${a} · देवनागरी: ${b}`};
/* joined consonants apart, as in the splits: 'easy' writes ರ್ where it is said (ಹರ್‌ಮ್ಯ), 'all' does so for the first consonant of every ottu after a vowel */
const OTTU=[['ಅ-ಔಕ-ಹೞಽಾ-ೌ','ಕ-ಹೞ','್','ರ','ಕ್ಷ|ಜ್ಞ'],['अ-औक-हऴळऽा-ौ','क-हऴळ','्','र','क्ष|ज्ञ']].map(([v,c,x,r,k])=>[new RegExp(`([${v}॒॑᳚])(?!${k})([${c}]${x})(?=[${c}])`,'g'),new RegExp(`${r}${x}(?=[${c}])`,'g'),r+x+'\u200c']);
const ottu=(t,how)=>how!=='easy'&&how!=='all'?t:OTTU.reduce((s,[any,r,to])=>(how==='all'?s.replace(any,'$1$2\u200c'):s).replace(r,to),t);
/* simple English: how the long vowels are written. li ಈ, lu ಊ, le ಏ, lo ಓ. ee and oo stand for one sound at a time */
const LV={li:['ee','ii'],lu:['oo','uu'],le:['e','em','ee','ec'],lo:['o','om','oo','oc'],rt:['n','cap','dot'],rr:['n','cap','dot'],vh:['h','c']},AS={c:':',em:'ē',om:'ō',ec:'E',oc:'O'},lk=(p,k)=>LV[k].includes(p[k])?p[k]:k==='rr'?lk(p,'rt'):LV[k][0],lv=(p,k)=>{const v=lk(p,k);return AS[v]||v};
const setLv=(p,k,v)=>{p[k]=v;for(const[a,b,x,free,mark]of[['li','le','ee','ii','em'],['lu','lo','oo','uu','om']])if(p[b]===x&&(p[a]||x)===x)k===b?p[a]=free:p[b]=mark};
/* the ಟ row in the English lines of the Tamil texts: the lines carry ṭ ḍ ṇ ḷ; as chosen, plain t d n l, capitals (as in the Sanskrit lines) or as in IAST */
const TOP={'ṭ':'t','ḍ':'d','ṇ':'n','ḷ':'l'},rra=p=>({cap:'R',dot:'ṟ'})[lv(p,'rr')]||'r',top=(p,c)=>{const h=lv(p,'rt');return h==='dot'?c:h==='cap'?TOP[c].toUpperCase():TOP[c]};
const tops=()=>`<h4>The <span lang="kn" class="typed">ಟ</span> row in the English lines</h4><div class="seg">${[['n','Plain: ani vilakkai'],['cap','Capitals: aNi viLakkai'],['dot','As in IAST: aṇi viḷakkai']].map(([v,l])=>`<button class="pill" data-lv="rt:${v}">${l}</button>`).join('')}</div><p>Sets <span lang="kn" class="typed">ಟ ಡ ಣ ಳ</span> (T D N L, the tongue turned up) apart from <span lang="kn" class="typed">ತ ದ ನ ಲ</span>. The Sanskrit lines have the capitals already.</p>
<h4>The strong r, <span lang="ta">ற</span>, in the English lines</h4><div class="seg">${[['n','r: nirai'],['cap','R: niRai'],['dot','ṟ: niṟai']].map(([v,l])=>`<button class="pill" data-lv="rr:${v}">${l}</button>`).join('')}</div><p>Sets <span lang="ta">ற</span> apart from the soft <span lang="ta">ர</span>, also where there are no colours. <span lang="ta">ற்ற</span> stays tr.</p>`;
const vowels=ex=>`<h4>Long vowels in the English lines</h4>${[['li','ಈ','ई'],['lu','ಊ','ऊ'],['le','ಏ','ए'],['lo','ಓ','ओ']].map(([k,c,s])=>`<div class="seg">${LV[k].map((v,i)=>`<button class="pill" data-lv="${k}:${v}"><span lang="kn" class="typed">${c}</span> <span lang="sa">${s}</span> · ${AS[v]||v}: ${ex[k][i]}</button>`).join('')}</div>`).join('')}<p>Choose each one by itself, in any mix that reads naturally to you. Plain e and o do not show the length: short <span lang="kn" class="typed">ಎ ಒ</span> and long <span lang="kn" class="typed">ಏ ಓ</span> look the same. ee and oo stand for one sound at a time: choose ee for <span lang="kn" class="typed">ಏ</span>, and <span lang="kn" class="typed">ಈ</span> becomes ii; choose oo for <span lang="kn" class="typed">ಓ</span>, and <span lang="kn" class="typed">ಊ</span> becomes uu.</p>${ex===EX.ta?'':`<h4>Visarga (<span lang="kn" class="typed">ಅಃ</span>) in the English lines</h4><div class="seg">${[['h','h: namaha'],['c','The sign : nama:']].map(([v,l])=>`<button class="pill" data-lv="vh:${v}">${l}</button>`).join('')}</div>`}`;
const EX={ta:{li:['neer','niir'],lu:['poo','puu'],le:['per','pēr','peer','pEr'],lo:['podhu','pōdhu','poodhu','pOdhu']},sa:{li:['shree','shrii'],lu:['bhoomi','bhuumi'],le:['deva','dēva','deeva','dEva'],lo:['loka','lōka','looka','lOka']}};
const paintLv=p=>{for(const b of document.querySelectorAll('[data-lv]')){const[k,v]=b.dataset.lv.split(':');b.setAttribute('aria-pressed',String(lk(p,k)===v))}};
/* the switch in the bar at the top, for both scripts at once; with no letter chosen it starts with the usual five */
const shown=p=>{need(p);return Object.values(OF).some(([l,o])=>p[o]==='on'&&p[l].length)},show=(x,p)=>{need(p);for(const [,o] of Object.values(OF))p[o]=x;if(x==='on'&&!shown(p))for(const [l] of Object.values(OF))p[l]=[...FIVE]};
return {shown,show,lv,setLv,vowels,top,rra,tops,EX,paintLv,mark,ottu,line,panel,tap,paint,sum,need,NAME,reset(p){for(const k of['lk','ld','ok','od','lt','tl','ox','hw','hk','hl','hs'])delete p[k];need(p)}}})();
