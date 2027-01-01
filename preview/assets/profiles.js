/* Profiles: the choices in Text options kept under a name, to change between them with one tap, and a code that carries one to another device.
   The code is the profile itself, not a number to look up: the site has no place to keep anything. Only what differs from the usual view is in it,
   so it is short enough to type. Kept on this device as ct-profs, [{n: name, c: code}], and ct-prof, the name in use.
   A page shows them by putting PROFILES.html() into it; the rest is done here. The page is opened again after a change of profile. */
const PROFILES=(()=>{
const read=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},put=(k,v)=>localStorage.setItem(k,JSON.stringify(v));
const esc=t=>String(t).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt()+';');
/* What a code can hold: [number, where it is kept, its values with the usual one first, bits]. A code once given must stay readable: never change
   a number, the order of the values or the bits; new values go at the end of a list and new choices take a new number */
const two=o=>[o,'verse'==o?'line':'verse'],OO=['on','off'];
const LET=['k','kh','g','gh','G','c','C','j','J','Y','T','Th','D','Dh','N','t','th','d','dh','n','p','ph','b','bh','m','y','r','l','v','z','S','s','h','L','R','zh','rr'],FIVE=['gh','G','C','J','Y'];
/* a third original (o:) in l2 and a third split language (s:) in l3; codes made on 31 December 2026 may have them the other way round. New ones only at the end, 16 at most */
const LN=['','o:orig','o:korig','o:ata','o:akn','o:aen','o:pen','s:dev','s:tam','s:kan','s:simp','s:iast'];
const SET=[[1,'two.0',['kan','','dev','tam','simp','iast'],3],[2,'two.1',['simp','','dev','tam','kan','iast'],3],
 [3,'ot.0',['','orig','korig','ata','akn','aen','pen','pta','pkn'],4],[4,'ot.1',['','orig','korig','ata','akn','aen','pen','pta','pkn'],4],
 [5,'on',{all:['vm','me','mk','wm','lm','ia','ip','upa','vib','kvib'],usual:['vm']},14],
 [6,'split',['full','mid'],1],[7,'hy',OO,1],[8,'brk',['ac','pp'],1],[9,'col',OO,1],
 [10,'v1',['both','a','b'],2],[11,'v2',['b','a','both'],2],[12,'v3',['both','a','b','c'],2],[13,'sv',OO,1],[14,'ra',['std','easy','all'],2],[15,'tk',OO,1],
 [16,'li',['ee','ii'],2],[17,'lu',['oo','uu'],2],[18,'le',['e','em','ee','ec'],3],[19,'lo',['o','om','oo','oc'],3],[20,'rt',['n','cap','dot'],2],[21,'rr',[undefined,'n','cap','dot'],2],
 [22,'low',two('line'),1],[23,'olow',two('line'),1],[24,'slow',two('verse'),1],[25,'sp',OO,1],[26,'whole',['off','on'],1],[27,'mode',['auto','light','dark'],2],
 [28,'fs',[1,.7,.8,.9,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8],5],[29,'ok',OO,1],[30,'od',OO,1],[31,'lt',['both','kan','dev'],2],[32,'tl',OO,1],
 [33,'lk',{all:LET,usual:FIVE},40],[34,'ld',{all:LET,usual:FIVE},40],
 [36,'len',['4','3','5','6','8'],3],[37,'lb',['off','a','c'],2],
 [40,'ct-ara:split',[true,false,'word'],2],[41,'ct-ara:oe',[false,true],1],[42,'ct-ara:easy',[true,false],1],[43,'ct-ara:inst',[true,false],1],
 [44,'ct-svara',[true,false],1],[45,'ct-pause',[true,false],1],
 [46,'brs',['new','old'],1],[47,'vs',['plus','hy'],1],[48,'st',OO,1],[49,'ox',['off','3','row','two'],2],[50,'ro',OO,1],[51,'vg',['off','on'],1],[52,'hw',['under','side'],1],[53,'ch',['off','a','c','long'],2],[54,'jo',['off','on'],1],[55,'an',OO,1],[56,'aft',['off','on'],1],[57,'sl',['off','on'],1],[58,'qk',OO,1],[59,'l2',LN,4],[60,'l3',LN,4],[61,'vh',['h','c'],1],[62,'cut',OO,1]];
