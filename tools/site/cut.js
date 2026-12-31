/* The split for chanting on the pages that write their own steps: the daily parayana, the sandhya, the festivals, the tarpanam, the sankalpams and the main page.
   The words come from data/festivals/splits.txt (the build puts them here): each printed word that is split, with a hyphen at each break. A word that is not in the list stays as printed.
   And the green colour for the words joined by a hyphen, in every language, on these pages and on the Aradhanam pages. The choices are kept in ct-prefs: cut (the split), jo (the colour), vh (the visarga in English) */
const CUT=(()=>{const LIST='',W=new Map(),M={'ಅ':'','ಆ':'ಾ','ಇ':'ಿ','ಈ':'ೀ','ಉ':'ು','ಊ':'ೂ','ಋ':'ೃ','ಏ':'ೇ','ಐ':'ೈ','ಓ':'ೋ','ಔ':'ೌ'};
/* the printed word again: ಅಸ್ಮದ್-ಆಚಾರ್ಯ, ಅಸ್ಮದಾಚಾರ್ಯ. Where that is not enough the list has the printed word too, before = */
const whole=s=>s.split('-').reduce((a,x)=>a.endsWith('್')&&x[0]in M?a.slice(0,-1)+M[x[0]]+x.slice(1):a+x);
for(const l of LIST.split(' ')){const[a,b]=l.split('=');W.set(b?a:whole(a),b||a)}
const prefs=()=>{try{return JSON.parse(localStorage.getItem('ct-prefs'))||{}}catch{return{}}},keep=p=>{try{localStorage.setItem('ct-prefs',JSON.stringify(p))}catch{}};
/* ಜಂಬೂದ್ವೀಪೇ and the other lands of the sankalpam have their first part in bold, a text of its own. A step inside the page of a day follows that page: printed there while its split is put away. A short word does not break at the end of a line */
const only=document.documentElement.classList,say=t=>{const p=prefs();return p.cut==='off'||only.contains('only')&&p.sp==='off'?t:t.replace(/^(ದ್ವೀಪೇ|ವರ್ಷೇ|ಖಂಡೇ)(?=[\s)]|$)/,p.hy==='off'?' $1':'-\u2060$1').replace(/[\u0c80-\u0cff\u0951\u0952\u1cda]+/g,w=>{const s=W.get(w);return s?p.hy==='off'?s.replace(/-/g,' '):s.length<16?s.replace(/-/g,'-\u2060'):s:w})};
const SAY='.say p,.say .t>span,.kx,.rct td,#snkt p,.st>span',NOT='.me,.small,small,.cue,.part,.hint,.ps,.lbl',at=e=>!!e.closest('.say p,.say .t>span,.kx,.rct td,#snkt p')&&!e.closest(NOT);
/* the boxes: each piece of text in one is put in a span; undo() puts the texts of the page back, before the page draws its words again */
const css=document.createElement('style');css.textContent=`:root{--said:#c4ecd0}:root[data-theme=dark]{--said:#1d5232}@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--said:#1d5232}}@media print{:root:root{--said:#c4ecd0!important}}
.said,.sbx{display:inline!important}.said{background:linear-gradient(var(--tg,var(--said)),var(--tg,var(--said))) 0 50%/100% 1.42em no-repeat;-webkit-print-color-adjust:exact;print-color-adjust:exact}.said.b0{border-radius:.25em 0 0 .25em}.said.b1{border-radius:0 .25em .25em 0}.said.b0.b1{border-radius:.25em}`;document.head.append(css);
let done=[];const undo=()=>{for(const[a,b]of done)if(a.parentNode)a.replaceWith(b);done=[]};
const paint=()=>{const p=prefs(),on=p.jo==='on';for(const b of document.querySelectorAll('[data-pf]')){const[k,l]=b.dataset.pf.split(':');b.textContent=l+': '+((k==='cut'?p.cut!=='off':k==='jo'?on:p.vh==='c')?'shown':'hidden');b.setAttribute('aria-pressed',String(b.textContent.endsWith('shown')))}
 undo();if(!on)return;
 for(const e of document.querySelectorAll(SAY)){const w=document.createTreeWalker(e,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT),N=[];let s='';
  while(w.nextNode()){const x=w.currentNode;if(x.nodeType===1){if(x.matches('br,.l2,[style*="block"]'))s+=' ';continue}if(x.parentElement.closest(NOT))continue;N.push([s.length,x]);s+=x.data}
  const cuts=new Map();
  for(const m of s.matchAll(/[^\s,;।॥|()_-]+(?:-[^\s,;।॥|()_-]+)+/g)){const a=m.index,b=a+m[0].length;for(const[at,x]of N){const i=Math.max(a-at,0),j=Math.min(b-at,x.length);if(i<j)cuts.set(x,[...(cuts.get(x)||[]),[i,j,at+i===a,at+j===b]])}}
  for(const[x,C]of cuts){const box=document.createElement('span');box.className='sbx';let k=0;for(const[i,j,f,l]of C){const p=document.createElement('span');p.className='said'+(f?' b0':'')+(l?' b1':'');p.textContent=x.data.slice(i,j);box.append(x.data.slice(k,i),p);k=j}
   box.append(x.data.slice(k));x.replaceWith(box);done.push([box,x])}}};
const flip=k=>{const p=prefs();if(k==='cut')p.cut=p.cut==='off'?'on':'off';else if(k==='jo')p.jo=p.jo==='on'?'off':'on';else p.vh=p.vh==='c'?'h':'c';keep(p);dispatchEvent(new Event('letters'))};   /* the page draws its words again */
document.addEventListener('click',e=>{const b=e.target.closest('[data-pf]');if(b)flip(b.dataset.pf.split(':')[0]);else if(e.target.closest('[data-tone]'))setTimeout(paint)});
matchMedia('(prefers-color-scheme:dark)').addEventListener('change',()=>setTimeout(paint));
addEventListener('panel',()=>{const g=document.querySelectorAll('#panel .grp')[1];if(!g||!document.querySelector(SAY+',#out,#v-day,#said'))return;
 g.insertAdjacentHTML('beforeend',['cut:Split for chanting','jo:Joined words in green',...(typeof LETTERS==='undefined'?['vh:Visarga sign in English']:[])].map(x=>`<button data-pf="${x}"></button>`).join(''));paint()});
/* what these pages take from ct-prefs, for a page inside another one that has to follow it */
const seen=()=>{const p=prefs();return['cut','sp','jo','vh','hy','li','lu','le','lo'].map(k=>p[k]).join()};
return{say,at,paint,undo,seen}})();
