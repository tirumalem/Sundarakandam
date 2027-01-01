/* My links: one's own links on the page of a text, a festival or a rite, like My videos. YouTube links play in place, one after another;
   other links open in a new tab. Nothing is asked of YouTube before a link is added or played.
   Kept on this device as ct-own, {page: [{v: video, t: start in seconds} or {l: YouTube playlist} or {u: address}, each with n: name and p: the one part of a long text it is for]}.
   The page is the name of the text on read.html, and the file (with the festival or rite) elsewhere. */
(()=>{
/* not in the parts of parayana.html that open inside the page of the day */
if(location.search.includes('only='))return;
const TUBE='https://www.youtube-nocookie.com',reads=/read\.html$/.test(location.pathname)||!!document.getElementById('verses'),KEY='ct-own';
const esc=t=>String(t).replace(/[&<>"']/g,c=>`&#${c.charCodeAt()};`),all=()=>{try{const o=JSON.parse(localStorage.getItem(KEY));return o&&typeof o==='object'&&!Array.isArray(o)?o:{}}catch{return{}}};
const at=()=>{if(reads){const [d,n]=(document.body.dataset.at||'').split('/');return[d,n||'']}
  const f=location.pathname.split('/').pop()||'index.html',a=f==='utsava.html'?location.hash.slice(1).split('/')[0]:'';return[a?f+'#'+a:f,'']};
const secs=t=>{if(!t)return 0;if(/^\d+$/.test(t))return +t;const m=/^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$/.exec(t);return m?(+m[1]||0)*3600+(+m[2]||0)*60+(+m[3]||0):0};
/* a YouTube link in its usual forms, or another web address, or nothing */
const parse=s=>{let u;try{u=new URL(/^https?:\/\//i.test(s)?s:'https://'+s)}catch{return null}
  const h=u.hostname.replace(/^(www|m|music)\./,''),p=u.pathname.split('/').filter(Boolean),tube=h==='youtube.com'||h==='youtube-nocookie.com';
  const v=h==='youtu.be'?p[0]:tube?p[0]==='watch'?u.searchParams.get('v'):['shorts','embed','live'].includes(p[0])?p[1]:'':'';
  if(/^[\w-]{11}$/.test(v||'')&&v!=='videoseries'){const t=secs(u.searchParams.get('t')||u.searchParams.get('start'));return{v,...(t?{t}:{})}}
  const l=tube&&u.searchParams.get('list');if(l&&/^(PL|OL|UU|FL)[\w-]{8,60}$/.test(l))return{l};
  return /^https?:$/.test(u.protocol)&&/\.[a-z]{2,}$/i.test(u.hostname)&&!u.username&&!u.password&&u.href.length<=600?{u:u.href}:null};
const href=x=>x.v?`https://www.youtube.com/watch?v=${x.v}${x.t?'&t='+x.t:''}`:x.l?`https://www.youtube.com/playlist?list=${x.l}`:/^https?:\/\//.test(x.u)?x.u:'#';
const name=x=>x.n||(x.v?'YouTube video':x.l?'YouTube playlist':x.u.replace(/^https?:\/\/(www\.)?/,'').replace(/\/$/,'').slice(0,60)),same=(a,b)=>a.v===b.v&&a.l===b.l&&a.u===b.u&&(a.p||'')===(b.p||'');

const css=document.createElement('style');css.textContent=`#mylinks{min-height:48px}.ml summary{cursor:pointer;min-height:48px;display:flex;align-items:center;gap:8px;width:fit-content;font-weight:600;font-size:16px}.ml summary::before{content:"+";font-weight:700}.ml[open] summary::before{content:"−"}
.ml .box{border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:0 0 14px;max-width:680px;box-sizing:border-box}.ml ul{list-style:none;margin:0;padding:0}.ml li{display:flex;flex-wrap:wrap;align-items:center;border-bottom:1px solid var(--line);margin:0;padding:4px 0}
.ml .pl{flex:1 1 200px;min-width:0;min-height:48px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;text-align:left;background:none;border:0;color:inherit;font:inherit;font-size:16px;line-height:1.35;font-weight:600;padding:4px 6px;text-decoration:none;cursor:pointer;overflow-wrap:anywhere}.ml .pl small{font-weight:400;color:var(--soft)}.ml .on .pl{text-decoration:underline;text-underline-offset:4px}
.ml .mv{min-width:42px;min-height:48px;background:none;border:0;color:inherit;font-size:17px;cursor:pointer;padding:0}.ml .mv:disabled{opacity:.3}.ml form{display:grid;gap:10px;flex:1 0 100%;padding:10px 0;margin:0}.ml label{display:grid;gap:3px;font-size:15px;color:var(--soft)}.ml label.ck{display:flex;gap:10px;align-items:center;min-height:44px;color:inherit}
.ml input:not([type=checkbox]),.ml textarea{box-sizing:border-box;width:100%;min-height:48px;border:1.5px solid var(--line);border-radius:9px;background:var(--bg);color:var(--ink);padding:10px;font:inherit;font-size:16px}.ml textarea{min-height:72px;resize:vertical}.ml .ck input{width:22px;height:22px;accent-color:var(--gold)}
.ml .row{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 6px}.ml .b{min-height:44px;border:1.5px solid var(--line);border-radius:22px;padding:0 16px;background:none;color:inherit;font:inherit;font-size:16px;font-weight:600;cursor:pointer}.ml .b.main{background:var(--gold);border-color:var(--gold);color:#2a0f08}
.ml iframe{display:block;width:100%;aspect-ratio:16/9;border:0;border-radius:10px;background:#000;margin-bottom:6px}.ml .stage[hidden]{display:none}.ml .stage p{margin:0 0 10px}.ml .stage a{color:inherit}.ml .msg{margin:6px 0}.ml .msg:empty{display:none}.ml .small{font-size:14.5px;color:var(--soft);margin:6px 0 0}@media(max-width:560px){.ml .pl{flex-basis:100%}}@media print{#mylinks{display:none!important}}`;document.head.append(css);

let host=document.getElementById('mylinks');
if(!host){const m=document.querySelector('main');if(!m)return;host=document.createElement('div');host.id='mylinks';host.className='in';m.before(host)}
host.innerHTML='<details class="ml"><summary></summary><div class="box"><div class="stage" hidden></div><div class="top2"></div><ul></ul><p class="msg" role="status"></p><form class="add"></form><div class="sg"></div><p class="small">These links are kept on this device only. To take them to another one, use <a href="settings.html#share" style="color:inherit">Share with another device</a>.</p></div></details>';
const q=s=>host.querySelector(s),D=q('details'),stage=q('.stage'),ul=q('ul');
/* a good public link can be suggested for the site: GitHub opens with the page and the links filled in, and nothing is sent before the person
   sends it there. The open issues whose title begins "Link:" are the list the keeper of the site goes through */
const ISSUE='https://github.com/tirumalem/Sundarakandam/issues/new';
let sug=false,page='',n='',cur=null,seen=false,edit=null,back=null,L=[];
/* the name of the part being read, for a text that has several */
const part=()=>{const s=document.getElementById('part');return reads&&s&&s.options.length>1?s.options[s.selectedIndex]?.textContent||'':''},whole=()=>!!document.querySelector('#verses>.pt');
const pname=p=>{const s=document.getElementById('part');return[...(s?.options||[])].find(o=>o.value===p)?.textContent||'Part '+p};
const shown=()=>L.filter(x=>!x.p||whole()||x.p===n),plays=()=>shown().filter(x=>!x.u);
const say=(t,undo)=>{q('.msg').innerHTML=t?esc(t)+(undo?' <button type="button" class="b" data-ml="undo">Undo</button>':''):''};
const save=()=>{const o=all();if(L.length)o[page]=L;else delete o[page];try{Object.keys(o).length?localStorage.setItem(KEY,JSON.stringify(o)):localStorage.removeItem(KEY)}catch{say('This browser did not keep the link. Private windows often do not.')}};
const only=(x,id)=>part()?`<label class="ck"><input type="checkbox" name="p"${x?.p?' checked':''}>Only for ${esc(x?.p?pname(x.p):part())}</label>`:'';
const list=()=>{const S=shown(),P=plays();q('summary').textContent=`My links${S.length?` (${S.length})`:''}`;
  q('.top2').innerHTML=P.length>1?'<div class="row"><button type="button" class="b main" data-ml="all">▶ Play all</button><button type="button" class="b" data-ml="prev">Previous</button><button type="button" class="b" data-ml="next">Next</button></div>':'';
  ul.innerHTML=S.map((x,i)=>{const nm=esc(name(x)),sub=[x.l?'YouTube playlist':'',x.p?'Only for '+esc(pname(x.p)):''].filter(Boolean).join(' · '),in_=`<span>${x===cur?'♪':x.u?'↗':'▶'} ${nm}</span>${sub?`<small>${sub}</small>`:''}`;
    return`<li class="${x===cur?'on':''}">${x.u?`<a class="pl" href="${esc(href(x))}" target="_blank" rel="noopener noreferrer">${in_}</a>`:`<button type="button" class="pl" data-ml="play" data-i="${i}">${in_}</button>`}<button type="button" class="mv" data-ml="up" data-i="${i}" aria-label="Move up: ${nm}"${i?'':' disabled'}>↑</button><button type="button" class="mv" data-ml="down" data-i="${i}" aria-label="Move down: ${nm}"${i<S.length-1?'':' disabled'}>↓</button><button type="button" class="mv" data-ml="edit" data-i="${i}" aria-expanded="${x===edit}" aria-label="Edit: ${nm}">✎</button><button type="button" class="mv" data-ml="del" data-i="${i}" aria-label="Remove: ${nm}">✕</button>${x===edit?`<form class="ed"><label>Name<input name="n" maxlength="100" value="${esc(x.n||'')}"></label><label>Link<input name="u" value="${esc(href(x))}" inputmode="url" autocapitalize="off"></label>${only(x)}<div class="row"><button class="b main">Save</button><button type="button" class="b" data-ml="edit" data-i="${i}">Cancel</button></div></form>`:''}</li>`}).join('');suggest()};
const where=()=>document.title.replace(/\s+/g,' ').trim().slice(0,90);
const suggest=()=>{const S=shown();if(!S.length)sug=false;q('.sg').innerHTML=!S.length?'':!sug?'<button type="button" class="b" data-ml="sug">Suggest a link for the site</button>':`<form class="sf"><b>Suggest for ${esc(where())}</b>${S.map((x,i)=>`<label class="ck"><input type="checkbox" name="s" value="${i}"${S.length===1?' checked':''}>${esc(name(x))}</label>`).join('')}<label>Why it is good, if you like<input name="why" maxlength="300" autocomplete="off"></label><p class="small">The keeper of the site looks at each suggestion before anything is added. GitHub opens in a new tab with this filled in; you send it there, with a free GitHub account. Suggestions are public, so choose only links that everyone may see.</p><div class="row"><button class="b main">Go on to GitHub ↗</button><button type="button" class="b" data-ml="sug">Cancel</button></div></form>`};
const form=()=>{const f=q('.add'),u=f.elements.u?.value||'',m=f.elements.n?.value||'';f.innerHTML=`<label>Add links, one on each line: YouTube, or any web page<textarea name="u" required placeholder="https://…" autocapitalize="off" autocomplete="off" spellcheck="false"></textarea></label><label>Name, if you want your own (for one link)<input name="n" maxlength="100" autocomplete="off"></label>${only()}<div><button class="b main">Add</button></div>`;f.elements.u.value=u;f.elements.n.value=m};
const tell=(f,...a)=>stage.querySelector('iframe')?.contentWindow?.postMessage(JSON.stringify({event:'command',func:f,args:a}),TUBE);
const play=x=>{const was=cur;cur=x;seen=false;say('');
  if(was&&was.v&&x.v&&!stage.hidden)tell('loadVideoById',x.v,x.t||0);
  else{stage.innerHTML=`<iframe src="${TUBE}/embed/${x.l?`videoseries?list=${x.l}&`:x.v+'?'}autoplay=1&enablejsapi=1&playsinline=1${x.t?'&start='+x.t:''}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe><p></p>`;
    const f=stage.firstChild;f.onload=()=>{f.contentWindow?.postMessage('{"event":"listening","id":1,"channel":"widget"}',TUBE);tell('addEventListener','onError')}}
  stage.hidden=false;stage.firstChild.title=name(x);stage.lastChild.innerHTML=`<b>${esc(name(x))}</b> · <a href="${esc(href(x))}" target="_blank" rel="noopener">Open in YouTube ↗</a> · <button type="button" class="b" data-ml="stop">Close</button>`;list()};
const stop=()=>{cur=null;stage.hidden=true;stage.innerHTML='';list()};
const step=(d,self)=>{const P=plays();if(!P.length)return;let i=P.indexOf(cur)+d;if(i<0)i=P.length-1;if(i>=P.length){if(self){say('That was the last video here.');return}i=0}play(P[i])};
addEventListener('message',e=>{if(e.origin!==TUBE||!cur||e.source!==stage.querySelector('iframe')?.contentWindow)return;let m;try{m=JSON.parse(e.data)}catch{return}
  if(m.event==='onError'){const t=name(cur),P=plays(),end=P.indexOf(cur)===P.length-1;if(!end)step(1,true);say(`${t}: YouTube does not play this here. ${end?'Open it in YouTube.':'Went on to the next one.'}`);return}
  const s=m.info?.playerState;if(s===1)seen=true;else if(s===0&&seen&&cur.v){seen=false;step(1,true)}});
/* the name, as YouTube gives it */
const title=async(x,pg)=>{if(x.n||x.u)return;try{const r=await fetch('https://www.youtube.com/oembed?format=json&url='+encodeURIComponent(href({v:x.v,l:x.l}))),t=r.ok&&(await r.json()).title;if(t&&!x.n&&pg===page&&L.includes(x)){x.n=String(t).slice(0,100);save();if(!edit)list()}}catch{}};
host.addEventListener('submit',e=>{e.preventDefault();e.stopPropagation();const f=e.target;
  if(f.classList.contains('sf')){const S=shown(),P=[...f.querySelectorAll('[name=s]:checked')].map(c=>S[c.value]);if(!P.length){say('Choose a link first.');return}
    const plain=t=>String(t).replace(/[\[\]<>@`\n]/g,' ').trim(),why=plain(f.elements.why.value),b=`Page: ${where()}\nPlace: ${page}${n&&part()?' / '+n:''}\n\n${P.map(x=>`- ${plain(name(x))}\n  ${href({...x,t:0})}`).join('\n')}${why?'\n\nWhy: '+why:''}\n`;
    open(ISSUE+'?title='+encodeURIComponent('Link: '+where())+'&body='+encodeURIComponent(b),'_blank','noopener');sug=false;suggest();say('GitHub has opened in a new tab. Press the button there to send it.');return}
  const m=f.elements.n.value.trim();
  if(f.classList.contains('add')){const p=f.elements.p?.checked?n:'',bad=[],N=[];let twice=0;
    for(const w of f.elements.u.value.split(/\s+/).filter(Boolean)){const x=parse(w);if(!x){bad.push(w);continue}if(p)x.p=p;[...L,...N].some(y=>same(x,y))?twice++:N.push(x)}
    if(m&&N.length===1)N[0].n=m;L.push(...N);f.elements.u.value=bad.join('\n');f.elements.n.value=bad.length?m:'';
    say([N.length?`${N.length} added.`:'',twice?`${twice} already here.`:'',bad.length?`${bad.length} left in the box: not a web address.`:''].filter(Boolean).join(' '));save();list();N.forEach(x=>title(x,page));return}
  const x=edit,u=parse(f.elements.u.value.trim());if(!u){say('This is not a web address.');return}
  const other=u.v!==x.v||u.l!==x.l||u.u!==x.u,p=f.elements.p?(f.elements.p.checked?x.p||n:''):x.p;if(p)u.p=p;if(L.some(y=>y!==x&&same(y,u))){say('This link is already here.');return}
  const old=x.n;for(const k of['v','l','u','t','p','n'])delete x[k];Object.assign(x,u);if(m&&!(other&&m===old))x.n=m;edit=null;save();say('Saved.');if(x===cur&&other)stop();list();title(x,page)});
host.addEventListener('click',e=>{e.stopPropagation();const b=e.target.closest('[data-ml]');if(!b)return;const a=b.dataset.ml,i=+b.dataset.i,S=shown(),x=S[i];
  if(a==='sug'){sug=!sug;suggest();q('.sg input,.sg button')?.focus()}else if(a==='play')play(x);else if(a==='all')play(plays()[0]);else if(a==='next')step(1);else if(a==='prev')step(-1);else if(a==='stop')stop();
  else if(a==='edit'){edit=edit===x?null:x;list();ul.querySelector('.ed input')?.focus()}
  else if(a==='del'){const j=L.indexOf(x),W=L;back=()=>W.splice(j,0,x);L.splice(j,1);if(x===cur)stop();if(x===edit)edit=null;save();list();say(`Removed: ${name(x)}.`,true)}
  else if(a==='undo'&&back){back();back=null;save();say('');list()}
  else if(a==='up'||a==='down'){const y=S[i+(a==='up'?-1:1)],j=L.indexOf(x),k=L.indexOf(y);L[j]=y;L[k]=x;save();list();const t=ul.querySelector(`[data-ml=${a}][data-i="${i+(a==='up'?-1:1)}"]`);(t.disabled?t.parentNode.querySelector('.pl'):t).focus()}});
host.addEventListener('change',e=>e.stopPropagation());host.addEventListener('input',e=>e.stopPropagation());host.addEventListener('keydown',e=>e.stopPropagation());
/* another text, or another part of it: a video goes on while the text is the same */
const go=()=>{const[p,m]=at();if(p===page&&m===n)return;const fresh=p!==page;page=p;n=m;host.hidden=!p;if(!p)return;
  if(fresh){const o=all()[p];L=(Array.isArray(o)?o:[]).filter(x=>x&&(x.v||x.l||x.u));edit=back=null;sug=false;say('');stop();D.open=false;q('.add').reset()}
  else if(edit&&!shown().includes(edit))edit=null;
  list();form()};
/* the lists are read again when the page is shown again: they may have changed in another tab */
addEventListener('pageshow',e=>{if(e.persisted){page='';go()}});
if(reads)new MutationObserver(()=>setTimeout(go)).observe(document.body,{attributes:true,attributeFilter:['data-at']});else addEventListener('hashchange',()=>setTimeout(go));
go()})();
