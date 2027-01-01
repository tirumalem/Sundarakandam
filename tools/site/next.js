/* The experimental view (next.html, next-read.html). It changes the layout only: the texts, choices and pages are the site's own.
   Narrow screens: three tabs on the start page, an "Options" button in the reader. Wide screens: everything side by side. */
(()=>{
const MAP={'index.html':'next.html','read.html':'next-read.html'},to=h=>h.replace(/^(index\.html|read\.html)(?=$|[?#])/,m=>MAP[m]);
const fix=e=>{const a=e.target.closest&&e.target.closest('a[href]');if(!a)return;const h=a.getAttribute('href');if(to(h)!==h)a.setAttribute('href',to(h))};
for(const t of['pointerdown','click','auxclick','keydown'])document.addEventListener(t,fix,true);
const el=(tag,cls,html='')=>{const x=document.createElement(tag);x.className=cls;x.innerHTML=html;return x};

const now=document.getElementById('now'),out=document.getElementById('out'),used=document.getElementById('used');
if(now&&out){
  /* Narrow: Library (nine tiles, and one opens its pages), Today and Mine. Wide: a menu that stays at the left, and beside it only
     what is chosen in it (the day at first). Both keep the place in the address (#tab-mine, #sec-2), so that Back works. */
  const main=out.parentElement,wide=matchMedia('(min-width:1000px)');
  const tabs=el('nav','nx-tabs'),lib=el('div','nx-lib'),back=el('a','nx-back','← Library'),rail=el('nav','nx-rail'),menu=el('div','');back.href='#';
  tabs.setAttribute('aria-label','Parts of the start page');rail.setAttribute('aria-label','Sections');rail.append(menu);main.prepend(rail,tabs,lib,back);
  /* the sign in the round of each tile, by the heading of its group */
  const SIGN={'Every day':'श्री','Ramayana and Hanuman':'रा','Divya Prabandham':'தி','Stotras and Vedas':'ॐ','Puranas and Gita':'गी','Festivals and rites':'❁','Tarpanam':'त','General':'✦'};
  const esc=s=>s.replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
  const tile=(href,sign,name)=>`<a class="nx-tile" href="${href}"><i aria-hidden="true">${sign}</i><b>${esc(name)}</b></a>`;
  /* the groups of the start page, as last seen there (the lists have headings of their own); before it has been seen, by their usual order */
  let kept=Object.keys(SIGN).map((n,i)=>[n,i]);
  const draw=()=>{
    for(const dd of now.querySelectorAll('dl.dd')){if(dd.closest('.day'))continue;const d=el('details','day','<summary>What the day asks for</summary>');dd.before(d);d.append(dd)}
    const h=location.hash.slice(1),tab=h==='tab-today'?'today':h==='tab-mine'?'mine':'lib',sec=(/^sec-(\d+)$/.exec(h)||[])[1];
    const inside=document.body.classList.contains('inside');   /* a list or search results: all of it is shown */
    const groups=[...out.querySelectorAll(':scope>h2.grp')];let list=[];
    groups.forEach((g,i)=>{const name=g.firstChild.textContent,cats=g.nextElementSibling,mine=name==='Your family';if(!mine)list.push([name,i]);
      const on=inside||(mine?tab==='mine':tab==='lib'&&sec==i);g.classList.toggle('nx-off',!on);cats?.classList.toggle('nx-off',!on)});
    if(!inside&&list.length&&/^(|sec-\d+|tab-\w+)$/.test(h))kept=list;else list=kept;
    document.body.dataset.tab=tab;document.body.dataset.sec=tab==='lib'&&sec!==undefined?'1':'';
    const item=(href,sign,name,here)=>`<a href="${href}"${here&&!inside?' aria-current="page"':''}><i aria-hidden="true">${sign}</i>${esc(name)}</a>`;
    const nav=item('#','⌂','Today',tab!=='mine'&&sec===undefined)+list.map(([n,i])=>item('#sec-'+i,SIGN[n]||'✦',n,tab==='lib'&&sec==i)).join('')
      +item('#stotras/bhajans','♪','Bhajans')+item('#tab-mine','★','Mine',tab==='mine')+item('settings.html','⚙','Settings');
    if(menu.dataset.html!==nav){menu.dataset.html=nav;menu.innerHTML=nav}
    const first=now.querySelector(':scope>a');
    const html=(first?`<a class="nx-go" href="${first.getAttribute('href')}">${first.innerHTML}</a>`:'')
      +`<div class="nx-grid">${list.map(([n,i])=>tile('#sec-'+i,SIGN[n]||'✦',n)).join('')}${tile('#stotras/bhajans','♪','Bhajans')}</div>`
      +`<p class="nx-quick">${[['#stotras/bhajans','Bhajans'],['videos.html','My videos'],['sankalpam.html#plan','My poojas'],['suggestions.html','Suggest'],['settings.html','Settings']].map(([u,n])=>`<a href="${u}">${n}</a>`).join('')}</p>`;
    if(lib.dataset.html!==html){lib.dataset.html=html;lib.innerHTML=html}
    const bar=[['','Library'],['tab-today','Today'],['tab-mine','Mine']].map(([k,n])=>`<a href="#${k}"${tab===(k.slice(4)||'lib')?' aria-current="page"':''}>${n}</a>`).join('');
    if(tabs.dataset.html!==bar){tabs.dataset.html=bar;tabs.innerHTML=bar}
  };
  /* home.js draws the parts again by itself; follow it */
  const watch=new MutationObserver(()=>{draw();watch.takeRecords()});
  for(const x of[now,out])watch.observe(x,{childList:true,subtree:true});
  addEventListener('hashchange',()=>{draw();scrollTo(0,0)});
  new MutationObserver(draw).observe(document.body,{attributes:true,attributeFilter:['class']});draw();
  /* lists: a title that only repeats the English name in small letters gives way to the name; no dot left over */
  const tidy=()=>{for(const b of out.querySelectorAll('.list b')){if(!b.hidden&&/^[a-z0-9 _.·-]+$/.test(b.textContent)&&b.nextElementSibling?.tagName==='STRONG')b.hidden=true;
    if(/\s*·\s*$/.test(b.textContent))b.textContent=b.textContent.replace(/\s*·\s*$/,'')}};
  new MutationObserver(tidy).observe(out,{childList:true,subtree:true});tidy()}

/* The reader: the row of lists in the bar gives way to the everyday choices, behind "Options" on a narrow screen and in a column at the
   right on a wide one. They press the page's own controls (in Text options, #disp), so every choice is the same and kept as before. */
const disp=document.getElementById('disp'),row=document.querySelector('.bar .r1');
if(disp&&row){
  const wide=matchMedia('(min-width:1100px)');
  const q=s=>disp.querySelector(s),all=s=>[...disp.querySelectorAll(s)];
  const open=el('button','ib','Options');open.type='button';open.id='nxAa';row.querySelector('.nav').before(open);
  const box=document.createElement('dialog');box.id='nxOpt';box.setAttribute('aria-label','Reading choices');
  const side=el('aside','nx-panel');side.setAttribute('aria-label','Reading choices');document.body.append(box,side);
  document.body.classList.add('nx-ready');   /* only now are the usual controls hidden */
  const chip=(k,label,on)=>`<button type="button" class="nx-chip" data-nx="${k}" aria-pressed="${!!on}">${label}</button>`;
  const group=(h,chips)=>chips.length?`<section><h3>${h}</h3><div>${chips.join('')}</div></section>`:'';
  /* up to three lines of one kind, chosen as the three lists do it: data-pos for the split lines, data-opos for the printed text */
  const lines=(attr,k)=>{const first=q(`select[${attr}="0"]`);if(!first)return[];const chosen=all(`select[${attr}]`).map(s=>s.value);
    return[...first.options].filter(o=>o.value).map(o=>chip(k+':'+o.value,o.textContent.replace(/, (as printed|original|generated)/,''),chosen.includes(o.value)))};
  const NAMES={wm:'Word by word',lm:'Line by line',vm:'Whole verse',ia:'Inner meaning',ip:'From pravachanam',me:'English',mk:'ಕನ್ನಡ',bme:'English',bmk:'ಕನ್ನಡ'};
  const ticks=keys=>keys.flatMap(k=>{const i=q(`input[data-k="${k}"]`);return i?[chip('k:'+k,NAMES[k],i.checked)]:[]});
  const on=keys=>keys.some(k=>q(`input[data-k="${k}"]`)?.checked);
  const html=()=>{const ver=[...document.querySelectorAll('#tools [data-ver]')].map(b=>chip('v:'+b.dataset.ver,b.textContent,b.getAttribute('aria-pressed')==='true'));
    return`<header><b>Reading</b><button type="button" class="nx-chip" data-nx="done">Done</button></header>`
      +group('Chanting lines',lines('data-pos','s'))+group('As printed',lines('data-opos','o'))
      +group('Meaning in',ticks(['me','mk','bme','bmk']))+group('Show',ticks(['wm','lm','vm','ia','ip']))
      +group('Text size',[chip('fs:-0.1','A−'),chip('fs:0.1','A+')])
      +group('Page',['auto','light','dark'].map(m=>chip('m:'+m,m[0].toUpperCase()+m.slice(1),q(`[data-set="mode:${m}"]`)?.getAttribute('aria-pressed')==='true')))
      +group('Text',ver)
      +`<footer>${chip('go:marksBtn','★ Bookmarks')}${chip('go:saveBtn','Print or save')}${chip('go:dispBtn','All options')}</footer>`};
  const draw=()=>{
    /* on a wide screen the meaning stands beside the lines, when one is shown */
    document.body.classList.toggle('nx-mean',on(['me','mk'])&&on(['wm','lm','vm','ia','ip']));
    const t=wide.matches?side:box.open?box:null;if(!t)return;const h=html();if(t.dataset.html!==h){t.dataset.html=h;t.innerHTML=h}};
  const dock=()=>{document.body.classList.toggle('nx-dock',wide.matches);if(wide.matches&&box.open)box.close();draw()};
  const pick=(attr,v)=>{const S=all(`select[${attr}]`),at=S.findIndex(s=>s.value===v),s=at>=0?S[at]:S.find(s=>!s.value)||S.at(-1);s.value=at>=0?'':v;s.dispatchEvent(new Event('change',{bubbles:true}))};
  const act=(e,host)=>{e.stopPropagation();const b=e.target.closest('[data-nx]');if(!b)return;const[k,v]=b.dataset.nx.split(/:(.*)/);
    if(k==='done')return box.close();
    if(k==='go'){box.close();document.getElementById(v).click();return}
    if(k==='v'){box.close();document.querySelector(`#tools [data-ver="${CSS.escape(v)}"]`)?.click();return}
    if(k==='s')pick('data-pos',v);else if(k==='o')pick('data-opos',v);else if(k==='k')q(`input[data-k="${v}"]`)?.click();
    else if(k==='fs')q(`[data-fs="${v}"]`)?.click();else if(k==='m')q(`[data-set="mode:${v}"]`)?.click();
    setTimeout(()=>{draw();host.querySelector(`[data-nx="${b.dataset.nx}"]`)?.focus({preventScroll:true})})};
  open.addEventListener('click',e=>{e.stopPropagation();box.showModal();box.dataset.html='';draw()});
  box.addEventListener('click',e=>{if(e.target===box)return box.close();act(e,box)});
  side.addEventListener('click',e=>act(e,side));
  /* the page makes its controls again for every text, and they can also be changed in All options */
  let soon=0;const later=()=>{clearTimeout(soon);soon=setTimeout(draw,60)};
  for(const id of['disp','tools','verses'])new MutationObserver(later).observe(document.getElementById(id),{childList:true});
  disp.addEventListener('close',later);document.addEventListener('change',later);
  wide.addEventListener('change',dock);dock()}

const foot=document.querySelector('.foot')||document.querySelector('.about');
if(foot){const a=el('p','nx-out','Experimental view. <button type="button">Open the usual view</button>');
  a.querySelector('button').onclick=()=>{location.href=(/next-read/.test(location.pathname)?'read.html':'index.html')+location.hash};foot.after(a)}
})();
