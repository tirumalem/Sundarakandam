/* Reading features for a visitor's own page or text file, opened in My documents (space.html).
   DOC(cfg) runs inside the frame of the document, which is apart from this site; it is put there as text, after letters.js. It changes only what is
   shown, never the file. Text inside [data-keep], such as a meaning in Kannada, keeps its own letters. A document can have choices of its own: groups of buttons, [role=group][aria-label], inside [data-choices]. They are shown in Text options, and a press there presses the button here. The two sides speak by messages: {doc:'set',o} {doc:'find',q,step} {doc:'go',i,t} {doc:'here'} {doc:'print'} {doc:'choose',i} {doc:'meanings'} go in,
   {doc:'ready',own,heads,indic,choices,mean} {doc:'meanings',rows} {doc:'choices',choices} {doc:'found',n,at} {doc:'here',i,t} {doc:'keep',k,v} come out. */
function DOC(cfg){
const out=m=>parent.postMessage(m,'*');
/* a frame apart from the site has no storage; what the document keeps is kept for it by the page around it */
const S=new Map(Object.entries(cfg.kept||{})),box={getItem:k=>S.has(String(k))?S.get(String(k)):null,setItem(k,v){S.set(String(k),String(v));out({doc:'keep',k:String(k),v:String(v)})},removeItem(k){S.delete(String(k));out({doc:'keep',k:String(k),v:null})},clear(){for(const k of[...S.keys()])box.removeItem(k)},key:i=>[...S.keys()][i]??null,get length(){return S.size}};
try{Object.defineProperty(window,'localStorage',{value:box,configurable:true})}catch{}
const INDIC=/[\u0900-\u0963\u0966-\u097f\u0c80-\u0cff]/,SV=/[\u0951\u0952\u1cda]/g,SKIP='script,style,noscript,template,select,textarea,svg,header .bar,[contenteditable]';
const esc=s=>s.replace(/[&<>]/g,c=>`&#${c.charCodeAt(0)};`);
const toDev=t=>t.replace(/[\u0c81-\u0cef]/g,c=>c==='\u0cde'?'ऴ':c==='\u0cd5'||c==='\u0cd6'?'':String.fromCharCode(c.charCodeAt(0)-0x380));
const toKan=t=>t.replace(/[\u0901-\u0963\u0966-\u096f]/g,c=>c==='ऴ'?'ೞ':c==='ऩ'?'ನ':c==='\u0951'||c==='\u0952'?c:String.fromCharCode(c.charCodeAt(0)+0x380));
const toEn=t=>t.split(/([\u0900-\u097f\u0c80-\u0cff\u1cda\u200c\u200d]+)/).map((x,i)=>i%2?LETTERS.line(x.replace(/\u200d/g,'')).replace(/\u0951/g,'\u030d').replace(/\u0952/g,'\u0331').replace(/\u1cda/g,'\u030e'):x).join('');
const TO={kn:toKan,sa:toDev,en:toEn,'':t=>t};
/* joined consonants apart, as in pers.js */
const OTTU=[['ಅ-ಔಕ-ಹೞಽಾ-ೌ','ಕ-ಹೞ','್','ರ','ಕ್ಷ|ಜ್ಞ'],['अ-औक-हऴळऽा-ौ','क-हऴळ','्','र','क्ष|ज्ञ']].map(([v,c,x,r,k])=>[new RegExp(`([${v}॒॑᳚])(?!${k})([${c}]${x})(?=[${c}])`,'g'),new RegExp(`${r}${x}(?=[${c}])`,'g'),r+x+'\u200c']);
const ottu=(t,how)=>how!=='easy'&&how!=='all'?t:OTTU.reduce((s,[any,r,to])=>(how==='all'?s.replace(any,'$1$2\u200c'):s).replace(r,to),t);
/* for the search: any script, any spelling, without marks */
const plain=t=>toEn(t.replace(SV,'')).normalize('NFD').replace(/[\u0300-\u036f]/g,m=>m==='\u0325'?'i':m==='\u0323'?'\ue000':'').replace(/([rl])\ue000/g,'$1i').replace(/\ue000/g,'').toLowerCase()
 .replace(/sh/g,'s').replace(/([kgcjtdpb])h+/g,'$1').replace(/aa/g,'a').replace(/ee/g,'i').replace(/oo/g,'u').replace(/w/g,'v').replace(/ru(?=[^aeiou]|$)/g,'ri').replace(/m/g,'n').replace(/[^a-z0-9]/g,'').replace(/(.)\1+/g,'$1');
let N=[],B=[],o={s:'',l2:'',l3:'',sv:true,ra:'std',p:null,z:1,dark:false},hits=[],at=-1,own=false;
const block=e=>{while(e!==document.body&&/^(inline|contents|ruby)/.test(getComputedStyle(e).display))e=e.parentElement;return e};
function read(){const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,n=>!n.data.trim()||n.parentElement.closest(SKIP)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT),M=new Map();
 while(w.nextNode()){const n=w.currentNode,e=block(n.parentElement);let b=M.get(e);if(!b){M.set(e,b={e,n:[],l2:null,l3:null});B.push(b)}const x={n,t:n.data,k:INDIC.test(n.data)&&!n.parentElement.closest('[data-keep]')};b.n.push(x);if(x.k)N.push(x)}
 for(const b of B){b.t=b.n.map(x=>x.t).join('');if(b.t.length<260&&b.n.some(x=>x.k))b.e.classList.add('doc-ln')}}
