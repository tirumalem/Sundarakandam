/* The experimental view (next.html, next-read.html): links stay in it, and on the start page what the day asks for is folded away. */
(()=>{
const MAP={'index.html':'next.html','read.html':'next-read.html'},to=h=>h.replace(/^(index\.html|read\.html)(?=$|[?#])/,m=>MAP[m]);
const fix=e=>{const a=e.target.closest&&e.target.closest('a[href]');if(!a)return;const h=a.getAttribute('href');if(to(h)!==h)a.setAttribute('href',to(h))};
for(const t of['pointerdown','click','auxclick','keydown'])document.addEventListener(t,fix,true);
const now=document.getElementById('now');
if(now){const fold=()=>{for(const dd of now.querySelectorAll('dl.dd')){if(dd.closest('.day'))continue;const d=document.createElement('details');d.className='day';d.innerHTML='<summary>What the day asks for</summary>';dd.before(d);d.append(dd)}};
  new MutationObserver(fold).observe(now,{childList:true,subtree:true});fold()}
/* one tile for each page on the start page, and no dot left over after a title that has only one script */
const out=document.getElementById('out');
if(out){const tidy=()=>{if(!document.body.classList.contains('inside')){const seen=new Set;for(const a of out.querySelectorAll('.cats a')){const h=a.getAttribute('href').replace(/^next/,'index');seen.has(h)?a.remove():seen.add(h)}}
    for(const b of out.querySelectorAll('.list b'))if(!b.hidden&&/^[a-z0-9 _.·-]+$/.test(b.textContent)&&b.nextElementSibling?.tagName==='STRONG')b.hidden=true;
    for(const b of out.querySelectorAll('.list b'))if(/\s*·\s*$/.test(b.textContent))b.textContent=b.textContent.replace(/\s*·\s*$/,'')};
  new MutationObserver(tidy).observe(out,{childList:true,subtree:true});tidy()}
const foot=document.querySelector('.foot')||document.querySelector('.about');
if(foot){const a=document.createElement('p');a.className='nx-out';const usual=/next-read/.test(location.pathname)?'read.html':'index.html';
  a.innerHTML='Experimental view. <button type="button" style="min-height:44px;text-decoration:underline">Open the usual view</button>';
  a.querySelector('button').onclick=()=>{location.href=usual+location.hash};foot.after(a)}
})();
