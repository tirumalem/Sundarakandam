/* The two personal Aradhanam pages: chanting split, meanings, a second script, bookmarks, display, printing and an offline copy.
   Put into the page by build_site.py; it uses the script changer (SV, deva, roman), get, put, zoom and script of the page. */
const PAGE=location.pathname.split('/').pop().replace(/(\.html)?$/,'.html'),NAME=$('ttl').textContent;
const own=Object.assign({split:false,hy:true,ra:'std',two:'',me:false,mk:false,easy:true,inst:true,pr:'normal',paper:'A4'},get('ct-ara',{}));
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
const render=()=>{const two=own.two!==scr&&own.two;
  for(const v of VERSES)v.p.innerHTML=(word()?v.word:own.split?v.split:v.raw).map(t=>{const c=SVARA.test(t)?' class="svl"':'';return`<span${c} lang="${LANG[scr][1]}">${line(t,scr)}</span>${two?`<span class="l2${c&&' svl'}" lang="${LANG[two][1]}">${line(t,two)}</span>`:''}`}).join('');
  $('svb').hidden=!VERSES.some(v=>v.raw.some(t=>SVARA.test(t)));$('psb').hidden=!VERSES.some(v=>v.raw.some(t=>t.includes('¦')));
  const c=document.body.classList;c.toggle('on-me',own.me);c.toggle('on-mk',own.mk);c.toggle('no-inst',!own.inst);c.toggle('no-easy',!own.easy);
  for(const b of document.querySelectorAll('[data-own]')){const[k,x]=b.dataset.own.split(':');b.setAttribute('aria-pressed',String(x===undefined?!!own[k]:(k==='split'&&own.split==='word'&&!PADA?'true':String(own[k]))===x))}
  for(const b of document.querySelectorAll('[data-two]')){b.hidden=b.dataset.two===scr;b.setAttribute('aria-pressed',String((two||'')===b.dataset.two))}};
const plain=script;script=()=>{plain();render()};

/* the line of page being read stays where it is when the length of the page changes */
const bar=()=>document.querySelector('.tb').getBoundingClientRect().bottom;
const topV=()=>VERSES.find(v=>v.el.getBoundingClientRect().bottom>bar()+10);
const still=fn=>{const v=scrollY>300&&topV(),y=v&&v.el.getBoundingClientRect().top;fn();if(v)scrollBy(0,v.el.getBoundingClientRect().top-Math.max(y,bar()+8))};
const now=()=>SECS.filter(s=>s.getBoundingClientRect().top<bar()+30).pop()||SECS[0];
const secName=s=>s.querySelector('h2').textContent;

/* bookmarks: the same list as the other texts, so they are on the start page too */
const marks=()=>get('ct-marks',[]),addr=id=>PAGE+'#'+id;
const paint=()=>{const on=new Set(marks().map(m=>m[0]));for(const v of VERSES){const y=on.has(addr(v.el.id)),b=v.el.querySelector('.mark');b.textContent=y?'★':'☆';b.setAttribute('aria-pressed',String(y))}};
for(const v of VERSES)v.el.insertAdjacentHTML('afterbegin','<button class="mark" aria-label="Bookmark this verse"></button>');
const listMarks=()=>{const l=marks();$('marks').innerHTML=head('Bookmarks')+(l.length?`<ul class="bm">${l.map(([h,n,at])=>`<li><a href="${esc(/\.html#/.test(h)?h:'read.html#'+h)}"><strong>${esc(n)}</strong><em class="typed">${esc(at)}</em></a><button class="pill" data-un="${esc(h)}" aria-label="Remove bookmark: ${esc(n+', '+at)}">✕</button></li>`).join('')}</ul>`:'<p>No bookmarks yet. Tap ☆ beside a verse to keep your place here.</p>')};

