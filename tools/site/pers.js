/* The two personal Aradhanam pages: chanting split, meanings, a second script, bookmarks, display, printing and an offline copy.
   Put into the page by build_site.py; it uses the script changer (SV, deva, roman), get, put, zoom and script of the page. */
const PAGE=location.pathname.split('/').pop().replace(/(\.html)?$/,'.html'),NAME=$('ttl').textContent;
const own=Object.assign({split:true,easy:true,inst:true,pr:'normal',paper:'A4'},get('ct-ara',{}));
/* the lines, the meanings and the way of the split are one choice for the whole site (common.js); the rest belongs to these pages */
const site=()=>get('ct-prefs',{}),KEY={kn:'kan',sa:'dev',en:'simp'},SCR={kan:'kn',dev:'sa',tam:'sa',simp:'en',iast:'en'};
if(site().view!==2){put('ct-prefs',{...site(),view:2,two:['kan','simp'],on:['vm']});scr='kn';put('sk41.script',scr)}
if(!own.view){own.view=2;own.split=true}
{const p=site(),on=p.on||[];Object.assign(own,{hy:p.hy!=='off',ra:p.ra||'std',me:on.includes('me'),mk:on.includes('mk'),two:SCR[(p.two||[])[1]]||''});own.none=(p.two||[])[0]===''&&!!(own.two||own.me||own.mk)}
const same=(old,s)=>SCR[old]===s?old:KEY[s]||'';
const saveOwn=()=>{put('ct-ara',{split:own.split,oe:own.oe,easy:own.easy,inst:own.inst,pr:own.pr,paper:own.paper,view:2});const p=site(),t=p.two||[],on=(p.on||[]).filter(k=>k!=='me'&&k!=='mk');
  put('ct-prefs',{...p,hy:own.hy?'on':'off',ra:own.ra,on:[...on,...['me','mk'].filter(k=>own[k])],two:[own.none?'':same(t[0],scr),same(t[1],own.two)]})};
let was=scr,lp={};
const LANG={kn:['ಕನ್ನಡ','sa-Knda'],sa:['देवनागरी','sa'],en:['English','sa-Latn']},TO={sa:deva,en:roman};
const VERSES=[...document.querySelectorAll('.v')].map(el=>{const p=el.querySelector('.st'),raw=[...p.children].map(x=>x.dataset.t||x.textContent);
  return{el,p,raw,split:p.dataset.s?p.dataset.s.split('\n'):raw,word:p.dataset.p?p.dataset.p.split('\n'):raw}});
/* the word split, with the sandhi undone, is on the short version only; the other page shows the chanting split instead */
const PADA=!!document.querySelector('[data-p]'),word=()=>own.split==='word'&&PADA;
const SECS=[...document.querySelectorAll('main section[id]')];
/* one line in one script; ‑ is a gap that only the split has */
/* easy reading: ra 'easy' writes ರ್ where it is said (ಹರ್‌ಮ್ಯ for ಹರ್ಮ್ಯ, हर्‌म्य for हर्म्य); 'all' does so for the first consonant of
   every ottu that follows a vowel (ಸಿದ್‌ಧ, सिद्‌ध), as it is said with that vowel. ಕ್ಷ and ಜ್ಞ stay letters of their own. */