/* the value of a choice as it is kept, and as a number (0 = the usual one) */
const load=()=>({p:read('ct-prefs',{})||{},a:read('ct-ara',{})||{},s:read('ct-svara',true),w:read('ct-pause',true)});
const value=(S,k)=>k==='ct-svara'?S.s:k==='ct-pause'?S.w:k.startsWith('ct-ara:')?S.a[k.slice(7)]:/\.\d$/.test(k)?S.p[k.slice(0,-2)]?.[+k.at(-1)]:S.p[k];
const mask=(L,A)=>L.reduce((n,k,i)=>A.includes(k)?n+2**i:n,0);
const nr=(L,v)=>{if(Array.isArray(L)){if(typeof v==='number')v=Math.round(v*10)/10;return Math.max(0,L.indexOf(v))}const u=mask(L.all,L.usual);return Array.isArray(v)?mask(L.all,v)===u?0:mask(L.all,v)+1:0};

/* ---- the code: letters and digits that are not taken for one another (no I, L, O, U), with two at the end that find a slip in typing ---- */
const ABC='0123456789ABCDEFGHJKMNPQRSTVWXYZ',bits=(n,w)=>n.toString(2).padStart(w,'0');
const sum=t=>{let c=0x155;for(const x of t){c^=ABC.indexOf(x)<<5;for(let i=0;i<5;i++)c=c&512?(c<<1^0x233)&1023:c<<1&1023}return ABC[c>>5]+ABC[c&31]};
const pack=N=>{let b='001';const same=N[33]&&N[33]===N[34];
  for(const[i,,,w]of SET){if(!N[i]||same&&i===34)continue;b+=bits(same&&i===33?35:i,6)+bits(N[i],w)}
  b+='0'.repeat(5-(b.length%5||5));let t='';for(let i=0;i<b.length;i+=5)t+=ABC[parseInt(b.slice(i,i+5),2)];return t+sum(t)};
const tidy=t=>String(t).toUpperCase().replace(/[\s\-–—.]/g,'').replace(/O/g,'0').replace(/[IL]/g,'1');
/* the numbers in a code, or null when it is not one */
const unpack=t=>{t=tidy(t);if(!/^[0-9A-HJKMNP-TV-Z]{3,80}$/.test(t)||sum(t.slice(0,-2))!==t.slice(-2))return null;
  const b=[...t.slice(0,-2)].map(x=>bits(ABC.indexOf(x),5)).join('');if(b.slice(0,3)!=='001')return null;
  const N={};let at=3,last=0;while(b.length-at>=6){const i=parseInt(b.slice(at,at+6),2);at+=6;if(!i)break;const S=SET.find(x=>x[0]===(i===35?33:i));if(!S||b.length-at<S[3])return null;
    const n=parseInt(b.slice(at,at+S[3]),2);at+=S[3];if(!n||S[0]<=last||n>=(Array.isArray(S[2])?S[2].length:2**S[2].all.length+1))return null;last=S[0];N[S[0]]=n;if(i===35)N[34]=n}
  return /1/.test(b.slice(at))||b.length-at>=11?null:N};
const numbers=()=>{const S=load();const N=Object.fromEntries(SET.map(([i,k,L])=>[i,nr(L,value(S,k))]));
  /* how long words are written (37) is in the code only with Long words only */
  if(S.p.ch!=='long')N[37]=0;else if(!S.p.lb)N[37]=1;return N};
