/* The meanings of all the verses of a text by themselves, to read, copy, print or save. Used by read.html, the Aradhanam pages and My documents.
   MEANINGS({title, scopes:[[key, label]], lang:'en'|'kn'|'both', kinds:['vm', …], get}) opens the window. get(scope, say) gives the rows, in order:
   {h} for a heading and {n, w, en, kn} for a verse: its number, or its first words where it has none, and the two meanings */
const MEANINGS=(()=>{
const esc=t=>String(t).replace(/[&<>"]/g,c=>`&#${c.charCodeAt(0)};`),LIMIT=300;let D,o,scope,lang,kinds,rows=[],turn=0;
const CSS=`#mgd{border:0;border-radius:16px;background:var(--bg,#fff);color:var(--ink,#111);width:min(720px,calc(100vw - 24px));max-height:88dvh;padding:0 20px 22px;overflow:auto}#mgd::backdrop{background:#0008}
#mgd .mh{position:sticky;top:0;z-index:1;background:var(--bg,#fff);display:flex;align-items:center;gap:10px;padding:12px 0;border-bottom:1px solid var(--line,#ccc)}#mgd .mh h2{flex:1;margin:0;font-size:21px;text-align:left;color:inherit}
#mgd .mb{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}#mgd .pill{margin:0;min-height:44px}#mgd .pill[aria-pressed=true]{background:var(--gold,#e2b04a);border-color:var(--gold,#e2b04a);color:#2a0f08;font-weight:600}#mgd .mt{margin:14px 0 -4px;font-weight:600;font-size:15px}#mgd .pill:disabled{opacity:.45}#mgd [role=status],#mgd .mw{font-size:15.5px;color:var(--soft,#555);margin:8px 0}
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
const list=R=>`<div class="mgl">${R.map(r=>{if(r.h)return`<h3>${esc(r.h)}</h3>`;
  const body=chosen(r).map(([k,B])=>(named(k)?`<p class="k">${LAB[k]}</p>`:'')+B.map(x=>(!r.sum&&x.t?`<p class="k t">${esc(x.t)}</p>`:'')+two(x).map(([l,t])=>String(t).split('\n').map(p=>`<p lang="${l}">${esc(p)}</p>`).join('')).join('')+(x.by?`<p class="by">${esc(x.by)}</p>`:'')).join('')).join('');
  return r.sum?`<div class="ms"><b>Summary: ${esc([lang!=='kn'&&r.t,lang!=='en'&&r.tk].filter(Boolean).join(' · '))}</b>${body}</div>`:`<div class="mr${r.n?'':' nw'}${body.length>1500?' lg':''}"><b>${esc(r.n||r.w||'')}</b><div>${body}</div></div>`}).join('')}</div>`;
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
  print(){let s=document.getElementById('mgs');if(!s){s=document.createElement('div');s.id='mgs';document.body.append(s)}s.innerHTML=`<h2>${esc(o.title)}</h2>`+list(shown());const r=document.documentElement;D.close();r.classList.add('mgp');addEventListener('afterprint',()=>{r.classList.remove('mgp');s.innerHTML=''},{once:true});document.fonts.ready.then(()=>print())},
  save(){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+text()],{type:'text/plain;charset=utf-8'}));a.download=o.title.replace(/[\\/:*?"<>|]+/g,' ').trim().slice(0,80)+' - meanings.txt';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);say('Saved as a text file.')}};
return q=>{o=q;scope=o.scopes[0][0];lang=o.lang||'en';kinds=new Set(o.kinds?.length?o.kinds:['vm']);
  if(!D){const c=document.createElement('style');c.textContent=CSS;document.head.append(c);D=document.createElement('dialog');D.id='mgd';D.setAttribute('aria-label','Meaning document');document.body.append(D);
    /* this window answers its own buttons; the page around it has other uses for them */
    D.addEventListener('click',e=>{e.stopPropagation();if(e.target===D)return D.close();const b=e.target.closest('button');if(!b)return;const[k,v]=(b.dataset.mg||'').split(':');
      if('mgx' in b.dataset)D.close();else if(b.dataset.do)DO[b.dataset.do]();else if(k==='s'){scope=v;load()}else if(k==='l'){lang=v;show()}else if(k==='k'){kinds.has(v)?kinds.delete(v):kinds.add(v);if(!kinds.size)kinds.add(v);show()}})}
  const seg=(k,L)=>`<div class="mb" role="group">${L.map(([v,l])=>`<button class="pill" data-mg="${k}:${v}">${l}</button>`).join('')}</div>`;
  D.innerHTML=`<div class="mh"><h2>Meaning document</h2><button class="pill" data-mgx>Done</button></div>${o.scopes.length>1?'<p class="mt">How much</p>'+seg('s',o.scopes.map(([k,l])=>[k,esc(l)])):''}<p class="mt">What to include</p>${seg('k',KIND)}<p class="mw"></p><p class="mt">Language</p>${seg('l',[['en','English'],['kn','<span lang="kn">ಕನ್ನಡ</span>'],['both','Both']])}<div class="mb"><button class="pill" data-do="copy">Copy</button><button class="pill" data-do="print">Save as PDF, or print</button><button class="pill" data-do="save">Save as text</button></div><p role="status"></p><div class="ml"></div>`;
  D.showModal();load()}})();
