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
/* the sankalpam for each date of the 41-day parayana, in the Sundara Kandam section and in the search */
const sankalpam=()=>{const d=parayana(),pill=(h,l,c='')=>`<a class="pill${c}" href="parayana.html${h}">${l}</a>`;
  return `<h2 class="grp">Sankalpam by date<small>41 days, December 13, 2026 to January 22, 2027</small></h2><ul class="list one"><li><a href="parayana.html${d?'':'#schedule'}"><b>ಸುಂದರಕಾಂಡ ಪಾರಾಯಣ ಸಂಕಲ್ಪ</b><strong>Sundara Kandam 41-day parayana sankalpam</strong><em>The full sankalpam for each day, with its tithi, nakshatra and sargas.</em></a><div class="vers">${d?pill('#day-'+d.n,`Today, day ${d.n}`,' solid'):''}${pill('#schedule','All 41 dates')}${pill('#shlokas','Opening and closing shlokas')}</div></li></ul>`};
/* the views after "All texts": the stotras by category come right after the Sundara Kandam */
const VIEWS=[COLLECTIONS[0],['stotras','Stotras'],['vedic','Vedic texts'],...COLLECTIONS.slice(1)];
const cards=ks=>`<div class="cats">${ks.map(k=>`<a href="${k==='vedic'?'#vedic':'#stotras/'+k}"><b>${esc(LISTS[k].name)}</b><span>${LISTS[k].items.length} ${LISTS[k].items.length===1?'text':'texts'}</span></a>`).join('')}</div>`;
const grid=()=>HEADS.map(([h,ks])=>`<h2 class="grp">${esc(h)}</h2>${cards(ks)}`).join('');
const upTo='<a class="pill up" href="#stotras">← All categories</a>';
/* "All texts" is one card for each collection: the lists themselves are a tap further */
const overview=()=>`<h2 class="grp">Collections</h2><div class="cats">${VIEWS.map(([k,l])=>`<a href="#${k}"><b>${esc(l)}</b><span>${k==='stotras'?`${HEADS.flatMap(h=>h[1]).length} categories`:`${k==='vedic'?LISTS.vedic.items.length:COLLECTIONS.find(c=>c[0]===k)[2].length} texts`}</span></a>`).join('')}</div>`;
/* Divya Prabandham: its start page, one thousand, one Aazhvaar, or the decads of one long work */
const PW=Object.keys(PRAB),THOUSANDS=[...new Set(PW.map(i=>WORKS[i].sec))];
/* each Aazhvaar in the traditional order, with the category of stotras on them */
const AZH=[['Poygai Aazhvaar','poigai-azhvar'],['Bhoothaththaazhvaar','bhutattazhvar'],['Peyaazhvaar','peyazhvar'],['Thirumazhisai Aazhvaar','tirumazhisai-azhvar'],['Nammaazhvaar','nammazhvar'],['Madhurakavi Aazhvaar','madhurakavi-azhvar'],['Kulasekhara Aazhvaar','kulasekhara-azhvar'],['Periyaazhvaar','periyazhvar'],['Aandaal','andal'],['Thondaradippodi Aazhvaar','tondaradippodi-azhvar'],['Thiruppaan Aazhvaar','tiruppan-azhvar'],['Thirumangai Aazhvaar','tirumangai-azhvar'],['Thiruvarangaththu Amudhanaar','ramanuja']];
const DAILY=['podu-taniyangal','thiruppallaandu','thiruppalliyezhuchi','tiruppaavai','amalanaadhipiraan','kanninun-siruththambu','saattumurai'];
const DMORE=['108divyadesapasurangal','desikaprabandhamindex'];
const by_=a=>PW.filter(i=>PRAB[i].by===a),nos=ids=>`${PRAB[ids[0]].nos[0]}–${PRAB[ids.at(-1)].nos[1]}`;
const texts=n=>`${n} ${n===1?'text':'texts'}`;
const dcard=(h,b,s)=>`<a href="${h}"><b>${esc(b)}</b><span>${esc(s)}</span></a>`;
/* pasuram 1 to 4000 to its place: the numbers inside a work follow from the number of its first pasuram */
const pasuram=n=>{const id=PW.find(i=>n>=PRAB[i].nos[0]&&n<=PRAB[i].nos[1]);if(!id)return null;const p=PRAB[id],d=p.dec.filter(x=>x[5]<=n).at(-1),k=d?`${d[0]}.${n-d[5]+1}`:String(n-p.nos[0]+1);
  return {id,k,url:`read.html#${verOf(id)}/${d?partOf(id,d):1}/${k}`}};