const now=()=>pack(numbers()),show=c=>c.match(/.{1,4}/g).join('-');
const back=(L,n)=>Array.isArray(L)?L[n]:n?L.all.filter((k,i)=>Math.floor((n-1)/2**i)%2):[...L.usual];
const SCR={kan:'kn',dev:'sa',tam:'sa',simp:'en',iast:'en'};
function apply(c){const N=unpack(c);if(!N)return false;const S=load(),p=S.p,a=S.a,V={};
  for(const k of['hk','hl','hs'])delete p[k];p.two=['kan','simp'];p.ot=['',''];
  for(const[i,k,L]of SET){const v=back(L,N[i]||0);
    if(k==='ct-svara'||k==='ct-pause')V[k]=v;else if(k.startsWith('ct-ara:'))a[k.slice(7)]=v;else if(/\.\d$/.test(k))p[k.slice(0,-2)][+k.at(-1)]=v;else if(v===undefined)delete p[k];else p[k]=v}
  if(p.ch!=='long')p.lb='a';p.lf=1;
  p.view=2;p.tt=1;a.view=2;put('ct-prefs',p);put('ct-ara',a);put('ct-svara',V['ct-svara']);put('ct-pause',V['ct-pause']);
  put('sk41.size',Math.min(1.6,Math.max(.8,p.fs)));if(SCR[p.two[0]])put('sk41.script',SCR[p.two[0]]);return true}

/* ---- the list ---- */
const name=t=>String(t??'').replace(/[<>\u0000-\u001f]/g,'').replace(/\s+/g,' ').trim().slice(0,30),eq=(a,b)=>a.toLowerCase()===b.toLowerCase();
const clean=L=>{const o=[];for(const x of Array.isArray(L)?L:[]){const n=name(x?.n);if(n&&typeof x.c==='string'&&unpack(x.c)&&!o.some(y=>eq(y.n,n))&&o.length<20)o.push({n,c:tidy(x.c)})}return o};
const list=()=>clean(read('ct-profs',[])),cur=()=>{const n=read('ct-prof','');return list().find(x=>x.n===n)},was=()=>{const c=read('ct-prof-was','');return typeof c==='string'&&unpack(c)?c:''};
const LANG={kan:'ಕನ್ನಡ',dev:'देवनागरी',tam:'தமிழ்',simp:'English',iast:'IAST'};
/* a profile in a few words */
const say=c=>{const N=unpack(c)||{},v=i=>{const S=SET.find(x=>x[0]===i);return back(S[2],N[i]||0)},on=v(5);
  return[v(25)==='on'&&[v(1),v(2)].filter(Boolean).map(k=>LANG[k]).join(', '),[v(3),v(4)].some(Boolean)&&'with the original',v(25)==='on'&&(v(6)==='mid'?'Middle way':v(53)==='long'?'Long words only':v(53)!=='off'?'Full chant':'Full split'),(on.includes('me')||on.includes('mk'))&&'meaning',v(28)!==1&&`text ${Math.round(v(28)*100)}%`,{light:'light',dark:'dark'}[v(27)]].filter(Boolean).join(' · ')};
const HOME=/^https?:$/.test(location.protocol)?location.origin+location.pathname.replace(/[^\/]*$/,'settings.html'):'https://tirumalem.github.io/Sundarakandam/preview/settings.html';
const link=x=>`${HOME}#profile=${x.c}&n=${encodeURIComponent(x.n)}`;

