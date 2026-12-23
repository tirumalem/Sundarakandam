{
/* spelling differs from book to book: tiruppavai, thiruppaavai and tirupāvai should all find the same text */
const fold=t=>t.toLowerCase().replace(/ṛ/g,'ri').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/([tdkgbpcj])h/g,'$1').replace(/sh/g,'s').replace(/zh/g,'l').replace(/w/g,'v').replace(/ee/g,'i').replace(/oo/g,'u').replace(/y/g,'i').replace(/(.)\1+/g,'$1');
/* the names of the categories a text stands in are searched with it */
const inLists={};Object.values(LISTS).forEach(l=>l.items.forEach(i=>{if(typeof i==='string')(inLists[i]=inLists[i]||[]).push(l.name)}));
const words=Object.fromEntries(Object.entries(WORKS).map(([id,w])=>[id,fold([w.en,w.what,id,...(inLists[id]||[])].join(' '))+' '+[w.h,w.kn].join(' ')]));
const size=id=>{const d=DOCS[WORKS[id].docs[0][0]];const n=d.parts.reduce((a,p)=>a+p[1],0);return n?`${n.toLocaleString('en')} ${d.count}`:''};
const has=(w,n)=>/\d/.test(w.what)||!n;
const link=(x,i)=>`<li><a href="${esc(x.url||x.to||'#stotras/'+x.list)}"${x.url?' target="_blank" rel="noopener"':''}><strong class="${x.list?'fo':''}">${esc(x.en)}</strong><em>${esc(x.what)}</em></a></li>`;
const row=(id,i)=>{if(typeof id!=='string')return link(id);const w=WORKS[id],n=size(id);return `<li><a href="read.html#${w.docs[0][0]}">${w.h?`<b>${esc(w.h)}${w.kn&&w.kn!==w.h?' · '+esc(w.kn):''}</b>`:''}<strong>${i?i+'. ':''}${esc(w.en)}</strong><em>${esc(w.what)}${has(w,n)?'':' '+n+'.'}</em></a>${w.docs.length>1?`<div class="vers">${w.docs.map(([d,l])=>`<a class="pill" href="read.html#${d}">${esc(l)}</a>`).join('')}</div>`:''}</li>`};
const block=(name,ids,num)=>ids.length?`<h2 class="grp">${esc(name)}<small>${ids.length} ${ids.length===1?'text':'texts'}</small></h2><ul class="list">${ids.map((id,i)=>row(id,num?i+1:0)).join('')}</ul>`:'';
const by=(ids,f)=>{const m=new Map();ids.forEach(id=>{const k=f(WORKS[id]);m.set(k,[...(m.get(k)||[]),id])});return [...m].map(([k,v])=>block(k,v)).join('')};
/* the views after "All texts": the stotras by category come right after the Sundara Kandam */
const VIEWS=[COLLECTIONS[0],['stotras','Stotras'],['vedic','Vedic texts'],...COLLECTIONS.slice(1)];
const cards=ks=>`<div class="cats">${ks.map(k=>`<a href="${k==='vedic'?'#vedic':'#stotras/'+k}"><b>${esc(LISTS[k].name)}</b><span>${LISTS[k].items.length} ${LISTS[k].items.length===1?'text':'texts'}</span></a>`).join('')}</div>`;
const grid=()=>HEADS.map(([h,ks])=>`<h2 class="grp">${esc(h)}</h2>${cards(ks)}`).join('');
const upTo='<a class="pill up" href="#stotras">← All categories</a>';
/* "All texts" is one card for each collection: the lists themselves are a tap further */
const overview=()=>`<h2 class="grp">Collections</h2><div class="cats">${VIEWS.map(([k,l])=>`<a href="#${k}"><b>${esc(l)}</b><span>${k==='stotras'?`${HEADS.flatMap(h=>h[1]).length} categories`:`${k==='vedic'?LISTS.vedic.items.length:COLLECTIONS.find(c=>c[0]===k)[2].length} texts`}</span></a>`).join('')}</div>`;
let cat='';
let coll='all';
$('colls').innerHTML=[['all','All texts'],...VIEWS].map(([k,l])=>`<button class="pill" data-c="${k}">${esc(l)}</button>`).join('');
/* "19.5", "sarga 19" or "19 5" goes straight to the Sundara Kandam */
const direct=q=>{const m=/^(?:sundara\S*\s*)?(?:sarga\s*)?(\d+)(?:[\s.:,/]+(\d+))?$/i.exec(q);if(!m)return'';const p=DOCS.sundarakandam.parts[m[1]-1];if(!p||(m[2]&&(+m[2]<1||+m[2]>p[1])))return'';
  return `<ul class="list"><li><a href="read.html#sundarakandam/${+m[1]}${m[2]?'/'+ +m[2]:''}"><b>सुन्दरकाण्डम् · ಸುಂದರಕಾಂಡಮ್</b><strong>Sundara Kandam, Sarga ${+m[1]}${m[2]?', verse '+ +m[2]:''}</strong><em>${p[1]} verses in this sarga</em></a></li></ul>`};
