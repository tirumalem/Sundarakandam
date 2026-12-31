/* Made by the build from parayana.html */
const SANK=(()=>{
const deva=t=>t.replace(/ಂ(?=([ಕ-ಘ])|([ಚ-ಝ])|([ಟ-ಢ])|([ತ-ಧ])|[ಪ-ಭ])/g,(m,k,c,T,n)=>(k?'ಙ':c?'ಞ':T?'ಣ':n?'ನ':'ಮ')+'್').replace(/(^|[^ಂ-್])ಓಂ(?![ಂ-್])/g,'$1ॐ').replace(/[ಂ-್]/g,c=>String.fromCodePoint(c.codePointAt(0)-0x380));
/* the simple English of the reader: aa ee oo, ru, sh Sh, ch chh, T D N */
const C={'ಕ':'k','ಖ':'kh','ಗ':'g','ಘ':'gh','ಙ':'n','ಚ':'ch','ಛ':'chh','ಜ':'j','ಝ':'jh','ಞ':'n','ಟ':'T','ಠ':'Th','ಡ':'D','ಢ':'Dh','ಣ':'N','ತ':'t','ಥ':'th','ದ':'d','ಧ':'dh','ನ':'n','ಪ':'p','ಫ':'ph','ಬ':'b','ಭ':'bh','ಮ':'m','ಯ':'y','ರ':'r','ಲ':'l','ವ':'v','ಶ':'sh','ಷ':'Sh','ಸ':'s','ಹ':'h','ಳ':'L'};
const V={'ಾ':'aa','ಿ':'i','ೀ':'ee','ು':'u','ೂ':'oo','ೃ':'ru','ೄ':'roo','ೆ':'e','ೇ':'ē','ೈ':'ai','ೊ':'o','ೋ':'ō','ೌ':'au','್':''},I={'ಅ':'a','ಆ':'aa','ಇ':'i','ಈ':'ee','ಉ':'u','ಊ':'oo','ಋ':'ru','ಎ':'e','ಏ':'ē','ಐ':'ai','ಒ':'o','ಓ':'ō','ಔ':'au'};
/* the long vowels as chosen in Text options (ct-prefs): li, ee or ii; lu, oo or uu; le, e ē ee or E; lo, o ō oo or O */
const longs=()=>{let p={};try{p=JSON.parse(localStorage.getItem('ct-prefs'))||p}catch{}longs.vh=p.vh==='c';const m={ee:p.li==='ii'?'ii':'ee',oo:p.lu==='uu'?'uu':'oo','ē':{em:'ē',ee:'ee',ec:'E'}[p.le]||'e','ō':{om:'ō',oo:'oo',oc:'O'}[p.lo]||'o'};return x=>x.replace(/ee|oo|ē|ō/,y=>m[y])};
/* vh 'c': the visarga is written : in English too, nama: */
const roman=(t,end)=>{const L=longs();if(longs.vh)t=t.replace(/ಃ([\u0951\u0952\u1cda]+)/g,'$1ಃ').replace(/ಃ/g,':');return t.replace(/ಂ(?=[ಟ-ಢ])/g,'N').replace(/ಂ(?=[ಕ-ನ])/g,'n').replace(/ಂ/g,'m').replace(/([ಕ-ಹ])([ಾ-್]?)/g,(m,c,v)=>C[c]+(v?L(V[v]):'a')).replace(/[ಅ-ಔ]/g,c=>L(I[c]))
 .replace(/(ai|au|aa|ee|oo|ii|uu|a|i|u|e|o|ē|ō|E|O)([\u0951\u0952\u1cda]?)ಃ(?=\s*([।॥,]|$))/g,(m,v,s,z)=>v+s+'h'+(!z&&!end?'':({ai:'i',au:'u',aa:'a',ee:L('ee')==='ee'?'i':'e',oo:L('oo')==='oo'?'u':'o',ii:'i',uu:'u','ē':'e','ō':'o',E:'e',O:'o'}[v]||v))).replace(/ಃ/g,'h').replace(/ಽ/g,"'").replace(/॥/g,'||').replace(/।/g,'|')
 /* a long word may break between syllables, with a hyphen */
 .replace(/[a-zA-Zēō']{16,}/g,w=>w.replace(/(aa|ee|oo|ii|uu|ai|au|[aeiouēōEO])([^aeiouēōEO]*?)(?=(?:kSh|chh|[kgcjtdpbTDsS]h|[^aeiouēōEO])[yrlv]?[aeiouēōEO])/g,'$1$2\u00ad'))};
/* svaras: Kannada and Devanagari have marks of their own; over and under Latin letters they are drawn by the page.
   Any words with marks are first put in a .sv of their own. pause: show the gold lines, off: leave the marks out */
const SVARA=/[\u0951\u0952\u1cda]/,SV=(t,f,on,pause)=>{t=on?t:t.replace(/[\u0951\u0952\u1cda]/g,'');const e=x=>x.replace(/[&<>"]/g,c=>'&#'+c.charCodeAt()+';');
 return(f===roman?e(roman(t,true)).replace(/(ai|au|aa|ee|oo|ii|uu|[a-zA-Zēō])([\u0951\u0952\u1cda])/g,(m,c,a)=>`<span class="${{'\u0952':'sa','\u0951':'ss','\u1cda':'sd'}[a]}">${c}</span>`):e(f(t).replace(/([\u0951\u0952\u1cda])([ಂಃंः])/g,'$2$1'))).replace(/ (?=[।॥|])/g,'\u00a0').replace(/ ?¦ ?/g,pause?' <span class="ps" aria-hidden="true"></span> ':' ')};
/* the split for chanting (cut.js), on the pages that have it, in the words to say */
const cutOf=(t,e)=>typeof CUT!=='undefined'&&CUT.at(e)?CUT.say(t):t;
const svaras=(f,on,pause)=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),L=[];while(w.nextNode())if(SVARA.test(w.currentNode.data)&&!w.currentNode.parentElement.closest('.sv,script,style,.typed'))L.push(w.currentNode);
 for(const x of L){const s=document.createElement('span');s.className='sv';s.dataset.t=x.data;x.replaceWith(s)}
 const all=document.querySelectorAll('.sv');for(const e of all)e.innerHTML=SV(cutOf(e.dataset.t,e),f,on,pause);return all.length};

return{deva,roman,kala:"<p>ಹರಿರೋಂ ತತ್ಸತ್ ಶ್ರೀಗೋವಿಂದ ಗೋವಿಂದ ಗೋವಿಂದ, ಅಸ್ಯ ಶ್ರೀಭಗವತಃ ಮಹಾಪುರುಷಸ್ಯ ಶ್ರೀವಿಷ್ಣೋರಾಜ್ಞಯಾ ಪ್ರವರ್ತಮಾನಸ್ಯ ಅದ್ಯಬ್ರಹ್ಮಣಃ ದ್ವಿತೀಯಪರಾರ್ಧೇ ಶ್ರೀಶ್ವೇತವರಾಹಕಲ್ಪೇ ವೈವಸ್ವತಮನ್ವಂತರೇ ಕಲಿಯುಗೇ ಪ್ರಥಮಪಾದೇ <b>ಜಂಬೂ<\/b>ದ್ವೀಪೇ <b>ಭಾರತ<\/b>ವರ್ಷೇ <b>ಭರತ<\/b>ಖಂಡೇ ಶಕಾಬ್ದೇ ಮೇರೋಃ <b>ದಕ್ಷಿಣೇ<\/b> ಪಾರ್ಶ್ವೇ (<b>ಕ್ರೌಂಚ<\/b>ದ್ವೀಪೇ <b>ರಮಣಕ<\/b>ವರ್ಷೇ <b>ಐಂದ್ರ<\/b>ಖಂಡೇ ಶಕಾಬ್ದೇ ಮೇರೋಃ <b>ಪಶ್ಚಿಮೇ<\/b> ಪಾರ್ಶ್ವೇ), ಅಸ್ಮಿನ್ ವರ್ತಮಾನೇ ಸೌರಮಾನೇನ ಚಾಂದ್ರಮಾನೇನ ಚ ವ್ಯಾವಹಾರಿಕೇ ಪ್ರಭವಾದಿಷಷ್ಟಿಸಂವತ್ಸರಾಣಾಂ ಮಧ್ಯೇ,<\/p>"}})();
