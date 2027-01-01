/* The language of the site: letters for the texts, chosen on the start page and kept as sk41.script (kn, sa, en), with the first line of the
   texts in ct-prefs and the letters of the Adhyayana page in ad21.script. A new visitor starts in English; what was chosen before stays. */
window.LANGUAGE=(()=>{const K={en:'simp',kn:'kan',sa:'dev'},OF={kan:'kn',dev:'sa',tam:'sa',simp:'en',iast:'en'},AD={kn:0,sa:1,en:2};
const get=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{return null}},put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}};
if(get('ct-prefs')===null&&get('sk41.script')===null){put('ct-prefs',{view:2,lf:1,two:['simp','kan'],on:['vm'],...(get('sk41.size')?{fs:get('sk41.size')}:{})});put('sk41.script','en');if(get('ad21.script')===null)put('ad21.script',2)}
/* the chosen language becomes the first line; if it had another line, the two change places */
const PAIR={en:['simp','kan'],sa:['dev','simp'],kn:['kan','simp']};
const set=s=>{const p=get('ct-prefs')||{view:2,lf:1,on:['vm']},two=[...(p.two||['kan','simp'])],old=two[0];
  /* still as the site starts: the usual two lines of the other language, so that trying the buttons changes nothing else */
  if(!/^s:/.test(p.l2||'')&&!/^s:/.test(p.l3||'')&&Object.values(PAIR).some(x=>x.join()===two.join())){p.two=PAIR[s]}else
  if(OF[old]!==s){const x=['l2','l3'].find(k=>OF[String(p[k]||'').replace(/^s:/,'')]===s);let k=K[s];
    if(OF[two[1]]===s){k=two[1];two[1]=old}else if(x){k=p[x].slice(2);p[x]=old?'s:'+old:''}
    two[0]=k;p.two=two}
  p.sp='on';put('ct-prefs',p);put('sk41.script',s);put('ad21.script',AD[s]);return p};
return{set,now:()=>{const s=get('sk41.script');return K[s]?s:'kn'},pair:()=>[...(PAIR[get('sk41.script')]||PAIR.kn)]}})();
/* The link at the top left goes to the page the reader came from. Its own address (the start page or a list on it) is for a page that was
   opened directly. Days, dates and sargas of one page are not pages of their own, so one tap leaves them all. */
const BACK=(()=>{
const key=u=>{u=new URL(u,location.href);/* the experimental view (next.html, next-read.html) counts as the same pages */
  const f=(u.pathname.split('/').pop()||'index.html').replace(/^next-read\.html$/,'read.html').replace(/^next\.html$/,'index.html'),h=u.hash.slice(1).split('/');
  return f+(f==='utsava.html'?'#'+h[0]+(h[0]==='tarpanam'?'/'+(h[1]||'darsha'):''):f==='read.html'?'#'+(h[0]||'sundarakandam'):'')};
const first=key(location.href),nav=window.navigation&&navigation.entries&&navigation.currentEntry;let leaving=false;
/* the last entry of this tab's history that is another page of this site; older browsers only say where the page was opened from */
const before=()=>{const here=key(location.href);
  if(nav){const E=navigation.entries();for(let i=navigation.currentEntry.index-1;i>=0;i--)if(E[i].url&&key(E[i].url)!==here)return E[i];return null}
  if(here!==first)return{url:location.href};
  try{const r=new URL(document.referrer);return r.origin===location.origin&&key(r)!==here&&history.length>1?{url:r.href}:null}catch{return null}};
const link=()=>document.querySelector('a#back,a.home');
const show=()=>{const a=link(),b=before();if(!a)return;
  const s=a.querySelector('span');a.dataset.own??=(s||a).textContent;if(b){(s||a).textContent=s?'\u00a0Back':'← Back';a.setAttribute('aria-label','Back to the page before')}else{(s||a).textContent=a.dataset.own;a.setAttribute('aria-label',a.dataset.own.replace('←','').trim())}
  /* the start page stays one tap away */
  let h=document.getElementById('home');const far=b&&key(b.url)!=='index.html'&&!s;
  if(far&&!h){h=document.createElement('a');h.id='home';h.href='index.html';h.textContent='Home';h.style.margin='0';a.after(h)}else if(!far&&h)h.remove()};
document.addEventListener('click',e=>{const a=e.target.closest('a#back,a.home');if(!a||e.metaKey||e.ctrlKey||e.shiftKey)return;const b=before();if(!b)return;
  e.preventDefault();if(b.key)navigation.traverseTo(b.key).finished.catch(()=>{});else{leaving=key(location.href);history.back()}});
addEventListener('popstate',()=>{if(leaving&&key(location.href)===leaving)history.back();else leaving=false;setTimeout(show)});
addEventListener('hashchange',()=>setTimeout(show));
/* a page kept by the browser is drawn again when the names or settings were changed on the page after it */
const kept=()=>{try{return JSON.stringify(Object.keys(localStorage).filter(k=>/^ct-/.test(k)&&k!=='ct-last'&&k!=='ct-used').sort().map(k=>[k,localStorage[k]]))}catch{return''}};let was='';
addEventListener('pagehide',()=>{was=kept()});
addEventListener('pageshow',e=>{leaving=false;if(e.persisted&&was!==kept())location.reload();else show()});
/* What is used most, for the list on the start page. A page counts once it has been open for ten seconds, and again only after half an hour.
   ct-used, on this device: {page: [score, time, its title]}. The score halves in 30 days, so old habits make room for new ones */
let timer=0,counted='';
const use=()=>{if(window!==top)return;const k=key(location.href);if(k===counted)return;clearTimeout(timer);if(/^(index|settings)\.html/.test(k))return;
  timer=setTimeout(function go(){if(document.hidden){timer=setTimeout(go,5000);return}counted=k;
    try{const o=JSON.parse(localStorage.getItem('ct-used'))||{},t=Date.now(),old=o[k];if(old&&t-old[1]<18e5)return;
      o[k]=[(old?old[0]*.5**((t-old[1])/2592e6):0)+1,t,document.title];
      localStorage.setItem('ct-used',JSON.stringify(Object.fromEntries(Object.entries(o).sort((a,b)=>b[1][1]-a[1][1]).slice(0,80))))}catch{}},10000)};
use();addEventListener('hashchange',use);
/* for a page that writes the link itself */
return(href,label)=>{const a=link();a.href=href;a.dataset.own=label;show()}})();
/* the date today at the place chosen beside "Today" or in Settings, for the pages that count days; without a choice, the date of the device.
   The time zones are those of PLACES in almanac.js */
window.dayHere=()=>{const Z={in:'Asia/Kolkata',us:'America/New_York',uc:'America/Chicago',um:'America/Denver',up:'America/Los_Angeles',ca:'America/Toronto',uk:'Europe/London',eu:'Europe/Berlin',ae:'Asia/Dubai',sg:'Asia/Singapore',au:'Australia/Sydney',nz:'Pacific/Auckland'},get=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{}},k=get('ct-place'),d=new Date();
 try{const p=Object.fromEntries(new Intl.DateTimeFormat('en-US',{timeZone:k==='here'?get('ct-here')?.tz:Object.hasOwn(Z,k)?Z[k]:undefined,year:'numeric',month:'numeric',day:'numeric'}).formatToParts(d).map(x=>[x.type,+x.value]));return{y:p.year,m:p.month,d:p.day}}catch{return{y:d.getFullYear(),m:d.getMonth()+1,d:d.getDate()}}};