/* what is open in the section: '' , 'new', 'ren', 'send', 'code' or 'come' (a profile that has come and is not saved yet) */
let mode='',come=null,msg='',err=false,sure='';
const field=(id,l,v='',x='')=>`<label class="pfl">${l}<input type="text" id="${id}" value="${esc(v)}" autocomplete="off" spellcheck="false"${x}></label>`;
const btn=(a,l,x='')=>`<button class="pill" data-pf="${a}"${x}>${l}</button>`;
function inside(){const L=list(),c=cur(),n=now(),w=was(),diff=c&&c.c!==n;
  return `${L.length?`<div class="seg typed">${L.map((x,i)=>btn('use:'+i,esc(x.n),` aria-pressed="${x===c||!!c&&x.n===c.n}"`)).join('')}${w&&w!==n?btn('was','My choices before'):''}</div>${c?`<p class="typed"><b>${esc(c.n)}</b>: ${say(c.c)}${diff?'. <b>You have changed something since.</b>':''}</p>`:'<p>Tap a profile to use it.</p>'}`
   :`<p>Keep your choices under a name, such as one for the Tamil texts and one for the Sanskrit, and change between them with one tap.</p>${w&&w!==n?`<div class="seg">${btn('was','My choices before')}</div>`:''}`}
${diff?`<div class="seg typed">${btn('upd','Save the changes in '+esc(c.n))}${btn('use:'+L.findIndex(x=>x.n===c.n),'Undo the changes')}</div>`:''}
<div class="seg">${btn('new',L.length?'Save as a new profile':'Save my choices as a profile')}${c?btn('ren','Rename')+btn('del',sure==='del'?'Tap again to delete':'Delete')+btn('send','Send to another device'):''}${btn('code','I have a code')}</div>
${mode==='new'?`<div class="pfb">${field('pfName','Name','',' maxlength="30" placeholder="For example, Tamil"')}<div class="seg">${btn('save',sure==='save'?'Tap again to replace it':'Save')}${btn('shut','Cancel')}</div></div>`
 :mode==='ren'&&c?`<div class="pfb">${field('pfName','New name',c.n,' maxlength="30"')}<div class="seg">${btn('rename','Save the name')}${btn('shut','Cancel')}</div></div>`
 :mode==='send'&&c?`<div class="pfb typed">${diff?'<p>This sends the profile as it was saved, without the changes you made since.</p>':''}<h4>Type this code on the other device</h4><p class="pfc" id="pfCode">${show(c.c)}</p><p>There, open Text options, Profiles, and tap “I have a code”. Small or capital letters and the hyphens do not matter.</p><div class="seg">${btn('copy','Copy the code')}${btn('link','Send a link')}</div><h4>Or scan it with a phone</h4><div class="pfq" id="pfQr"></div><p>The code holds only these display choices and nothing about you. The link and the picture also have the name of the profile. Later changes are not carried over by themselves: send it again.</p><div class="seg">${btn('shut','Close')}</div></div>`
 :mode==='code'?`<div class="pfb">${field('pfIn','Code, or link, from the other device','',' autocapitalize="characters"')}<div class="seg">${btn('open','Next')}${btn('shut','Cancel')}</div></div>`
 :mode==='come'&&come?`<div class="pfb typed"><h4>A profile from another device</h4><p>${say(come.c)}</p>${field('pfName','Name on this device',come.n,' maxlength="30" placeholder="For example, Tamil"')}<div class="seg">${btn('take',sure==='take'?'Tap again to replace it':'Save and use it')}${btn('shut','Do not use')}</div></div>`:''}
<p role="status" class="typed pfm${err?' bad':''}">${esc(msg)}</p>`}
const boxes=()=>document.querySelectorAll('[data-profiles]');
let drawn='';const state=()=>now()+JSON.stringify([list(),read('ct-prof',''),was()]);
const sum_=()=>{const c=cur();return c?c.n+(c.c!==now()?' · changed':''):list().length?'None in use':'None saved yet'};
const paint=()=>{drawn=state();for(const b of boxes()){b.innerHTML=inside();const s=b.closest('details')?.querySelector('summary small');if(s)s.textContent=sum_()}qrIn()};
/* the picture is made on this device; its small program is fetched only when it is asked for */
function qrIn(){const e=document.getElementById('pfQr'),c=cur();if(!e||!c)return;const go=()=>{e.innerHTML=typeof qr==='function'?qr(link(c)):'<p>The picture could not be made here. Use the code.</p>'};
  if(typeof qr==='function')return go();const s=document.createElement('script');s.src='assets/qr.js';s.onload=s.onerror=go;document.head.append(s)}
