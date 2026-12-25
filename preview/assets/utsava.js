/* Festivals and tarpanam: on which day each falls at a place, and the day's words for its sankalpa. Uses ALM (almanac.js) and FEST
   (data/festivals/festivals.txt, put into assets/festivals.js by the build). Used by the start page and by utsava.html. */
const UT=(()=>{
const A=typeof ALM!=='undefined'?ALM:require('./almanac.js');
const ti=t=>Math.floor(A.tithi(t)),nk=t=>Math.floor(A.nak(t))+1;
/* the days from a year ahead of `from` back to ten days before it, with what the rules ask for */
const books={};
const book=(from,p)=>{const k=[from.y,from.m,from.d,p.lat,p.lon].join();return books[k]??=(()=>{const L=[];let D=A.plus(from,-10);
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
  tithi:(L,i,[m,t,at='up'])=>{m=+m;t=t-1;const D=L[i];const ok=j=>L[j]&&L[j].at[at]===t;
    if(at==='apar'?!afternoon(L,i,t):ok(i)?(at==='up'?ok(i-1):ok(i+1)):!(L[i].at[at]===t-1&&L[i+1]&&L[i+1].at[at]===t+1))return false;
    const M=monthOf(D,t);return M.m===m&&!M.extra},
  ekadashi:(L,i,[m,half])=>{for(const e of half?[half==='1'?10:25]:[10,25])if(eka(L,i,e)&&(!m||month(L[i]).m===+m&&!month(L[i]).extra))return true;return false},
  'dhanus-ekadashi':(L,i)=>L[i].saura===9&&eka(L,i,10),
  varalakshmi:(L,i)=>{if(L[i].wd!==5)return false;for(let j=i;j<i+7;j++)if(RULES.tithi(L,j,[5,15,'up']))return true;return false},
  jayanti:(L,i)=>RULES.tithi(L,i,[5,23,'prad']),
  /* a yearly shraddham: the tithi in the afternoon, in the solar month; when it misses the afternoon of both days, the day it begins */
  yearly:(L,i,[m,t])=>{const D=L[i];if(D.saura!==+m)return false;t=t-1;return afternoon(L,i,t)||ti(D.up+(D.down-D.up)*.8)===(t+29)%30&&ti(L[i+1].up+(L[i+1].down-L[i+1].up)*.6)===(t+1)%30},
  /* the fortnight of Mahalaya: the dark half of Bhadrapada by the tithi of the afternoon */
  mahapaksha:(L,i)=>{const t=L[i].at.apar;if(t<15)return false;const M=monthOf(L[i],t);return M.m===6&&!M.extra},
  amavasya:(L,i)=>afternoon(L,i,29),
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
  return g.length===1?hl(g[0][0]):`<span class="alt">${g.map(([x,s,a],i)=>`<span><i>${i?'after '+clock(a,D.p,D):'until '+clock(s[2],D.p,D)}</i> ${hl(x)}</span>`).join('')}</span>`};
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
/* the place last chosen, else the one the clock of this device is set to */
const guess=()=>{const z=Intl.DateTimeFormat().resolvedOptions().timeZone||'';return/Kolkata|Calcutta/.test(z)?'in':(Object.entries({up:/Los_Angeles|Vancouver|Tijuana/,um:/Denver|Phoenix|Boise|Edmonton/,uc:/Chicago|Winnipeg|Menominee|Dakota|Matamoros/}).find(([,r])=>r.test(z))||['us'])[0]};
return{A,mahaName,tname,tithiAt:ti,MONTHS:SN.map(x=>x.split(',')[0]),sign,now,dates,today,words,TARP,tarpDays,STARS,SN,show,clock,guess,covers}})();
if(typeof module!=='undefined')module.exports=UT;
