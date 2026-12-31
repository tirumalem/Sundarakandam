/* Festivals and tarpanam: on which day each falls at a place, and the day's words for its sankalpa. Uses ALM (almanac.js) and FEST
   (data/festivals/festivals.txt, put into assets/festivals.js by the build). Used by the start page and by utsava.html. */
const UT=(()=>{
const A=typeof ALM!=='undefined'?ALM:require('./almanac.js');
const ti=t=>Math.floor(A.tithi(t)),nk=t=>Math.floor(A.nak(t))+1;
/* the days from a year ahead of `from` back to ten days before it, with what the rules ask for */
const books={};
const book=(from,p)=>{const k=[A.drik,from.y,from.m,from.d,p.lat,p.lon,p.tz].join();return books[k]??=(()=>{const L=[];let D=A.plus(from,-10);
  for(let i=0;i<455;i++){L.push(D);D.at??={aruna:ti(D.aruna),up:ti(D.up),noon:ti(D.noon),apar:ti(D.apar),prad:ti(D.prad),mid:ti(D.mid),n:nk(D.up),np:nk(D.prad)};D=A.plus(D,1)}return L})()};
const month=D=>D.lun??=A.lunar(D.up);
/* the lunar month a tithi of this day belongs to: the day can begin in the month before */
const monthOf=(D,t)=>t<5&&D.at.up>25?A.lunar(A.next(A.tithi,30,D.up)+36e5*(D.at.up===28?25:1)):month(D);
/* how much of the time for shraddha (0.6 to 0.8 of the day) a tithi covers */
const covers=(D,t)=>{let n=0;for(let k=0;k<=10;k++)n+=ti(D.up+(D.down-D.up)*(.6+.02*k))===t;return n};
const sign=D=>Math.floor(A.rasi(A.plus(D,1).t0))+1;
/* one of two days: the one with more of the afternoon */
const afternoon=(L,i,t)=>{const a=covers(L[i],t);return a>0&&a>=covers(L[i+1],t)&&a>covers(L[i-1],t)};
/* the tithi by which a day of Mahalaya goes: that of the afternoon; the eighth also when it only touches the afternoon */
const mahaTithi=D=>{const L=[A.plus(D,-1),D,A.plus(D,1)];return afternoon(L,1,22)?22:ti(D.apar)};
/* the Vaishnava fast: ekadashi both at sunrise and 96 minutes before it, the second of two such days; else the dvadashi. When dvadashi
   itself is there at two sunrises, the fast is on the first of them */
const eka=(L,i,e)=>{const X=k=>L[i+k].at,pure=x=>x.up===e&&x.aruna===e,two=k=>X(k).up===e+1&&X(k+1).up===e+1;
  return pure(X(0))?X(1).up!==e&&!two(1):X(0).up===e+1&&(X(-1).up===e||X(-1).up===e-1)&&(!pure(X(-1))||two(0))};
/* rule words: sank m [days after] | star solar-month star [prad, or last: the second time it comes in the month] | tithi lunar-month tithi [moment] | ekadashi [month half] | ... */
const RULES={
  sank:(L,i,[m,off])=>{const j=i-(+off||0);return L[j]&&L[j-1]&&L[j].saura===+m&&L[j-1].saura!==+m},
  /* the sun's change of sign for the rites: on the day in which it falls, up to midnight */
  sankr:(L,i,[m])=>L[i-1]&&sign(L[i])===+m&&sign(L[i-1])!==+m,
  star:(L,i,[m,n,at])=>{m=+m;n=+n;const D=L[i],on=(x,k)=>x&&x.saura===m&&x.at[k]===n;
    if(at==='prad')return on(D,'np')&&!on(L[i-1],'np');
    // the star four hours after sunrise, the first of two such days; if it misses that hour on both days, the evening it is there
    const h=x=>x.at.h??=nk(x.up+4*36e5);if(L[i].saura!==m)return false;
    if(h(L[i])===n?h(L[i-1])===n&&L[i-1].saura===m:!(h(L[i])%27+1===n&&L[i+1]&&h(L[i+1])===n%27+1))return false;
    const S=at==='last'?1:-1;for(let j=25;j<30;j++){const x=L[i+S*j];if(x&&x.saura===m&&h(x)===n)return false}
    return true},
  /* the same by the lunar month, an extra month left out */
  lstar:(L,i,[m,n,at])=>{n=+n;const h=x=>x.at.h??=nk(x.up+4*36e5),ok=x=>x&&h(x)===n&&month(x).m===+m&&!month(x).extra;if(!ok(L[i])||ok(L[i-1]))return false;
    const S=at==='last'?1:-1;for(let j=25;j<30;j++)if(ok(L[i+S*j]))return false;return true},
  tithi:(L,i,[m,t,at='up'])=>{m=+m;t=t-1;const D=L[i];const ok=j=>L[j]&&L[j].at[at]===t;
    if(at==='apar'?!afternoon(L,i,t):ok(i)?(at==='up'?ok(i-1):ok(i+1)):!(L[i].at[at]===(t+29)%30&&L[i+1]&&L[i+1].at[at]===(t+1)%30))return false;
    const M=monthOf(D,t);return M.m===m&&!M.extra},
  ekadashi:(L,i,[m,half])=>{for(const e of half?[half==='1'?10:25]:[10,25])if(eka(L,i,e)&&(!m||month(L[i]).m===+m&&!month(L[i]).extra))return true;return false},
  'dhanus-ekadashi':(L,i)=>L[i].saura===9&&eka(L,i,10),
  varalakshmi:(L,i)=>{if(L[i].wd!==5)return false;for(let j=i;j<i+7;j++)if(RULES.tithi(L,j,[5,15,'up']))return true;return false},
  jayanti:(L,i)=>RULES.tithi(L,i,[5,23,'prad']),
  /* a yearly shraddham: the tithi in the afternoon, in the solar month, or with l in the lunar month (an extra month is left out); when it misses the afternoon of both days, the day it begins */
  yearly:(L,i,[m,t,by])=>{const D=L[i];t=t-1;if(by==='l'){const M=monthOf(D,t);if(M.m!==+m||M.extra)return false}else if(D.saura!==+m)return false;return afternoon(L,i,t)||ti(D.up+(D.down-D.up)*.8)===(t+29)%30&&ti(L[i+1].up+(L[i+1].down-L[i+1].up)*.6)===(t+1)%30},
  /* the fortnight of Mahalaya: the dark half of Bhadrapada by the tithi of the afternoon */
  mahapaksha:(L,i)=>{const t=L[i].at.apar;if(t<15)return false;const M=monthOf(L[i],t);return M.m===6&&!M.extra},
  amavasya:(L,i)=>afternoon(L,i,29),
  /* a star each time it comes, four hours after sunrise; if it misses that hour on both days, the evening it is there */
  monthstar:(L,i,[n])=>{n=+n;const h=x=>x.at.h??=nk(x.up+4*36e5);return h(L[i])===n?h(L[i-1])!==n:h(L[i])%27+1===n&&h(L[i+1])===n%27+1},
  /* a weekday (0 is Sunday) in a solar month */
  weekday:(L,i,[m,d])=>L[i].saura===+m&&L[i].wd===+d,
  'dhanus-amavasya':(L,i)=>L[i].saura===9&&afternoon(L,i,29),
  /* Bharani in the dark half of Bhadrapada */
  mahabharani:(L,i)=>nk(L[i].apar)===2&&L[i].at.apar>=15&&month(L[i]).m===6&&!month(L[i]).extra&&nk(L[i-1].apar)!==2,
  next:(L,i,[r,...a])=>i>1&&RULES[r](L,i-1,a)};
/* the days of a rule from a day on, for about a year */
const dates=(rule,from,p)=>{const L=book(from,p),[r,...a]=rule.split(' '),o=[];if(!RULES[r])return o;
  for(let i=10;i<L.length-32;i++)if(RULES[r](L,i,a))o.push(L[i]);return o};
/* a festival of many days that is going on: [its first day, today's number] */
const LAST={dhanurmasa:32,navaratri:10};
const now=(f,D,p)=>{if(!LAST[f.id])return null;const S=dates(f.rule,A.plus(D,-LAST[f.id]),p)[0];if(!S||S.t0>D.t0)return null;const n=Math.round((D.t0-S.t0)/864e5)+1;return f.id==='dhanurmasa'&&D.saura!==9||n>LAST[f.id]?null:[S,n]};
const today=p=>{const x=A.local(Date.now(),p);return A.day(x.year,x.month,x.day,p)};

/* the words of the sankalpa, in Kannada script */
const Y='ಪ್ರಭವ ವಿಭವ ಶುಕ್ಲ ಪ್ರಮೋದೂತ ಪ್ರಜೋತ್ಪತ್ತಿ ಆಂಗೀರಸ ಶ್ರೀಮುಖ ಭಾವ ಯುವ ಧಾತೃ ಈಶ್ವರ ಬಹುಧಾನ್ಯ ಪ್ರಮಾಥಿ ವಿಕ್ರಮ ವೃಷ ಚಿತ್ರಭಾನು ಸ್ವಭಾನು ತಾರಣ ಪಾರ್ಥಿವ ವ್ಯಯ ಸರ್ವಜಿತ್ ಸರ್ವಧಾರಿ ವಿರೋಧಿ ವಿಕೃತಿ ಖರ ನಂದನ ವಿಜಯ ಜಯ ಮನ್ಮಥ ದುರ್ಮುಖಿ ಹೇವಿಳಂಬಿ ವಿಳಂಬಿ ವಿಕಾರಿ ಶಾರ್ವರಿ ಪ್ಲವ ಶುಭಕೃತ್ ಶೋಭಕೃತ್ ಕ್ರೋಧಿ ವಿಶ್ವಾವಸು ಪರಾಭವ ಪ್ಲವಂಗ ಕೀಲಕ ಸೌಮ್ಯ ಸಾಧಾರಣ ವಿರೋಧಿಕೃತ್ ಪರಿಧಾವಿ ಪ್ರಮಾದಿ ಆನಂದ ರಾಕ್ಷಸ ನಳ ಪಿಂಗಳ ಕಾಳಯುಕ್ತಿ ಸಿದ್ಧಾರ್ಥಿ ರೌದ್ರಿ ದುರ್ಮತಿ ದುಂದುಭಿ ರುಧಿರೋದ್ಗಾರಿ ರಕ್ತಾಕ್ಷಿ ಕ್ರೋಧನ ಅಕ್ಷಯ'.split(' ');
const SM='ಮೇಷ ವೃಷಭ ಮಿಥುನ ಕಟಕ ಸಿಂಹ ಕನ್ಯಾ ತುಲಾ ವೃಶ್ಚಿಕ ಧನುರ್ ಮಕರ ಕುಂಭ ಮೀನ'.split(' '),LM='ಚೈತ್ರ ವೈಶಾಖ ಜ್ಯೇಷ್ಠ ಆಷಾಢ ಶ್ರಾವಣ ಭಾದ್ರಪದ ಆಶ್ವಯುಜ ಕಾರ್ತಿಕ ಮಾರ್ಗಶೀರ್ಷ ಪುಷ್ಯ ಮಾಘ ಫಾಲ್ಗುಣ'.split(' ');
const RT=['ವಸಂತಋತೌ','ಗ್ರೀಷ್ಮಋತೌ','ವರ್ಷಋತೌ','ಶರದೃತೌ','ಹೇಮಂತಋತೌ','ಶಿಶಿರಋತೌ'],VS='ಭಾನು ಇಂದು ಭೌಮ ಸೌಮ್ಯ ಗುರು ಭೃಗು ಸ್ಥಿರ'.split(' ');
const TI='ಪ್ರಥಮಾಯಾಂ ದ್ವಿತೀಯಾಯಾಂ ತೃತೀಯಾಯಾಂ ಚತುರ್ಥ್ಯಾಂ ಪಂಚಮ್ಯಾಂ ಷಷ್ಠ್ಯಾಂ ಸಪ್ತಮ್ಯಾಂ ಅಷ್ಟಮ್ಯಾಂ ನವಮ್ಯಾಂ ದಶಮ್ಯಾಂ ಏಕಾದಶ್ಯಾಂ ದ್ವಾದಶ್ಯಾಂ ತ್ರಯೋದಶ್ಯಾಂ ಚತುರ್ದಶ್ಯಾಂ'.split(' ');
const NK='ಅಶ್ವಿನೀ ಭರಣೀ ಕೃತ್ತಿಕಾ ರೋಹಿಣೀ ಮೃಗಶಿರಾ ಆರ್ದ್ರಾ ಪುನರ್ವಸು ಪುಷ್ಯ ಆಶ್ಲೇಷಾ ಮಘಾ ಪೂರ್ವಫಲ್ಗುನೀ ಉತ್ತರಫಲ್ಗುನೀ ಹಸ್ತ ಚಿತ್ರಾ ಸ್ವಾತೀ ವಿಶಾಖಾ ಅನೂರಾಧಾ ಜ್ಯೇಷ್ಠಾ ಮೂಲಾ ಪೂರ್ವಾಷಾಢಾ ಉತ್ತರಾಷಾಢಾ ಶ್ರವಣ ಧನಿಷ್ಠಾ ಶತಭಿಷಙ್ ಪೂರ್ವಾಭಾದ್ರಾ ಉತ್ತರಾಭಾದ್ರಾ ರೇವತೀ'.split(' ');
const tn=i=>i===14?'ಪೂರ್ಣಿಮಾಯಾಂ':i===29?'ಅಮಾವಾಸ್ಯಾಯಾಂ':TI[i%15];
const clock=(t,p,D)=>new Intl.DateTimeFormat('en-US',{timeZone:p.tz,hour:'numeric',minute:'2-digit'}).format(t).replace(/\u202f/g,' ')+(A.local(t,p).day!==D.d?' next day':'');
/* the same words all through the time, or each with its time */
const alt=(sp,f,D)=>{const w=sp.map(s=>f(s[0],s[1])),g=[];w.forEach((x,i)=>g.length&&g.at(-1)[0]===x?g.at(-1)[1]=sp[i]:g.push([x,sp[i],sp[i][1]]));
  const hl=x=>`<b class="hl">${x}</b>`;
  return g.length===1?hl(g[0][0]):`<span class="alt">${g.map(([x,s],i)=>`<span><i>${i?'after '+clock(g[i-1][1][2],D.p,D):'until '+clock(s[2],D.p,D)}</i> ${hl(x)}</span>`).join('')}</span>`};
/* the day's part, for the time from a to b; `end` is what is vowed */
const words=(D,a,b,end,sm)=>{const T=A.spans(A.tithi,30,a,b),N=A.spans(A.nak,27,a,b),s=sm||D.saura,ys=Y[A.year(D,'solar')],yl=Y[A.year(D,'lunar')];
  const lm=(i,t)=>{const x=A.lunar(t+6e4);return(x.extra?'ಅಧಿಕ':'')+LM[x.m-1]};
  return `ಶ್ರೀ<b class="hl">${ys}</b>ನಾಮಸಂವತ್ಸರೇ${yl!==ys?` (ಚಾಂದ್ರಮಾನೇನ <b class="hl">${yl}</b>ನಾಮಸಂವತ್ಸರೇ)`:''}, <b class="hl">${s>=4&&s<=9?'ದಕ್ಷಿಣಾಯನೇ':'ಉತ್ತರಾಯಣೇ'}</b>, <b class="hl">${RT[Math.floor((s-1)/2)]}</b>, ಸೌರಮಾನೇನ <b class="hl">${SM[s-1]}ಮಾಸೇ</b>, ಚಾಂದ್ರಮಾನೇನ ${alt(T,(i,t)=>lm(i,t)+'ಮಾಸೇ',D)}, ${alt(T,i=>i<15?'ಶುಕ್ಲಪಕ್ಷೇ':'ಕೃಷ್ಣಪಕ್ಷೇ',D)}, ${alt(T,tn,D)} ಪುಣ್ಯತಿಥೌ, <b class="hl">${VS[D.wd]}</b>ವಾಸರಯುಕ್ತಾಯಾಂ, ${alt(N,i=>NK[i],D)} ನಕ್ಷತ್ರಯುಕ್ತಾಯಾಂ, ಪುಣ್ಯನಕ್ಷತ್ರ, ಪುಣ್ಯಯೋಗ, ಪುಣ್ಯಕರಣ, ವಿಷ್ಣುನಕ್ಷತ್ರ ವಿಷ್ಣುಯೋಗ ವಿಷ್ಣುಕರಣ ಏವಂಗುಣ ವಿಶೇಷಣ ವಿಶಿಷ್ಟಾಯಾಂ, ಅಸ್ಯಾಂ ${alt(T,tn,D)} ಪುಣ್ಯತಿಥೌ, ಶ್ರೀಭಗವದಾಜ್ಞಯಾ ಶ್ರೀಮನ್ನಾರಾಯಣಪ್ರೀತ್ಯರ್ಥಂ, ${end}`};

/* tarpana days: [id, English, Kannada, rules, what is vowed]. $ = after the names of the ancestors */
const RV='ಶ್ರಾದ್ಧಪ್ರತಿನಿಧಿ ತಿಲತರ್ಪಣಂ ಅದ್ಯ ಕರಿಷ್ಯೇ';
const SN=['Mesha (Chithirai)','Vrishabha (Vaikasi)','Mithuna (Aani)','Kataka (Aadi), start of Dakshinayana','Simha (Avani)','Kanya (Purattasi)','Tula (Aippasi)','Vrischika (Karthikai)','Dhanus (Margazhi)','Makara (Thai), start of Uttarayana','Kumbha (Maasi)','Meena (Panguni)'];
const SK='ಮೇಷ ವೃಷಭ ಮಿಥುನ ಕಟಕ ಸಿಂಹ ಕನ್ಯಾ ತುಲಾ ವೃಶ್ಚಿಕ ಚಾಪ ಮಕರ ಕುಂಭ ಮೀನ'.split(' ');
const TARP=[['darsha','Amavasya (darsha shraddham)','ದರ್ಶ ಶ್ರಾದ್ಧ',['amavasya'],()=>'ದರ್ಶಶ್ರಾದ್ಧಂ ತಿಲತರ್ಪಣರೂಪೇಣ ಕರಿಷ್ಯೇ'],
 ['sankramana','Sankramana, the sun enters a new sign','ಸಂಕ್ರಮಣ',SN.map((_,i)=>'sankr '+(i+1)),D=>sign(D)===10?'ಉತ್ತರಾಯಣಪುಣ್ಯಕಾಲೇ ಮಕರಸಂಕ್ರಮಣಶ್ರಾದ್ಧಂ ತಿಲತರ್ಪಣರೂಪೇಣ ಕರಿಷ್ಯೇ':sign(D)===4?'ದಕ್ಷಿಣಾಯನಪುಣ್ಯಕಾಲೇ ಕಟಕಸಂಕ್ರಮಣಪುಣ್ಯಕಾಲಶ್ರಾದ್ಧಂ ತಿಲತರ್ಪಣರೂಪೇಣ ಕರಿಷ್ಯೇ':SK[sign(D)-1]+'ಸಂಕ್ರಮಣಪುಣ್ಯಕಾಲೇ '+SK[sign(D)-1]+'ಸಂಕ್ರಮಣಶ್ರಾದ್ಧಂ ತಿಲತರ್ಪಣರೂಪೇಣ ಕರಿಷ್ಯೇ'],
 ['mahalaya','Mahalaya, in the dark half of Bhadrapada','ಮಹಾಲಯ',['mahapaksha'],D=>{const n=nk(D.apar),t=mahaTithi(D);return(D.saura===6?'ಕನ್ಯಾಗತೇ ಸವಿತರಿ ':'')+'ಆಷಾಢ್ಯಾದಿಪಂಚಮಹಾಪರಪಕ್ಷೇ '+(n===2?'ಮಹಾಭರಣೀಪುಣ್ಯಕಾಲೇ ':t===22?'ಮಧ್ಯಾಷ್ಟಮೀಪುಣ್ಯಕಾಲೇ ':t===27&&n===10?'ಗಜಚ್ಛಾಯಾಪುಣ್ಯಕಾಲೇ ':t===29?'ಮಹಾಲಯಾಮಾವಾಸ್ಯಾಪುಣ್ಯಕಾಲೇ ':'')+'ಸಕೃನ್ಮಹಾಲಯಾಖ್ಯಶ್ರಾದ್ಧಂ ತಿಲತರ್ಪಣರೂಪೇಣ ಕರಿಷ್ಯೇ'}],
 ['shraddham','Yearly shraddham at home, with homa','ಪ್ರತ್ಯಾಬ್ದಿಕ ಶ್ರಾದ್ಧ',[],()=>'ಪ್ರತ್ಯಾಬ್ದಿಕಶ್ರಾದ್ಧಂ ಕರಿಷ್ಯೇ'],
 ['ashtaka','Ashtaka, the dark eighth days of winter','ಅಷ್ಟಕಾ',['tithi 9 23 apar','tithi 10 23 apar','tithi 11 23 apar'],()=>'ಅಷ್ಟಕಾಶ್ರಾದ್ಧಂ ತಿಲತರ್ಪಣರೂಪೇಣ ಕರಿಷ್ಯೇ'],
 ['anvashtaka','Anvashtaka, the day after Ashtaka','ಅನ್ವಷ್ಟಕಾ',['next tithi 9 23 apar','next tithi 10 23 apar','next tithi 11 23 apar'],()=>'ಅನ್ವಷ್ಟಕಾಶ್ರಾದ್ಧಂ ತಿಲತರ್ಪಣರೂಪೇಣ ಕರಿಷ್ಯೇ'],
 ['surya-grahana','Solar eclipse','ಸೂರ್ಯಗ್ರಹಣ',[],()=>'ಸೂರ್ಯೋಪರಾಗಪುಣ್ಯಕಾಲೇ ಸೂರ್ಯೋಪರಾಗಶ್ರಾದ್ಧಂ ತಿಲತರ್ಪಣರೂಪೇಣ ಕರಿಷ್ಯೇ'],
 ['chandra-grahana','Lunar eclipse','ಚಂದ್ರಗ್ರಹಣ',[],()=>'ಸೋಮೋಪರಾಗಪುಣ್ಯಕಾಲೇ ಸೋಮೋಪರಾಗಶ್ರಾದ್ಧಂ ತಿಲತರ್ಪಣರೂಪೇಣ ಕರಿಷ್ಯೇ'],
 ['yugadi','Yugadi days','ಯುಗಾದಿ',['tithi 2 3 apar','tithi 6 28 apar','tithi 8 9 apar','tithi 11 30 apar'],()=>'ಯುಗಾದಿಪುಣ್ಯಕಾಲ'+RV],
 ['manvadi','Manvadi days','ಮನ್ವಾದಿ',['tithi 1 3 apar','tithi 1 15 apar','tithi 3 15 apar','tithi 4 10 apar','tithi 4 15 apar','tithi 5 23 apar','tithi 6 3 apar','tithi 7 9 apar','tithi 8 12 apar','tithi 8 15 apar','tithi 10 11 apar','tithi 11 7 apar','tithi 12 15 apar','tithi 12 30 apar'],()=>'ಮನ್ವಾದಿಪುಣ್ಯಕಾಲ'+RV],
 ['vyatipata','Vyatipata yoga','ವ್ಯತೀಪಾತ',[],()=>'ವ್ಯತೀಪಾತಪುಣ್ಯಕಾಲ'+RV],
 ['vaidhriti','Vaidhriti yoga','ವೈಧೃತಿ',[],()=>'ವೈಧೃತಿಪುಣ್ಯಕಾಲ'+RV],
 ['pareheni-pitru','Day after the father\'s yearly shraddham','ಪರೇಹನಿ, ಪಿತೃ',[],()=>'ಪೂರ್ವೇದ್ಯುಃ ಕೃತಪ್ರತ್ಯಾಬ್ದಿಕಶ್ರಾದ್ಧಾಂಗಂ ಅದ್ಯ ಪರೇಽಹನಿತರ್ಪಣಂ ಕರಿಷ್ಯೇ'],
 ['pareheni-matru','Day after the mother\'s yearly shraddham','ಪರೇಹನಿ, ಮಾತೃ',[],()=>'ಪೂರ್ವೇದ್ಯುಃ ಕೃತಪ್ರತ್ಯಾಬ್ದಿಕಶ್ರಾದ್ಧಾಂಗಂ ಅದ್ಯ ಪರೇಽಹನಿತರ್ಪಣಂ ಕರಿಷ್ಯೇ']];
const TE='Prathama Dvitiya Tritiya Chaturthi Panchami Shashthi Saptami Ashtami Navami Dashami Ekadashi Dvadashi Trayodashi Chaturdashi'.split(' '),tname=t=>t===14?'Purnima':t===29?'Amavasya':TE[t%15];
const mahaName=D=>{const t=mahaTithi(D),n=nk(D.apar);return n===2?'Mahabharani':t===22?'Madhyashtami':t===27&&n===10?'Gajacchaya':t===29?'amavasya':tname(t)};
/* the tarpana days of the coming year in order: [day, id, name]; where an amavasya and a sankramana meet, the sankramana is done */
const tarpDays=(ids,from,p)=>{const o=[];for(const[id,en,,rules]of TARP)if(ids.includes(id))for(const r of rules)for(const D of dates(r,from,p))o.push([D,id,id==='sankramana'?'Sankramana: '+SN[sign(D)-1]:id==='darsha'?'Amavasya':id==='mahalaya'?'Mahalaya: '+mahaName(D):en.split(',')[0]]);
  return o.sort((a,b)=>a[0].t0-b[0].t0).filter((x,i,L)=>!(x[1]==='darsha'&&L.some(y=>/sankramana|mahalaya/.test(y[1])&&y[0].t0===x[0].t0)))};
/* the azhvars and acharyas: name, Kannada, solar month, star, their work */
const STARS=[['Poigai Azhvar','ಪೊಯ್ಗೈ ಆಳ್ವಾರ್',7,22,'mudhal-thiruvandhaadhi'],['Bhoothathazhvar','ಭೂತತ್ತಾಳ್ವಾರ್',7,23,'irandaam-thiruvandhaadhi'],['Peyazhvar','ಪೇಯಾಳ್ವಾರ್',7,24,'moonraam-thiruvandhaadhi'],['Pillai Lokacharya','ಪಿಳ್ಳೈ ಲೋಕಾಚಾರ್ಯ',7,22,''],['Manavala Mamunigal','ಮಣವಾಳ ಮಾಮುನಿಗಳ್',7,19,'yatiraajavimshati'],['Thirumangai Azhvar','ತಿರುಮಂಗೈ ಆಳ್ವಾರ್',8,3,'periya-thirumozhi'],['Thiruppaan Azhvar','ತಿರುಪ್ಪಾಣಾಳ್ವಾರ್',8,4,'amalanaadhipiraan'],['Thondaradippodi Azhvar','ತೊಂಡರಡಿಪ್ಪೊಡಿ ಆಳ್ವಾರ್',9,18,'thiruppalliyezhuchi'],['Thirumazhisai Azhvar','ತಿರುಮಳಿಶೈ ಆಳ್ವಾರ್',10,10,'thiruchchandha-viruththam'],['Koorathazhvan','ಕೂರತ್ತಾಳ್ವಾನ್',10,13,'sriistavam'],['Kulasekara Azhvar','ಕುಲಶೇಖರ ಆಳ್ವಾರ್',11,7,'perumaal-thirumozhi'],['Madhurakavi Azhvar','ಮಧುರಕವಿ ಆಳ್ವಾರ್',1,14,'kanninun-siruththambu'],['Ramanuja','ರಾಮಾನುಜ',1,6,'saranagati-gadyam'],['Nammazhvar','ನಮ್ಮಾಳ್ವಾರ್',2,16,'thiruvaaymozhi'],['Periyazhvar','ಪೆರಿಯಾಳ್ವಾರ್',3,15,'periyaazhvaar-thirumozhi'],['Nathamuni','ನಾಥಮುನಿ',3,17,''],['Andal','ಆಂಡಾಳ್',4,11,'tiruppaavai'],['Alavandar (Yamunacharya)','ಆಳವಂದಾರ್',4,21,'chatusloki'],['Swami Desika','ಸ್ವಾಮಿ ದೇಶಿಕ',6,22,'hayagriva-stotram']];
const show=(D,o={weekday:'short',month:'short',day:'numeric'})=>new Intl.DateTimeFormat('en-US',{timeZone:'UTC',...o}).format(Date.UTC(D.y,D.m-1,D.d));
/* ---- what the reader entered on the settings page; it stays on the device ---- */
const read=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
/* the place: the one chosen, or by the clock of the device: the listed place of its time zone, with the device's own zone (Phoenix has no summer time) */
const ZONE={in:/Kolkata|Calcutta/,up:/Los_Angeles|Vancouver|Tijuana/,um:/Denver|Phoenix|Boise|Edmonton/,uc:/Chicago|Winnipeg|Menominee|Dakota|Matamoros/,ca:/Toronto|Montreal/,us:/New_York|Detroit|Indiana|Kentucky|Louisville/,uk:/London|Dublin/,eu:/Berlin|Paris|Amsterdam|Brussels|Zurich|Vienna|Stockholm|Copenhagen|Oslo|Madrid|Rome|Prague|Warsaw|Budapest|Luxembourg/,ae:/Dubai|Muscat/,sg:/Singapore|Kuala_Lumpur/,au:/Sydney|Melbourne|Hobart|Canberra/,nz:/Auckland/};
const auto=()=>{const tz=Intl.DateTimeFormat().resolvedOptions().timeZone||'America/New_York',k=Object.keys(ZONE).find(x=>ZONE[x].test(tz));if(k)return{...A.PLACES[k],tz,key:k};
  /* a zone not listed: the middle of the zone, so only the sunrise is approximate */
  const o=A.local(Date.UTC(2026,0,15),{tz}),h=(Date.UTC(o.year,o.month-1,o.day,o.hour,o.minute)-Date.UTC(2026,0,15))/36e5;return{name:tz.split('/').pop().replace(/_/g,' ')+' (sunrise approximate)',lat:/^Australia|^Antarctica/.test(tz)?-28:22,lon:h*15,tz,key:'zone'}};
const place=()=>{const k=read('ct-place','auto'),h=k==='here'&&read('ct-here',null);return h?{...h,name:String(h.name||'My location').replace(/[<>&"]/g,''),key:'here'}:A.PLACES[k]?{...A.PLACES[k],key:k}:auto()};
/* a second place for the panchangam: a key of the list or a city; null when there is none */
const place2=()=>{const k=read('ct-place2','');return k&&typeof k==='object'&&isFinite(k.lat)&&isFinite(k.lon)&&k.tz?{...k,name:String(k.name||'Second place').replace(/[<>&"]/g,''),key:'here'}:typeof k==='string'&&Object.hasOwn(A.PLACES,k)?{...A.PLACES[k],key:k}:null};
const options=()=>{const k=read('ct-place','auto'),on=k==='here'?read('ct-here',null)?'here':'auto':A.PLACES[k]?k:'auto';
  return[['auto','Automatic: '+auto().name],...(read('ct-here',null)?[['here',String(read('ct-here',null).name||'My location')]]:[]),...Object.entries(A.PLACES).map(([i,p])=>[i,p.name])].map(([i,n])=>`<option value="${i}"${i===on?' selected':''}>${esc(n)}</option>`).join('')};
const typed=t=>t&&String(t).trim()?`<b class="typed">${esc(String(t).trim())}</b>`:'<span class="blank"></span>';
/* the names of the land in the sankalpa: those of India or America, or one's own */
const land=()=>{const l=read('ct-land',{}).use;if(l)return l;const p=place();return p.tz==='Asia/Kolkata'||p.tz==='Asia/Calcutta'?'in':/^America\/|^Pacific\/Honolulu/.test(p.tz)&&p.lat>7?'us':'own'};
const kala=t=>{const l=land(),w=read('ct-land',{});t=t.replace(/<p class="small">.*?<\/p>\s*/s,'');
  if(l==='in')return t.replace(/ \(<b>ಕ್ರೌಂಚ.*?\)/,'');
  /* America: the words of India whole, up to dakshine parshve, then those of America whole in ( ) */
  if(l==='us')return t;
  return t.replace(/<b>ಜಂಬೂ.*?ಖಂಡೇ/,()=>`${typed(w.d)===typed('')?'<b>ಜಂಬೂ</b>':typed(w.d)+' '}ದ್ವೀಪೇ ${typed(w.v)} ವರ್ಷೇ ${typed(w.k)} ಖಂಡೇ`).replace(/<b>ದಕ್ಷಿಣೇ<\/b> ಪಾರ್ಶ್ವೇ \(.*?\)/,()=>typed(w.m)+' ಪಾರ್ಶ್ವೇ')};
/* the family: gotra with the names of the ancestors (ct-pitru), the rest in ct-self */
const RA='ಮೇಷ ವೃಷಭ ಮಿಥುನ ಕಟಕ ಸಿಂಹ ಕನ್ಯಾ ತುಲಾ ವೃಶ್ಚಿಕ ಧನೂ ಮಕರ ಕುಂಭ ಮೀನ'.split(' '),RE='Mesha Vrishabha Mithuna Kataka Simha Kanya Tula Vrischika Dhanus Makara Kumbha Meena'.split(' ');
const NE='Ashwini Bharani Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha Magha Purva_Phalguni Uttara_Phalguni Hasta Chitra Swati Vishakha Anuradha Jyeshtha Mula Purva_Ashadha Uttara_Ashadha Shravana Dhanishtha Shatabhisha Purva_Bhadrapada Uttara_Bhadrapada Revati'.split(' ').map(x=>x.replace('_',' '));
/* the one or two signs a star is in */
const signs=n=>[...new Set([0,1,2,3].map(p=>Math.floor((n*4+p)/9)))];
/* the family: English, m or f, the words "of my ...", and 1 when the gotra can be another one: a married sister or daughter has her husband's */
const REL={wife:['Wife','f','ಮಮ ಧರ್ಮಪತ್ನ್ಯಾಃ'],husband:['Husband','m','ಮಮ ಭರ್ತುಃ'],son:['Son','m','ಮಮ ಪುತ್ರಸ್ಯ'],daughter:['Daughter','f','ಮಮ ಪುತ್ರ್ಯಾಃ',1],father:['Father','m','ಮಮ ಪಿತುಃ'],mother:['Mother','f','ಮಮ ಮಾತುಃ'],brother:['Brother','m','ಮಮ ಭ್ರಾತುಃ'],sister:['Sister','f','ಮಮ ಭಗಿನ್ಯಾಃ',1],
 dinlaw:['Daughter-in-law','f','ಮಮ ಸ್ನುಷಾಯಾಃ'],soninlaw:['Son-in-law','m','ಮಮ ಜಾಮಾತುಃ',1],wbrother:['Brother-in-law: wife\'s brother','m','ಮಮ ಶ್ಯಾಲಸ್ಯ',1],sishusband:['Brother-in-law: sister\'s husband','m','ಮಮ ಭಗಿನೀಪತೇಃ',1],hbrother:['Brother-in-law: husband\'s brother','m','ಮಮ ಭರ್ತೃಭ್ರಾತುಃ'],grandson:['Son\'s son','m','ಮಮ ಪೌತ್ರಸ್ಯ'],granddaughter:['Son\'s daughter','f','ಮಮ ಪೌತ್ರ್ಯಾಃ',1],dson:['Daughter\'s son','m','ಮಮ ದೌಹಿತ್ರಸ್ಯ',1],ddaughter:['Daughter\'s daughter','f','ಮಮ ದೌಹಿತ್ರ್ಯಾಃ',1],sisson:['Sister\'s son','m','ಮಮ ಭಾಗಿನೇಯಸ್ಯ',1],sisdaughter:['Sister\'s daughter','f','ಮಮ ಭಾಗಿನೇಯ್ಯಾಃ',1],
 grandfather:['Father\'s father','m','ಮಮ ಪಿತಾಮಹಸ್ಯ'],grandmother:['Father\'s mother','f','ಮಮ ಪಿತಾಮಹ್ಯಾಃ'],mfather:['Mother\'s father','m','ಮಮ ಮಾತಾಮಹಸ್ಯ',1],mmother:['Mother\'s mother','f','ಮಮ ಮಾತಾಮಹ್ಯಾಃ',1],finlaw:['Father-in-law','m','ಮಮ ಶ್ವಶುರಸ್ಯ',1],minlaw:['Mother-in-law','f','ಮಮ ಶ್ವಶ್ರ್ವಾಃ',1]};
/* gotras to choose from, [English, as it is said]: the 20 of SriPedia (ibiblio.org/sripedia/kbhtml/Gotra.html), then the others named in Wikipedia's
   lists (Pravaras) and by trsiyengar.com (Gotra & Pravaram). No list is complete, so another one can always be typed */
const GOTRA=['Agastya ಆಗಸ್ತ್ಯ|Atreya ಆತ್ರೇಯ|Badarayana ಬಾದರಾಯಣ|Bharadvaja ಭಾರದ್ವಾಜ|Gargya ಗಾರ್ಗ್ಯ|Harita ಹರಿತ|Kanva ಕಣ್ವ|Kashyapa ಕಾಶ್ಯಪ|Kaundinya ಕೌಂಡಿನ್ಯ|Kaushika ಕೌಶಿಕ|Kutsa ಕುತ್ಸ|Maudgalya ಮೌದ್ಗಲ್ಯ|Naidhruva Kashyapa ನೈಧ್ರುವಕಾಶ್ಯಪ|Parashara ಪರಾಶರ|Sankriti ಸಂಕೃತಿ|Shandilya ಶಾಂಡಿಲ್ಯ|Shatamarshana ಶಠಮರ್ಷಣ|Srivatsa ಶ್ರೀವತ್ಸ|Vadhula ವಾಧೂಲ|Vishvamitra ವಿಶ್ವಾಮಿತ್ರ','Aghamarshana ಅಘಮರ್ಷಣ|Aja ಅಜ|Angirasa ಆಂಗಿರಸ|Arshtishena ಆರ್ಷ್ಟಿಷೇಣ|Atri ಅತ್ರಿ|Bhargava ಭಾರ್ಗವ|Bida ಬಿದ|Daivarata ದೈವರಾತ|Dhananjaya ಧನಂಜಯ|Dhanvantari ಧನ್ವಂತರಿ|Galava ಗಾಲವ|Gautama ಗೌತಮ|Gavishthira ಗವಿಷ್ಠಿರ|Idhmavaha ಇಧ್ಮವಾಹ|Indrakaushika ಇಂದ್ರಕೌಶಿಕ|Jamadagni ಜಮದಗ್ನಿ|Jatukarnya ಜಾತೂಕರ್ಣ್ಯ|Kalabodhana ಕಾಲಬೋಧನ|Kamakayana ಕಾಮಕಾಯನ|Kapila ಕಪಿಲ|Kapinjala ಕಪಿಂಜಲ|Kata ಕತ|Katyayana ಕಾತ್ಯಾಯನ|Kundina Gautama ಕುಂಡಿನಗೌತಮ|Laugakshi ಲೌಗಾಕ್ಷಿ|Lohita ಲೋಹಿತ|Markandeya ಮಾರ್ಕಂಡೇಯ|Mauna Bhargava ಮೌನಭಾರ್ಗವ|Mitrayu ಮಿತ್ರಯು|Paurukutsa ಪೌರುಕುತ್ಸ|Pulaha ಪುಲಹ|Pulastya ಪುಲಸ್ತ್ಯ|Purana ಪೂರಣ|Rahugana ರಹೂಗಣ|Rathitara ರಥೀತರ|Raukshaka ರೌಕ್ಷಕ|Rebha ರೇಭ|Sambhavaha ಸಾಂಭವಾಹ|Savarna ಸಾವರ್ಣ|Shaunaka ಶೌನಕ|Somavaha ಸೋಮವಾಹ|Suryadhvaja ಸೂರ್ಯಧ್ವಜ|Upamanyu ಉಪಮನ್ಯು|Vainya ವೈನ್ಯ|Vamadeva ವಾಮದೇವ|Vasishtha ವಸಿಷ್ಠ|Vatsa ವತ್ಸ|Yajnavaha ಯಜ್ಞವಾಹ|Yaska ಯಾಸ್ಕ'].map(t=>t.split('|').map(x=>[x.slice(0,x.lastIndexOf(' ')),x.slice(x.lastIndexOf(' ')+1)]));
const gname=g=>{const x=GOTRA.flat().find(x=>x[1]===g);return x?`${x[0]} (${x[1]})`:g||''};
const gotra=x=>x.g&&x.g.trim()?x.g:(REL[x.rel]||[])[3]?'':read('ct-pitru',{}).g;
/* one person: gotra, star, sign, name and what they are to the one who vows */
const person=(x,f,rel)=>{const n=x.nk===''||x.nk==null?null:+x.nk,r=n===null?null:signs(n).length===1?signs(n)[0]:x.ra===''||x.ra==null?null:+x.ra;
  return `${typed(gotra(x))} ${f?'ಗೋತ್ರೋದ್ಭವಾಯಾಃ':'ಗೋತ್ರೋದ್ಭವಸ್ಯ'} ${n===null?'<span class="blank"></span>':`<b>${NK[n]}</b>`} ನಕ್ಷತ್ರೇ ${r===null?'<span class="blank"></span>':`<b>${RA[r]}</b>`} ರಾಶೌ ${f?'ಜಾತಾಯಾಃ':'ಜಾತಸ್ಯ'} ${x.now?typed(x.name).replace('"typed"','"typed hl"'):typed(x.name)} ${f?'ನಾಮ್ನ್ಯಾಃ':'ನಾಮಧೇಯಸ್ಯ'}${rel?' '+rel:''}`};
const self=()=>read('ct-self',{}),filled=()=>{const s=self();return !!(s.name||s.nk||(s.fam||[]).length)};
/* the names for the 41-day sankalpam (ct-sank), a list of its own: {rel,name,g,nk,ra,on}. rel: a relationship, or m or f for a man or woman who is not
   family. on 'b': named only on the star birthday. `now` are the names whose star birthday it is */
const alike=(a,b)=>String(a||'').trim().toLowerCase()===String(b||'').trim().toLowerCase();
const inFamily=(n,solo)=>{const s=self();return !!n&&(alike(s.name,n)||!solo&&(s.fam||[]).some(x=>REL[x.rel]&&alike(x.name,n)))};
/* more lists can be made (ct-sanks): {id,n: its name,L: the names,solo: 1 when the family of Settings is not said with it,wish}. The first list is ct-sank.
   Which list a pooja uses is in ct-sankuse, by page: '' the first list, '-' no names. The 41-day parayana has the first list, all others none, until one is chosen */
const LISTS=()=>[{id:'',n:'Main list',L:read('ct-sank',[])},...read('ct-sanks',[])];
const useOf=p=>{const u=read('ct-sankuse',{})[p],d=p==='parayana'?'':'-';return u==null||u!=='-'&&!LISTS().some(x=>x.id===u)?d:u};
const listOf=id=>LISTS().find(x=>x.id===id)||LISTS()[0];
const isNamed=n=>{const T=listOf(useOf('parayana'));return inFamily(n,T.solo)||(T.L||[]).some(x=>x.rel&&alike(x.name,n));}
const named=(now=[],T=listOf(useOf('parayana')))=>{const on=n=>now.some(y=>alike(y,n));return Object.assign((T.L||[]).filter(x=>x.rel&&!inFamily(x.name,T.solo)&&(x.on!=='b'||on(x.name))).map(x=>({...x,now:on(x.name)})),{on,solo:T.solo,wish:T.wish})};
/* the family one by one, then the others of the list; `but` is a name that is said elsewhere */
const people=(more,but)=>{const s=self(),on=more.on||(()=>false),ok=x=>!but||!alike(x.name,but),fam=[...(more.solo?[]:s.fam||[]).map(x=>({...x,now:on(x.name)})),...more].filter(x=>REL[x.rel]&&ok(x)),rest=more.filter(x=>!REL[x.rel]&&ok(x));
  return[fam.map(x=>', '+person(x,REL[x.rel][1]==='f',REL[x.rel][2])).join(''),rest.map(x=>', '+person(x,x.rel==='f','')).join('')+(rest.length?' ಚ':'')]};
/* the optional line for a wish: oneself, the family one by one, those of the list `more`, and the wish */
const kamya=(more=[])=>{const s=self(),f=s.sex==='f',on=more.on||(()=>false),[fam,rest]=people(more),wish=more.wish||s.wish;
  return `${person({...s,rel:'',now:on(s.name)},f,'ಮಮ')}${fam}, ${f?'ಸಕುಟುಂಬಾಯಾಃ':'ಸಕುಟುಂಬಸ್ಯ'}${rest} ಕ್ಷೇಮಸ್ಥೈರ್ಯ ವೀರ್ಯ ವಿಜಯ ಆಯುರಾರೋಗ್ಯ ಐಶ್ವರ್ಯಾಭಿವೃದ್ಧ್ಯರ್ಥಂ${(filled()||more.length)&&!wish?'':` ${typed(wish)} ಸಿದ್ಧ್ಯರ್ಥಂ ಚ`}`};
/* ---- star birthdays ---- */
/* the moon as most almanac programs have it: true longitude (largest terms) less the Lahiri ayanamsa, in stars from Ashwini */
const drik=t=>{const T=(t/864e5+2440587.5+70/86400-2451545)/36525,q=Math.PI/180,D=297.8501921+445267.1114034*T,M=357.5291092+35999.0502909*T,m=134.9633964+477198.8675055*T,F=93.272095+483202.0175233*T;let l=218.3164477+481267.88123421*T;
  for(const[k,a,b,c,d]of[[6.288774,0,0,1,0],[1.274027,2,0,-1,0],[.658314,2,0,0,0],[.213618,0,0,2,0],[-.185116,0,1,0,0],[-.114332,0,0,0,2],[.058793,2,0,-2,0],[.057066,2,-1,-1,0],[.053322,2,0,1,0],[.045758,2,-1,0,0],[-.040923,0,1,-1,0],[-.03472,1,0,0,0],[-.030383,0,1,1,0],[.015327,2,0,0,-2],[-.012528,0,0,1,2],[.01098,0,0,1,-2],[.010675,4,0,-1,0],[.010034,0,0,3,0]])l+=k*Math.sin((a*D+b*M+c*m+d*F)*q);
  return A.mod(l-23.853-1.39697*T)*27/360};
/* what a birth date and time say: star and sign by both reckonings, solar and lunar month. Before sunrise it is still the day before */
const birth=(d,time,p)=>{const[y,m,g]=d.split('-').map(Number),c=(time||'12:00').split(':').map(Number);let D=A.day(y,m,g,p);
  const u=Date.UTC(y,m-1,g,c[0],c[1]);let t=u;for(let i=0;i<2;i++){const o=A.local(t,p);t+=u-Date.UTC(o.year,o.month-1,o.day,o.hour,o.minute)}
  if(time&&t<D.up)D=A.plus(D,-1);const v=A.nak(t),k=drik(t),l=A.lunar(D.up),s=x=>Math.floor(x*4/9)%12;
  return{t,D,star:Math.floor(v),sign:s(v),star2:Math.floor(k),sign2:s(k),saura:D.saura,lunar:l.m,from:time?null:[...new Set(A.spans(A.nak,27,D.t0,A.plus(D,1).t0).map(x=>x[0]))]}};
/* the star birthdays from a day on, one a year. When the star comes twice in the month it is the second; `both` has the first too */
const birthdays=(star,kind,m,from,p,years=1)=>{const o=[],r=kind==='l'?'lstar':'star';let D=from;
  for(let i=0;i<years+1&&o.length<years;i++){const L=dates(`${r} ${m} ${star+1} last`,D,p),F=dates(`${r} ${m} ${star+1}`,D,p);
    for(const x of L)if(!o.some(y=>Math.abs(y.t0-x.t0)<200*864e5)&&o.length<years){x.first=F.find(y=>{const g=(x.t0-y.t0)/864e5;return g>20&&g<33});o.push(x)}
    D=A.plus(D,365)}return o};
const LE='Chaitra Vaishakha Jyeshtha Ashadha Shravana Bhadrapada Ashvayuja Kartika Margashirsha Pushya Magha Phalguna'.split(' ');
/* the yearly shraddham of the father (yf) or mother (ym): by the lunar month unless Settings say solar. key: where its month is kept */
const yearly=(N,w)=>{const solar=N.ycount==='s',key=w+(solar?'m':'l'),m=N[key],t=N[w+'t'];return{solar,key,m,t,months:solar?SN.map(x=>x.split(',')[0]):LE.map((x,i)=>`${x} (${LM[i]})`),rule:m&&t?`yearly ${m} ${t}${solar?'':' l'}`:''}};
const BDAY=()=>read('ct-bday',[]);
/* where a person was born: a town of cities.js as {name,lat,lon,tz}, or the key of a wide area */
const birthplace=x=>x.p?.tz?x.p:A.PLACES[x.p]||place();
/* star, sign and month of a person on the birthday list, as far as they are known. Only the name must be there. d: the whole birth date; or else
   the parts of it that are known, mo, da and y; s: star, r: rashi, bm: birth month (solar or lunar, as x.m says). What is not known is null.
   A day and month without the year still give the solar month, which moves by a day at most from year to year */
const got=v=>v===''||v==null?null:+v;
const born=x=>{const s=got(x.s),r=got(x.r),fit=(n,o)=>{const g=signs(n);return g.includes(r)?r:o!=null?o:g.length===1?g[0]:null};
  if(x.d){const b=birth(x.d,x.t,birthplace(x)),n=s===null?b.star:s;return{...b,known:true,own:n!==b.star,star:n,sign:fit(n,n===b.star?b.sign:n===b.star2?b.sign2:null),month:x.m==='l'?b.lunar:b.saura}}
  const p=place(),m=got(x.bm)??(x.mo&&x.da&&x.m!=='l'?A.day(today(p).y,+x.mo,+x.da,p).saura:null);return{known:false,own:false,star:s,sign:s===null?r:fit(s),month:m,year:got(x.y),from:[]}};
/* completed years. With the year alone it is left out for the months that can run over the new year */
const ageOn=(D,b,x)=>b.known?Math.round((D.t0-b.t)/864e5/365.2425):b.year&&!(x.m==='l'?[9,10]:[9]).includes(b.month)?D.y-b.year:null;
const nextBday=(x,years=1,from)=>{const p=place(),b=born(x),f=from||today(p);return b.star===null||b.month===null?[]:birthdays(b.star,x.m,b.month,f,p,years).map(D=>({D,b,age:ageOn(D,b,x),days:Math.round((Date.UTC(D.y,D.m-1,D.d)-Date.UTC(f.y,f.m-1,f.d))/864e5)}))};
/* the next day of a star in any month */
const nextStar=n=>{const p=place(),f=today(p);return SN.flatMap((_,i)=>dates(`star ${i+1} ${n+1}`,f,p)).sort((a,b)=>a.t0-b.t0)[0]};
/* the star birthdays of the list that fall in the days from a day on: [{n: which day, b: the entry, x: as nextBday}] */
/* the list a pooja uses: its choice on the page, and the optional line in its sankalpam. D is the day: a name said only on the star birthday comes on that day */
const use=(p,id)=>{const u=read('ct-sankuse',{});u[p]=id;try{localStorage.setItem('ct-sankuse',JSON.stringify(u))}catch{}};
const choice=(p,l='Names in the sankalpam')=>{const u=useOf(p);return`<label class="nop">${l}<select data-names="${p}">${[...(p==='parayana'?[]:[{id:'-',n:'No names'}]),...LISTS()].map(x=>`<option class="typed" value="${esc(x.id)}"${x.id===u?' selected':''}>${esc(x.n)}</option>`).join('')}</select></label>`};
const wishFor=(p,D)=>{const u=useOf(p);return u==='-'?'':kamya(named(starDays(D,1).map(x=>x.b.n),listOf(u)))};
const starDays=(from,days)=>BDAY().flatMap(b=>{try{const x=nextBday(b,1,from)[0];return x&&x.days<days?[{n:x.days+1,b,x}]:[]}catch{return[]}}).sort((a,b)=>a.n-b.n);
/* the poojas a person has planned (ct-poojas): {id,k: a kind of POOJA, 'f:' and a festival, or 'own', n and w: its own name and Sanskrit,l: the list of names ('-' none),d: its days as 2027-01-05,x: those that are done}.
   POOJA: [name, as it is said in the sankalpam, the page with the steps and what that page calls its list] */
const POOJA={aradhanam:['Aradhanam (pooja) at home','ಶ್ರೀಭಗವದಾರಾಧನಂ','utsava.html#aradhanam'],homam:['Homam at home','ಹೋಮಂ','utsava.html#homam','homam'],a108:['Archana, 108 names','ಅಷ್ಟೋತ್ತರಶತನಾಮಾರ್ಚನಂ','index.html#ashtottaram'],a1000:['Archana, 1,000 names','ಸಹಸ್ರನಾಮಾರ್ಚನಂ','read.html#vishnu-sahasranamam'],vsn:['Vishnu Sahasranama parayana','ಶ್ರೀವಿಷ್ಣುಸಹಸ್ರನಾಮಸ್ತೋತ್ರಪಾರಾಯಣಂ','read.html#vishnu-sahasranamam'],sundara:['Sundara Kandam parayana','ಶ್ರೀಮದ್ರಾಮಾಯಣಸುಂದರಕಾಂಡಪಾರಾಯಣಂ','read.html#sundarakandam'],temple:['Temple pooja','ವಿಶೇಷಪೂಜಾಂ','utsava.html#temple','temple'],special:['Special pooja','ವಿಶೇಷಪೂಜಾಂ']};
/* the common ones, each with its days: n days, or until the day before a rule, or n days of a rule; start: the rule of the first day, off days from it; part: what is read each day; src: where the days are from */
const SARGAS=L=>L.map(([a,b,x])=>[`sargas ${a} to ${b}`+(x||''),`read.html#sundarakandam/${a}`]),VPURAM='https://www.ibiblio.org/sripedia/srirangasri/archives/mar04/msg00047.html';
Object.assign(POOJA,{
 s9:['Sundara Kandam in 9 days','ಶ್ರೀಮದ್ರಾಮಾಯಣಸುಂದರಕಾಂಡನವಾಹಪಾರಾಯಣಂ','read.html#sundarakandam','',{n:9,part:SARGAS([[1,5],[6,15],[16,20],[21,26],[27,33],[34,40],[41,52],[53,60],[61,68,', then the Pattabhisheka sarga']]),src:['SriPedia, V. Sadagopan',VPURAM],note:'Often read in the nine days that end on Rama Navami.'}],
 s10:['Sundara Kandam, 7 sargas a day','ಶ್ರೀಮದ್ರಾಮಾಯಣಸುಂದರಕಾಂಡಪಾರಾಯಣಂ','read.html#sundarakandam','',{n:10,part:SARGAS([...Array(10)].map((_,i)=>[i*7+1,Math.min(68,i*7+7),i===9?', then the Pattabhisheka sarga':''])),src:['SriPedia, V. Sadagopan','https://ibiblio.org/sripedia/oppiliappan/archives/may04/msg00139.html']}],
 r9:['Whole Ramayana in 9 days','ಶ್ರೀಮದ್ರಾಮಾಯಣನವಾಹಪಾರಾಯಣಂ','index.html#ramayana','',{n:9,src:['Hindu Blog','https://www.hindu-blog.com/2023/04/navaha-parayanam-in-hindu-religion-non.html'],note:'It ends with the Pattabhisheka. The source does not say how much to read each day.'}],
 r27:['Whole Ramayana in 27 days','ಶ್ರೀಮದ್ರಾಮಾಯಣಪಾರಾಯಣಂ','index.html#ramayana','',{n:27,start:'monthstar 7',src:['Statue of Equality, the ashram of Chinna Jeeyar Swami','https://statueofequality.org/?p=51548'],note:'From one Punarvasu, the star of Sri Rama, to the next. Then comes the Pattabhisheka. That is about 20 sargas a day.'}],
 b7:['Bhagavatam in 7 days (saptaham)','ಶ್ರೀಮದ್ಭಾಗವತಸಪ್ತಾಹಪಾರಾಯಣಂ','read.html#bhagavatam-01','',{n:7,part:[['skandha 1 to 3.22','01'],['3.23 to 5.12','03/23'],['5.13 to the end of skandha 7','05/13'],['8.1 to 10.3, the birth of Krishna','08'],['10.4 to 10.54, the wedding of Rukmini','10/4'],['10.55 to 11.13','10/55'],['11.14 to the end of skandha 12','11/14']].map(([t,x])=>[t,'read.html#bhagavatam-'+x]),src:['The Indian Dharma','https://theindiandharma.org/2019/06/24/episode-14-shrimad-bhaagawatha-puraana-seven-important-parts-saptaaham'],note:'Other traditions stop at other chapters on some days.'}],
 tp:['Thiruppavai in Dhanurmasa','ಧನುರ್ಮಾಸೇ ಅರುಣೋದಯಕಾಲೇ ವಿಶೇಷಾರಾಧನಂ ಶ್ರೀವ್ರತಪ್ರಬಂಧಪಾರಾಯಣಂ ಚ','utsava.html#dhanurmasa','',{start:'sank 9',until:'sank 10',in:9,src:['Dhanurmasa, on this site, with its sources','utsava.html#dhanurmasa'],note:'Until the day before Makara Sankranti, 29 or 30 days.'}],
 ad:['Adhyayana Utsavam, 21 days','ಅಧ್ಯಯನೋತ್ಸವೇ ದಿವ್ಯಪ್ರಬಂಧಪಾರಾಯಣಂ','adhyayana.html','',{n:21,start:'dhanus-ekadashi',off:-10,src:['koyil.org','https://granthams.koyil.org/2013/11/anadhyayana-kalam-and-adhyayana-uthsavam/'],note:'Ten days before Vaikuntha Ekadashi, ten from that day, and the last day. What is recited each day is on its page.'}],
 nv:['Navaratri, 9 days','ಶರನ್ನವರಾತ್ರಮಹೋತ್ಸವೇ ಶ್ರೀಮಹಾಲಕ್ಷ್ಮೀಸಮೇತಶ್ರೀಮನ್ನಾರಾಯಣವಿಶೇಷಾರಾಧನಂ','utsava.html#navaratri','',{n:9,start:'tithi 7 1 up',src:['Navaratri, on this site, with its sources','utsava.html#navaratri'],note:'Vijayadashami is the day after. It has its own sankalpam on the same page.'}],
 pv:['Pavitrotsavam, 3 days','ಪವಿತ್ರೋತ್ಸವಾಂಗಂ ವಿಶೇಷಾರಾಧನಂ','utsava.html#temple','',{n:3,start:'ekadashi 5 1',src:['Tirumala Tirupati Devasthanams','https://tirumala.org/Pavithrotsavam.aspx'],note:'From Ekadashi in Shravana, as at Tirumala. Other temples have other days and lengths, so ask yours.'}],
 ek:['Ekadashi, both in each month','ಏಕಾದಶೀಮುಪೋಷ್ಯ ದ್ವಾದಶ್ಯಾಂ ಪಾರಣಾಂ','utsava.html#ekadashi','',{n:24,rule:'ekadashi',src:['Every Ekadashi, on this site, with its sources','utsava.html#ekadashi']}],
 sv:['Thiruvonam (Shravana) vratam, each month','ಶ್ರವಣವ್ರತಂ','','',{n:12,rule:'monthstar 22',src:['Hindu Blog','https://www.hindu-blog.com/2015/04/sravana-vratham-procedure-how-to.html'],note:'A fast like that of Ekadashi, from sunrise to the next sunrise.'}],
 sw:['Swati, Lakshmi Narasimha, each month','ಶ್ರೀಲಕ್ಷ್ಮೀನೃಸಿಂಹವಿಶೇಷಾರಾಧನಂ','utsava.html#aradhanam','',{n:12,rule:'monthstar 15',src:['Hindu Blog, on Ahobilam','https://www.hindu-blog.com/2025/01/ahobilam-narasimha-temple-swathi.html'],note:'His birth star, kept every month with a thirumanjanam at Ahobilam.'}],
 pu:['Purattasi Saturdays, Srinivasa','ಶ್ರೀನಿವಾಸವಿಶೇಷಾರಾಧನಂ','utsava.html#aradhanam','',{n:5,rule:'weekday 6 6',src:['Thanjavur Parampara','https://thanjavurparampara.com/post/2016/10/25/purattasi-shani-kizhamai-mavilaku-mavu-poojai'],note:'Four or five Saturdays. The lamp of rice flour (mavilakku) is on one of them, often the first, third or fifth. Tap the others to leave them out.'}]});
/* the first day a common pooja would begin, from a day on */
const planStart=(k,D)=>{const c=POOJA[k]?.[4];if(!c?.start||c.in&&D.saura===c.in)return D;const o=c.off||0;return dates(c.start,A.plus(D,-o),D.p).map(x=>A.plus(x,o)).find(x=>x.t0>=D.t0)||D};
/* its days from the first one; n when another number is chosen. The days of a rule end where a season ends */
const planDays=(k,D,n)=>{const c=POOJA[k]?.[4]||{},run=m=>[...Array(m)].map((_,i)=>A.plus(D,i));
 if(c.rule){const o=[];for(const x of dates(c.rule,D,D.p)){if(o.length>=(n||c.n)||o.length&&x.t0-o.at(-1).t0>45*864e5)break;o.push(x)}return o}
 if(c.until&&!n){const e=dates(c.until,A.plus(D,1),D.p)[0],m=e?Math.round((e.t0-D.t0)/864e5):30;return run(Math.min(108,m>32?30:m))}
 return run(n||c.n||1)};
/* what is read on a day of it: [words, address] */
const planPart=(x,d)=>{const c=POOJA[x.k]?.[4];if(!c)return null;
 if(x.k==='tp'){const D=A.day(...d.split('-').map(Number),place()),f=typeof FEST==='undefined'?null:FEST.find(f=>f.id==='dhanurmasa'),r=f&&now(f,D,D.p);if(!r)return null;const n=Math.min(30,r[1]);return[n===29&&A.plus(D,1).saura===10?'pasurams 29 and 30':`pasuram ${n}`,`read.html#tiruppaavai.acharya/1/${n}`]}
 return c.part?.[x.d.indexOf(d)]||null};
const poojas=()=>{const L=read('ct-poojas',[]);return Array.isArray(L)?L.filter(x=>x&&Array.isArray(x.d)&&x.d.length):[]};
const festOf=x=>typeof FEST==='undefined'||!/^f:/.test(x.k)?null:FEST.find(f=>f.id===x.k.slice(2));
const poojaName=x=>x.k==='own'?x.n||'Pooja':POOJA[x.k]?.[0]||festOf(x)?.name||'Pooja';
const isoOf=D=>`${D.y}-${String(D.m).padStart(2,'0')}-${String(D.d).padStart(2,'0')}`;
/* the planned poojas of the next days that are not done: [[days from today, its day, the pooja]] */
const poojasDue=(n=7)=>{const f=today(place()),at=(y,m,d)=>Date.UTC(y,m-1,d)/864e5;return poojas().flatMap(x=>x.d.filter(d=>!(x.x||[]).includes(d)).map(d=>[at(...d.split('-').map(Number))-at(f.y,f.m,f.d),d,x])).filter(x=>x[0]>=0&&x[0]<=n).sort((a,b)=>a[0]-b[0])};
const NAMES=[['g','Your gotra'],['f1','Father'],['f2','Father\'s father'],['f3','Father\'s grandfather'],['m1','Mother'],['m2','Father\'s mother'],['m3','Father\'s grandmother'],['m4','Father\'s great-grandmother'],['mg','Mother\'s father\'s gotra'],['a1','Mother\'s father'],['a2','His father'],['a3','His grandfather'],['b1','Mother\'s mother'],['b2','Mother\'s father\'s mother'],['b3','His grandmother'],['b4','His great-grandmother']];
/* a living mother (or her mother) is not named, so she is not asked for; the generation before takes her place */
const asked=N=>NAMES.filter(([k])=>N.ma?k!=='m1':k!=='m4').filter(([k])=>N.mm?k!=='b1':k!=='b4').filter(([k])=>!N.mf||!/^(mg|a|b)/.test(k));
/* the panchangam of a day, sunrise to the next sunrise: [name, value] for the short view and for the rest. The yoga is the sum of sun and moon in 27 parts, the karana half a tithi.
   Rahu kalam, yamagandam and gulika are one of the eight parts of the daylight, by the weekday. */
const YE='Prabhava Vibhava Shukla Pramoduta Prajotpatti Angirasa Shrimukha Bhava Yuva Dhatri Ishvara Bahudhanya Pramathi Vikrama Vrisha Chitrabhanu Svabhanu Tarana Parthiva Vyaya Sarvajit Sarvadhari Virodhi Vikriti Khara Nandana Vijaya Jaya Manmatha Durmukhi Hevilambi Vilambi Vikari Sharvari Plava Shubhakrit Shobhakrit Krodhi Vishvavasu Parabhava Plavanga Kilaka Saumya Sadharana Virodhikrit Paridhavi Pramadi Ananda Rakshasa Nala Pingala Kalayukti Siddharthi Raudri Durmati Dundubhi Rudhirodgari Raktakshi Krodhana Akshaya'.split(' ');
const YO='Vishkambha Priti Ayushman Saubhagya Shobhana Atiganda Sukarma Dhriti Shula Ganda Vriddhi Dhruva Vyaghata Harshana Vajra Siddhi Vyatipata Variyan Parigha Shiva Siddha Sadhya Shubha Shukla Brahma Indra Vaidhriti'.split(' ');
const KR='Bava Balava Kaulava Taitila Gara Vanija Vishti (Bhadra)'.match(/\w+( \(\w+\))?/g),karana=k=>k===0?'Kimstughna':k>56?['Shakuni','Chatushpada','Naga'][k-57]:KR[(k-1)%7];
const RI='Vasanta Grishma Varsha Sharad Hemanta Shishira'.split(' ');
const panchang=D=>{const c=t=>clock(t,D.p,D),run=(f,n,nm)=>{const L=A.spans(f,n,D.up,D.up2-2*6e4);return L.map((s,i)=>i<L.length-1?`<b>${nm(s[0])}</b> until ${c(s[3])}`:i?`<b>${nm(s[0])}</b>`:`<b>${nm(s[0])}</b>, all day`).join(', then ')};
  const part=L=>{const e=(D.down-D.up)/8,a=D.up+(L[D.wd]-1)*e;return`${c(a)} to ${c(a+e)}`},m=A.lunar(D.up),s=D.saura0,ys=YE[A.year(D,'solar')],yl=YE[A.year(D,'lunar')];
  return{short:[['Tithi',run(A.tithi,30,t=>(t===14||t===29?'':t<15?'Shukla ':'Krishna ')+tname(t))],['Nakshatra',run(A.nak,27,n=>NE[n])],['Sun',`rises ${c(D.up)}, sets ${c(D.down)}`],['Rahu kalam',part([8,2,7,5,6,4,3])],['Yamagandam',part([5,4,3,2,1,7,6])],['Gulika kalam',part([7,6,5,4,3,2,1])]],
   rest:[['Vara','Bhanu Indu Bhauma Saumya Guru Bhrigu Sthira'.split(' ')[D.wd]+' vara'],['Yoga',run(t=>A.mod(A.nak(t)+A.rasi(t)*2.25,27),27,i=>YO[i])],['Karana',run(t=>A.tithi(t)*2,60,karana)],
    ['Solar month',SN[s-1].split(',')[0]],['Lunar month',(m.extra?'Adhika ':'')+LE[m.m-1]+', '+(ti(D.up)<15?'bright half':'dark half')],['Season',`${RI[Math.floor((s-1)/2)]}, ${s>=4&&s<=9?'Dakshinayana':'Uttarayana'}`],['Year',ys+(yl!==ys?` (lunar: ${yl})`:'')]]}};
/* ---- what the day asks for and what to avoid: the rules and their sources are in data/achara/achara.txt ---- */
/* the morning after a fast: from sunrise or the end of Harivasara (the first quarter of Dvadashi) to the end of Dvadashi */
const parana=(F,p)=>{const N=A.plus(F,1),s=A.spans(A.tithi,30,N.up-216e6,N.up+108e6).filter(x=>(x[0]===11||x[0]===26)&&x[1]<N.down).at(-1),q=s[1]+(s[3]-s[1])/4,from=Math.max(N.up,q),c=t=>clock(t,p,N);
  return{N,from,to:s[3],late:s[3]<=N.up,short:s[3]>N.up&&s[3]-N.up<72e5,hari:q>N.up,words:s[3]<=N.up?`soon after sunrise, ${c(N.up)}. Dvadashi has ended before sunrise`:`from ${c(from)}${q>N.up?', when Harivasara ends,':''} to ${c(s[3])}, when Dvadashi ends`}};
const FULL=[12,4,8];
/* Veda study by the tithi at sunrise: why there is none on this day, or '' */
const vedaBar=D=>{const up=ti(D.up),m=month(D).m;return up===29||up===28?'Amavasya'+(up===28?' tomorrow':''):FULL.includes(m)&&(up===14||up===13)?'the full moon of '+LE[m-1]+(up===13?' tomorrow':''):''};
/* the season without the Divya Prabandham at home: from the day after Krittika of the solar Karttika (Thirukkarthigai) to the day the 4,000 begins again,
   the day after the 21 of the Adhyayana Utsavam, which is 11 days after Vaikuntha Ekadashi. null when it is over for the solar year of D; hasta: the Hasta of Makara, when some begin again */
const seasons={},season=(D,p)=>{const y=D.m<3?D.y-1:D.y,k=[A.drik,y,p.lat,p.lon,p.tz].join();return seasons[k]??=(()=>{const f=A.day(y,11,10,p),K=dates('star 8 3 prad',f,p)[0],E=K&&dates('dhanus-ekadashi',K,p)[0];return E&&{deepam:K,from:A.plus(K,1),utsava:A.plus(E,-10),to:A.plus(E,11),hasta:dates('star 10 13',f,p)[0]}})()};
/* the two kinds of study on a day, for the panchangam: [name, may it be recited, words] */
const study=(D,p)=>{const L=book(D,p),bar=vedaBar(D),up=ti(D.up),n=L.findIndex((x,i)=>i>10&&vedaBar(x)),S=season(D,p),d=x=>show(x,{weekday:'long',month:'long',day:'numeric'}),custom={0:'Prathama',7:'Ashtami',13:'Chaturdashi',14:'Purnima'}[up%15];
  const veda=bar?`No study today: ${bar}.`:`Study day.${custom?` Many leave out ${custom}.`:''} Next day without study: ${d(L[n])}.`;
  let nal='Recited.';if(S){const t=D.t0;
    if(t>=S.from.t0&&t<S.to.t0)nal=`Not recited at home until ${d(S.to)}.${D.saura===9?' Thiruppavai and Thiruppalliyezhuchi are, in Margazhi.':''}${t>=S.utsava.t0?` Day ${Math.round((t-S.utsava.t0)/864e5)+1} of the Adhyayana Utsavam.`:''}`;
    else if(t>=S.to.t0&&S.hasta&&t<S.hasta.t0)nal=`Recited${t===S.to.t0?' again from today':' again'}. Some homes wait until ${d(S.hasta)}, the Hasta of the month of Thai.`;
    else if(t<S.from.t0&&S.from.t0-t<30*864e5)nal=`Recited. It stops at home from ${d(S.from)}, the day after Thirukkarthigai.`}
  return[['Veda',!bar,veda],['Nalayiram',!/^Not/.test(nal),nal]]};
/* [kind, words, 1 = also on the main page] */
const practice=(D,p)=>{const L=book(D,p),i=10,o=[],up=ti(D.up),n=nk(D.up),fast=RULES.ekadashi(L,i,[]),after=RULES.ekadashi(L,i-1,[]),tarp=tarpDays(['darsha','sankramana','mahalaya'],D,p)[0],T=tarp&&tarp[0].t0===D.t0?tarp[2]:'';
  if(fast)o.push(['Ekadashi','The day of the fast. Break it tomorrow '+parana(D,p).words+'.',1]);
  if(after){const x=parana(L[i-1],p);o.push(['Dvadashi',`Break the fast ${x.words}.${x.short?' It is a short Dvadashi: do the rites early.':''}${T?' Do the tarpanam first.':''}`,1])}
  if(T)o.push(['Tarpanam',T.replace(/^\w/,c=>c.toUpperCase())+'.',1]);
  const h=x=>nk(x.up+1728e4);if(h(D)===22&&h(L[i-1])!==22||h(D)===21&&h(L[i+1])===23)o.push(['Shravana','Vratam, where the family keeps it.',1]);
  const day=['','','Tuesday','','','Friday',''][D.wd],dv=up===11||up===26,tu=[day,dv&&'Dvadashi',(up===29||T==='Amavasya')&&'Amavasya',/^Sank/.test(T)&&'the first day of a solar month'].filter(Boolean);
  o.push(['Tulasi',tu.length?`Do not pluck it today: ${tu.join(', ')}.`:'May be plucked today, in the morning after sunrise.',tu.length?1:0]);
  const w={5:'Shashthi',7:'Ashtami',10:'Ekadashi',11:'Dvadashi',13:'Chaturdashi',14:'Purnima'}[up%15]||(up===29?'Amavasya':''),hc=[D.wd===2?'Tuesday':D.wd===6?'Saturday':D.wd===5?'Friday':'',up===29?'Amavasya':up===14?'Purnima':w,fast&&w!=='Ekadashi'&&'a fasting day',n===2?'Bharani':n===3?'Krittika':'',T&&'a tarpanam day'].filter(Boolean);
  o.push(['Haircut',hc.length?`Not today: ${hc.join(', ')}.`:D.wd===1||D.wd===3?'A good day for it.':'Allowed, but Monday and Wednesday are better.',hc.length?1:0]);
  const ec=vedaBar(D);
  o.push(['Veda',ec?`No Veda study: ${ec}.`:'No bar to study by the tithi. Not at sunset.',ec?1:0]);
  const na=study(D,p)[1];o.push(['Divya Prabandham',na[2],na[1]?0:1]);
  return o};
const fasts=(D,p,n)=>{const L=dates('ekadashi',D,p).slice(0,n);return L.map(F=>[F,parana(F,p)])};
/* what the panchangam shown is, in words */
const reck=()=>A.drik?'Drik (Thirukkanitham), the true places of the sun and moon with the Lahiri ayanamsha. Worked out by this site and checked against <a href="https://www.drikpanchang.com/" target="_blank" rel="noopener">Drik Panchang</a>.':'Vakya. Worked out by this site and fitted to a printed Vakya calendar for April 2026 to May 2027.';
/* cities by name: the list is fetched when first used, and nothing typed leaves the device */
let cities=null,asking;
const fold=t=>t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f.']/g,'').replace(/[^a-z0-9]+/g,' ').trim();
const load=()=>asking??=new Promise(ok=>{const s=document.createElement('script');s.src='assets/cities.js';s.onload=()=>{cities=CITY.rows.split('\n').map(r=>{const[n,a,z,lat,lon,o='']=r.split('|'),[st,c,ab]=CITY.areas[a].split('|');
  return{p:{name:[n,st,c].filter(Boolean).join(', '),lat:+lat,lon:+lon,tz:CITY.zones[z]},n:fold(n),o:o?o.split(',').map(fold):[],w:' '+fold([n,o,st,c,ab].join(' '))}});ok()};s.onerror=()=>{asking=undefined;s.remove();ok()};document.head.append(s)});
/* best first: the whole name, then names that begin so, then any words of name, state and land; larger towns first in each */
function find(t){const q=fold(t),f=fold(t.split(',')[0]);if(q.length<2)return[];const W=q.split(' '),R=[[],[],[],[]];
 for(const c of cities||[])if(W.every(w=>c.w.includes(' '+w)))R[c.n===f||c.o.includes(f)?0:c.n.startsWith(f)?1:c.o.some(o=>o.startsWith(f))?2:3].push(c.p);
 const wide=Object.entries(A.PLACES).filter(([,p])=>W.every(w=>(' '+fold(p.name)).includes(' '+w))).map(([k,p])=>({key:k,name:p.name+', city not known'}));
 return wide.some(x=>fold(A.PLACES[x.key].name)===q)?[...wide,...R.flat().slice(0,30)]:[...R.flat().slice(0,30),...wide]}
const towns={fold,load,find,get ready(){return!!cities},get asked(){return!!asking}};
/* the reader's own printed copy, a PDF or a picture: kept in this browser only, to open beside the page. It is not read by the site */
const odb=()=>new Promise((ok,no)=>{const r=indexedDB.open('my-panchangam',1);r.onupgradeneeded=()=>r.result.createObjectStore('f');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)});
const ostore=async(m,f)=>{const d=await odb();try{return await new Promise((ok,no)=>{const t=d.transaction('f',m),q=f(t.objectStore('f'));t.oncomplete=()=>ok(q.result);t.onerror=t.onabort=()=>no(t.error)})}finally{d.close()}};
let ourl='';const copy={get:()=>ostore('readonly',s=>s.get('copy')).catch(()=>null),put:f=>ostore('readwrite',s=>s.put({name:f.name,file:f},'copy')),del:()=>ostore('readwrite',s=>s.delete('copy')),url:f=>{if(ourl)URL.revokeObjectURL(ourl);return ourl=URL.createObjectURL(f.file)}};
return{A,study,season,place2,planStart,planDays,planPart,POOJA,poojas,poojaName,festOf,isoOf,poojasDue,practice,fasts,reck,towns,copy,panchang,mahaName,tname,tithiAt:ti,MONTHS:SN.map(x=>x.split(',')[0]),sign,now,dates,today,words,TARP,tarpDays,STARS,SN,show,clock,covers,place,options,land,kala,kamya,filled,self,signs,RE,NE,GOTRA,gname,REL,NAMES,asked,esc,typed,read,born,birthplace,yearly,nextBday,nextStar,BDAY,starDays,LISTS,useOf,listOf,use,choice,wishFor,people,named,isNamed,inFamily,NK,RA,LM,Y,SM,RT,VS,TI,drik,birth}})();
if(typeof module!=='undefined')module.exports=UT;