const draw=()=>{
  const q=$('q').value.trim();
  document.querySelectorAll('#colls button').forEach(b=>b.setAttribute('aria-pressed',String(!q&&b.dataset.c===coll)));
  if(q){const f=fold(q).split(/\s+/),rank=id=>{const n=fold(WORKS[id].en);return n.startsWith(f[0])?2:n.includes(f[0])?1:0},hit=Object.keys(WORKS).filter(id=>f.every(x=>words[id].includes(x))||words[id].includes(q)).sort((a,b)=>rank(b)-rank(a));
    const d=direct(q),lists=Object.keys(LISTS).filter(k=>f.every(x=>fold(LISTS[k].name).includes(x)));$('out').innerHTML=d+(lists.length?`<h2 class="grp">Categories</h2>${cards(lists)}`:'')+block('Results',hit)||`<p class="foot">No text matches “${esc(q)}”. Try part of a name, or a sarga number such as 19.5.</p>`;return}
  if(coll==='all')$('out').innerHTML=overview();
  else if(coll==='stotras')$('out').innerHTML=cat?upTo+block(LISTS[cat].name,LISTS[cat].items):grid();
  else if(coll==='vedic'){const l=LISTS.vedic.items;$('out').innerHTML=block('Split for chanting, with meanings',l.filter(x=>typeof x==='string'))+block('To be added (PDFs on prapatti.com)',l.filter(x=>typeof x!=='string'))}
  else{const c=COLLECTIONS.find(x=>x[0]===coll);$('out').innerHTML=coll==='prabandham'?by(c[2],w=>w.sec||'Recited with it'):block(c[1],c[2],true)}
};
const pick=k=>{const [a,b='']=k.split('/');coll=VIEWS.some(c=>c[0]===a)?a:'all';cat=coll==='stotras'&&LISTS[b]?b:'';draw()};
const to=k=>{$('q').value='';if(location.hash.slice(1)===k)pick(k);else location.hash=k};
$('colls').addEventListener('click',e=>{const b=e.target.closest('button');if(b)to(b.dataset.c)});
$('q').addEventListener('input',draw);
addEventListener('hashchange',()=>{$('q').value='';pick(location.hash.slice(1));if(cat)$('colls').scrollIntoView();else if(scrollY>$('colls').offsetTop)$('colls').scrollIntoView()});
/* where you are: the last place read, and today's part of the 41 days */
const last=store.get('ct-last',null),day=parayana();
$('now').innerHTML=(last?`<a href="read.html#${esc(last.hash)}"><span>Continue reading</span><b>${esc(last.name)}</b><span>${esc(last.at)}</span></a>`:'')
 +(day?`<a href="parayana.html"><span>41-day parayana, today</span><b>Day ${day.n}: ${day.sargas.length>1?'sargas':'sarga'} ${day.sargas.join(' and ')}</b><span>Sankalpam, opening shlokas, sargas, closing shlokas</span></a>`:'')
 +(last?'':`<a href="read.html#sundarakandam"><span>Start reading</span><b>Sundara Kandam</b><span>68 sargas, 2,865 verses</span></a>`);
$('count').textContent=Object.keys(WORKS).length.toLocaleString('en');
pick(location.hash.slice(1));
}
