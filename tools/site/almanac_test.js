/* node tools/site/almanac_test.js: the almanac against the times in the 41-day sankalpam (tools/site/parayana.html) */
const fs=require('fs'),path=require('path'),A=require('./almanac.js');
const s=fs.readFileSync(path.join(__dirname,'parayana.html'),'utf8'),i=s.indexOf('const D=')+8;
const D=JSON.parse(s.slice(i,s.indexOf('}]}]',i)+4));
let sum={up:[],tithi:[],nak:[]};
for(const d of D){const x=new Date(d.date.replace(/^[^,]*, /,'')+' UTC'),day=A.day(x.getUTCFullYear(),x.getUTCMonth()+1,x.getUTCDate(),A.PLACES.us);
  const min=t=>{const o=A.local(t,A.PLACES.us);return o.hour*60+o.minute+o.second/60},pm=q=>{const m=q.match(/(\d+):(\d+) ([AP])M/);return(+m[1]%12)*60+ +m[2]+(m[3]==='P'?720:0)},
    diff=(a,b)=>{let e=a-b;if(e>720)e-=1440;if(e<-720)e+=1440;return e};
  const rows=d.tb.split('<tr>');sum.up.push(diff(min(day.up),pm(d.tb.match(/ಸೂರ್ಯೋದಯ ([^<]*)/)[1])));
  for(const[k,row,f,n]of[['tithi',rows[1],A.tithi,30],['nak',rows[2],A.nak,27]]){const m=row.match(/▲ (\d+:\d+ [AP]M)/)||row.match(/(\d+:\d+ [AP]M) \(/);if(m)sum[k].push(diff(min(A.next(f,n,day.up)),pm(m[1])))}}
for(const k in sum)console.log(k,sum[k].length,'days; difference in minutes: mean',(sum[k].reduce((a,b)=>a+b,0)/sum[k].length).toFixed(1),'most',Math.max(...sum[k].map(Math.abs)).toFixed(1));
if(process.argv[2]==='-v')for(const k of['tithi','nak'])console.log(k,sum[k].map(x=>x.toFixed(0)).join(' '));
/* the words of utsava.js against the same 41 printed days, letter by letter */
const U=require('./utsava.js'),US=A.PLACES.us,IN=A.PLACES.in,hl=t=>[...t.matchAll(/<b class="hl">(.*?)<\/b>/g)].map(m=>m[1]).join(' ');let off=[];
for(const d of D){const x=new Date(d.date.replace(/^[^,]*, /,'')+' UTC'),day=A.day(x.getUTCFullYear(),x.getUTCMonth()+1,x.getUTCDate(),US),b=d.k.at(-1).b;
  const a=hl(b.slice(0,b.indexOf('<p class="vow"'))),w=hl(U.words(day,day.up,A.plus(day,1).t0-6e4,''));if(a!==w)off.push(d.n+'\n  printed '+a+'\n  ours    '+w)}
console.log('sankalpa words:',D.length-off.length,'of',D.length,'days the same',off.join('\n'));
/* the days of T.R.S. Iyengar's chart for 2026-27 (India), with those of hindupad.com for the birth stars */
const CHART=`sank 1|Apr 14;tithi 2 3 up|Apr 20;star 1 6|Apr 22;tithi 2 14 prad|Apr 30;star 2 16|May 30;star 3 14|Jun 24;sank 4|Jul 17;sank 4 17|Aug 3;star 4 11 last|Aug 14;sankr 5|Aug 17;star 5 22|Aug 26;tithi 5 15 noon|Aug 27;next tithi 5 15 noon|Aug 28;varalakshmi|Aug 28;jayanti|Sep 4;star 5 13|Sep 13;sankr 6|Sep 17;star 6 22|Sep 22;mahabharani|Sep 29;tithi 6 23 apar|Oct 3;tithi 6 30 apar|Oct 10;tithi 7 1 up|Oct 12;tithi 7 9 up|Oct 20;tithi 7 10 up|Oct 21;tithi 7 29 aruna|Nov 8;star 7 19|Nov 13;star 8 3 prad|Nov 24;sank 9|Dec 16;dhanus-ekadashi|Dec 20;tithi 9 23 apar|Dec 31;next tithi 9 23 apar|Jan 1;dhanus-amavasya|Jan 7;sank 9 26|Jan 11;sank 10 -1|Jan 14;sank 10|Jan 15;sank 10 1|Jan 16;tithi 10 23 apar|Jan 29;tithi 11 7 aruna|Feb 13;star 11 10|Feb 21;tithi 11 23 apar|Feb 28;sank 12|Mar 15;star 12 12|Mar 22;tithi 1 1 up|Apr 7;star 1 14|Apr 30;star 3 15|Jun 25;star 3 17|Jun 27;star 7 22|Oct 20;star 7 23|Oct 21;star 7 24|Oct 22;star 8 4|Nov 25;star 9 18|Jan 4;star 10 10|Jan 24;star 10 13|Jan 27;star 11 7|Feb 18`.split(';').map(x=>x.split('|'));
/* the fortnight of Mahalaya names one eighth day, the one of the rule, at every place */
for(const p of Object.values(A.PLACES))for(let y=2025;y<2036;y++){const f=A.day(y,6,1,p),k=L=>L.map(x=>U.show(x)).join(),a=k(U.dates('tithi 6 23 apar',f,p)),b=k(U.dates('mahapaksha',f,p).filter(x=>U.TARP.find(t=>t[0]==='mahalaya')[4](x).includes('ಮಧ್ಯಾಷ್ಟಮೀ')));if(a!==b&&!U.dates('mahabharani',f,p).some(x=>k([x])===a))console.log('Madhyashtami differs',p.name,y,a,'/',b)}
/* a yearly shraddham falls on the tithi of its month, once or twice */
for(const by of['','l']){let none=0,n=0;for(const p of[US,IN])for(let m=1;m<13;m++)for(let t=1;t<31;t++){const L=U.dates(`yearly ${m} ${t} ${by}`,A.day(2026,4,1,p),p);n++;if(!L.length)none++;for(const x of L)if(!by&&x.saura!==m)console.log('wrong month',m,t)}console.log('yearly shraddham by',by?'lunar':'solar','month:',n-none,'of',n,'month and tithi pairs have a day')}
const F=A.day(2026,4,10,IN),got=r=>U.dates(r,F,IN).slice(0,1).map(x=>U.show(x,{month:'short',day:'numeric'})).join(),miss=CHART.filter(([r,w])=>got(r)!==w);
console.log('festival days:',CHART.length-miss.length,'of',CHART.length,'as printed; not:',miss.map(([r,w])=>`${r} (print ${w}, ours ${got(r)})`).join(', '));