/* the version last chosen inside a text; else the first one, which has the word meanings where there are any */
const verOf=id=>{const ds=WORKS[id].docs.map(d=>d[0]),want=store.get('ct-prab','');return ds.find(d=>want&&d.endsWith(want))||ds[0]};
const partOf=(id,d)=>DOCS[verOf(id)].f==='tv'?PRAB[id].dec.indexOf(d)+1:d[4];
const prow=id=>{const w=WORKS[id],p=PRAB[id];return `<li><a href="read.html#${verOf(id)}"><b>${esc(w.h)} · ${esc(w.kn)}</b><strong>${esc(w.en)}</strong><em>${esc(w.what).replace(/\d+–\d+/,'<span class="nb">$&</span>')}</em></a>${p.dec.length?`<div class="vers"><a class="pill" href="#prabandham/${id}">${p.dec.length} thirumozhis ›</a></div>`:''}</li>`};
const NTH=['First','Second','Third','Fourth'];
const thousand=(s,i)=>{const ids=PW.filter(x=>WORKS[x].sec===s),[ta,k,e]=s.split(' · ');return `<section class="thou" id="th${i+1}"><h2><span>${NTH[i]} thousand · pāsurams ${nos(ids)}</span>${esc(k)} · ${esc(ta)}<small>${esc(e)} · ${texts(ids.length)}</small></h2><ul class="list">${ids.map(prow).join('')}</ul></section>`};
const TABS=[['','The 4,000'],['daily','Daily recitation'],['azhvaars','By Aazhvaar'],['related','Related texts']];
const tabs=k=>`<div class="vers tabs" role="group" aria-label="Divya Prabandham">${TABS.map(([t,l])=>`<a class="pill${t===k?' solid':''}"${t===k?' aria-current="true"':''} href="#prabandham${t?'/'+t:''}">${l}</a>`).join('')}</div>`;
const pStart=()=>tabs('')+`<form class="goto" id="goto"><label for="pn">Go to pāsuram</label><input id="pn" type="number" inputmode="numeric" min="1" max="4000" required placeholder="1–4000"><button class="pill solid">Go</button></form>
<div class="cats four">${THOUSANDS.map((s,i)=>{const ids=PW.filter(x=>WORKS[x].sec===s);return dcard(`#prabandham/${i+1}`,s.split(' · ')[1],`${NTH[i]} · ${nos(ids)}`)}).join('')}</div>${THOUSANDS.map(thousand).join('')}`;
const pDaily=()=>tabs('daily')+`<h2 class="grp">Daily recitation<small>in the order recited</small></h2><ul class="list one">${DAILY.map(i=>PRAB[i]?prow(i):row(i)).join('')}</ul>`;
const pAzh=()=>tabs('azhvaars')+`<h2 class="grp">By Aazhvaar</h2><div class="cats">${AZH.map(([a,l])=>{const ids=by_(a);return dcard(`#prabandham/${l}`,a,`${texts(ids.length)} · ${ids.reduce((n,i)=>n+PRAB[i].nos[1]-PRAB[i].nos[0]+1,0).toLocaleString('en')} ${ids.length===1&&PRAB[ids[0]].nos[0]===PRAB[ids[0]].nos[1]?'pāsuram':'pāsurams'}`)}).join('')}</div>`;
const pMore=()=>tabs('related')+block('Taniyans',['podu-taniyangal','naalaayirattaniyangal-vad'])+block('Closing verses',['saattumurai'])+`<h2 class="grp">Collections</h2><div class="cats">${DMORE.map(k=>dcard('#stotras/'+k,k[0]==='1'?'Pāsurams on the 108 Divya Desams':'Desika Prabandham',texts(LISTS[k].items.filter(x=>typeof x==='string').length))).join('')}</div>`;
const pWork=id=>{const w=WORKS[id],p=PRAB[id],v=verOf(id),groups=new Map();p.dec.forEach(d=>groups.set(d[4],[...(groups.get(d[4])||[]),d]));
  return `<h2 class="grp">${esc(w.h)} · ${esc(w.kn)}<small>${esc(w.en)} · ${esc(w.what)}</small></h2>`
  +[...groups].map(([n,ds])=>`${groups.size>1?`<h3 class="pth">Paththu ${n}</h3>`:''}<div class="cats decs">${ds.map(d=>`<a href="read.html#${v}/${partOf(id,d)}/d${d[0]}"><b>${d[0]} · ${esc(d[1])}</b><span>${esc(d[3])}</span></a>`).join('')}</div>`).join('')};
