/* The search button in the top bar of every page. It opens a box over the page; the results come from the start page itself (index.html?find,
   see home.js), so they are the same in both places. Where the top bar scrolls away, a round button stays in the corner. On the start page that button goes up to its search box. */
(()=>{if(new URLSearchParams(location.search).has('find')||window!==top)return;
const icon='<svg viewBox="0 0 24 24" width="21" height="21" aria-hidden="true" style="display:block;margin:auto"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M15.4 15.4 21 21" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>';
const btn=document.createElement('button');btn.type='button';btn.id='findBtn';btn.innerHTML=icon;btn.setAttribute('aria-label','Search');btn.title='Search';
const colls=document.getElementById('colls'),nav=document.querySelector('.r1 .nav'),bar=document.querySelector('header .top');
/* the round one, there while `bar` is out of sight */
const css=document.createElement('style');css.textContent=`#findFar{position:fixed;right:max(14px,env(safe-area-inset-right));bottom:calc(16px + env(safe-area-inset-bottom));z-index:6;width:54px;height:54px;min-height:54px;margin:0;padding:0;border:0;border-radius:50%;background:var(--gold);color:#2a0f08;box-shadow:0 3px 14px #0006;cursor:pointer}#findFar[hidden]{display:none}@media print{#findFar{display:none!important}}`;
const far=(bar,open)=>{document.head.append(css);const b=document.createElement('button');b.type='button';b.id='findFar';b.hidden=true;b.innerHTML=icon;b.setAttribute('aria-label','Search');b.addEventListener('click',e=>{e.stopPropagation();open()});document.body.append(b);
  new IntersectionObserver(([x])=>{b.hidden=x.isIntersecting}).observe(bar)};
if(colls){far(document.querySelector('header'),()=>{const q=document.getElementById('q');q.focus({preventScroll:true});scrollTo(0,0)});return}
if(nav){btn.className='ib';nav.append(btn)}
else if(bar){const l=bar.querySelector('#less');l&&l.parentNode===bar?l.before(btn):bar.querySelector('a').after(btn)}
else return;
css.textContent+=`header .top #findBtn{width:44px;min-height:44px;padding:0;border:0;background:none;color:inherit}
@media(max-width:560px){header .top a~#findBtn:has(~b){margin-left:auto}}
#find{border:0;border-radius:16px;background:var(--bg);color:var(--ink);width:min(720px,calc(100vw - 20px));max-width:none;height:min(760px,calc(100dvh - 24px));max-height:none;margin:12px auto auto;padding:0;overflow:hidden;box-shadow:0 10px 50px #0007;font:16px/1.5 "Noto Sans","Noto Sans Kannada",sans-serif}#find[open]{display:flex;flex-direction:column}#find::backdrop{background:#0008}
#find .fh{display:flex;gap:8px;padding:12px;border-bottom:1px solid var(--line)}#find input{flex:1;min-width:0;height:48px;border:1.5px solid var(--line);border-radius:10px;padding:0 14px;background:var(--bg);color:var(--ink);font:inherit;font-size:17px;-webkit-appearance:none;appearance:none}#find input::placeholder{color:var(--soft);opacity:.75}
#find .fh button{width:auto;height:48px;min-height:48px;margin:0;padding:0 14px;border:1.5px solid var(--line);border-radius:10px;background:none;color:inherit;font:inherit;font-weight:600}#find p{margin:0;padding:16px;color:var(--soft)}#find iframe{flex:1;width:100%;border:0;background:var(--bg)}#find [hidden]{display:none}@media print{#find,#findBtn{display:none!important}}`;document.head.append(css);
let d,q,frame,hint;
const send=()=>{const on=!!q.value.trim();frame.hidden=!on;hint.hidden=on;frame.contentWindow?.postMessage({find:q.value},'*')};
const make=()=>{d=document.createElement('dialog');d.id='find';d.setAttribute('aria-label','Search');
  d.innerHTML='<div class="fh"><input type="search" aria-label="Find a text" placeholder="Text, sarga 19.5, pāsuram 1.2.1" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search"><button type="button">Close</button></div><p>Type the name of a text, festival or category, in any spelling. A number opens the place: “sarga 19.5” or “pāsuram 474”.</p><iframe title="Search results" hidden></iframe>';
  document.body.append(d);q=d.querySelector('input');frame=d.querySelector('iframe');hint=d.querySelector('p');frame.onload=send;frame.src=(/next(-read)?\.html$/.test(location.pathname)?'next.html':'index.html')+'?find';
  q.addEventListener('input',send);
  /* the pages have their own keys and clicks */
  for(const t of['click','change','input','submit'])d.addEventListener(t,e=>{e.stopPropagation();if(t==='click'&&(e.target===d||e.target.closest('button')))d.close()});
  d.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Enter'&&e.target===q)q.blur()})};
const open=()=>{if(!d)make();if(!d.open)d.showModal();q.focus();q.select()};btn.addEventListener('click',e=>{e.stopPropagation();open()});if(!nav)far(bar,open);
/* a result was tapped: also when it is on this very page */
addEventListener('message',e=>{if(d&&e.source===frame.contentWindow&&e.data==='found')d.close()});
addEventListener('pageshow',()=>d?.open&&d.close())})();