const OTTU=[['ಅ-ಔಕ-ಹೞಽಾ-ೌ','ಕ-ಹೞ','್','ರ','ಕ್ಷ|ಜ್ಞ'],['अ-औक-हऴळऽा-ौ','क-हऴळ','्','र','क्ष|ज्ञ']].map(([v,c,x,r,k])=>[new RegExp(`([${v}॒॑᳚])(?!${k})([${c}]${x})(?=[${c}])`,'g'),new RegExp(`${r}${x}(?=[${c}])`,'g'),r+x+'\u200c']);
const ottu=(t,how)=>how!=='easy'&&how!=='all'?t:OTTU.reduce((s,[any,r,to])=>(how==='all'?s.replace(any,'$1$2\u200c'):s).replace(r,to),t);
/* ಅಲಂ‑ಕಾರ is still alan-kaara: before a gap of the split the nasal goes with the next letter, as in the unsplit word */
const nasal=t=>t.replace(/ಂ(?=‑(?:([ಕ-ಘ])|([ಚ-ಝ])|([ಟ-ಢ])|([ತ-ಧ])|[ಪ-ಭ]))/g,(m,k,c,T,n)=>(k?'ಙ':c?'ಞ':T?'ಣ':n?'ನ':'ಮ')+'್');
const line=(t,s)=>SV((x=>own.split&&!own.hy&&!word()?x.replace(/‑/g,' '):x)((o=>own.split&&s!=='en'?ottu(o,own.ra):o)(s==='kn'?t:nasal(t))),TO[s]||(x=>x),svara,pause).replace(/‑/g,'<span class="hy">-</span>');
/* the letters, as in the other texts (letters.js); not in the text as printed */
const help=(t0,s)=>{const t=ACT.kn(t0);return ACT.tags((own.split||own.oe)&&s!=='en'?LETTERS.mark(line(t,s),s==='sa'?'dev':'kan',own.split?lp:{...lp,ra:'std'}):line(t,s))};
ACT.mark(document,'main section p:not(.st):not(.me):not(.mk):not(.tag):not(.keep),main section h3,main section h4');
/* the second language: chosen for the split text; under the original, English or none */
const second=()=>{const t=own.split?own.two:own.oe?'en':'';return t!==scr&&t};
/* first language None: the second alone, or only the meanings. Something is always left to read */
const render=()=>{if(own.none&&!second()&&!own.me&&!own.mk)own.none=false;const two=second();lp={...site(),ra:own.ra};LETTERS.paint(lp);
  for(const v of VERSES)v.p.innerHTML=(word()?v.word:own.split?v.split:v.raw).map(t=>{const c=SVARA.test(t)?' class="svl"':'';return`${own.none?'':`<span${c} lang="${LANG[scr][1]}">${help(t,scr)}</span>`}${two?`<span class="${own.none?'':'l2'}${c&&' svl'}" lang="${LANG[two][1]}">${help(t,two)}</span>`:''}`}).join('');
  $('fnone').setAttribute('aria-pressed',String(!!own.none));if(own.none)for(const b of $('topline').querySelectorAll('.scr button'))b.setAttribute('aria-pressed','false');
  $('svb').hidden=!VERSES.some(v=>v.raw.some(t=>SVARA.test(t)));$('psb').hidden=!VERSES.some(v=>v.raw.some(t=>t.includes('¦')));$('marksline').previousElementSibling.hidden=$('svb').hidden&&$('psb').hidden;
  const c=document.body.classList;c.toggle('no-st',!!own.none&&!two);c.toggle('on-me',own.me);c.toggle('on-mk',own.mk);c.toggle('no-inst',!own.inst);c.toggle('no-easy',!own.easy);
  for(const b of document.querySelectorAll('[data-own]')){const[k,x]=b.dataset.own.split(':');b.setAttribute('aria-pressed',String(x===undefined?!!own[k]:(k==='split'&&own.split==='word'&&!PADA?'true':String(own[k]))===x))}
  LETTERS.paintLv(lp);
  for(const b of document.querySelectorAll('[data-two]')){b.hidden=b.dataset.two===scr;b.setAttribute('aria-pressed',String((own.two===scr?'':own.two||'')===b.dataset.two))}
  for(const b of document.querySelectorAll('[data-orig]'))b.setAttribute('aria-pressed',String(b.dataset.orig===(own.split?'off':own.oe&&two?'e':'o')))};
const plain=script;document.addEventListener('click',e=>{if(e.target.closest('#topline .scr button')&&own.none){own.none=false;saveOwn();still(render)}},true);script=()=>{if(scr!==was){if(own.two===scr)own.two=was;was=scr;saveOwn()}plain();render()};