const tell=(t,bad=false)=>{msg=t;err=bad;paint()},to=(m,id)=>{mode=m;msg='';err=false;sure='';paint();if(id)document.getElementById(id)?.focus()};
const full='This browser does not let the site save anything. Is it a private window?';
/* use a profile. What was chosen before is kept, if it is in no profile and is not simply the usual view */
function use(c,n){const old=now(),L=list();
  try{if(old!==c&&old!==pack({})&&!L.some(x=>x.c===old))put('ct-prof-was',old);put('ct-prof',n);if(!apply(c))return tell('This profile could not be read.',true)}catch{return tell(full,true)}
  try{sessionStorage.setItem('ct-prof-say',n?`Now in use: ${n}`:'Your choices from before are back')}catch{}
  /* the reader: open at the verse being read */
  const at=read('ct-last',{})?.hash,h=location.hash.slice(1).split('/');if(document.getElementById('verses')&&typeof at==='string'&&at.split('/').slice(0,2).join('/')===h.slice(0,2).join('/'))history.replaceState(null,'','#'+at);
  location.reload()}
function add(n,c,again){const L=list(),i=L.findIndex(x=>eq(x.n,n));if(!n)return tell('Type a name first.',true),0;
  if(i>=0&&sure!==again){const v=document.getElementById('pfName').value;sure=again;tell(`There is already a profile named ${L[i].n}. Tap again to replace it, or type another name.`,true);document.getElementById('pfName').value=v;return 0}
  if(i<0&&L.length>=20)return tell('There is room for 20 profiles. Delete one first.',true),0;
  i<0?L.push({n,c}):L[i]={n,c};try{put('ct-profs',L)}catch{return tell(full,true),0}return 1}
/* a code or a whole link */
const parse=t=>{const m=/profile=([\w-]+)(?:&n=([^&\s]*))?/.exec(t);let n='';try{n=m&&m[2]?name(decodeURIComponent(m[2])):''}catch{}const c=tidy(m?m[1]:t);return unpack(c)?{c,n}:null};
const receive=t=>{const x=parse(t);if(!x)return false;come=x;to('come');return true};
const copy=async(t,ok)=>{try{await navigator.clipboard.writeText(t);tell(ok)}catch{const e=document.getElementById('pfCode');getSelection().selectAllChildren(e);tell('The browser did not allow copying. Copy the code by hand.',true)}};
document.addEventListener('click',e=>{const b=e.target.closest('[data-pf]');if(!b)return;const [a,i]=b.dataset.pf.split(':'),L=list(),c=cur(),typed=()=>name(document.getElementById('pfName')?.value);
  if(a==='use'){const x=L[+i];if(x)c&&c.n===x.n&&c.c===now()?tell('This profile is in use.'):use(x.c,x.n)}
  else if(a==='was'){const w=was();try{localStorage.removeItem('ct-prof-was')}catch{}use(w,'')}
  else if(a==='upd'&&c){try{put('ct-profs',L.map(x=>x.n===c.n?{n:x.n,c:now()}:x));tell(`Saved in ${c.n}.`)}catch{tell(full,true)}}
  else if(a==='new')to('new','pfName');else if(a==='ren')to('ren','pfName');else if(a==='send')to('send');else if(a==='code')to('code','pfIn');else if(a==='shut'){come=null;to('')}
  else if(a==='save'){const n=typed();if(add(n,now(),'save')){put('ct-prof',list().find(x=>eq(x.n,n)).n);to('');tell(`Saved as ${n}.`)}}
  else if(a==='rename'&&c){const n=typed();if(!n)tell('Type a name first.',true);else if(L.some(x=>x.n!==c.n&&eq(x.n,n)))tell(`There is already a profile named ${n}.`,true);else{put('ct-profs',L.map(x=>x.n===c.n?{n,c:x.c}:x));put('ct-prof',n);to('');tell(`The name is now ${n}.`)}}
  else if(a==='del'&&c){if(sure!=='del'){mode='';sure='del';tell(`Delete ${c.n}? The page stays as it looks now.`)}else{put('ct-profs',L.filter(x=>x.n!==c.n));put('ct-prof','');to('');tell(`${c.n} is deleted.`)}}
  else if(a==='copy'&&c)copy(show(c.c),'The code is copied.');
  else if(a==='link'&&c){const u=link(c);if(navigator.share)navigator.share({title:`Profile ${c.n}`,url:u}).catch(x=>{if(x.name!=='AbortError')copy(u,'The link is copied. Paste it in a message to your other device.')});else copy(u,'The link is copied. Paste it in a message to your other device.')}
  else if(a==='open'){const v=document.getElementById('pfIn').value;if(!v.trim())tell('Type the code first.',true);else if(!receive(v)){tell('This is not a complete code. Compare it with the other device, letter by letter.',true);const f=document.getElementById('pfIn');f.value=v;f.focus()}}
  else if(a==='take'&&come){const n=typed(),x=come;if(add(n,x.c,'take'))use(x.c,list().find(y=>eq(y.n,n)).n)}});