/* one text as html: the consonants apart, and the sound of the chosen letters after them */
const dress=t=>{t=ottu(t,o.ra);return LETTERS.mark(esc(t),/[\u0c80-\u0cff]/.test(t)?'kan':'dev',{...o.p,ra:o.ra})};
/* the meanings written in a document: [data-meaning=en or kn], or the classes me and mk of the pages made for this site */
const MG='[data-meaning],.me,.mk',tongue=e=>e.dataset.meaning||(e.matches('.mk')?'kn':'en');
const meanings=()=>{const R=[];let P=null,r;for(const e of document.querySelectorAll('h1,h2,h3,'+MG)){if(e.closest('header,nav,dialog')||e.parentElement.closest(MG))continue;const t=e.textContent.replace(/\s+/g,' ').trim();
  if(!e.matches(MG)){R.push({h:B.filter(b=>e.contains(b.e)).map(b=>b.n.filter(x=>b.e!==e||x.n.parentElement.closest('small')===null||getComputedStyle(x.n.parentElement).display!=='block').map(x=>x.n.data).join('').trim()).filter(Boolean).join(' · ').slice(0,160)||t.slice(0,160)});P=null;continue}
  const k=tongue(e);if(P!==e.parentElement||r[k]){P=e.parentElement;const f=B.find(b=>b.t.trim()&&P.contains(b.e)&&!b.e.closest(MG+',.src'));r={w:f?f.t.replace(SV,'').replace(/\s+/g,' ').trim().slice(0,60):'',en:'',kn:''};R.push(r)}r[k]=t}return R};
/* first language None, where there are meanings: the second language alone, or no lines at all */
const bare=()=>o.s==='none'&&!!document.querySelector(MG);
function draw(){const none=bare(),o=none?{...O(),s:O().l2,l2:O().l3,l3:''}:O(),f=TO[o.s]||TO[''];const away=none&&!o.s;
 for(const b of B)b.e.classList.toggle('doc-off',away&&b.n.some(x=>x.k)&&!/[A-Za-z]{3}/.test(b.t)&&!b.e.closest('h1,h2,h3,h4,nav,header')&&!b.e.querySelector(MG));
 if(away&&![...document.querySelectorAll(MG)].some(e=>e.getClientRects().length)){const b=document.querySelector('[data-choices] button[data-shows=meaning][aria-pressed=false]');if(b){b.click();out({doc:'choices',choices:choices()})}}
 for(const x of N){let t=o.sv?x.t:x.t.replace(SV,'');t=f(t);let el=x.n;
  if(o.p&&o.s!=='en'){t=ottu(t,o.ra);const h=dress(t);if(h.includes('<')){el=document.createElement('span');el.innerHTML=h}}
  if(el===x.n){if(x.at&&x.at!==x.n){x.at.replaceWith(x.n)}if(x.n.data!==t)x.n.data=t}else (x.at||x.n).replaceWith(el);x.at=el}
 for(const b of B)for(const j of['l2','l3']){const k=b.n.filter(x=>x.k),l=o[j]&&o[j]!==o.s&&!(j==='l3'&&o.l3===o.l2)?o[j]:'';if(l&&k.length&&!b.e.closest('header')){const t=TO[l](b.n.filter(x=>x.k||!/[A-Za-z]/.test(x.t)).map(x=>o.sv?x.t:x.t.replace(SV,'')).join('').replace(/\s+/g,' ').trim());
   if(!b[j]){b[j]=document.createElement('span');b[j].className='doc-l2'}if(o.p&&l!=='en')b[j].innerHTML=dress(t);else b[j].textContent=t;b[j].lang=l==='en'?'sa-Latn':l;let q=j==='l3'&&b.l2||k.at(-1).at;while(q.parentElement&&q.parentElement!==b.e)q=q.parentElement;if(b[j].previousSibling!==q)q.after(b[j])}
  else if(b[j]){b[j].remove();b[j]=null}}
 document.documentElement.style.zoom=o.z===1?'':o.z;document.documentElement.classList.toggle('doc-dark',!!o.dark)}