/* the line of page being read stays where it is when the length of the page changes */
const bar=()=>document.querySelector('.tb').getBoundingClientRect().bottom;
const topV=()=>VERSES.find(v=>v.el.getBoundingClientRect().bottom>bar()+10);
const still=fn=>{const v=scrollY>300&&topV(),y=v&&v.el.getBoundingClientRect().top;fn();if(v)scrollBy(0,v.el.getBoundingClientRect().top-Math.max(y,bar()+8))};
const now=()=>SECS.filter(s=>s.getBoundingClientRect().top<bar()+30).pop()||SECS[0];
const secName=s=>s.querySelector('h2').textContent;

/* bookmarks: the same list as the other texts, so they are on the start page too */
const marks=()=>get('ct-marks',[]),addr=id=>PAGE+'#'+id;
/* the page as a whole: its address with nothing after the # */
const WHOLE=PAGE+'#',keepRow='<div class="seg keepall"><button class="pill" data-whole>☆ Bookmark this text</button></div>';
const paint=()=>{const on=new Set(marks().map(m=>m[0]));for(const b of document.querySelectorAll('[data-whole]')){const y=on.has(WHOLE);b.textContent=y?'★ Text bookmarked':'☆ Bookmark this text';b.setAttribute('aria-pressed',String(y))}for(const v of VERSES){const y=on.has(addr(v.el.id)),b=v.el.querySelector('.mark');b.textContent=y?'★':'☆';b.setAttribute('aria-pressed',String(y))}};
for(const v of VERSES)v.el.insertAdjacentHTML('afterbegin','<button class="mark" aria-label="Bookmark this verse"></button>');
const listMarks=()=>{const l=marks();$('marks').innerHTML=head('Bookmarks')+keepRow+(l.length?`<ul class="bm">${l.map(([h,n,at])=>`<li><a href="${esc(/\.html#/.test(h)?h:'read.html#'+h)}"><strong>${esc(n)}</strong><em class="typed">${esc(at)}</em></a><button class="pill" data-un="${esc(h)}" aria-label="Remove bookmark: ${esc(n+', '+at)}">✕</button></li>`).join('')}</ul>`:'<p>No bookmarks yet. Tap ☆ beside a verse, or keep the whole text with the button above.</p>');paint()};

