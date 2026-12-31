/* The index of a document that is printed or saved: its headings, or the numbers of its verses where it has no more than one heading.
   In a saved page it stands on the left (on a phone, under Contents at the top). On paper and in a PDF, as chosen: down the left side of
   every page, on a page of its own at the front, or nowhere. Of a list too long for the side only the main headings stand there, or every
   second, third … one.
   TOC.nav([{id, t, sub, num}]) gives the index; the text beside it goes in an element with class tocm */
const TOC=(()=>{const esc=t=>String(t).replace(/[&<>"]/g,c=>`&#${c.charCodeAt(0)};`),SIDE=88,KEY='ct-toc';
/* Safari, and every browser on an iPhone, does not repeat the side on every page. There each page gets a copy of its own: boxes that float one
   under the other, each too tall to share a page. The pages are counted first, by measuring the text as it will be on paper */
const fill=()=>{document.querySelectorAll('.tocx').forEach(e=>e.remove());const n=document.querySelector('.toc-side'),u=navigator.userAgent;
  if(!n||!/AppleWebKit/.test(u)||/Chrome|Chromium|Android/.test(u))return;
  const root=document.documentElement;root.classList.add('tocf');
  const css=[...document.styleSheets].flatMap(s=>{try{return[...s.cssRules]}catch{return[]}}),pg=css.filter(r=>r.type===6).map(r=>r.cssText).join(' '),mm=/letter/i.test(pg)?[215.9,279.4]:[210,297],m=+(/margin:\s*([\d.]+)mm/.exec(pg)||[])[1]||14,px=96/25.4*.94; /* Safari prints that much larger */
  const M=css.filter(r=>r.type===4&&/print|screen/.test(r.media.mediaText)).map(r=>[r,r.media.mediaText]),b=document.body,was=b.style.cssText;
  M.forEach(([r,t])=>{r.media.mediaText=/print/.test(t)?'all':'not all'});b.style.cssText=was+`;width:${(mm[0]-2*m)*px}px!important;box-sizing:border-box!important`;
  let pages=1;const H=(mm[1]-2*m)*px,box=n.nextElementSibling,y0=box?box.getBoundingClientRect().top:0;let end=H,add=0;
  const walk=e=>{for(const c of e.children){const s=getComputedStyle(c);if(s.display==='none'||s.position==='absolute'||s.position==='fixed')continue;const r=c.getBoundingClientRect();if(!r.height)continue;
      const top=()=>r.top-y0+add;if(/page|always/.test(s.breakBefore)&&top()>end-H+1){add+=end-top();end+=H;pages++}
      while(top()>=end){end+=H;pages++}
      if(top()+r.height<=end)continue;
      if(s.breakInside.startsWith('avoid')&&r.height<H){add+=end-top();end+=H;pages++}
      else if([...c.children].some(k=>!/^inline|^contents/.test(getComputedStyle(k).display)))walk(c);
      else while(top()+r.height>end){end+=H;pages++}}};
  if(box)walk(box);
  M.forEach(([r,t])=>{r.media.mediaText=t});b.style.cssText=was;
  const c=n.cloneNode(true);c.removeAttribute('id');c.classList.add('tocx');c.setAttribute('aria-hidden','true');c.querySelectorAll('.x').forEach(e=>e.remove());for(let i=1;i<pages;i++)n.after(c.cloneNode(true))};
const mode=()=>{let v=null;try{v=JSON.parse(localStorage.getItem(KEY))}catch{}return['side','front','off'].includes(v)?v:'side'};
const css=`.toc a{display:block;color:inherit;text-decoration:none;padding:5px 8px;border-radius:6px}.toc a.s{padding-left:22px}.toc summary{font-weight:600;padding:6px 8px;cursor:pointer}.toc.num div{display:flex;flex-wrap:wrap}
@media screen{.tocx{display:none!important}.tocw{display:grid;grid-template-columns:230px minmax(0,1fr);gap:0 28px;max-width:1080px;margin:0 auto;padding:0 16px}.toc{position:sticky;top:0;align-self:start;height:100vh;overflow:auto;box-sizing:border-box;padding:16px 10px 16px 0;border-right:1px solid #d9c9b5;font:15px/1.35 system-ui,sans-serif}.toc a:hover{background:#8881}.toc a:focus-visible,.toc summary:focus-visible{outline:2px solid #b8860b}
.tocm{min-width:0;padding:16px 0 60px}.tocm [id]{scroll-margin-top:16px}}
@media screen and (max-width:760px){.tocw{display:block}.toc{height:auto;max-height:70vh;padding:4px 0;border:0;border-bottom:1px solid #d9c9b5;background:var(--bg,#fff);z-index:3}.toc a{padding:10px 8px}.toc a.s{padding-left:22px}.tocm [id]{scroll-margin-top:56px}}
@media print{.toc{color:#333;font-family:system-ui,sans-serif}.toc details::details-content{content-visibility:visible;height:auto}.toc summary{list-style:none;padding:0 0 3px}.toc summary::-webkit-details-marker{display:none}.toc a{padding:0;border-radius:0}.toc-off{display:none!important}
.toc-side{position:fixed;left:0;top:0;width:31mm;font-size:var(--tf);line-height:1.22;border-right:.3mm solid #d9c9b5;padding-right:1mm;box-sizing:border-box}.toc-side a{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.toc-side a.s{padding-left:2.5mm}.toc-side.num a{width:8mm}.toc-side a.x{display:none}.tocf .toc-side{position:static;float:left;clear:left;break-inside:avoid;height:62vh}.tocf body>.toc-side{margin-left:-35mm}.toc-side+.tocm{margin-left:35mm}.toc-side+.tocm .sheet-part:not(.cp) .verse{display:block}.toc-side+.tocm .sheet-part:not(.cp) .num{display:flex;flex-wrap:wrap;gap:0 10px;align-items:baseline;margin:0 0 4px}
.toc-front{break-after:page;font-size:10.5pt;line-height:1.5}.toc-front summary{font-size:15pt}.toc-front:not(.num) div{columns:2;column-gap:10mm}.toc-front a{break-inside:avoid}.toc-front a.s{padding-left:5mm}.toc-front.num{break-after:auto;margin-bottom:6mm}.toc-front.num a{margin-right:3mm}}`;
/* the size of the letters at the side: as large as the page has room for, in points */
const nav=L=>{if(L.length<2)return'';const num=L[0].num,room=num?SIDE*3:SIDE;let K=L;if(K.length>room&&L.some(x=>!x.sub))K=L.filter(x=>!x.sub);
  if(K.length>room){const k=Math.ceil(K.length/room);K=K.filter((_,i)=>i%k===0)}const keep=new Set(K),rows=num?Math.ceil(K.length/3):K.length,at=mode();
  return`<nav class="toc toc-${at}${num?' num':''}" style="--tf:${Math.min(9,Math.floor(640/(rows+2)/1.22*10)/10)}pt" aria-label="Contents"><details open><summary>Contents</summary><div>${L.map(x=>`<a href="#${x.id}"${x.sub||!keep.has(x)?` class="${x.sub?'s':''}${keep.has(x)?'':' x'}"`:''}>${esc(x.t)}</a>`).join('')}</div></details></nav>`};
const pick=()=>`<label class="tocp">Index in the PDF or on paper <select data-toc>${[['side','On the left of every page'],['front','On the first page'],['off','None']].map(([v,l])=>`<option value="${v}"${v===mode()?' selected':''}>${l}</option>`).join('')}</select></label>`;
document.addEventListener('change',e=>{if(e.target.matches?.('[data-toc]'))try{localStorage.setItem(KEY,JSON.stringify(e.target.value))}catch{}},true);
/* in a saved page: on a phone the list is closed at first and after a choice */
const js=`const tocFill=${fill};(()=>{const d=document.querySelector('.toc details'),m=matchMedia('(max-width:760px)');if(!d)return;const f=()=>{d.open=!m.matches};f();m.addEventListener('change',f);d.addEventListener('click',e=>{if(e.target.closest('a')&&m.matches)d.open=false});let was;addEventListener('beforeprint',()=>{was=d.open;d.open=true;tocFill()});addEventListener('afterprint',()=>{d.open=was})})()`;
return{nav,pick,css,js,fill}})();
/* The meanings of all the verses of a text by themselves, to read, copy, print or save. Used by read.html, the Aradhanam pages and My documents.
   MEANINGS({title, scopes:[[key, label]], lang:'en'|'kn'|'both', kinds:['vm', …], get}) opens the window. get(scope, say) gives the rows, in order:
   {h} for a heading and {n, w, en, kn} for a verse: its number, or its first words where it has none, and the two meanings */
const MEANINGS=(()=>{
const esc=t=>String(t).replace(/[&<>"]/g,c=>`&#${c.charCodeAt(0)};`),LIMIT=300;let D,o,scope,lang,kinds,rows=[],turn=0;
const CSS=`#mgd{border:0;border-radius:16px;background:var(--bg,#fff);color:var(--ink,#111);width:min(720px,calc(100vw - 24px));max-height:88dvh;padding:0 20px 22px;overflow:auto}#mgd::backdrop{background:#0008}
#mgd .mh{position:sticky;top:0;z-index:1;background:var(--bg,#fff);display:flex;align-items:center;gap:10px;padding:12px 0;border-bottom:1px solid var(--line,#ccc)}#mgd .mh h2{flex:1;margin:0;font-size:21px;text-align:left;color:inherit}
#mgd .mb{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}#mgd .pill{margin:0;min-height:44px}#mgd .pill[aria-pressed=true]{background:var(--gold,#e2b04a);border-color:var(--gold,#e2b04a);color:#2a0f08;font-weight:600}#mgd .mi{margin:0 0 8px}.tocp{display:block;font-size:15.5px}.tocp select{display:block;min-height:44px;margin-top:4px;font:inherit;max-width:100%}#mgd .mt{margin:14px 0 -4px;font-weight:600;font-size:15px}#mgd .pill:disabled{opacity:.45}#mgd [role=status],#mgd .mw{font-size:15.5px;color:var(--soft,#555);margin:8px 0}
.mgl h3{font-size:18px;margin:22px 0 8px;break-after:avoid}.mgl .mr{display:grid;grid-template-columns:auto minmax(0,1fr);gap:0 12px;margin:0 0 14px;break-inside:avoid}.mgl .mr>b{min-width:2.2em;font-weight:600;color:var(--red,#a8141a)}.mgl .mr.nw{display:block}.mgl .mr.nw>b{display:block;font-size:.86em}.mgl p{margin:0 0 4px;font-size:17px;line-height:1.6;color:inherit;max-width:none}.mgl p.k{font-size:14.5px;font-weight:600;color:var(--soft,#555);margin-top:8px;break-after:avoid}.mgl div>.k:first-child{margin-top:0}.mgl .mr.lg{break-inside:auto}.mgl p.by{font-weight:400;font-size:13.5px;color:var(--soft,#555)}.mgl .ms{border-left:4px solid var(--gold,#e2b04a);padding:4px 0 4px 14px;margin:0 0 18px;break-inside:avoid}
#mgs{display:none}@media print{html.mgp body>*{display:none!important}html.mgp body>#mgs{display:block!important}#mgs{color:#111;background:#fff}#mgs h2{font-size:20px;margin:0 0 12px;color:#111}#mgs .mgl p{font-size:15px;line-height:1.5}#mgs .mgl .k{font-size:12.5px;color:#555}#mgs .mgl .by{font-size:11.5px;color:#555}#mgs .mgl .mr>b{color:#a8141a}}`;
/* what the document holds. A row has en and kn for the whole verse, and more[kind] = [{t: small heading, en, kn, by: source}] for the others;
   a summary is a row of its own, {sum:1, t, tk, en, kn, by}, before its first verse */
const KIND=[['vm','Whole verse'],['wm','Word by word'],['lm','Line by line'],['ia','Inner meaning, written by AI'],['ip','Inner meaning, from pravachanam'],['sum','Summary by chapter']];
const LAB={wm:'Word by word',lm:'Line by line',ia:'Inner meaning, written by AI',ip:'Inner meaning, from pravachanam'};
const ok=x=>lang==='both'?x.en||x.kn:x[lang],bits=(r,k)=>(k==='vm'?[r]:r.more?.[k]||[]).filter(ok);
const chosen=r=>r.h?[]:r.sum?kinds.has('sum')&&ok(r)?[['sum',[r]]]:[]:KIND.filter(([k])=>k!=='sum'&&kinds.has(k)).map(([k])=>[k,bits(r,k)]).filter(x=>x[1].length);
const has=r=>chosen(r).length>0,there=k=>rows.some(r=>!r.h&&(k==='sum'?r.sum:!r.sum&&(k==='vm'?r.en||r.kn:r.more?.[k]?.length)));
const two=x=>[lang!=='kn'&&x.en&&['en',x.en],lang!=='en'&&x.kn&&['kn',x.kn]].filter(Boolean);
/* the kind is named above it when more than one kind is chosen, or when it is written by AI or taken from a talk. The whole verse comes
   first, right beside the number, and needs no name */
const named=k=>k!=='sum'&&k!=='vm'&&(/^i/.test(k)||[...kinds].filter(x=>x!=='sum').length>1);
const list=(R,p='')=>`<div class="mgl">${R.map((r,i)=>{const at=p&&` id="${p}${i}"`;if(r.h)return`<h3${at}>${esc(r.h)}</h3>`;
  const body=chosen(r).map(([k,B])=>(named(k)?`<p class="k">${LAB[k]}</p>`:'')+B.map(x=>(!r.sum&&x.t?`<p class="k t">${esc(x.t)}</p>`:'')+two(x).map(([l,t])=>String(t).split('\n').map(p=>`<p lang="${l}">${esc(p)}</p>`).join('')).join('')+(x.by?`<p class="by">${esc(x.by)}</p>`:'')).join('')).join('');
  return r.sum?`<div class="ms"><b>Summary: ${esc([lang!=='kn'&&r.t,lang!=='en'&&r.tk].filter(Boolean).join(' · '))}</b>${body}</div>`:`<div class="mr${r.n?'':' nw'}${body.length>1500?' lg':''}"${at}><b>${esc(r.n||r.w||'')}</b><div>${body}</div></div>`}).join('')}</div>`;
/* the whole document with its index: the headings; the verses by number where there is one heading or none */
const doc=()=>{const R=shown(),H=R.map((r,i)=>({r,i})).filter(x=>x.r.h),V=R.map((r,i)=>({r,i})).filter(x=>x.r.n),L=H.length>1?H.map(({r,i})=>({id:'g'+i,t:r.h,sub:!r.top&&H.some(x=>x.r.top)})):V.map(({r,i})=>({id:'g'+i,t:r.n,num:1}));
  return`<div class="tocw">${TOC.nav(L)}<div class="tocm"><h2>${esc(o.title)}</h2>${list(R,'g')}</div></div>`};
/* the rows that have what is asked for, and the headings that have such a row below them */
const shown=()=>{const keep=new Set();let top=null,h=null;for(const r of rows){if(r.top){top=r;h=null}else if(r.h)h=r;else if(has(r)){keep.add(r);keep.add(top);keep.add(h)}}return rows.filter(r=>keep.has(r))};
const verses=R=>R.filter(r=>!r.h&&!r.sum).length;
const text=()=>o.title+'\n\n'+shown().map(r=>{if(r.h)return'\n'+r.h+'\n';
  const body=chosen(r).flatMap(([k,B])=>[named(k)&&LAB[k]+':',...B.flatMap(x=>[!r.sum&&x.t,...two(x).map(y=>y[1]),x.by&&`(${x.by})`])]).filter(Boolean),head=r.sum?'Summary: '+[lang!=='kn'&&r.t,lang!=='en'&&r.tk].filter(Boolean).join(' · '):r.n?r.n+'.':r.w||'';
  return(r.n&&body.length===1?head+' '+body[0]:[head,...body].filter(Boolean).join('\n'))+'\n'}).join('\n').trim()+'\n';
const say=t=>{D.querySelector('[role=status]').textContent=t};
const paint=()=>{for(const b of D.querySelectorAll('[data-mg]')){const[k,v]=b.dataset.mg.split(':');if(v)b.setAttribute('aria-pressed',String(k==='k'?kinds.has(v)&&there(v):(k==='s'?scope:lang)===v))}};
const show=()=>{const none=[];for(const b of D.querySelectorAll('[data-mg^="k:"]')){const k=b.dataset.mg.slice(2);b.disabled=!there(k);if(b.disabled)none.push(b.textContent)}
  D.querySelector('.mw').textContent=none.length?`Not written yet for ${scope==='all'?'this text':'this part'}: ${none.join(', ')}.`:'';
  if(![...kinds].some(there)&&there('vm'))kinds.add('vm');
  paint();const R=shown(),n=verses(R),m=R.filter(r=>r.sum).length,miss=n?verses(rows)-n:0;for(const b of D.querySelectorAll('[data-do]'))b.disabled=!n&&!m;
  let k=0;const cut=R.findIndex(r=>!r.h&&!r.sum&&++k>LIMIT);D.querySelector('.ml').innerHTML=list(cut<0?R:R.slice(0,cut));
  say(n||m?`${[n&&`${n.toLocaleString('en')} ${n===1?'verse':'verses'}`,m&&`${m} ${m===1?'summary':'summaries'}`].filter(Boolean).join(' and ')}.${miss?` ${miss.toLocaleString('en')} more ${miss===1?'has':'have'} none of these meanings in this language.`:''}${cut<0?'':` The first ${LIMIT} are shown here. Copy, print and save have them all.`}`:'There are no meanings here for these choices.')};
const load=async()=>{const my=++turn;rows=[];paint();D.querySelector('.ml').innerHTML='';for(const b of D.querySelectorAll('[data-do]'))b.disabled=true;say('Collecting the meanings…');
  try{const R=await o.get(scope,t=>my===turn&&say(t));if(my!==turn)return;rows=R;show()}catch{if(my===turn)say('Not every part loaded. Check your connection, then choose again.')}};
const DO={
  async copy(){const t=text();try{await navigator.clipboard.writeText(t)}catch{const a=document.createElement('textarea');a.value=t;D.append(a);a.select();const ok=document.execCommand('copy');a.remove();if(!ok)return say('This browser did not allow copying. Use Save as text.')}say('Copied. Paste it where you want it.')},
  print(){let s=document.getElementById('mgs');if(!s){s=document.createElement('div');s.id='mgs';document.body.append(s)}s.innerHTML=doc();const r=document.documentElement;D.close();r.classList.add('mgp');addEventListener('afterprint',()=>{r.classList.remove('mgp');s.innerHTML=''},{once:true});document.fonts.ready.then(()=>{TOC.fill();print()})},
  page(){give(`<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${esc(o.title)} - meanings</title><style>body{margin:0;background:var(--bg);color:var(--ink);font-family:system-ui,"Noto Sans Kannada","Kannada Sangam MN",sans-serif;color-scheme:light dark;--bg:#fff;--ink:#1b1513;--soft:#555;--red:#a8141a;--gold:#e2b04a}@media screen and (prefers-color-scheme:dark){body{--bg:#141011;--ink:#f4ece6;--soft:#c4b5ab;--red:#ff7a6b}}h2{font-size:24px;margin:0 0 12px}@page{margin:14mm}${CSS.slice(CSS.indexOf('.mgl h3'),CSS.indexOf('#mgs{display'))}${TOC.css}</style></head><body>${doc()}<script>${TOC.js}<\/script></body></html>`,'html','text/html')},
  save(){give('\ufeff'+text(),'txt','text/plain')}};
const give=(t,ext,type)=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:type+';charset=utf-8'}));a.download=o.title.replace(/[\\/:*?"<>|]+/g,' ').trim().slice(0,80)+' - meanings.'+ext;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);say(ext==='html'?'Saved. Open the file in any browser; it needs no internet.':'Saved as a text file.')};
return q=>{o=q;scope=o.scopes[0][0];lang=o.lang||'en';kinds=new Set(o.kinds?.length?o.kinds:['vm']);
  if(!D){const c=document.createElement('style');c.textContent=CSS+TOC.css;document.head.append(c);D=document.createElement('dialog');D.id='mgd';D.setAttribute('aria-label','Meaning document');document.body.append(D);
    /* this window answers its own buttons; the page around it has other uses for them */
    D.addEventListener('click',e=>{e.stopPropagation();if(e.target===D)return D.close();const b=e.target.closest('button');if(!b)return;const[k,v]=(b.dataset.mg||'').split(':');
      if('mgx' in b.dataset)D.close();else if(b.dataset.do)DO[b.dataset.do]();else if(k==='s'){scope=v;load()}else if(k==='l'){lang=v;show()}else if(k==='k'){kinds.has(v)?kinds.delete(v):kinds.add(v);if(!kinds.size)kinds.add(v);show()}})}
  const seg=(k,L)=>`<div class="mb" role="group">${L.map(([v,l])=>`<button class="pill" data-mg="${k}:${v}">${l}</button>`).join('')}</div>`;
  D.innerHTML=`<div class="mh"><h2>Meaning document</h2><button class="pill" data-mgx>Done</button></div>${o.scopes.length>1?'<p class="mt">How much</p>'+seg('s',o.scopes.map(([k,l])=>[k,esc(l)])):''}<p class="mt">What to include</p>${seg('k',KIND)}<p class="mw"></p><p class="mt">Language</p>${seg('l',[['en','English'],['kn','<span lang="kn">ಕನ್ನಡ</span>'],['both','Both']])}<div class="mb"><button class="pill" data-do="copy">Copy</button><button class="pill" data-do="print">Save as PDF, or print</button><button class="pill" data-do="page">Save as a web page</button><button class="pill" data-do="save">Save as text</button></div><p class="mi">${TOC.pick()}</p><p role="status"></p><div class="ml"></div>`;
  D.showModal();load()}})();
