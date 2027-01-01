/* Settings on another phone or computer: what is entered on this device goes over as a QR code, a link or a file. The site has no place to keep
   it: in the link everything is after the #, which a browser never sends to a web site. The other device shows what has come and asks first. */
(()=>{const $=id=>document.getElementById(id),esc=UT.esc,read=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},put=(k,v)=>localStorage.setItem(k,JSON.stringify(v));
const some=x=>x!=null&&(typeof x!=='object'||Object.keys(x).length>0),same=(a,b)=>String(a||'').trim().toLowerCase()===String(b||'').trim().toLowerCase();
const many=(n,w)=>`${n} ${w}${n===1?'':'s'}`,people=L=>L.map(x=>x.n||x.name).filter(Boolean).map(esc).join(', ');
/* the parts: [id, name, what is stored, what to say of it]. Where one was reading, and downloads, stay behind */
const PARTS=[['view','Text options',['ct-prefs','sk41.script','sk41.size','ct-svara','ct-pause','ct-steps','ct-kalai','ct-prab','ad21.script','ad21.way','ct-ara','ct-profs','ct-prof'],d=>'Languages, split, marks, text size, colours'+(d['ct-profs']?.length?', and '+many(d['ct-profs'].length,'profile'):'')],
 ['place','Place',['ct-place','ct-place2','ct-here','ct-land','ct-panch'],d=>d['ct-place']==='here'?d['ct-here']?.name||'Your exact location, to about a kilometre':UT.A.PLACES[d['ct-place']]?.name||'Automatic'],
 ['self','You and your family',['ct-self'],d=>{const s=d['ct-self']||{};return[esc(s.name||''),people(s.fam||[])].filter(Boolean).join(', ')||'Veda, stage of life and the wish'}],
 ['names','Gotra, and names for tarpanam and shraddham',['ct-pitru','ct-kin'],d=>'Names of the ancestors, yearly shraddham'+(some(d['ct-kin'])?`, ${many(d['ct-kin'].filter(x=>!x.b&&!x.off).length,'other')} for Mahalaya`:'')],
 ['bday','Star birthdays',['ct-bday','ct-bday-remind','ct-bday-order'],d=>people(d['ct-bday']||[])],
 ['sank','Names for the sankalpam',['ct-sank','ct-sanks','ct-sankuse','ct-poojas'],d=>[people(d['ct-sank']||[]),many((d['ct-sanks']||[]).length+1,'list'),d['ct-poojas']?.length?many(d['ct-poojas'].length,'planned pooja'):''].filter(Boolean).join('. ')],
 ['marks','Bookmarks',['ct-marks'],d=>many((d['ct-marks']||[]).length,'bookmark')],
 ['vids','My videos and links',['ct-vlists','ct-own','ct-vids','ct-vids-again'],d=>{const Q=d['ct-vlists']||[],n=Q.reduce((a,q)=>a+q.L.length,(d['ct-vids']||[]).length),m=Object.values(d['ct-own']||{}).reduce((a,l)=>a+l.length,0);return[n||!m?many(n,'video')+(Q.length>1?` in ${Q.length} lists`:''):'',m?many(m,'link')+' under My links':''].filter(Boolean).join(', ')}],
 ['done','Days marked as done',['sk41.done','ad21.done'],d=>many((d['sk41.done']||[]).length+(d['ad21.done']||[]).length,'day')]];
/* a part is there when its first list or any of its values is filled */
const main={bday:'ct-bday',sank:'ct-sank',self:'ct-self',names:'ct-pitru',marks:'ct-marks',vids:'ct-vlists'};
const has=(p,d)=>main[p[0]]?some(d[main[p[0]]])||p[0]==='sank'&&(some(d['ct-sanks'])||some(d['ct-poojas']))||p[0]==='names'&&some(d['ct-kin'])||p[0]==='vids'&&(some(d['ct-vids'])||some(d['ct-own'])):p[2].some(k=>some(d[k]));
const mine=ids=>Object.fromEntries(PARTS.filter(p=>ids.includes(p[0])).flatMap(p=>p[2]).map(k=>[k,read(k,null)]).filter(x=>some(x[1])));
const local=()=>mine(PARTS.map(p=>p[0]));

/* ---- only what this site itself would have written is taken from a link or file ---- */
const str=(t,n=200)=>typeof t==='string'||typeof t==='number'?String(t).replace(/[<>\u0000-\u001f]/g,'').slice(0,n):'',num=(t,a,b)=>/^\d{1,4}$/.test(t)&&+t>=a&&+t<=b,zone=z=>{try{new Intl.DateTimeFormat('en',{timeZone:z});return typeof z==='string'&&!!z}catch{return false}};
const obj=(o,f)=>o&&typeof o==='object'&&!Array.isArray(o)?f(o):undefined,list=(L,f)=>Array.isArray(L)?L.slice(0,500).map(f).filter(Boolean):undefined;
const flat=o=>obj(o,o=>Object.fromEntries(Object.entries(o).filter(([k,v])=>/^[a-zA-Z]\w{0,11}$/.test(k)&&['string','number','boolean'].includes(typeof v)).map(([k,v])=>[k,typeof v==='boolean'||v===1?v:str(v)])));
const spot=p=>obj(p,p=>Math.abs(p.lat)<=66&&Math.abs(p.lon)<=180&&zone(p.tz)?{...(p.name?{name:str(p.name)}:{}),lat:+p.lat,lon:+p.lon,tz:p.tz}:undefined);
const person=x=>{const o=flat(x)||{};if(!num(o.nk,0,26))delete o.nk;if(o.nk==null||!num(o.ra,0,11))delete o.ra;if(o.rel&&!Object.hasOwn(UT.REL,o.rel)&&!['m','f'].includes(o.rel))o.rel='';return o};
const real=d=>/^\d{4}-\d\d-\d\d$/.test(d)&&+d.slice(0,4)>=1900&&+d.slice(0,4)<=2100&&!isNaN(new Date(d+'T00:00Z'))&&new Date(d+'T00:00Z').toISOString().slice(0,10)===d;
const born=x=>obj(x,x=>{const o={n:str(x.n).trim(),m:x.m==='l'?'l':'s'};if(!o.n)return;const g=str(x.g,60).trim();if(g)o.g=g;if(real(x.d))o.d=x.d;if(/^\d\d:\d\d$/.test(x.t)&&x.t<'24')o.t=x.t;const p=typeof x.p==='string'&&Object.hasOwn(UT.A.PLACES,x.p)?x.p:spot(x.p);if(p)o.p=p;
 for(const[k,a,b]of[['s',0,26],['r',0,11],['bm',1,12],['mo',1,12],['da',1,31],['y',1900,2100]])if(num(x[k],a,b))o[k]=String(x[k]);return o});
const days=n=>L=>{const o=list(L,x=>Number.isInteger(x)&&x>0&&x<=n&&x);return o&&[...new Set(o)]},one=(...L)=>v=>L.includes(v)?v:undefined;
const word=v=>/^[\w.-]{0,24}$/.test(v)?v:undefined,yes=v=>typeof v==='boolean'?v:undefined;
const dset=L=>list(L,d=>real(d)?d:undefined)||[];
const vids=L=>list(L,x=>obj(x,x=>{const n=str(x.n,100).trim(),o=/^[\w-]{11}$/.test(x.v)?{v:x.v,...(Number.isInteger(x.t)&&x.t>0&&x.t<1e5?{t:x.t}:{})}:/^(PL|OL|UU|FL)[\w-]{8,60}$/.test(x.l)?{l:x.l}:0;return o?{...o,...(n?{n}:{})}:undefined}));
const CLEAN={'ct-poojas':L=>list(L,x=>obj(x,x=>{const d=dset(x.d),k=str(x.k,40);if(!d.length||!/^\w{1,16}$/.test(x.id)||!/^(f:)?[\w-]{1,36}$/.test(k))return;const n=str(x.n,60).trim(),w=str(x.w,120).trim();return{id:x.id,k,l:word(x.l)??'-',d,x:dset(x.x),...(n?{n}:{}),...(w?{w}:{})}})),'ct-prefs':o=>obj(o,o=>Object.fromEntries(Object.entries(o).filter(([k])=>/^\w{1,8}$/.test(k)).map(([k,v])=>[k,Array.isArray(v)?v.slice(0,40).filter(x=>typeof x==='string'&&word(x)!=null):typeof v==='string'?word(v):typeof v==='number'?(k==='fs'?Math.min(2.4,Math.max(.6,v)):v):undefined]).filter(x=>x[1]!==undefined))),
 'sk41.script':one('kn','sa','en'),'sk41.size':v=>v>=.8&&v<=1.6?+v:undefined,'ct-svara':yes,'ct-pause':yes,'ct-steps':one('kn','both'),'ct-kalai':one('vad','ten'),'ct-prab':v=>typeof v==='string'?word(v):undefined,'ad21.script':one(0,1,2),'ad21.way':one('vad','ten'),'ct-ara':flat,'ct-profs':L=>PROFILES.clean(L),'ct-prof':v=>typeof v==='string'?str(v,30):undefined,
 'ct-panch':one('vakya','drik'),'ct-place':v=>v==='auto'||v==='here'||Object.hasOwn(UT.A.PLACES,v)?v:undefined,'ct-here':spot,'ct-place2':v=>typeof v==='string'?Object.hasOwn(UT.A.PLACES,v)?v:undefined:spot(v),'ct-land':flat,'ct-pitru':flat,'ct-kin':L=>list(L,x=>obj(x,x=>{const r=str(x.r,40),n=str(x.n,80).trim(),g=str(x.g,60).trim();return r?{r,...(n?{n}:{}),...(g?{g}:{}),...(x.b?{b:1}:{}),...(x.off?{off:1}:{})}:undefined})),'ct-bday-remind':one('0','1','3','7'),'ct-bday-order':one('next','own'),
 'ct-self':o=>obj(o,o=>{const s=person(o),f=list(o.fam,x=>obj(x,person));delete s.rel;if(f?.length)s.fam=f;return s}),'ct-bday':L=>list(L,born),'ct-sank':L=>list(L,x=>obj(x,person)),'ct-sanks':L=>list(L,x=>obj(x,x=>/^\w{1,16}$/.test(x.id)&&str(x.n,60).trim()?{id:x.id,n:str(x.n,60).trim(),L:list(x.L,y=>obj(y,person))||[],...(x.solo?{solo:1}:{}),...(str(x.wish).trim()?{wish:str(x.wish).trim()}:{})}:undefined)),'ct-sankuse':o=>obj(o,o=>Object.fromEntries(Object.entries(o).filter(([k,v])=>/^[\w-]{1,30}$/.test(k)&&/^(-|\w{0,16})$/.test(v)))),
 'ct-marks':L=>list(L,m=>Array.isArray(m)&&/^[\p{L}\p{M}\p{N}_.\-~#\/%?=]{1,200}$/u.test(m[0])&&!m[0].startsWith('/')?[m[0],str(m[1]),str(m[2])]:0),'ct-vids':vids,'ct-vlists':L=>list(L,q=>obj(q,q=>{const n=str(q.n,40).trim();return n?{n,L:vids(q.L)||[]}:undefined})),'ct-vids-again':yes,'ct-own':o=>obj(o,o=>Object.fromEntries(Object.entries(o).slice(0,2000).map(([k,L])=>{const l=/^[\w.\-#]{1,90}$/.test(k)&&k!=='__proto__'&&list(L,x=>obj(x,x=>{const p=num(x.p,1,999)?{p:String(x.p)}:{},y=vids([x])[0];if(y)return{...y,...p};let u;try{u=new URL(x.u)}catch{return}const n=str(x.n,100).trim();return /^https?:$/.test(u.protocol)&&!u.username&&!u.password&&u.href.length<=600?{u:u.href,...(n?{n}:{}),...p}:undefined}));return l&&l.length?[k,l]:0}).filter(Boolean))),'sk41.done':days(41),'ad21.done':days(21)};
const clean=o=>Object.fromEntries(Object.entries(CLEAN).filter(([k])=>o&&typeof o==='object'&&Object.hasOwn(o,k)).map(([k,f])=>{try{return[k,f(o[k])]}catch{return[k,undefined]}}).filter(x=>some(x[1])));

/* ---- packing: JSON, made small where the browser can ---- */
const b64=u=>{let s='';for(const b of u)s+=String.fromCharCode(b);return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')},un64=t=>Uint8Array.from(atob(t.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
const through=async(u,S)=>new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(S)).arrayBuffer());
const pack=async d=>{const u=new TextEncoder().encode(JSON.stringify(d));try{return'z'+b64(await through(u,new CompressionStream('deflate-raw')))}catch{return'j'+b64(u)}};
const unpack=async t=>{let u=un64(t.slice(1));if(t[0]==='z')u=await through(u,new DecompressionStream('deflate-raw'));return clean(JSON.parse(new TextDecoder().decode(u)))};

/* ---- giving ---- */
const css=document.createElement('style');css.textContent=`#share .pt,#got .pt{display:flex;gap:12px;align-items:flex-start;padding:11px 0;border-bottom:1px solid var(--line);cursor:pointer}.pt input{width:24px;height:24px;flex:none;margin:2px 0 0;accent-color:var(--gold)}.pt span{min-width:0;overflow-wrap:anywhere}.pt b{display:block}.pt small{font-size:15px;color:var(--soft)}
#share .qr svg{display:block;width:min(100%,340px);margin:14px 0;border-radius:8px}#share textarea{width:100%;min-height:76px;border:1.5px solid var(--line);border-radius:9px;background:var(--bg);color:var(--ink);padding:10px;font:16px/1.4 inherit;box-sizing:border-box}#got{border:2px solid var(--gold);border-radius:12px;padding:16px;margin:18px 0}#got h2{margin-top:0}#share button,#got button{margin:8px 8px 0 0}`;document.head.append(css);
const box=$('share'),rows=(d,on)=>PARTS.filter(p=>has(p,d)).map(p=>`<label class="pt"><input type="checkbox" value="${p[0]}"${on(p[0])?' checked':''}><span><b>${p[1]}</b><small>${p[3](d)}</small></span></label>`).join('');
const picked=e=>[...e.querySelectorAll('input[type=checkbox]:checked')].map(x=>x.value);
let off=new Set,url='',turn=0;
function draw(){const d=local();box.innerHTML=`<h2>Use these settings on another device</h2><p>Send what is entered here to your other phone or computer, or to someone in the family. Choose what goes along:</p>
<div id="parts">${rows(d,k=>!off.has(k))||'<p><b>Nothing is entered on this device yet.</b></p>'}</div>
<h3>Send</h3><p><b>Phone beside you:</b> open its camera and point it at this code.</p><div class="qr" id="qr"></div><p><b>Device somewhere else:</b> send the link in a message or mail to yourself, and open it there.</p>
<button class="go main" id="shLink">Send the link</button><button class="go" id="shCopy">Copy the link</button><button class="go" id="shFile">Save as a file</button><p id="shMsg" role="status"></p>
<p class="small">The names themselves are inside the code, the link and the file. Anyone who has one can read them, so send it only to your own people. This site does not receive or keep them. Later changes are not carried over by themselves: send again.</p>
<h3>Receive</h3><p>Opening the link or scanning the code is enough. If it opened in the wrong browser, paste the link here, or choose the saved file.</p><textarea id="shIn" aria-label="Link from the other device" placeholder="Paste the link here" autocomplete="off" spellcheck="false"></textarea><button class="go" id="shOpen">Open the pasted link</button><label class="go" style="cursor:pointer;margin:8px 0 0;display:inline-flex;align-items:center">Choose a file<input type="file" id="shPick" accept=".json,application/json" style="position:absolute;opacity:0;width:1px;height:1px"></label><p id="shErr" role="status"></p>`;make()}
/* the address the other device can open: this page on the site, also when it was opened from a folder */
const HOME=/^https?:$/.test(location.protocol)?location.origin+location.pathname:'https://tirumalem.github.io/Sundarakandam/preview/settings.html';
async function make(){const t=++turn,ids=picked($('parts')),d=mine(ids),any=some(d);const u=any?HOME+'#get='+await pack(d):'';if(t!==turn)return;url=u;
 for(const b of['shLink','shCopy','shFile'])$(b).disabled=!any;const c=any&&url.length<=1200?qr(url):'';$('qr').innerHTML=!any?'<p>Tick at least one part.</p>':c||'<p>This is too much for one code. Untick a part, such as Bookmarks or Text options, or send the link.</p>'}
const say=t=>$('shMsg').textContent=t,copy=async()=>{try{await navigator.clipboard.writeText(url);say('The link is copied. Paste it in a message to your other device.')}catch{$('shIn').value=url;$('shIn').select();say('The link is in the box below. Copy it from there.')}};
function save(){const d=mine(picked($('parts'))),a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({site:'srivaishnava-documents',data:d})],{type:'application/json'}));a.download='my-settings.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);say('Saved as my-settings.json. On the other device choose it on this page, under Receive.')}

/* ---- receiving ---- */
let come=null;
const got=document.createElement('section');got.id='got';got.hidden=true;document.querySelector('main').prepend(got);
/* what taking a part does to what is here */
const note=(p,d,me)=>{const here=has(p,me);if(!here)return'New on this device';if(p[0]==='bday'||p[0]==='sank'){const k=main[p[0]],f=p[0]==='bday'?'n':'name',A=me[k]||[],B=d[k]||[],n=B.filter(x=>A.some(y=>same(x[f],y[f]))).length;return[B.length-n?`${B.length-n} added`:'',n?`${n} with the same name replaced`:'','the others here stay'].filter(Boolean).join(', ')}
 return p[0]==='marks'||p[0]==='done'||p[0]==='vids'?'Added to yours':'Replaces what is on this device'+(d['ct-profs']&&me['ct-profs']?', except the profiles, which are added to yours':'')};
function show(d){come=d;const me=local(),P=PARTS.filter(p=>has(p,d));if(!P.length)return fail();
 got.hidden=false;got.innerHTML=`<h2>Settings from another device</h2><p>Nothing is saved yet. Tick what you want on this device:</p>${P.map(p=>`<label class="pt"><input type="checkbox" value="${p[0]}" checked><span><b>${p[1]}</b><small>${[p[3](d),note(p,d,me)].filter(Boolean).join('. ')}.</small></span></label>`).join('')}
${d['ct-self']||d['ct-pitru']||d['ct-sank']?'<p class="small"><b>If this device belongs to someone else in the family:</b> “You” and the relationships are as the sender sees them, and the ancestors are the sender\'s. Leave those out, or correct them below afterwards.</p>':''}<button class="go main" id="gotYes">Use the ticked parts here</button><button class="go" id="gotNo">Do not use</button><p id="gotMsg" role="status"></p>`;got.scrollIntoView();got.querySelector('h2').tabIndex=-1;got.querySelector('h2').focus({preventScroll:true})}
const fail=()=>{got.hidden=false;got.innerHTML='<h2>The settings could not be read</h2><p>The link or file is not complete. Ask for it again, or scan the code.</p><button class="go" id="gotNo">Close</button>';got.scrollIntoView()};
const merge=(k,v)=>{const o=read(k,null);if(k==='ct-bday'||k==='ct-sank'){const f=k==='ct-bday'?'n':'name',L=(o||[]).slice();for(const x of v){const i=L.findIndex(y=>same(y[f],x[f]));i<0?L.push(x):L[i]=x}return L}
 if(k==='ct-kin')return[...(o||[]),...v.filter(x=>!(o||[]).some(y=>y.r===x.r&&same(y.n||'',x.n||'')))];if(k==='ct-sanks'||k==='ct-poojas')return[...(o||[]).filter(x=>!v.some(y=>y.id===x.id)),...v];if(k==='ct-sankuse')return{...o,...v};if(k==='ct-profs')return PROFILES.clean([...v,...(o||[])]);if(k==='ct-own'){const O={...o};for(const p in v)O[p]=[...(O[p]||[]),...v[p].filter(x=>!(O[p]||[]).some(y=>y.v===x.v&&y.l===x.l&&y.u===x.u&&(y.p||'')===(x.p||'')))];return O}if(k==='ct-vlists'){const Q=(o||[]).map(q=>({...q,L:[...q.L]}));for(const q of v){const t=Q.find(x=>same(x.n,q.n));t?t.L.push(...q.L.filter(x=>!t.L.some(y=>y.v===x.v&&y.l===x.l))):Q.push(q)}return Q}if(k==='ct-vids')return[...(o||[]),...v.filter(x=>!(o||[]).some(y=>y.v===x.v&&y.l===x.l))];if(k==='ct-marks')return[...v,...(o||[]).filter(m=>!v.some(x=>x[0]===m[0]))];if(k==='sk41.done'||k==='ad21.done')return[...new Set([...(o||[]),...v])].sort((a,b)=>a-b);return k==='ct-prefs'?{...o,...v}:v};
function take(){const ids=picked(got),K=PARTS.filter(p=>ids.includes(p[0])).flatMap(p=>p[2]).filter(k=>k in come);if(!K.length){$('gotMsg').textContent='Tick at least one part.';return}
 const was=Object.fromEntries(K.map(k=>[k,localStorage.getItem(k)]));
 try{for(const k of K)put(k,merge(k,come[k]))}catch{for(const k in was)was[k]===null?localStorage.removeItem(k):localStorage.setItem(k,was[k]);$('gotMsg').textContent='This browser does not let the site save anything. Is it a private window?';return}
 try{sessionStorage.setItem('ct-undo',JSON.stringify(was))}catch{}location.reload()}
const open=async t=>{const m=/(?:#|^)get=([zj][\w-]+)/.exec(t);try{if(!m)throw 0;show(await unpack(m[1]))}catch{fail()}};
/* the names do not stay in the address or in the history */
const fromHash=()=>{if(!location.hash.startsWith('#get='))return;const h=location.hash;history.replaceState(null,'',location.pathname+location.search);open(h)};
document.addEventListener('change',e=>{if(e.target.closest('#parts')){const x=e.target;x.checked?off.delete(x.value):off.add(x.value);make()}
 else if(e.target.id==='shPick'){const f=e.target.files[0];e.target.value='';if(f)(f.size>1e6?Promise.reject():f.text()).then(t=>show(clean(JSON.parse(t).data))).catch(fail)}
 /* something above was changed: the code must have it */
 else if(!e.target.closest('#share,#got'))setTimeout(draw)});
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const i=b.id;
 if(i==='shLink'){if(navigator.share)navigator.share({title:'Settings for Srivaishnava Documents',url}).catch(x=>{if(x.name!=='AbortError')copy()});else copy()}
 else if(i==='shCopy')copy();else if(i==='shFile')save();else if(i==='shOpen'){const t=$('shIn').value.trim();if(!t)$('shErr').textContent='Paste the link first.';else{$('shIn').value='';open(t)}}
 else if(i==='gotYes')take();else if(i==='gotNo'){come=null;got.hidden=true;got.innerHTML=''}
 else if(i==='undo'){const w=JSON.parse(sessionStorage.getItem('ct-undo')||'{}');for(const k in w)if(k in CLEAN)w[k]===null?localStorage.removeItem(k):localStorage.setItem(k,w[k]);sessionStorage.removeItem('ct-undo');sessionStorage.setItem('ct-undone','1');location.reload()}
 else if(i==='undoNo'){sessionStorage.removeItem('ct-undo');got.hidden=true}
 else if(!b.closest('#share,#got'))setTimeout(draw)});
addEventListener('hashchange',fromHash);
draw();
try{if(sessionStorage.getItem('ct-undo')&&!location.hash.startsWith('#get=')){got.hidden=false;got.innerHTML='<h2>Saved on this device</h2><p role="status">The settings from the other device are in use now. Check them below.</p><button class="go main" id="undoNo">OK</button><button class="go" id="undo">Undo</button>';scrollTo(0,0)}
else if(sessionStorage.getItem('ct-undone')){sessionStorage.removeItem('ct-undone');got.hidden=false;got.innerHTML='<h2>Undone</h2><p role="status">This device is as it was before.</p><button class="go" id="gotNo">Close</button>'}}catch{}
fromHash();if(location.hash==='#share'&&got.hidden)box.scrollIntoView()})();