const head=t=>`<div class="dh"><h2>${t}</h2><button class="pill" data-close>Done</button></div>`;
const seg=(k,o)=>`<div class="seg">${o.map(([v,l])=>`<button class="pill" data-own="${k}:${v}">${l}</button>`).join('')}</div>`;
const EASY=document.querySelector('.easy');
const yes=(k,a='Show',b='Hide')=>seg(k,[['true',a],['false',b]]);
const part=(id,t,b)=>`<details data-sec="${id}"${id==='orig'||id==='split'?' open':''}><summary><span>${t}</span><small></small></summary><div class="dsb">${b}</div></details>`;
$('disp').innerHTML=head('Text options')+`<p>Tap a heading to open it. These choices stay the same in every text.</p>
${part('prof','Profiles',PROFILES.html())}
${part('orig','Original text',`<div class="seg">${[['off','Off'],['o','Original'],['e','Original + English']].map(([k,l])=>`<button class="pill" data-orig="${k}">${l}</button>`).join('')}</div><p>The text as printed, not split, in the first language chosen below. Original + English: each line with English below it. This page has either the original or the split text.</p>`)}
${part('split','Split text for chanting',`${yes('split')}<h4>First language</h4><div id="topline" class="seg"><button class="pill" id="fnone">None</button></div><p>None shows the second language alone, or only the meaning.</p><h4>Second, below it</h4><div class="seg typed"><button class="pill" data-two="">None</button>${Object.entries(LANG).map(([k,[l,g]])=>`<button class="pill" data-two="${k}" lang="${g}">${l}</button>`).join('')}</div>`)}
${part('words','Splitting the words',`<h4>Parts of one word</h4>${yes('hy','Hyphen -','Space')}<p>Say the parts together, with no pause.</p>
${PADA?`<h4>Sandhi undone</h4>${seg('split',[['word','Show'],['true','Hide']])}<p>The word split, for learning the meaning, not for chanting. The Vedic mantras and the Tamil verses stay as printed.</p>`:''}`)}
${part('sound','Letters and sounds',`<h4><span lang="kn">ಒತ್ತಕ್ಷರ / ಸಂಯುಕ್ತಾಕ್ಷರ</span> · <span lang="sa">संयुक्ताक्षरम्</span></h4>${seg('ra',[['std','<span>Usual: ಕರ್ಮ, ಭಕ್ತ · <span lang="sa">कर्म, भक्त</span></span>'],['easy','<span>ರ್ apart: ಕ<b class="rr">ರ್</b>\u200cಮ, ಭಕ್ತ · <span lang="sa">क<b class="rr">र्</b>\u200cम, भक्त</span></span>'],['all','<span>All apart: ಕ<b class="rr">ರ್</b>\u200cಮ, ಭಕ್\u200cತ · <span lang="sa">क<b class="rr">र्</b>\u200cम, भक्\u200cत</span></span>']])}<p>Joined consonants. Apart is easier to read: each consonant is written where it is said, and <b class="rr">ರ್</b> is bold, in its own colour.</p>
${LETTERS.vowels(LETTERS.EX.sa)}
<h4>Svara and pause marks</h4><div id="marksline" class="seg"></div>`)}
${part('letters',LETTERS.NAME,LETTERS.panel())}
${part('mean','Meaning',`<button class="pill" data-allm>Make a meaning document</button><p>The meanings of all the verses by themselves, to save as a PDF, print or copy.</p><h4>English</h4>${yes('me')}<h4 lang="kn">ಕನ್ನಡ</h4>${yes('mk')}`)}
${part('steps','Steps of the puja',`<h4>What to do</h4>${yes('inst')}${EASY?`<h4>Easy guide</h4>${yes('easy')}`:''}`)}
${part('look','Text size and page',`<h4>Text size</h4><div class="seg"><button class="pill" data-z="-.1" aria-label="Smaller text">A−</button><button class="pill" data-z="0" id="pc" aria-label="Default text size"></button><button class="pill" data-z=".1" aria-label="Larger text">A+</button></div>
<h4>Page</h4><div class="seg">${[['auto','Auto'],['light','Light'],['dark','Dark']].map(([k,l])=>`<button class="pill" data-mode="${k}">${l}</button>`).join('')}</div>`)}`;
/* what is chosen now, under the heading of each section: the pressed buttons, ticks and lists in it */
const sums=()=>document.querySelectorAll('#disp details').forEach(d=>{const l=[];if(d.dataset.sec==='prof'){d.querySelector('summary small').textContent=PROFILES.sum();return}
  d.querySelectorAll('select,input:checked,[aria-pressed=true],#fs,#pc').forEach(e=>{if(e.closest('[hidden]')||e.closest('details')!==d||d.dataset.sec==='split'&&!own.split||/^split:(true|false)/.test(e.dataset.own))return;
    let t=(e.matches('select')?e.value&&e.selectedOptions[0]?.textContent:(e.closest('label')||e).textContent)||'';
    if(/^(Show|Hide)$/.test(t)){t=t==='Show'?e.parentElement.previousElementSibling?.textContent||'':''}t=e.dataset.lv?LETTERS.lv(lp,e.dataset.lv.slice(0,2)):t.trim().split(' · ')[0];if(t&&t!=='None')l.push(t)});
  const m=d.dataset.sec==='mean'&&!d.querySelector('[data-own="me:true"][aria-pressed=true],[data-own="mk:true"][aria-pressed=true]');d.querySelector('summary small').textContent=d.dataset.sec==='letters'?LETTERS.sum(lp):m||!l.length?'Off':l.join(' · ')});