/* the first block that can be seen, below a bar that stays at the top */
const bar=()=>{const h=[...document.querySelectorAll('body>header,body>nav')].filter(x=>/sticky|fixed/.test(getComputedStyle(x).position));return h.length?Math.max(...h.map(x=>x.getBoundingClientRect().bottom)):0};
const to=(e,mid)=>{e.scrollIntoView({block:mid?'center':'start'});if(!mid)scrollBy(0,-bar()-8)};
const top=()=>{const y=bar()+4;let i=B.findIndex(b=>!b.e.closest('header')&&(r=>r.height&&r.bottom>y)(b.e.getBoundingClientRect()));return Math.max(0,i)};
/* the document's own choices: [[heading, [[number of the button, label, is it on]]]] */
const own2=()=>[...document.querySelectorAll('[data-choices] button')],choices=()=>{const Q=own2();return[...document.querySelectorAll('[data-choices] [role=group]')].map(g=>[g.getAttribute('aria-label')||'',[...g.querySelectorAll('button')].map(b=>[Q.indexOf(b),b.textContent.trim(),b.getAttribute('aria-pressed')==='true'])])};
const O=()=>o;
function hold(f){const b=B[top()],y=b&&b.e.getBoundingClientRect().top;f();if(b&&scrollY>4)scrollBy(0,b.e.getBoundingClientRect().top-y)}
function find(q,step){if(q!=null){for(const b of hits)b.e.classList.remove('doc-hit','doc-now');const k=plain(q);hits=k.length>1?B.filter(b=>!b.e.closest('header')&&b.e.getClientRects().length&&(b.p??=plain(b.t)).includes(k)):[];for(const b of hits)b.e.classList.add('doc-hit');
   const from=top();at=hits.findIndex(b=>B.indexOf(b)>=from);if(at<0)at=0;step=0}
 if(hits.length){hits[at]?.e.classList.remove('doc-now');at=(at+(step||0)+hits.length)%hits.length;hits[at].e.classList.add('doc-now');to(hits[at].e,true)}out({doc:'found',n:hits.length,at})}
addEventListener('message',e=>{if(e.source!==parent||!e.data||!e.data.doc)return;const m=e.data;
 if(m.doc==='set'){o={...o,...m.o};if(own){o.s=o.l2=o.l3='';o.sv=true;o.ra='std';o.p=null;o.z=1}hold(draw)}
 else if(m.doc==='find')find(m.q,m.step);
 else if(m.doc==='go'){const b=B[m.i]&&(m.t==null||B[m.i].t.trim().startsWith(m.t))?B[m.i]:B.find(b=>b.t.trim().startsWith(m.t));if(b)to(b.e)}
 else if(m.doc==='here'){const i=top();if(B[i])out({doc:'here',i,t:B[i].t.trim().slice(0,60)})}
 else if(m.doc==='choose'){own2()[m.i]?.click();out({doc:'choices',choices:choices()})}
 else if(m.doc==='meanings')out({doc:'meanings',rows:meanings()});
 else if(m.doc==='print')print()});
addEventListener('keydown',e=>{if(e.key==='Escape'&&!e.defaultPrevented)out({doc:'close'})});
const start=()=>{const c=document.createElement('style');c.textContent='.doc-ln,.doc-l2{text-wrap:balance}.doc-l2{display:block;font-size:.82em;line-height:1.6;opacity:.78;text-indent:0;font-weight:400;margin-bottom:.3em}.hint{color:#00696f;font:400 .62em/1 system-ui,sans-serif;margin:0 .1em 0 .05em}b.rr{color:#c2107f;font-weight:700}html.doc-dark{filter:invert(.92) hue-rotate(180deg);background:#fff}html.doc-dark img,html.doc-dark video{filter:invert(1) hue-rotate(180deg)}.doc-off{display:none!important}.doc-hit{background:#ffe9a8!important;color:#2a0f08!important}.doc-now{outline:3px solid #e2a32a;outline-offset:2px}@media print{html{zoom:1!important;filter:none!important}html.doc-dark img{filter:none!important}.doc-hit{background:none!important}.doc-now{outline:0}}';
 document.head.append(c);own=!!document.querySelector('#opt #script');if(own2().length)document.documentElement.classList.add('doc-choices');read();
 const heads=B.map((b,i)=>[i,b]).filter(([,b])=>/^H[1-3]$/.test(b.e.tagName)&&!b.e.closest('header')).slice(0,300).map(([i,b])=>[i,b.t.trim().slice(0,80),+b.e.tagName[1]]);
 out({doc:'ready',own,heads,indic:N.length>0,choices:choices(),mean:document.querySelectorAll(MG).length})};
document.readyState==='loading'?addEventListener('DOMContentLoaded',()=>setTimeout(start)):setTimeout(start)}