const pBack='<a class="pill up" href="#prabandham">← Divya Prabandham</a>';
const VIEW={daily:pDaily,azhvaars:pAzh,related:pMore};
const pView=k=>{const a=AZH.find(x=>x[1]===k);
  if(VIEW[k])return VIEW[k]();
  if(a){const on=LISTS[k].items.filter(i=>typeof i==='string'&&!PRAB[i]);return '<a class="pill up" href="#prabandham/azhvaars">← All Aazhvaars</a>'+`<h2 class="grp">${esc(a[0])}<small>${texts(by_(a[0]).length)}</small></h2><ul class="list">${by_(a[0]).map(prow).join('')}</ul>`+(on.length?block(k==='ramanuja'?'Stotras on or by Raamaanuja':`Stotras on or by ${a[0]}`,on):'')}
  if(PRAB[k]&&PRAB[k].dec.length)return pBack+pWork(k);
  return pStart()};
let cat='';
let coll='all';
$('colls').innerHTML=[['all','All texts'],...VIEWS].map(([k,l])=>`<button class="pill" data-c="${k}">${esc(l)}</button>`).join('');
/* "19.5", "sarga 19" or "19 5" goes straight to the Sundara Kandam */
const direct=q=>{const pm=/^(?:p[aā]+suram|naalaayiram|nālāyiram)\s*(\d+)$/i.exec(q),pp=pm&&pasuram(+pm[1]);if(pp){const w=WORKS[pp.id];return `<ul class="list"><li><a href="${pp.url}"><b>${esc(w.h)} · ${esc(w.kn)}</b><strong>${esc(w.en)} ${pp.k}</strong><em>Pāsuram ${+pm[1]} of the 4,000 · ${esc(PRAB[pp.id].by)}</em></a></li></ul>`}
  const m=/^(?:sundara\S*\s*)?(?:sarga\s*)?(\d+)(?:[\s.:,/]+(\d+))?$/i.exec(q);if(!m)return'';const p=DOCS.sundarakandam.parts[m[1]-1];if(!p||(m[2]&&(+m[2]<1||+m[2]>p[1])))return'';
  return `<ul class="list"><li><a href="read.html#sundarakandam/${+m[1]}${m[2]?'/'+ +m[2]:''}"><b>सुन्दरकाण्डम् · ಸುಂದರಕಾಂಡಮ್</b><strong>Sundara Kandam, Sarga ${+m[1]}${m[2]?', verse '+ +m[2]:''}</strong><em>${p[1]} verses in this sarga</em></a></li></ul>`};