document.addEventListener('click',()=>setTimeout(sums));
{const box=document.querySelector('header .scr');box.classList.add('seg');for(const b of box.children)b.classList.add('pill');$('topline').prepend(box);for(const i of['svb','psb']){$(i).classList.add('pill');$('marksline').append($(i))}for(const i of['less','more'])$(i).remove()}
$('save').innerHTML=head('Print or save')+`<h3>How much</h3><select id="scope" aria-label="How much to print"><option value="all">Whole text</option><option value="one">Only the section I am reading</option></select>
<h3>Paper size</h3>${seg('paper',[['A4','A4'],['letter','Letter']])}<h3>Layout</h3>${seg('pr',[['normal','Normal'],['compact','Compact']])}
<p>The print has the script, split and meanings now on the page.</p>${typeof TOC!=='undefined'?TOC.pick():''}<div class="seg"><button class="pill" id="doPrint">Print, or save as PDF</button><button class="pill" id="doOff"${window.OFFLINE||location.protocol==='file:'?' hidden':''}>Download offline copy</button></div>
<p id="msg" role="status">For a PDF, choose “Save as PDF” in the print window. The offline copy is one file with this whole page; it opens without internet.</p>`;
$('goto').innerHTML=SECS.map(s=>`<option value="${s.id}">${esc(secName(s))}</option>`).join('');

/* light or dark is one choice for the whole site */
const mode=()=>get('ct-prefs',{}).mode||'auto',theme=()=>{const m=mode(),r=document.documentElement;if(m==='auto')delete r.dataset.theme;else r.dataset.theme=m;for(const b of document.querySelectorAll('[data-mode]'))b.setAttribute('aria-pressed',String(b.dataset.mode===m))};
const pct=()=>{$('pc').textContent=Math.round(size*100)+'%'};

const b64=async u=>{const b=await(await fetch(u)).blob();return new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)})};
const offline=async()=>{$('msg').textContent='Preparing the offline copy…';
  try{let h=await(await fetch(PAGE)).text(),c=await(await fetch('assets/fonts.css')).text();
    for(const u of new Set([...c.matchAll(/url\((fonts\/[^)]+)\)/g)].map(m=>m[1]))){const d=await b64('assets/'+u);c=c.split(`url(${u})`).join(`url(${d})`)}
    h=h.replace(/<link rel="stylesheet"[^>]*>/,()=>`<style>${c}</style>`).replace(/<link rel="apple-touch-icon"[^>]*>/,'');
    for(const m of[...h.matchAll(/<script src="([^"]+)"><\/script>/g)]){const s=(await(await fetch(m[1])).text()).replace(/<\/script/g,'<\\/script');h=h.replace(m[0],()=>`<script>${s}<\/script>`)}
    h=h.replace('<body>','<body><script>window.OFFLINE=1<\/script>').replace(/href="([\w-]+\.html[^"]*)"/g,(m,u)=>`href="${new URL(u,location.href).href}"`);
    const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([h],{type:'text/html;charset=utf-8'}));a.download=PAGE.replace('.html','-offline.html');document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);
    $('msg').textContent='Saved. Share this one file; it needs no internet.'}
  catch{$('msg').textContent='The copy was not made. Check your connection, then try again.'}};
const print_=()=>{const c=document.body.classList;SECS.forEach(s=>s.classList.toggle('now',s===cur));c.toggle('one',$('scope').value==='one');c.toggle('cpt',own.pr==='compact');
  let p=$('pageSize');if(!p){p=document.createElement('style');p.id='pageSize';document.head.append(p)}p.textContent=`@page{size:${own.paper};margin:${own.pr==='compact'?'10mm':'14mm'}}`;
  /* the index of its sections (meanings.js), only on paper; one section needs none */
  $('ptoc')?.remove();const m=document.querySelector('main');
  if($('scope').value!=='one'&&typeof TOC!=='undefined'){if(!$('tocCss')){const s=document.createElement('style');s.id='tocCss';s.textContent='@media screen{#ptoc,.tocx{display:none}}@media print{body:has(>.toc-side){padding-left:35mm!important}#ptoc a{color:inherit;text-decoration:none}}'+TOC.css.slice(0,TOC.css.indexOf('@media screen'))+TOC.css.slice(TOC.css.indexOf('@media print'));document.head.append(s)}
    m.insertAdjacentHTML('beforebegin',TOC.nav(SECS.map(s=>({id:s.id,t:secName(s)}))));const n=m.previousElementSibling;if(n?.matches('.toc'))n.id='ptoc'}
  $('save').close();document.fonts.ready.then(()=>{if(typeof TOC!=='undefined')TOC.fill();window.print()})};

