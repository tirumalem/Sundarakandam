/* shared by the library and the reader */
const $=id=>document.getElementById(id);
const esc=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const store={get(k,d){try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}}};
/* first visit: carry over the size and colour mode chosen on the older pages */
const prefs=Object.assign({fs:1,mode:'auto',split:'full',col:'on',brk:'ac',hy:'on',v1:'both',v2:'both',v3:'both',sv:'on',pr:'normal',lay:'block',pair:{},hide:{}},(o=>({fs:o.fs||1,mode:o.mode||'auto',split:o.split||'full'}))(store.get('sk-settings',{})||{}),store.get('ct-prefs',{}));
const keep=()=>store.set('ct-prefs',prefs);
/* bookmarks, kept on this device: [address "id/part/verse", name of the text, where in it], newest first */
const marks=()=>store.get('ct-marks',[]);
const unmark=h=>store.set('ct-marks',marks().filter(m=>m[0]!==h));
const markList=(list,base)=>`<ul class="list marks">${list.map(([h,name,at])=>`<li><a href="${esc(base+h)}" data-mark="${esc(h)}"><strong>${esc(name)}</strong><em>${esc(at)}</em></a><button class="pill" data-unmark="${esc(h)}" aria-label="Remove bookmark: ${esc(name+', '+at)}">✕</button></li>`).join('')}</ul>`;
const theme=()=>{const r=document.documentElement;if(prefs.mode==='light'||prefs.mode==='dark')r.dataset.mode=prefs.mode;else delete r.dataset.mode;r.style.setProperty('--fs',prefs.fs)};
theme();
/* the 41-day parayana: day 1 is 13 December 2026; 2 sargas a day for 27 days, then 1 a day for 14 */
const parayana=()=>{const d=new Date(),n=Math.round((Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())-Date.UTC(2026,11,13))/864e5)+1;
  return n<1||n>41?null:{n,sargas:n<=27?[2*n-1,2*n]:[27+n]}};
