/* shared by the library and the reader */
const $=id=>document.getElementById(id);
const esc=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const store={get(k,d){try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}}};
/* first visit: carry over the size and colour mode chosen on the older pages */
const prefs=Object.assign({fs:1,mode:'auto',split:'full',ch:'off',len:'4',lb:'a',jo:'off',brs:'new',vs:'plus',st:'on',ro:'on',vg:'off',an:'on',aft:'off',sl:'off',qk:'on',l2:'',l3:'',col:'on',brk:'ac',hy:'on',v1:'both',v2:'b',v3:'both',sv:'on',ra:'std',tk:'on',li:'ee',lu:'oo',le:'e',lo:'o',rt:'n',pr:'normal',whole:'off',two:['kan','simp'],low:'line',ot:['',''],olow:'line',slow:'verse',sp:'on',on:['vm']},(o=>({fs:o.fs||1,mode:o.mode||'auto',split:o.split||'full'}))(store.get('sk-settings',{})||{}),store.get('ct-prefs',{}));
/* ற்ற is chanted tt (pōtti, not pōtri): both ways used to be the first choice, and it was saved with the others */
if(!prefs.tt){prefs.tt=1;if(prefs.v2==='both')prefs.v2='b'}
/* the originals used to be ticks among prefs.on, with English below each line as a choice of its own */
{const O=['korig','orig','pen','aen'],o=O.filter(k=>prefs.on.includes(k)||k==='pen'&&prefs.oe==='on');if(o.length){if(!prefs.ot.some(Boolean)&&o.some(k=>prefs.on.includes(k)))prefs.ot=[o[0],prefs.oe==='on'&&o.includes('pen')&&o[0]!=='pen'?'pen':o[1]||''];prefs.on=prefs.on.filter(k=>!O.includes(k))}delete prefs.oe}
/* One view for every text: two, the top and the bottom split line, and on, what else is shown. The script and the text size are shared with
   the pages that are not texts (parayana, festivals, Aradhanam), which keep them as sk41.script and sk41.size */
const SCRIPT={kan:'kn',dev:'sa',tam:'sa',simp:'en',iast:'en'},small=()=>Math.min(1.6,Math.max(.8,prefs.fs));
const keep=()=>{store.set('ct-prefs',prefs);store.set('sk41.size',small());const s=SCRIPT[prefs.two[0]];if(s)store.set('sk41.script',s)};
/* Long words only is written as in Full chant unless another way is chosen; for its first day, 31 December 2026, it was Full learn, and that was saved with the other choices */
if(!prefs.lf){prefs.lf=1;if(prefs.lb==='off'){prefs.lb='a';if(store.get('ct-prefs',null))store.set('ct-prefs',prefs)}}
if(prefs.view!==2){for(const k of['pair','hide','lay','eo','kv'])delete prefs[k];prefs.view=2;prefs.two=['kan','simp'];prefs.on=['vm'];if(prefs.fs===1)prefs.fs=store.get('sk41.size',1);keep()}
else{const s=store.get('sk41.script',''),z=store.get('sk41.size',0),top=prefs.two[0];
  if(z&&z!==small())prefs.fs=z;
  if(top&&SCRIPT[top]&&s&&s!==SCRIPT[top]){const k={kn:'kan',sa:'dev',en:'simp'}[s];if(k)prefs.two=[k,SCRIPT[prefs.two[1]]===s?top:prefs.two[1]]}}
/* bookmarks, kept on this device: [address "id/part/verse", name of the text, where in it], newest first */
const marks=()=>store.get('ct-marks',[]);
const unmark=h=>store.set('ct-marks',marks().filter(m=>m[0]!==h));
const markList=(list,base)=>`<ul class="list marks">${list.map(([h,name,at])=>`<li><a href="${esc(/\.html#/.test(h)?h:base+h)}" data-mark="${esc(h)}"><strong>${esc(name)}</strong><em>${esc(at)}</em></a><button class="pill" data-unmark="${esc(h)}" aria-label="Remove bookmark: ${esc(name+', '+at)}">✕</button></li>`).join('')}</ul>`;
const theme=()=>{const r=document.documentElement;if(prefs.mode==='light'||prefs.mode==='dark')r.dataset.mode=prefs.mode;else delete r.dataset.mode;r.style.setProperty('--fs',prefs.fs)};
theme();
/* the 41-day parayana: day 1 is 13 December 2026; 2 sargas a day for 27 days, then 1 a day for 14 */
const parayana=()=>{const d=dayHere(),n=Math.round((Date.UTC(d.y,d.m-1,d.d)-Date.UTC(2026,11,13))/864e5)+1;
  return n<1||n>41?null:{n,sargas:n<=27?[2*n-1,2*n]:[27+n]}};
/* the numbers of one pasuram of the Divya Prabandham, from its number g in the 4,000:
   k     its place, 1.1.1 or 1. acharya.org names the tens in words and prints only the last figure;
         it prints no number in the two madals and Thiruvezhukootrirukkai (ac is false there)
   pp    prapatti.com's number: it counts Thiruppallaandu as 1.1, so its first ten of Periyaazhvaar Thirumozhi is 1.2
   run   the running count of the work that prapatti.com prints beside it, in works made of tens
   last  the count of the 4,000 with Thiruvaaymozhi before Raamaanusa Nootrandhaadhi (contents list of Project Madurai)
   pm    the number Project Madurai prints: its 7th pasuram of Thiruvaaymozhi says 2788, and all after it go on from there
   one   the count with each madal as one pasuram and without the Nootrandhaadhi, 3,776 in all */
const pnos=(id,g)=>{const p=PRAB[id],i=g-p.nos[0]+1,d=p.dec.filter(x=>x[5]<=g).at(-1),k=d?`${d[0]}.${g-d[5]+1}`:String(i),pt=id==='periyaazhvaar-thirumozhi',tm=id==='thiruvaaymozhi',rn=id==='raamaanusa-nootrandhaadhi',md=g>2672&&g<2791;
  return {g,k,ac:g<2672||g>2790,pp:id==='thiruppallaandu'?'1.1.'+i:pt?k.replace(/^1\.(\d+)/,(_,x)=>'1.'+(+x+1)):k,run:d?i+(pt?12:0):0,
    last:tm?g-108:rn?g+1102:g,pm:tm?g-(i>6?117:108):rn?g+1102:g,one:rn?0:tm?g-224:md?(g<2713?2673:2674):g}};
/* talks: the first one in each language, then the others */
const byLang=T=>{const seen=new Set,a=T.filter(t=>!seen.has(t[4])&&seen.add(t[4]));return [...a,...T.filter(t=>!a.includes(t))]};