let cur=SECS[0],timer;
const place=()=>{cur=now();if(document.activeElement!==$('goto'))$('goto').value=cur.id;
  if(scrollY>300){const v=topV();put('ct-last',{hash:addr(v&&cur.contains(v.el)?v.el.id:cur.id),name:NAME,at:secName(cur)})}};
addEventListener('scroll',()=>{clearTimeout(timer);timer=setTimeout(place,200)},{passive:true});
$('goto').addEventListener('change',e=>{const id=e.target.value;e.target.blur();history.replaceState(history.state,'','#'+id);$(id).scrollIntoView()});
document.addEventListener('click',e=>{const b=e.target.closest('button,a');if(!b){if(e.target.tagName==='DIALOG')e.target.close();return}const d=b.dataset;
  if(d.open){if(d.open==='marks'){listMarks();script()}$(d.open).showModal()}
  else if('close'in d)b.closest('dialog').close();
  else if('allm'in d){$('disp').close();MEANINGS({title:NAME,scopes:[['all','Whole text']],lang:own.mk?own.me?'both':'kn':'en',get:async()=>SECS.flatMap(s=>[{h:secName(s)},...VERSES.filter(v=>s.contains(v.el)).map(v=>({w:v.raw[0].replace(/[\u0951\u0952\u1cda¦]/g,'').slice(0,60),en:v.el.querySelector('.me')?.textContent||'',kn:v.el.querySelector('.mk')?.textContent||''}))])})}
  else if(b.id==='fnone'){own.none=!own.none;if(own.none&&!second()&&!own.me&&!own.mk)own.me=true;saveOwn();plain();still(render)}
  else if(d.hint){const p=site();LETTERS.tap(d.hint,p);put('ct-prefs',p);still(render)}
  else if(d.lv){const p=site();LETTERS.setLv(p,...d.lv.split(':'));put('ct-prefs',p);still(()=>script())}
  else if(d.own){const[k,x]=d.own.split(':');own[k]=x===undefined?!own[k]:x==='true'?true:x==='false'?false:x;saveOwn();still(render)}
  else if(d.orig){own.split=d.orig==='off'?(own.split||true):false;own.oe=d.orig==='e';if(own.oe&&scr==='en'){scr='kn';put('sk41.script',scr);script()}saveOwn();still(render)}
  else if('two'in d){own.two=d.two;if(own.none&&!second()&&!own.me&&!own.mk)own.me=true;saveOwn();still(render)}
  else if(d.z){still(()=>zoom(+d.z?size+ +d.z:1));pct()}
  else if(d.mode){put('ct-prefs',{...get('ct-prefs',{}),mode:d.mode});theme()}
  else if('whole'in d){const l=marks();put('ct-marks',l.some(m=>m[0]===WHOLE)?l.filter(m=>m[0]!==WHOLE):[[WHOLE,NAME,'Whole text'],...l]);if(b.closest('#marks')){listMarks();script()}paint()}
  else if(d.un){put('ct-marks',marks().filter(m=>m[0]!==d.un));listMarks();script();paint()}
  else if(b.className==='mark'){const v=VERSES.find(v=>v.el===b.parentNode),h=addr(v.el.id),l=marks();
    put('ct-marks',l.some(m=>m[0]===h)?l.filter(m=>m[0]!==h):[[h,NAME,secName(b.closest('section'))+': '+v.raw[0].replace(/[\u0951\u0952\u1cda¦]/g,'').slice(0,40)],...l]);paint()}
  else if(b.id==='doPrint')print_();else if(b.id==='doOff')offline();
  else if(b.closest('.bm')){$('marks').close()}
  else if(b.id==='less'||b.id==='more')pct()});
document.querySelector('main').insertAdjacentHTML('afterbegin',keepRow.replace('keepall','keepall nopr').replace('</div>','<button class="pill" data-allm>Meaning document</button></div>'));
theme();pct();paint();
