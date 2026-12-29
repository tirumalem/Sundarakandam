/* The meanings of all the verses of a text by themselves, to read, copy, print or save. Used by read.html, the Aradhanam pages and My documents.
   MEANINGS({title, scopes:[[key, label]], lang:'en'|'kn'|'both', get}) opens the window. get(scope, say) gives the rows, in order:
   {h} for a heading and {n, w, en, kn} for a verse: its number, or its first words where it has none, and the two meanings */
const MEANINGS=(()=>{
const esc=t=>String(t).replace(/[&<>"]/g,c=>`&#${c.charCodeAt(0)};`),LIMIT=300;let D,o,scope,lang,rows=[],turn=0;
const CSS=`#mgd{border:0;border-radius:16px;background:var(--bg,#fff);color:var(--ink,#111);width:min(720px,calc(100vw - 24px));max-height:88dvh;padding:0 20px 22px;overflow:auto}#mgd::backdrop{background:#0008}
#mgd .mh{position:sticky;top:0;z-index:1;background:var(--bg,#fff);display:flex;align-items:center;gap:10px;padding:12px 0;border-bottom:1px solid var(--line,#ccc)}#mgd .mh h2{flex:1;margin:0;font-size:21px;text-align:left;color:inherit}
#mgd .mb{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}#mgd .pill{margin:0;min-height:44px}#mgd .pill[aria-pressed=true]{background:var(--gold,#e2b04a);border-color:var(--gold,#e2b04a);color:#2a0f08;font-weight:600}#mgd [role=status]{font-size:15.5px;color:var(--soft,#555);margin:8px 0}
.mgl h3{font-size:18px;margin:22px 0 8px;break-after:avoid}.mgl .mr{display:grid;grid-template-columns:auto minmax(0,1fr);gap:0 12px;margin:0 0 14px;break-inside:avoid}.mgl .mr>b{min-width:2.2em;font-weight:600;color:var(--red,#a8141a)}.mgl .mr.nw{display:block}.mgl .mr.nw>b{display:block;font-size:.86em}.mgl p{margin:0 0 4px;font-size:17px;line-height:1.6;color:inherit;max-width:none}
#mgs{display:none}@media print{html.mgp body>*{display:none!important}html.mgp body>#mgs{display:block!important}#mgs{color:#111;background:#fff}#mgs h2{font-size:20px;margin:0 0 12px;color:#111}#mgs .mgl p{font-size:15px;line-height:1.5}#mgs .mgl .mr>b{color:#a8141a}}`;
const has=r=>lang==='both'?r.en||r.kn:r[lang],list=R=>`<div class="mgl">${R.map(r=>r.h?`<h3>${esc(r.h)}</h3>`:`<div class="mr${r.n?'':' nw'}"><b>${esc(r.n||r.w||'')}</b><div>${lang!=='kn'&&r.en?`<p lang="en">${esc(r.en)}</p>`:''}${lang!=='en'&&r.kn?`<p lang="kn">${esc(r.kn)}</p>`:''}</div></div>`).join('')}</div>`;
/* the verses that have the meaning asked for, and the headings that have such a verse below them */
const shown=()=>{const keep=new Set();let top=null,h=null;for(const r of rows){if(r.top){top=r;h=null}else if(r.h)h=r;else if(has(r)){keep.add(r);keep.add(top);keep.add(h)}}return rows.filter(r=>keep.has(r))};
const verses=R=>R.filter(r=>!r.h).length;
const text=()=>o.title+'\n\n'+shown().map(r=>r.h?'\n'+r.h+'\n':[r.n?r.n+'.':r.w||'',lang!=='kn'&&r.en,lang!=='en'&&r.kn].filter(Boolean).join(r.n&&lang!=='both'?' ':'\n')+'\n').join('\n').trim()+'\n';
const say=t=>{D.querySelector('[role=status]').textContent=t};
const paint=()=>{for(const b of D.querySelectorAll('[data-mg]')){const[k,v]=b.dataset.mg.split(':');if(v)b.setAttribute('aria-pressed',String((k==='s'?scope:lang)===v))}};
const show=()=>{paint();const R=shown(),n=verses(R),miss=verses(rows)-n;for(const b of D.querySelectorAll('[data-do]'))b.disabled=!n;
  let k=0;const cut=R.findIndex(r=>!r.h&&++k>LIMIT);D.querySelector('.ml').innerHTML=list(cut<0?R:R.slice(0,cut));
  say(n?`${n.toLocaleString('en')} ${n===1?'verse':'verses'}.${miss?` ${miss.toLocaleString('en')} more ${miss===1?'has':'have'} no meaning in this language.`:''}${cut<0?'':` The first ${LIMIT} are shown here. Copy, print and save have them all.`}`:'There are no meanings here in this language.')};
const load=async()=>{const my=++turn;rows=[];paint();D.querySelector('.ml').innerHTML='';for(const b of D.querySelectorAll('[data-do]'))b.disabled=true;say('Collecting the meanings…');
  try{const R=await o.get(scope,t=>my===turn&&say(t));if(my!==turn)return;rows=R;show()}catch{if(my===turn)say('Not every part loaded. Check your connection, then choose again.')}};
const DO={
  async copy(){const t=text();try{await navigator.clipboard.writeText(t)}catch{const a=document.createElement('textarea');a.value=t;D.append(a);a.select();const ok=document.execCommand('copy');a.remove();if(!ok)return say('This browser did not allow copying. Use Save as text.')}say('Copied. Paste it where you want it.')},
  print(){let s=document.getElementById('mgs');if(!s){s=document.createElement('div');s.id='mgs';document.body.append(s)}s.innerHTML=`<h2>${esc(o.title)}</h2>`+list(shown());const r=document.documentElement;D.close();r.classList.add('mgp');addEventListener('afterprint',()=>{r.classList.remove('mgp');s.innerHTML=''},{once:true});document.fonts.ready.then(()=>print())},
  save(){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+text()],{type:'text/plain;charset=utf-8'}));a.download=o.title.replace(/[\\/:*?"<>|]+/g,' ').trim().slice(0,80)+' - meanings.txt';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);say('Saved as a text file.')}};
return q=>{o=q;scope=o.scopes[0][0];lang=o.lang||'en';
  if(!D){const c=document.createElement('style');c.textContent=CSS;document.head.append(c);D=document.createElement('dialog');D.id='mgd';D.setAttribute('aria-label','Meanings');document.body.append(D);
    /* this window answers its own buttons; the page around it has other uses for them */
    D.addEventListener('click',e=>{e.stopPropagation();if(e.target===D)return D.close();const b=e.target.closest('button');if(!b)return;const[k,v]=(b.dataset.mg||'').split(':');
      if('mgx' in b.dataset)D.close();else if(b.dataset.do)DO[b.dataset.do]();else if(k==='s'){scope=v;load()}else if(k==='l'){lang=v;show()}})}
  const seg=(k,L)=>`<div class="mb" role="group">${L.map(([v,l])=>`<button class="pill" data-mg="${k}:${v}">${l}</button>`).join('')}</div>`;
  D.innerHTML=`<div class="mh"><h2>Meanings</h2><button class="pill" data-mgx>Done</button></div>${o.scopes.length>1?seg('s',o.scopes.map(([k,l])=>[k,esc(l)])):''}${seg('l',[['en','English'],['kn','<span lang="kn">ಕನ್ನಡ</span>'],['both','Both']])}<div class="mb"><button class="pill" data-do="copy">Copy</button><button class="pill" data-do="print">Print, or save as PDF</button><button class="pill" data-do="save">Save as text</button></div><p role="status"></p><div class="ml"></div>`;
  D.showModal();load()}})();
