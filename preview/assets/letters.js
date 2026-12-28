/* Help with the letters, in the split lines in Kannada and Devanagari. Used by the reader and by the two personal Aradhanam pages.
   1. ರ್ that stands alone is set bold, in a colour of its own (class rr), when ರ್ is written apart (Display > Splitting the words).
   2. The letters chosen in Display have their sound in English after the syllable: ರಾಘ(gha)ವ.
   The choice is in ct-prefs: hl, on or off; hs, in which script (both, kan, dev); hk, the letters, by the keys below. */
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
const HEAVY=['kh','gh','C','J','Th','Dh','th','dh','ph','bh'];
const dv=t=>[...t].map(c=>String.fromCharCode(c.charCodeAt(0)-0x380)).join('');
const kn=t=>t.replace(/[\u0901-\u0963]/g,c=>c==='ऴ'?'ೞ':c==='ऩ'?'ನ':String.fromCharCode(c.charCodeAt(0)+0x380));
const CON={'ೞ':'ḻ','ಱ':'r'},KEY={};for(const [k,c,s] of L){KEY[k]=c;if(k!=='R')CON[c]=s.slice(0,-1)}
const VOW={'ಾ':'ā','ಿ':'i','ೀ':'ī','ು':'u','ೂ':'ū','ೃ':'ṛ','ೄ':'ṝ','ೢ':'ḷ','ೆ':'e','ೇ':'e','ೈ':'ai','ೊ':'o','ೋ':'o','ೌ':'au','್':''},END={'ಂ':'ṃ','ಃ':'ḥ','ಁ':'m̐'};
/* one syllable: its consonants, also where a coloured span begins or ends between them, then the vowel sign and what follows it */
const CO='ಕ-ಹೞक-हऴ',TAG='(?:<\\/?span[^>]*>)*',ONE=new RegExp(`((?:[${CO}][್्]${TAG})*[${CO}])([್्]\\u200c?|[ಂಃಁಾ-ೌಂ-ಃँ-ःा-ौॢ॒॑᳚]*)|[ಋऋ]([ಂಃँ-ः॒॑᳚]*)`,'g');
const RR=new RegExp(`(?<![್्])([ರर][್्])(?=\\u200c|(?!${TAG}[${CO}]))`,'g');
const say=(t,long)=>{let o='',a=false;for(const c of kn(t.replace(/<[^>]*>|[\u200c॒॑᳚]/g,''))){
    if(c in CON){o+=(a?'a':'')+CON[c];a=true}else if(c==='ಋ'){o+='ṛ'}else if(c in VOW){o+=long&&c==='ೇ'?'ē':long&&c==='ೋ'?'ō':VOW[c];a=false}else if(c in END){o+=(a?'a':'')+END[c];a=false}}
  return o+(a?'a':'')};
const need=p=>{p.hl??='on';p.hs??='both';if(!Array.isArray(p.hk))p.hk=[...FIVE];return p};
/* html of split lines in one script (kan or dev). The second sounds in parentheses, (ಸಿ), are left as they are */
const mark=(html,script,p,long)=>{need(p);const apart=p.ra==='easy'||p.ra==='all',want=p.hl==='on'&&(p.hs==='both'||p.hs===script)?p.hk.map(k=>KEY[k]).filter(Boolean):[];
  if(!apart&&!want.length)return html;
  return html.split(/(<span class="va">[^<]*<\/span>)/).map((t,i)=>{if(i%2)return t;
    if(want.length)t=t.replace(ONE,m=>{const k=kn(m.replace(/<[^>]*>/g,''));return want.some(w=>k.includes(w)||(w==='ಋ'&&k.includes('ೃ')))?`${m}<span class="hint" lang="sa-Latn">(${say(m,long)})</span>`:m});
    return apart?t.replace(RR,'<b class="rr">$1</b>'):t}).join('')};
/* the section in Display */
const btn=(a,v,l,x='')=>`<button class="pill"${x} data-hint="${a}:${v}">${l}</button>`,seg=(a,o)=>`<div class="seg">${o.map(([v,l])=>btn(a,v,l)).join('')}</div>`;
const NAME='English letters beside the text';
const panel=()=>`<h4>English in parentheses</h4>${seg('hl',[['on','Show'],['off','Hide']])}<p>The sound of the letters you choose, after the syllable: <span lang="kn">ರಾಘ</span>(gha)<span lang="kn">ವ</span>, <span lang="sa">राघ</span>(gha)<span lang="sa">व</span>. Only in the split lines; the text as printed stays as it is.</p>
<h4>In which script</h4>${seg('hs',[['both','Both'],['kan','<span lang="kn">ಕನ್ನಡ</span>'],['dev','<span lang="sa">देवनागरी</span>']])}
<h4>Which letters</h4><div class="seg">${btn('set','five','<span lang="kn">ಘ ಙ ಛ ಝ ಞ</span>')}${btn('set','heavy','All with h')}${btn('set','none','Clear')}</div>
<div class="ltrs">${L.map(([k,c,s])=>btn('key',k,`<span lang="kn">${c}</span> <span lang="sa">${dv(c)}</span><small>${s}</small>`)).join('')}</div>
<p>Tap a letter to turn it on or off. The spelling is the exact one (IAST): <span lang="kn">ಚ</span> ca, <span lang="kn">ಛ</span> cha, <span lang="kn">ಟ</span> ṭa, <span lang="kn">ತ</span> ta. The simple English lines write <span lang="kn">ಚ</span> as cha and <span lang="kn">ಛ</span> as chha.</p>`;
const SETS={five:FIVE,heavy:HEAVY,none:[]},same=(a,b)=>a.length===b.length&&a.every(x=>b.includes(x));
/* a tap on one of its buttons, "key:gh": changes the choice */
const tap=(v,p)=>{need(p);const [a,x]=v.split(':');
  if(a==='set')p.hk=[...SETS[x]];else if(a==='key')p.hk=p.hk.includes(x)?p.hk.filter(k=>k!==x):[...p.hk,x];else{p[a]=x;return}
  if(p.hk.length)p.hl='on'};
const paint=p=>{need(p);for(const b of document.querySelectorAll('[data-hint]')){const [a,x]=b.dataset.hint.split(':');b.setAttribute('aria-pressed',String(a==='key'?p.hk.includes(x):a==='set'?same(p.hk,SETS[x]):p[a]===x))}};
const sum=p=>{need(p);return p.hl==='on'&&p.hk.length?L.filter(l=>p.hk.includes(l[0])).map(l=>l[1]).join(' '):'Off'};
return {mark,panel,tap,paint,sum,need,NAME,reset(p){delete p.hl;delete p.hs;delete p.hk;need(p)}}})();