const draw=()=>{
  const q=$('q').value.trim();
  document.querySelectorAll('#colls button').forEach(b=>{const on=!q&&b.dataset.c===coll;b.setAttribute('aria-pressed',String(on));if(on){const c=$('colls');c.scrollLeft=b.offsetLeft-c.offsetLeft-(c.clientWidth-b.offsetWidth)/2}});
  if(q){const f=fold(q).split(/\s+/),rank=id=>{const n=fold(WORKS[id].en);return n.startsWith(f[0])?2:n.includes(f[0])?1:0},hit=Object.keys(WORKS).filter(id=>f.every(x=>words[id].includes(x))||words[id].includes(q)).sort((a,b)=>rank(b)-rank(a));
    const d=direct(q),lists=Object.keys(LISTS).filter(k=>f.every(x=>fold(LISTS[k].name).includes(x)));$('out').innerHTML=d+(/(^| )(sankal|paraia|ಸಂಕಲ್|ಪಾರಾಯ)/.test(f.join(' '))?sankalpam():'')+(lists.length?`<h2 class="grp">Categories</h2>${cards(lists)}`:'')+block('Results',hit)||`<p class="foot">No text matches “${esc(q)}”. Try part of a name, or a sarga number such as 19.5.</p>`;return}
  if(coll==='all'){const l=marks();$('out').innerHTML=(l.length?`<h2 class="grp">Bookmarks<small>${l.length} kept on this device</small></h2>${markList(l,'read.html#')}`:'')+overview()}
  else if(coll==='stotras')$('out').innerHTML=cat?upTo+block(LISTS[cat].name,LISTS[cat].items):grid();
  else if(coll==='vedic'){const l=LISTS.vedic.items;$('out').innerHTML=block('Split for chanting, with meanings',l.filter(x=>typeof x==='string'))+block('To be added (PDFs on prapatti.com)',l.filter(x=>typeof x!=='string'))}
  else if(coll==='prabandham')$('out').innerHTML=pView(cat);
  else{const c=COLLECTIONS.find(x=>x[0]===coll);$('out').innerHTML=(coll==='sundara'?sankalpam():'')+block(c[1],c[2],true)}
};
const pick=k=>{const [a,b='']=k.split('/');coll=VIEWS.some(c=>c[0]===a)?a:'all';cat=coll==='prabandham'||(coll==='stotras'&&LISTS[b])?b:'';draw()};
const to=k=>{$('q').value='';if(location.hash.slice(1)===k)pick(k);else location.hash=k};
$('colls').addEventListener('click',e=>{const b=e.target.closest('button');if(b)to(b.dataset.c)});
$('q').addEventListener('input',draw);
$('out').addEventListener('click',e=>{const b=e.target.closest('[data-unmark]');if(b){unmark(b.dataset.unmark);draw()}});
/* coming back from the reader, show the bookmarks as they are now */
addEventListener('pageshow',e=>{if(e.persisted)draw()});
$('out').addEventListener('submit',e=>{e.preventDefault();const p=pasuram(+$('pn').value);if(p)location.href=p.url});
/* a card of one thousand goes down to its section, also when tapped a second time */
const toThousand=()=>{const t=coll==='prabandham'&&$('th'+cat);if(t)t.scrollIntoView();return !!t};
$('out').addEventListener('click',e=>{const a=e.target.closest('.four a');if(a&&a.getAttribute('href')===location.hash){e.preventDefault();toThousand()}});
addEventListener('hashchange',()=>{$('q').value='';pick(location.hash.slice(1));if(toThousand());else if(cat)$('colls').scrollIntoView();else if(scrollY>$('colls').offsetTop)$('colls').scrollIntoView()});
/* where you are: the last place read, and today's part of the 41 days */
const last=store.get('ct-last',null),day=parayana();
$('now').innerHTML=(last?`<a href="read.html#${esc(last.hash)}"><span>Continue reading</span><b>${esc(last.name)}</b><span>${esc(last.at)}</span></a>`:'')
 +(day?`<a href="parayana.html"><span>41-day parayana, today</span><b>Day ${day.n}: ${day.sargas.length>1?'sargas':'sarga'} ${day.sargas.join(' and ')}</b><span>Sankalpam, opening shlokas, sargas, closing shlokas</span></a>`:'')
 +(last?'':`<a href="read.html#sundarakandam"><span>Start reading</span><b>Sundara Kandam</b><span>68 sargas, 2,865 verses</span></a>`);
$('count').textContent=Object.keys(WORKS).length.toLocaleString('en');
pick(location.hash.slice(1));
document.fonts.ready.then(toThousand);
}
