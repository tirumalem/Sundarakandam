/* The almanac behind the festival and tarpana dates and their sankalpa: sunrise, tithi, nakshatra, months, year.
   Tithi, nakshatra and sankranti follow the Vakya reckoning, as in the calendar used for the 41-day sankalpam (moon's equation 5 deg 1',
   sun's 2 deg 9', apparent solar time). Its few standing corrections were fitted to the 800 times printed in that calendar from April 2026 to May 2027, and
   tools/site/almanac_test.js checks it against them and against a printed Srivaishnava festival chart. Sunrise is astronomical. */
const ALM=(()=>{
const R=Math.PI/180,sin=d=>Math.sin(d*R),cos=d=>Math.cos(d*R),mod=(a,n=360)=>((a%n)+n)%n;
const PLACES={in:{name:'India',lat:12.97,lon:77.59,tz:'Asia/Kolkata'},us:{name:'US East',lat:40.5,lon:-74.45,tz:'America/New_York'},uc:{name:'US Central',lat:32.8,lon:-96.8,tz:'America/Chicago'},um:{name:'US Mountain',lat:39.7,lon:-105,tz:'America/Denver'},up:{name:'US Pacific',lat:37.4,lon:-122,tz:'America/Los_Angeles'},ca:{name:'Canada East',lat:43.65,lon:-79.4,tz:'America/Toronto'},uk:{name:'United Kingdom',lat:51.5,lon:-0.1,tz:'Europe/London'},eu:{name:'Central Europe',lat:50.1,lon:8.7,tz:'Europe/Berlin'},ae:{name:'Gulf (Dubai)',lat:25.2,lon:55.3,tz:'Asia/Dubai'},sg:{name:'Singapore, Malaysia',lat:1.35,lon:103.8,tz:'Asia/Singapore'},au:{name:'Australia East',lat:-33.9,lon:151.2,tz:'Australia/Sydney'},nz:{name:'New Zealand',lat:-36.8,lon:174.8,tz:'Pacific/Auckland'}};
const T=t=>((t/864e5+2440587.5)+70/86400-2451545)/36525;   // milliseconds UTC -> centuries
/* the true sun, for sunrise and the equation of time */
const sun=t=>{const c=T(t),M=357.52911+35999.05029*c;return mod(280.46646+36000.76983*c+(1.914602-0.004817*c)*sin(M)+0.019993*sin(2*M)+0.000289*sin(3*M)-0.00569)};
const ra=t=>{const l=sun(t);return mod(Math.atan2(cos(23.436)*sin(l),cos(l))/R)};
const eot=t=>mod(280.46646+36000.76983*T(t)-0.0057-ra(t)+180)-180;
/* the Vakya sun and moon: mean place less the equation, sidereal; days of Ujjain from the start of the Kali age */
const EP=-1132959,YR=365+279457/1080000,MO=27+4644439/14438334,CR=EP-1955880000*YR,AY=1577917828000/(4320000000-387),AM=1577917828/(57753336-488199);
const uj=t=>t/864e5+719163+75.7683/360+eot(t)/360,pos=(u,p)=>360*mod((u-CR)/p,1);
const eqs=u=>Math.asin(sin(pos(u,AY)-0.9088)*13.547/360)/R;   // the sun's equation; a twentieth of it moves the moon too
const rasi=t=>{const u=uj(t);return mod(pos(u,YR)+0.1408-eqs(u))/30};
const chandra=t=>{const u=uj(t);return mod(pos(u,MO)-0.4052-Math.asin(sin(pos(u,AM)+2.803)*31.3374/360)/R-eqs(u)*0.0495)};
/* the other reckoning, Drik (Thirukkanitham): the true sun and moon, sidereal by the Lahiri ayanamsha. The moon by the main terms of Meeus,
   Astronomical Algorithms, ch. 47: [D, M, M', F, millionths of a degree]; checked against drikpanchang.com */
const ML=[[0,0,1,0,6288774],[2,0,-1,0,1274027],[2,0,0,0,658314],[0,0,2,0,213618],[0,1,0,0,-185116],[0,0,0,2,-114332],[2,0,-2,0,58793],[2,-1,-1,0,57066],[2,0,1,0,53322],[2,-1,0,0,45758],[0,1,-1,0,-40923],[1,0,0,0,-34720],[0,1,1,0,-30383],[2,0,0,-2,15327],[0,0,1,2,-12528],[0,0,1,-2,10980],[4,0,-1,0,10675],[0,0,3,0,10034],[4,0,-2,0,8548],[2,1,-1,0,-7888],[2,1,0,0,-6766],[1,0,-1,0,-5163],[1,1,0,0,4987],[2,-1,1,0,4036],[2,0,2,0,3994],[4,0,0,0,3861],[2,0,-3,0,3665],[0,1,-2,0,-2689],[2,0,-1,2,-2602],[2,-1,-2,0,2390],[1,0,1,0,-2348],[2,-2,0,0,2236],[0,1,2,0,-2120],[0,2,0,0,-2069],[2,-2,-1,0,2048],[2,0,1,-2,-1773],[2,0,0,2,-1595],[4,-1,-1,0,1215],[0,0,2,2,-1110]];
const ayan=c=>23.85306+1.396971*c,moon=t=>{const c=T(t),d=297.8501921+445267.1114034*c-.0018819*c*c,m=357.5291092+35999.0502909*c,a=134.9633964+477198.8675055*c+.0087414*c*c,f=93.272095+483202.0175233*c-.0036539*c*c;
  return 218.3164477+481267.88123421*c-.0015786*c*c+ML.reduce((s,[D,M,A,F,k])=>s+k*sin(D*d+M*m+A*a+F*f),0)/1e6};
/* which of the two is used: the one chosen on this device */
let drik=false;const use=k=>{drik=k==='drik'};try{use(JSON.parse(localStorage.getItem('ct-panch')))}catch{}
const surya=t=>drik?mod(sun(t)-ayan(T(t)))/30:rasi(t),soma=t=>drik?mod(moon(t)-ayan(T(t))):chandra(t);
const tithi=t=>mod(soma(t)-surya(t)*30)/12,nak=t=>soma(t)*27/360;
/* local time: midnight of a date (y, m 1-12, d) at a place, in milliseconds UTC */
const off={};const local=(t,p)=>{const f=off[p.tz]??=new Intl.DateTimeFormat('en-US',{timeZone:p.tz,hourCycle:'h23',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric',second:'numeric'});
  const o={};for(const x of f.formatToParts(t))o[x.type]=+x.value;return o};
const midnight=(y,m,d,p)=>{const u=Date.UTC(y,m-1,d);let t=u;for(let i=0;i<2;i++){const o=local(t,p);t+=u-Date.UTC(o.year,o.month-1,o.day,o.hour,o.minute,o.second)}return t};
/* sunrise and sunset (upper edge, with refraction) of the day that begins at t0 */
const rise=(t0,p,dir)=>{let t=t0+12*36e5+dir*6*36e5;
  for(let i=0;i<4;i++){const dec=Math.asin(sin(23.436)*sin(sun(t)))/R,
    g=mod(280.46061837+360.98564736629*(t/864e5+2440587.5-2451545)),H=Math.acos((sin(-0.833)-sin(p.lat)*sin(dec))/(cos(p.lat)*cos(dec)))/R*dir;
    let dh=mod(H-(g+p.lon-ra(t))+180)-180;t+=dh/360.98564736629*864e5}
  return t};
/* when f (which only grows, and wraps at n) next reaches a whole number after t */
const next=(f,n,t)=>{const k=Math.floor(f(t)),at=x=>mod(f(x)-k,n);let a=t,b=t;do{a=b;b+=36e5}while(at(b)<1);
  while(b-a>1e4){const m=(a+b)/2;at(m)<1?a=m:b=m}return b};
/* the pieces of a day, sunrise to the next sunrise: [[number, from, to], ...] */
const spans=(f,n,a,b)=>{const o=[];let t=a;while(t<b){const e=next(f,n,t);o.push([Math.floor(f(t)),t,Math.min(e,b),e]);t=e+2e4}return o};
/* the lunar month at t (amanta): 1 = Chaitra; and whether it is an extra month */
const lunar=t=>{
  let a=t-tithi(t)*0.984353*864e5;for(let i=0;i<6;i++){let e=tithi(a);if(e>15)e-=30;a-=e*0.984353*864e5}
  if(a>t)a-=29.53*864e5;for(let i=0;i<6;i++){let e=tithi(a);if(e>15)e-=30;a-=e*0.984353*864e5}
  let b=a+29.53*864e5;for(let i=0;i<6;i++){let e=tithi(b);if(e>15)e-=30;b-=e*0.984353*864e5}
  const r=Math.floor(surya(a)),q=Math.floor(surya(b));return{m:(r+1)%12+1,extra:r===q,from:a,to:b}};
/* a day at a place, with the moments that decide which day a festival falls on */
const cache={};
const day=(y,m,d,p)=>{const k=[drik,y,m,d,p.lat,p.lon,p.tz].join();if(cache[k])return cache[k];const t0=midnight(y,m,d,p),n=new Date(Date.UTC(y,m-1,d+1)),t1=midnight(n.getUTCFullYear(),n.getUTCMonth()+1,n.getUTCDate(),p);
  const up=rise(t0,p,-1),down=rise(t0,p,1),up2=rise(t1,p,-1),L=down-up;
  return cache[k]={y,m,d,p,t0,up,down,up2,aruna:up-96*6e4,noon:up+L/2,apar:up+L*.7,prad:down+36*6e4,mid:(down+up2)/2,wd:new Date(Date.UTC(y,m-1,d)).getUTCDay(),
    saura:Math.floor(surya(down))+1,saura0:Math.floor(surya(up))+1}};
const plus=(D,n)=>{const x=new Date(Date.UTC(D.y,D.m-1,D.d+n));return day(x.getUTCFullYear(),x.getUTCMonth()+1,x.getUTCDate(),D.p)};
/* the year's name: number in the cycle of sixty. solar: from Mesha; lunar: from Chaitra */
const year=(D,kind)=>{const c=lunar(D.up),after=kind==='solar'?!(D.m<4||D.m===4&&D.saura===12):!(D.m<=2||D.m<=5&&c.m>=10);return mod((after?D.y:D.y-1)-1987,60)};
return{PLACES,use,get drik(){return drik},get called(){return drik?'Drik':'Vakya'},sun,tithi,nak,rasi:surya,local,midnight,rise,next,spans,lunar,day,plus,year,mod}})();
if(typeof module!=='undefined')module.exports=ALM;
