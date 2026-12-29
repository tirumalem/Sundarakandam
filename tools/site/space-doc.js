/* Reading features for a visitor's own page or text file, opened in My documents (space.html).
   DOC(cfg) runs inside the frame of the document, which is apart from this site; it is put there as text, after letters.js. It changes only what is
   shown, never the file. The two sides speak by messages: {doc:'set',o} {doc:'find',q,step} {doc:'go',i,t} {doc:'here'} {doc:'print'} go in,
   {doc:'ready',own,heads,indic} {doc:'found',n,at} {doc:'here',i,t} {doc:'keep',k,v} come out. */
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
/* for the search: any script, any spelling, without marks */
const plain=t=>toEn(t.replace(SV,'')).normalize('NFD').replace(/[\u0300-\u036f]/g,m=>m==='\u0325'?'i':m==='\u0323'?'\ue000':'').replace(/([rl])\ue000/g,'$1i').replace(/\ue000/g,'').toLowerCase()
 .replace(/sh/g,'s').replace(/([kgcjtdpb])h+/g,'$1').replace(/aa/g,'a').replace(/ee/g,'i').replace(/oo/g,'u').replace(/w/g,'v').replace(/ru(?=[^aeiou]|$)/g,'ri').replace(/m/g,'n').replace(/[^a-z0-9]/g,'').replace(/(.)\1+/g,'$1');
let N=[],B=[],o={s:'',l2:'',sv:true,h:'',z:1},hits=[],at=-1,own=false;
const block=e=>{while(e!==document.body&&/^(inline|contents|ruby)/.test(getComputedStyle(e).display))e=e.parentElement;return e};
function read(){const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,n=>!n.data.trim()||n.parentElement.closest(SKIP)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT),M=new Map();
 while(w.nextNode()){const n=w.currentNode,e=block(n.parentElement);let b=M.get(e);if(!b){M.set(e,b={e,n:[],l2:null});B.push(b)}const x={n,t:n.data,k:INDIC.test(n.data)};b.n.push(x);if(x.k)N.push(x)}
 for(const b of B)b.t=b.n.map(x=>x.t).join('')}
function draw(){const f=TO[o.s]||TO[''],p=o.h?{lk:LETTERS_FOR[o.h],ld:LETTERS_FOR[o.h],ok:'on',od:'on',lt:'both'}:null;
 for(const x of N){let t=o.sv?x.t:x.t.replace(SV,'');t=f(t);let el=x.n;
  if(p&&o.s!=='en'){const h=LETTERS.mark(esc(t),/[\u0c80-\u0cff]/.test(t)?'kan':'dev',p);if(h.includes('class="hint"')){el=document.createElement('span');el.innerHTML=h}}
  if(el===x.n){if(x.at&&x.at!==x.n){x.at.replaceWith(x.n)}if(x.n.data!==t)x.n.data=t}else (x.at||x.n).replaceWith(el);x.at=el}
 for(const b of B){const k=b.n.filter(x=>x.k);if(o.l2&&k.length&&!b.e.closest('header')){const t=TO[o.l2](b.n.filter(x=>x.k||!/[A-Za-z]/.test(x.t)).map(x=>o.sv?x.t:x.t.replace(SV,'')).join('').replace(/\s+/g,' ').trim());
   if(!b.l2){b.l2=document.createElement('span');b.l2.className='doc-l2'}b.l2.textContent=t;b.l2.lang=o.l2==='en'?'sa-Latn':o.l2;let q=k.at(-1).at;while(q.parentElement&&q.parentElement!==b.e)q=q.parentElement;if(b.l2.previousSibling!==q)q.after(b.l2)}
  else if(b.l2){b.l2.remove();b.l2=null}}
 document.documentElement.style.zoom=o.z===1?'':o.z}
const LETTERS_FOR={five:['gh','G','C','J','Y'],heavy:['kh','gh','C','J','Th','Dh','th','dh','ph','bh']};
/* the first block that can be seen, below a bar that stays at the top */
const bar=()=>{const h=[...document.querySelectorAll('body>header,body>nav')].filter(x=>/sticky|fixed/.test(getComputedStyle(x).position));return h.length?Math.max(...h.map(x=>x.getBoundingClientRect().bottom)):0};
const to=(e,mid)=>{e.scrollIntoView({block:mid?'center':'start'});if(!mid)scrollBy(0,-bar()-8)};
const top=()=>{const y=bar()+4;let i=B.findIndex(b=>!b.e.closest('header')&&(r=>r.height&&r.bottom>y)(b.e.getBoundingClientRect()));return Math.max(0,i)};
function hold(f){const b=B[top()],y=b&&b.e.getBoundingClientRect().top;f();if(b&&scrollY>4)scrollBy(0,b.e.getBoundingClientRect().top-y)}
function find(q,step){if(q!=null){for(const b of hits)b.e.classList.remove('doc-hit','doc-now');const k=plain(q);hits=k.length>1?B.filter(b=>!b.e.closest('header')&&(b.p??=plain(b.t)).includes(k)):[];for(const b of hits)b.e.classList.add('doc-hit');
   const from=top();at=hits.findIndex(b=>B.indexOf(b)>=from);if(at<0)at=0;step=0}
 if(hits.length){hits[at]?.e.classList.remove('doc-now');at=(at+(step||0)+hits.length)%hits.length;hits[at].e.classList.add('doc-now');to(hits[at].e,true)}out({doc:'found',n:hits.length,at})}
addEventListener('message',e=>{if(e.source!==parent||!e.data||!e.data.doc)return;const m=e.data;
 if(m.doc==='set'){o={...o,...m.o};if(own){o.s=o.l2=o.h='';o.sv=true;o.z=1}hold(draw)}
 else if(m.doc==='find')find(m.q,m.step);
 else if(m.doc==='go'){const b=B[m.i]&&(m.t==null||B[m.i].t.trim().startsWith(m.t))?B[m.i]:B.find(b=>b.t.trim().startsWith(m.t));if(b)to(b.e)}
 else if(m.doc==='here'){const i=top();if(B[i])out({doc:'here',i,t:B[i].t.trim().slice(0,60)})}
 else if(m.doc==='print')print()});
addEventListener('keydown',e=>{if(e.key==='Escape'&&!e.defaultPrevented)out({doc:'close'})});
const start=()=>{const c=document.createElement('style');c.textContent='.doc-l2{display:block;font-size:.82em;line-height:1.6;opacity:.78;text-indent:0;font-weight:400;margin-bottom:.3em}.hint{color:#00696f;font:400 .62em/1 system-ui,sans-serif;margin:0 .1em 0 .05em}.doc-hit{background:#ffe9a8!important;color:#2a0f08!important}.doc-now{outline:3px solid #e2a32a;outline-offset:2px}@media print{html{zoom:1!important}.doc-hit{background:none!important}.doc-now{outline:0}}';
 document.head.append(c);own=!!document.querySelector('#opt #script');read();
 const heads=B.map((b,i)=>[i,b]).filter(([,b])=>/^H[1-3]$/.test(b.e.tagName)&&!b.e.closest('header')).slice(0,300).map(([i,b])=>[i,b.t.trim().slice(0,80),+b.e.tagName[1]]);
 out({doc:'ready',own,heads,indic:N.length>0})};
document.readyState==='loading'?addEventListener('DOMContentLoaded',()=>setTimeout(start)):setTimeout(start)}
