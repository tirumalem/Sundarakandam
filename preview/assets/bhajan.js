/* The videos of a song (Bhajans). The page of a song carries its videos in data-v, from data/bhajans/videos.txt. Nothing is asked of YouTube
   before a tap. One's own links are kept on this device only, as ct-bh:SONG {p: the card last played, o: {card: [video, seconds, name]}};
   the card "own" is for a song with no video. Only the 11 letters of the video and the seconds are kept from a link. */
(()=>{
const get=s=>{try{return JSON.parse(localStorage.getItem('ct-bh:'+s))||{}}catch{return{}}},put=(s,v)=>{try{v.o&&!Object.keys(v.o).length&&delete v.o;Object.keys(v).length?localStorage.setItem('ct-bh:'+s,JSON.stringify(v)):localStorage.removeItem('ct-bh:'+s)}catch{}};
const el=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e};
const button=(text,act,key)=>{const b=el('button','pill',text);b.type='button';b.dataset.bh=act;if(key!==undefined)b.dataset.i=key;return b};
const ID=/^[\w-]{11}$/;
const seconds=t=>{if(!t)return 0;if(/^\d+$/.test(t))return +t;const m=/^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$/.exec(t);return m?(+m[1]||0)*3600+(+m[2]||0)*60+(+m[3]||0):0};
/* a YouTube link in its usual forms, or nothing */
const parse=s=>{let u;try{u=new URL(/^https?:\/\//i.test(s=s.trim())?s:'https://'+s)}catch{return null}
  const h=u.hostname.replace(/^(www|m|music)\./,''),p=u.pathname.split('/').filter(Boolean);
  const v=h==='youtu.be'?p[0]:h==='youtube.com'||h==='youtube-nocookie.com'?(p[0]==='watch'?u.searchParams.get('v'):['shorts','embed','live'].includes(p[0])?p[1]:''):'';
  return v&&ID.test(v)?[v,seconds(u.searchParams.get('t')||u.searchParams.get('start'))]:null};
const watch=(v,t)=>`https://www.youtube.com/watch?v=${v}${t?'&t='+t:''}`;
/* the cards of a song: the site's videos, each with one's own link over it where there is one; without any, one card of one's own */
const cards=box=>{const s=box.dataset.song,mine=get(s).o||{},list=JSON.parse(box.dataset.v);
  return (list.length?list.map((x,i)=>[String(i),x]):[['own',null]]).map(([k,x])=>{const o=mine[k];
    return o&&ID.test(o[0])?{k,v:o[0],t:+o[1]||0,who:String(o[2]||'Your video'),mine:true,site:x}:x?{k,v:x[0],t:0,who:x[1],len:x[2],chosen:x[3],site:x}:{k,v:'',site:null}})};
const form=(c,open)=>{const f=el('form','bhf');f.dataset.i=c.k;f.hidden=!open;
  const a=el('input'),n=el('input');a.type='text';a.inputMode='url';a.name='link';a.placeholder='Paste a YouTube link here';a.autocomplete='off';a.setAttribute('aria-label','YouTube link');a.value=c.mine?watch(c.v,c.t):c.v?watch(c.v):'';
  n.type='text';n.name='who';n.placeholder='Name, such as the singer';n.setAttribute('aria-label','Name for the card');n.value=c.mine?c.who:'';n.maxLength=80;
  const save=el('button','pill solid','Save');f.append(a,n,save);if(c.mine&&c.site)f.append(button('Back to the site’s video','back',c.k));f.append(el('p','bhm'));f.lastChild.setAttribute('role','status');return f};
const fill=box=>{const s=box.dataset.song,C=cards(box),st=get(s),p=C.find(c=>c.k===st.p&&c.v)||C.find(c=>c.v);
  box.textContent='';box.dataset.full='1';
  const stage=el('div','bhp');stage.hidden=true;box.append(stage);
  const row=el('div','bhc');box.append(row);
  for(const c of C){const d=el('div','bhk'+(p&&c.k===p.k?' on':''));d.dataset.i=c.k;
    if(c.v){const b=el('button','bhplay');b.type='button';b.dataset.bh='play';b.dataset.i=c.k;b.append(el('b','','▶ '+c.who));
        b.append(el('small','',[c.mine?'your link':c.len,c.chosen?'chosen':''].filter(Boolean).join(' · ')));d.append(b,button('Edit','edit',c.k))}
    d.append(form(c,!c.v));row.append(d)}
  if(C.some(c=>c.mine&&c.site))box.append(button('Back to all the site’s videos','all'))};
const play=(box,k)=>{const s=box.dataset.song,c=cards(box).find(x=>x.k===k);if(!c||!c.v)return;const stage=box.querySelector('.bhp');
  const f=el('iframe');f.src=`https://www.youtube-nocookie.com/embed/${c.v}?autoplay=1&enablejsapi=1&playsinline=1${c.t?'&start='+c.t:''}`;
  f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';f.title=c.who;
  f.addEventListener('load',()=>f.contentWindow?.postMessage(JSON.stringify({event:'listening',id:s}),'https://www.youtube-nocookie.com'));
  const a=el('a','bha','Open on YouTube');a.href=watch(c.v,c.t);a.target='_blank';a.rel='noopener';
  stage.textContent='';stage.append(f,el('p','bhm'),a);stage.hidden=false;
  box.querySelectorAll('.bhk').forEach(d=>d.classList.toggle('on',d.dataset.i===k));put(s,{...get(s),p:k})};
addEventListener('message',e=>{if(e.origin!=='https://www.youtube-nocookie.com')return;let m;try{m=JSON.parse(e.data)}catch{return}
  if(m.event!=='onError'||![101,150].includes(m.info))return;
  for(const f of document.querySelectorAll('.bhp iframe'))if(f.contentWindow===e.source)f.nextSibling.textContent='This video may not be played inside another page. Open it on YouTube.'});
document.addEventListener('click',e=>{const b=e.target.closest('[data-bh]'),box=b?.closest('.bhv');if(!box)return;const k=b.dataset.i,s=box.dataset.song;
  if(b.dataset.bh==='play')play(box,k);
  else if(b.dataset.bh==='edit'){const f=b.parentNode.querySelector('.bhf');f.hidden=!f.hidden;if(!f.hidden)f.elements.link.focus()}
  else{const st=get(s);if(b.dataset.bh==='all')delete st.o;else if(st.o)delete st.o[k];put(s,st);fill(box)}});
document.addEventListener('submit',e=>{const f=e.target.closest('.bhf'),box=f?.closest('.bhv');if(!box)return;e.preventDefault();
  const s=box.dataset.song,k=f.dataset.i,text=f.elements.link.value.trim(),st=get(s),got=text&&parse(text),site=cards(box).find(c=>c.k===k).site;
  if(text&&!got){f.querySelector('.bhm').textContent='This is not a YouTube link.';return}
  st.o=st.o||{};const who=f.elements.who.value.trim();
  if(!got||site&&got[0]===site[0]&&!got[1]&&!who)delete st.o[k];else st.o[k]=[got[0],got[1],who];
  put(s,st);fill(box)});
/* the reader draws the verses again with each choice: fill whatever is new */
const scan=()=>document.querySelectorAll('.bhv:not([data-full])').forEach(fill);
new MutationObserver(scan).observe(document.documentElement,{childList:true,subtree:true});scan();
})();
