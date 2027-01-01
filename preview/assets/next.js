/* The experimental view (next.html, next-read.html): links stay in it, and on the start page what the day asks for is folded away. */
(()=>{
const MAP={'index.html':'next.html','read.html':'next-read.html'},to=h=>h.replace(/^(index\.html|read\.html)(?=$|[?#])/,m=>MAP[m]);
const fix=e=>{const a=e.target.closest&&e.target.closest('a[href]');if(!a)return;const h=a.getAttribute('href');if(to(h)!==h)a.setAttribute('href',to(h))};
for(const t of['pointerdown','click','auxclick','keydown'])document.addEventListener(t,fix,true);
const now=document.getElementById('now'),out=document.getElementById('out'),used=document.getElementById('used');
if(now&&out){
  /* The start page in three tabs. Library: nine tiles, and one opens its pages. Today: the day. Mine: what is used most, and the family's pages.
     The tab and the open tile are in the address (#tab-today, #sec-2), so that Back works; home.js takes these for the start page. */
  const main=out.parentElement,el=(tag,cls,html='')=>{const x=document.createElement(tag);x.className=cls;x.innerHTML=html;return x};
  const tabs=el('nav','nx-tabs'),lib=el('div','nx-lib'),back=el('a','nx-back','← Library');back.href='#';
  tabs.setAttribute('aria-label','Parts of the start page');main.prepend(tabs,lib,back);
  /* the sign in the round of each tile, by the heading of its group */
  const SIGN={'Every day':'श्री','Ramayana and Hanuman':'रा','Divya Prabandham':'தி','Stotras and Vedas':'ॐ','Puranas and Gita':'गी','Festivals and rites':'❁','Tarpanam':'त','General':'✦'};
  const esc=s=>s.replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
  const tile=(href,sign,name)=>`<a class="nx-tile" href="${href}"><i aria-hidden="true">${sign}</i><b>${esc(name)}</b></a>`;
  const draw=()=>{
    for(const dd of now.querySelectorAll('dl.dd')){if(dd.closest('.day'))continue;const d=el('details','day','<summary>What the day asks for</summary>');dd.before(d);d.append(dd)}
    const h=location.hash.slice(1),tab=h==='tab-today'?'today':h==='tab-mine'?'mine':'lib',sec=(/^sec-(\d+)$/.exec(h)||[])[1];
    const groups=[...out.querySelectorAll(':scope>h2.grp')];let family=-1,list=[];
    groups.forEach((g,i)=>{const name=g.firstChild.textContent,cats=g.nextElementSibling,mine=name==='Your family';if(mine)family=i;else list.push([name,i]);
      const on=mine?tab==='mine':tab==='lib'&&sec==i;g.classList.toggle('nx-off',!on);cats?.classList.toggle('nx-off',!on)});
    document.body.dataset.tab=tab;document.body.dataset.sec=tab==='lib'&&sec!==undefined?'1':'';
    const first=now.querySelector(':scope>a');
    const html=(first?`<a class="nx-go" href="${first.getAttribute('href')}">${first.innerHTML}</a>`:'')
      +`<div class="nx-grid">${list.map(([n,i])=>tile('#sec-'+i,SIGN[n]||'✦',n)).join('')}${tile('#stotras/bhajans','♪','Bhajans')}</div>`
      +`<p class="nx-quick">${[['videos.html','My videos'],['sankalpam.html#plan','My poojas'],['suggestions.html','Suggest'],['settings.html','Settings']].map(([u,n])=>`<a href="${u}">${n}</a>`).join('')}</p>`;
    if(lib.dataset.html!==html){lib.dataset.html=html;lib.innerHTML=html}
    const bar=[['','Library'],['tab-today','Today'],['tab-mine','Mine']].map(([k,n])=>`<a href="#${k}"${tab===(k.slice(4)||'lib')?' aria-current="page"':''}>${n}</a>`).join('');
    if(tabs.dataset.html!==bar){tabs.dataset.html=bar;tabs.innerHTML=bar}
  };
  /* home.js draws the parts again by itself; follow it */
  const watch=new MutationObserver(()=>{draw();watch.takeRecords()});
  for(const x of[now,out])watch.observe(x,{childList:true,subtree:true});
  addEventListener('hashchange',()=>{draw();scrollTo(0,0)});draw();
  /* lists: a title that only repeats the English name in small letters gives way to the name; no dot left over */
  const tidy=()=>{for(const b of out.querySelectorAll('.list b')){if(!b.hidden&&/^[a-z0-9 _.·-]+$/.test(b.textContent)&&b.nextElementSibling?.tagName==='STRONG')b.hidden=true;
    if(/\s*·\s*$/.test(b.textContent))b.textContent=b.textContent.replace(/\s*·\s*$/,'')}};
  new MutationObserver(tidy).observe(out,{childList:true,subtree:true});tidy()}
/* The reader: the row of lists in the bar gives way to one button, "Aa", with the everyday choices. They press the page's own controls
   (in Text options, #disp), so every choice is the same and kept as before; all the other choices are one tap further. */
const disp=document.getElementById('disp'),row=document.querySelector('.bar .r1');
if(disp&&row){
  const q=s=>disp.querySelector(s),all=s=>[...disp.querySelectorAll(s)];
  const aa=document.createElement('button');aa.type='button';aa.className='ib';aa.id='nxAa';aa.textContent='Aa';aa.setAttribute('aria-label','Reading choices');
  row.querySelector('.nav').before(aa);
  const box=document.createElement('dialog');box.id='nxOpt';box.setAttribute('aria-label','Reading choices');document.body.append(box);
  const chip=(k,label,on)=>`<button type="button" class="nx-chip" data-nx="${k}" aria-pressed="${!!on}">${label}</button>`;
  const group=(h,chips)=>chips.length?`<section><h3>${h}</h3><div>${chips.join('')}</div></section>`:'';
  /* up to three lines of one kind, chosen as the three lists do it: data-pos for the split lines, data-opos for the printed text */
  const lines=(attr,k)=>{const first=q(`select[${attr}="0"]`);if(!first)return[];const now=all(`select[${attr}]`).map(s=>s.value);
    return[...first.options].filter(o=>o.value).map(o=>chip(k+':'+o.value,o.textContent.replace(/, (as printed|original|generated)/,''),now.includes(o.value)))};
  const NAMES={wm:'Word by word',lm:'Line by line',vm:'Whole verse',ia:'Inner meaning',ip:'From pravachanam',me:'English',mk:'ಕನ್ನಡ',bme:'English',bmk:'ಕನ್ನಡ'};
  const ticks=keys=>keys.flatMap(k=>{const i=q(`input[data-k="${k}"]`);return i?[chip('k:'+k,NAMES[k],i.checked)]:[]});
  const draw=()=>{const ver=[...document.querySelectorAll('#tools [data-ver]')].map(b=>chip('v:'+b.dataset.ver,b.textContent,b.getAttribute('aria-pressed')==='true'));
    box.innerHTML=`<header><b>Reading</b><button type="button" class="nx-chip" data-nx="done">Done</button></header>`
      +group('Chanting lines',lines('data-pos','s'))+group('As printed',lines('data-opos','o'))
      +group('Meaning in',ticks(['me','mk','bme','bmk']))+group('Show',ticks(['wm','lm','vm','ia','ip']))
      +group('Text size',[chip('fs:-0.1','A−'),chip('fs:0.1','A+')])
      +group('Page',['auto','light','dark'].map(m=>chip('m:'+m,m[0].toUpperCase()+m.slice(1),q(`[data-set="mode:${m}"]`)?.getAttribute('aria-pressed')==='true')))
      +group('Text',ver)
      +`<footer>${chip('go:marksBtn','★ Bookmarks')}${chip('go:saveBtn','Print or save')}${chip('go:dispBtn','All options')}</footer>`};
  const pick=(attr,v)=>{const S=all(`select[${attr}]`),at=S.findIndex(s=>s.value===v),s=at>=0?S[at]:S.find(s=>!s.value)||S.at(-1);s.value=at>=0?'':v;s.dispatchEvent(new Event('change',{bubbles:true}))};
  aa.addEventListener('click',e=>{e.stopPropagation();draw();box.showModal()});
  box.addEventListener('click',e=>{e.stopPropagation();if(e.target===box)return box.close();const b=e.target.closest('[data-nx]');if(!b)return;const[k,v]=b.dataset.nx.split(/:(.*)/);
    if(k==='done')return box.close();
    if(k==='go'){box.close();document.getElementById(v).click();return}
    if(k==='v'){box.close();document.querySelector(`#tools [data-ver="${CSS.escape(v)}"]`)?.click();return}
    if(k==='s')pick('data-pos',v);else if(k==='o')pick('data-opos',v);else if(k==='k')q(`input[data-k="${v}"]`).click();
    else if(k==='fs')q(`[data-fs="${v}"]`).click();else if(k==='m')q(`[data-set="mode:${v}"]`).click();
    setTimeout(()=>{draw();box.querySelector(`[data-nx="${b.dataset.nx}"]`)?.focus()})});
}
const foot=document.querySelector('.foot')||document.querySelector('.about');
if(foot){const a=document.createElement('p');a.className='nx-out';const usual=/next-read/.test(location.pathname)?'read.html':'index.html';
  a.innerHTML='Experimental view. <button type="button" style="min-height:44px;text-decoration:underline">Open the usual view</button>';
  a.querySelector('button').onclick=()=>{location.href=usual+location.hash};foot.after(a)}
})();