const head=t=>`<div class="dh"><h2>${t}</h2><button class="pill" data-close>Done</button></div>`;
const seg=(k,o)=>`<div class="seg">${o.map(([v,l])=>`<button class="pill" data-own="${k}:${v}">${l}</button>`).join('')}</div>`;
const EASY=document.querySelector('.easy');
const yes=(k,a='Show',b='Hide')=>seg(k,[['true',a],['false',b]]);
$('quick').innerHTML=(EASY?'<button class="pill" data-own="easy">Easy guide</button>':'')+'<button class="pill" data-own="split:true">Chanting split</button>'+(PADA?'<button class="pill" data-own="split:word">Word split</button>':'')+'<button class="pill" data-own="me">Meaning</button><button class="pill typed" data-own="mk" lang="kn">ಅರ್ಥ</button><button class="pill" data-open="show">Show ▾</button>';
$('show').innerHTML=head('Show')+`<h3>Verses</h3>${seg('split',[['false','As printed'],['true','Chanting split'],...(PADA?[['word','Word split']]:[])])}${PADA?'<p>Chanting split: the letters of the verse, with breaks to make it easy to say. Word split: the sandhi undone, so that each word is seen; for learning the meaning, not for chanting. The Vedic mantras and the Tamil verses stay as printed.</p>':''}
<h3>In the chanting split</h3>${yes('hy','- Hyphens','Spaces')}<p>Hyphen: parts of one word, said together with no pause.</p>
<h3>Ottu letters in the split</h3>${seg('ra',[['std','Usual ಹರ್ಮ್ಯ ಸಿದ್ಧ'],['easy','ರ್ apart ಹರ್\u200cಮ್ಯ'],['all','All apart ಸಿದ್\u200cಧ']])}<p>Easy reading, in Kannada and Devanagari: the first consonant is written where it is said, with the vowel before it.</p>
<h3>Second script under each line</h3><div class="seg typed"><button class="pill" data-two="">None</button>${Object.entries(LANG).map(([k,[l,g]])=>`<button class="pill" data-two="${k}" lang="${g}">${l}</button>`).join('')}</div>
<h3>Meaning in English</h3>${yes('me')}<h3>Meaning in Kannada</h3>${yes('mk')}<h3>What to do (instructions)</h3>${yes('inst')}${EASY?`<h3>Easy guide</h3>${yes('easy')}`:''}`;
$('disp').innerHTML=head('Display')+`<h3>Text size</h3><div class="seg"><button class="pill" data-z="-.1" aria-label="Smaller text">A−</button><button class="pill" data-z="0" id="pc" aria-label="Default text size"></button><button class="pill" data-z=".1" aria-label="Larger text">A+</button></div>
<h3>Page colour</h3><div class="seg">${[['auto','Auto'],['light','Light'],['dark','Dark']].map(([k,l])=>`<button class="pill" data-mode="${k}">${l}</button>`).join('')}</div>`;
$('save').innerHTML=head('Print or save')+`<h3>How much</h3><select id="scope" aria-label="How much to print"><option value="all">Whole text</option><option value="one">Only the section I am reading</option></select>
<h3>Paper size</h3>${seg('paper',[['A4','A4'],['letter','Letter']])}<h3>Layout</h3>${seg('pr',[['normal','Normal'],['compact','Compact']])}
<p>The print has the script, split and meanings now on the page.</p><div class="seg"><button class="pill" id="doPrint">Print, or save as PDF</button><button class="pill" id="doOff"${window.OFFLINE||location.protocol==='file:'?' hidden':''}>Download offline copy</button></div>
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
  $('save').close();document.fonts.ready.then(()=>window.print())};

let cur=SECS[0],timer;
const place=()=>{cur=now();if(document.activeElement!==$('goto'))$('goto').value=cur.id;
  if(scrollY>300){const v=topV();put('ct-last',{hash:addr(v&&cur.contains(v.el)?v.el.id:cur.id),name:NAME,at:secName(cur)})}};
addEventListener('scroll',()=>{clearTimeout(timer);timer=setTimeout(place,200)},{passive:true});
$('goto').addEventListener('change',e=>{const id=e.target.value;e.target.blur();history.replaceState(history.state,'','#'+id);$(id).scrollIntoView()});
document.addEventListener('click',e=>{const b=e.target.closest('button,a');if(!b){if(e.target.tagName==='DIALOG')e.target.close();return}const d=b.dataset;
  if(d.open){if(d.open==='marks'){listMarks();script()}$(d.open).showModal()}
  else if('close'in d)b.closest('dialog').close();
  else if(d.own){const[k,x]=d.own.split(':');own[k]=x===undefined?!own[k]:b.closest('#quick')&&String(own[k])===x?false:x==='true'?true:x==='false'?false:x;put('ct-ara',own);still(render)}
  else if('two'in d){own.two=d.two;put('ct-ara',own);still(render)}
  else if(d.z){still(()=>zoom(+d.z?size+ +d.z:1));pct()}
  else if(d.mode){put('ct-prefs',{...get('ct-prefs',{}),mode:d.mode});theme()}
  else if(d.un){put('ct-marks',marks().filter(m=>m[0]!==d.un));listMarks();script();paint()}
  else if(b.className==='mark'){const v=VERSES.find(v=>v.el===b.parentNode),h=addr(v.el.id),l=marks();
    put('ct-marks',l.some(m=>m[0]===h)?l.filter(m=>m[0]!==h):[[h,NAME,secName(b.closest('section'))+': '+v.raw[0].replace(/[\u0951\u0952\u1cda¦]/g,'').slice(0,40)],...l]);paint()}
  else if(b.id==='doPrint')print_();else if(b.id==='doOff')offline();
  else if(b.closest('.bm')){$('marks').close()}
  else if(b.id==='less'||b.id==='more')pct()});
theme();pct();paint();
