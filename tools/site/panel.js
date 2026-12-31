/* The Display panel of the pages that are not texts: the script, svara, size and colour controls of the page, moved out of its head
   and put under the same headings as in the texts. The page still answers the buttons itself. */
(()=>{const q=s=>document.querySelector('header '+s),scr=q('.scr'),top=q('.top');if(!scr||!top||document.getElementById('disp'))return;
const get=()=>{try{return JSON.parse(localStorage.getItem('ct-prefs'))||{}}catch{return{}}};
const css=document.createElement('style');css.textContent=`#panel{border:0;border-radius:16px;background:var(--bg);color:var(--ink);width:min(430px,calc(100vw - 24px));max-height:84dvh;padding:0 20px 22px;box-shadow:0 10px 50px #0007;font:16px/1.5 "Noto Sans","Noto Sans Kannada",sans-serif}#panel::backdrop{background:#0008}
#panel .ph{position:sticky;top:0;background:var(--bg);display:flex;align-items:center;justify-content:space-between;padding:12px 0;border-bottom:1px solid var(--line)}#panel .ph b{font-size:21px}#panel h3{font-size:19px;margin:18px 0 8px}#panel p{font-size:15px;color:var(--soft);margin:12px 0 0}
#panel button{width:auto;min-height:44px;margin:0 8px 8px 0;padding:0 16px;border:1.5px solid var(--line);border-radius:22px;background:none}#panel .scr{display:block;border:0;margin:0;width:auto;overflow:visible}#panel button[aria-pressed=true]{background:var(--gold);border-color:var(--gold);color:#2a0f08;font-weight:600}
#panel .grp:not(:has(button:not([hidden]))){display:none}.top #dispBtn{width:auto;padding:0 10px;font-weight:600}@media print{#panel{display:none!important}}`;document.head.append(css);
const d=document.createElement('dialog');d.id='panel';d.setAttribute('aria-label','Text options');
d.innerHTML=`<div class="ph"><b>Text options</b><button data-shut>Done</button></div><div class="grp"><h3>Language</h3></div><div class="grp"><h3>Sounds and marks</h3></div><div class="grp"><h3>Text size and page</h3><div></div><div>${['auto','light','dark'].map(m=>`<button data-tone="${m}">${m[0].toUpperCase()+m.slice(1)}</button>`).join('')}</div></div>${document.getElementById('profiles')?'':'<p><a href="settings.html#profiles">Profiles: change between your sets of choices</a></p>'}`;
const [a,b,c]=d.querySelectorAll('.grp');a.append(scr);for(const i of['svb','psb']){const e=q('#'+i);if(e)b.append(e)}
for(const i of['less','more'])c.children[1].append(q('#'+i));top.querySelector('.size')?.remove();document.body.append(d);
const btn=document.createElement('button');btn.id='dispBtn';btn.textContent='Text options';top.append(btn);
const tone=()=>{const m=get().mode||'auto',r=document.documentElement;if(m==='auto')delete r.dataset.theme;else r.dataset.theme=m;for(const e of d.querySelectorAll('[data-tone]'))e.setAttribute('aria-pressed',String(e.dataset.tone===m))};
document.addEventListener('click',e=>{if(e.target===d)return d.close();const t=e.target.closest('button');if(!t)return;
  if(t===btn)d.showModal();else if('shut'in t.dataset)d.close();else if(t.dataset.tone){try{localStorage.setItem('ct-prefs',JSON.stringify({...get(),mode:t.dataset.tone}))}catch{}tone()}});
tone();
/* a page may add its own choices to the panel */
dispatchEvent(new Event('panel'))})();