document.addEventListener('keydown',e=>{if(e.key!=='Enter'||e.isComposing||!['pfName','pfIn'].includes(e.target.id))return;e.preventDefault();e.target.closest('.pfb').querySelector('[data-pf]').click()});
document.addEventListener('input',e=>{if(e.target.id==='pfName'&&(sure==='save'||sure==='take')){const b=document.querySelector(`[data-pf="${sure}"]`);sure='';if(b)b.textContent=mode==='come'?'Save and use it':'Save';msg='';const m=document.querySelector('.pfm');if(m)m.textContent=''}});
/* after any other choice on the page: does it still agree with the profile in use? */
const look=e=>{if(e.target.closest?.('[data-pf],.pfb'))return;setTimeout(()=>{if(!boxes().length||state()===drawn)return;const f=document.querySelector('.pfb input'),v=f?.value;msg='';sure='';paint();if(f&&v)document.querySelector('.pfb input').value=v})};
document.addEventListener('click',look);document.addEventListener('change',look);
const css=document.createElement('style');css.textContent=`.pfb{border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:12px 0}.pfb h4:first-child{margin-top:0}.pfl{display:block;font-weight:600;margin-bottom:10px}.pfl input{display:block;width:100%;box-sizing:border-box;min-height:48px;margin-top:6px;padding:8px 12px;border:1.5px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink);font:500 18px/1.3 inherit;font-family:inherit}
.pfc{font:700 24px/1.5 ui-monospace,Menlo,Consolas,monospace!important;letter-spacing:.04em;color:var(--ink)!important;overflow-wrap:anywhere;user-select:all}.pfq svg{display:block;width:min(100%,260px);border-radius:8px}.pfm:empty{display:none}.pfm{font-weight:600}.pfm.bad{color:var(--red)!important}main [data-profiles] .pill[aria-pressed=true]{background:var(--gold);border-color:var(--gold);color:#2a0f08;font-weight:600}[data-profiles] .seg{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
.pfsay{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:99;max-width:90vw;box-sizing:border-box;padding:12px 20px;border-radius:24px;background:var(--ink);color:var(--bg);font-weight:600}@media print{.pfsay{display:none}}`;document.head.append(css);
try{const t=sessionStorage.getItem('ct-prof-say');if(t){sessionStorage.removeItem('ct-prof-say');const d=document.createElement('div');d.className='pfsay typed';d.setAttribute('role','status');document.body.append(d);d.textContent=t;setTimeout(()=>d.remove(),4000)}}catch{}
/* the Settings page has the section in its text, and a link with a profile opens there; the name does not stay in the address */
const come_=()=>{if(!location.hash.startsWith('#profile=')||!boxes().length)return;const h=location.hash;history.replaceState(null,'',location.pathname+location.search);
  if(!receive(h)){to('code');tell('The link is not complete. Ask for it again, or type the code.',true)}setTimeout(()=>boxes()[0].closest('section').scrollIntoView())};
if(boxes().length){paint();come_();addEventListener('hashchange',come_)}
return {html:()=>`<div data-profiles>${inside()}</div>`,receive,clean,sum:sum_,
 test:{now,apply,unpack,pack,show,SET}}})();
