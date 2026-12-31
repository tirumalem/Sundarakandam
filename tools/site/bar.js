/* The choices in the bar at the top, as on the reading page, for the pages that are not made by reader.js: the Aradhanam pages, My documents, and the pages with
   a Text options panel (panel.js). BAR(el,groups) draws them in el; call it again when something has changed.
   groups: [[name, [{l: what it is, o: [[value, text]], v: the value now, set: value => …, t: a longer explanation, hide: true while it has no use}]]] */
const BAR=(()=>{const css=`.tb.rb{background:var(--red);color:#fff6ef;border:0}.tb.rb .in>select,.tb.rb .in>button{height:44px;border:1.5px solid #ffffff59;border-radius:12px;background:none;color:#fff6ef}.tb.rb option{color:#1b1513;background:#fff}
.tb.rb .pill{border-color:#ffffff59;color:#fff6ef;background:none}.tb.rb .pill[aria-current],.tb.rb .pill[aria-pressed=true]{background:var(--gold);border-color:var(--gold);color:#2a0f08}
.qbar{display:flex;gap:8px;align-items:center;overflow-x:auto;scrollbar-width:none;padding-block:0 8px!important}.qbar:first-child{padding-top:8px!important}.qbar::-webkit-scrollbar{display:none}.qbar[hidden]{display:none!important}
.qbar .qg{flex:none;display:flex;height:44px;border:1.5px solid #ffffff59;border-radius:12px}.qbar label{flex:none;display:flex;flex-direction:column;justify-content:center;padding:2px 2px 0 9px;font:500 11px/1.2 "Noto Sans","Noto Sans Kannada",sans-serif;color:#fff6efcc}.qbar label+label{border-left:1px solid #ffffff33}.qbar label[hidden],.qbar .qg:not(:has(label:not([hidden]))){display:none}.qbar label:focus-within{box-shadow:inset 0 0 0 2px var(--gold);border-radius:10px}.qbar label span{white-space:nowrap}
.tb .qbar select,.qbar select{flex:none;field-sizing:content;min-width:3.6em;max-width:12em;height:24px;min-height:0;border:0;border-radius:0;padding:0;background:none;color:#fff6ef;font:600 15px "Noto Sans","Noto Sans Kannada","Noto Serif Devanagari",sans-serif;cursor:pointer}.qbar select:focus{outline:0}
@media(min-width:641px){.qbar{flex-wrap:wrap}.qbar .qg{max-width:100%;overflow-x:auto;scrollbar-width:none}}@media print{.qbar{display:none!important}}`;
const esc=t=>String(t).replace(/[&<>"]/g,c=>`&#${c.charCodeAt()};`);
return(el,groups)=>{if(!document.getElementById('barCss')){const s=document.createElement('style');s.id='barCss';s.textContent=css;document.head.append(s)}
  const L=groups.flatMap(g=>g[1]),h=groups.map(([n,I])=>`<div class="qg" role="group" aria-label="${esc(n)}">${I.map(x=>`<label${x.t?` title="${esc(x.t)}"`:''}><span>${esc(x.l)}</span><select>${x.o.map(([v,t])=>`<option value="${esc(v)}">${esc(t)}</option>`).join('')}</select></label>`).join('')}</div>`).join('');
  /* drawn anew only when the choices themselves are others, so that the one in use keeps its place */
  if(el._h!==h){el._h=h;el.innerHTML=h}
  el.classList.add('qbar','typed');el.hidden=!L.some(x=>!x.hide);
  el.querySelectorAll('select').forEach((s,i)=>{const x=L[i];s.value=String(x.v??'');s.parentNode.hidden=!!x.hide;s.onchange=()=>x.set(s.value)})}})();
/* the group for the letters (letters.js), the same everywhere. p: the choices; done(p) keeps them and draws the text again */
const BARLETTERS=(p,ra,done,plain)=>['Letters',[{l:'Joined ರ್ (r)',t:'Joined consonants: as usual, or written apart',o:[['std','Usual'],['easy','ರ್ apart'],['all','All apart']],v:ra,set:v=>done({ra:v})},
  {l:'ಒತ್ತಕ್ಷರ in English',t:'Words with many ottaksharas, with the whole word in English under them',o:[['off','Hide'],['3','3 joined'],['row','2 in a row'],['two','2 anywhere']],v:p.ox||'off',set:v=>{const q=structuredClone(p);LETTERS.tap('ox:'+v,q);done({p:q})}},
  {l:'English letters',t:'The sound of the letters you chose, in small English',o:[['on','Show'],['off','Hide']],v:LETTERS.shown(structuredClone(p))?'on':'off',set:v=>{const q=structuredClone(p);LETTERS.show(v,q);done({p:q})}},
  {l:'Visarga in English',t:'The visarga in the English lines: as h, or with its sign',o:[['h','h: namaha'],['c',': nama:']],v:p.vh||'h',set:v=>done({p:{...p,vh:v}}),hide:plain}]];
