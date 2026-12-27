/* A QR code (byte mode, level L, versions 1 to 25) as an SVG, made on the device. qr(text) gives '' when the text is too long to scan well.
   After the standard ISO/IEC 18004 */
const qr=text=>{const data=[...new TextEncoder().encode(text)],ECC=[7,10,15,20,26,18,20,24,30,18,20,24,26,30,22,24,28,30,28,28,28,28,30,30,26],BL=[1,1,1,1,1,2,2,2,2,4,4,4,4,4,6,6,6,6,7,8,8,9,9,10,12];
const align=v=>{if(v===1)return[];const n=Math.floor(v/7)+2,st=Math.ceil((v*4+4)/(n*2-2))*2,r=[6];for(let p=v*4+10;r.length<n;p-=st)r.splice(1,0,p);return r};
const raw=v=>{let r=(16*v+128)*v+64;if(v>1){const n=Math.floor(v/7)+2;r-=(25*n-10)*n-55;if(v>6)r-=36}return Math.floor(r/8)};
let v=1;for(;v<=25;v++)if(data.length+(v<10?2:3)<=raw(v)-ECC[v-1]*BL[v-1])break;if(v>25)return'';
/* the bits, filled up to the capacity */
const cap=raw(v)-ECC[v-1]*BL[v-1],bits=[],put=(x,n)=>{for(let i=n-1;i>=0;i--)bits.push(x>>>i&1)};put(4,4);put(data.length,v<10?8:16);data.forEach(b=>put(b,8));put(0,Math.min(4,cap*8-bits.length));while(bits.length%8)bits.push(0);
const code=[];for(let i=0;i<bits.length;i+=8)code.push(bits.slice(i,i+8).reduce((a,b)=>a<<1|b));for(let p=0xEC;code.length<cap;p^=0xEC^0x11)code.push(p);
/* Reed-Solomon */
const mul=(x,y)=>{let z=0;for(let i=7;i>=0;i--){z=z<<1^(z>>>7)*0x11D;z^=(y>>>i&1)*x}return z},deg=ECC[v-1],gen=Array(deg).fill(0);gen[deg-1]=1;for(let i=0,root=1;i<deg;i++,root=mul(root,2))for(let j=0;j<deg;j++){gen[j]=mul(gen[j],root);if(j+1<deg)gen[j]^=gen[j+1]}
const rem=d=>{const r=Array(deg).fill(0);for(const b of d){const f=b^r.shift();r.push(0);gen.forEach((g,i)=>r[i]^=mul(g,f))}return r};
const nb=BL[v-1],all=raw(v),short=nb-all%nb,len=Math.floor(all/nb)-deg,D=[],E=[];for(let i=0,k=0;i<nb;i++){const d=code.slice(k,k+=len+(i<short?0:1));D.push(d);E.push(rem(d))}
const out=[];for(let i=0;i<=len;i++)for(const d of D)if(i<d.length)out.push(d[i]);for(let i=0;i<deg;i++)for(const e of E)out.push(e[i]);
/* the modules: M holds dark or light, F what is part of the frame */
const n=v*4+17,M=[...Array(n)].map(()=>Array(n).fill(0)),F=M.map(r=>r.slice()),set=(x,y,d)=>{if(x>=0&&y>=0&&x<n&&y<n){M[y][x]=+d;F[y][x]=1}};
for(let i=0;i<n;i++){set(6,i,i%2===0);set(i,6,i%2===0)}
for(const[cx,cy]of[[3,3],[n-4,3],[3,n-4]])for(let y=-4;y<=4;y++)for(let x=-4;x<=4;x++){const d=Math.max(Math.abs(x),Math.abs(y));set(cx+x,cy+y,d!==2&&d!==4)}
const P=align(v),L=P.length-1;P.forEach((a,i)=>P.forEach((b,j)=>{if(!(i===0&&j===0||i===0&&j===L||i===L&&j===0))for(let y=-2;y<=2;y++)for(let x=-2;x<=2;x++)set(a+x,b+y,Math.max(Math.abs(x),Math.abs(y))!==1)}));
const format=m=>{const d=1<<3|m;let r=d;for(let i=0;i<10;i++)r=r<<1^(r>>>9)*0x537;const b=(d<<10|r)^0x5412,g=i=>b>>>i&1;for(let i=0;i<=5;i++)set(8,i,g(i));set(8,7,g(6));set(8,8,g(7));set(7,8,g(8));for(let i=9;i<15;i++)set(14-i,8,g(i));for(let i=0;i<8;i++)set(n-1-i,8,g(i));for(let i=8;i<15;i++)set(8,n-15+i,g(i));set(8,n-8,1)};format(0);
if(v>6){let r=v;for(let i=0;i<12;i++)r=r<<1^(r>>>11)*0x1F25;const b=v<<12|r;for(let i=0;i<18;i++){const a=n-11+i%3,c=Math.floor(i/3);set(a,c,b>>>i&1);set(c,a,b>>>i&1)}}
let i=0;for(let r=n-1;r>=1;r-=2){if(r===6)r=5;for(let k=0;k<n;k++)for(let j=0;j<2;j++){const x=r-j,y=(r+1&2)===0?n-1-k:k;if(!F[y][x]&&i<out.length*8){M[y][x]=out[i>>>3]>>>7-(i&7)&1;i++}}}
/* the mask that leaves the fewest long runs and blocks */
const MASK=[(x,y)=>(x+y)%2,(x,y)=>y%2,x=>x%3,(x,y)=>(x+y)%3,(x,y)=>(Math.floor(x/3)+Math.floor(y/2))%2,(x,y)=>x*y%2+x*y%3,(x,y)=>(x*y%2+x*y%3)%2,(x,y)=>((x+y)%2+x*y%3)%2];
const flip=m=>{for(let y=0;y<n;y++)for(let x=0;x<n;x++)if(!F[y][x]&&MASK[m](x,y)===0)M[y][x]^=1};
const cost=()=>{let c=0,dark=0;for(let a=0;a<n;a++)for(const g of[b=>M[a][b],b=>M[b][a]]){let run=0,was=-1;for(let b=0;b<n;b++){if(g(b)===was){if(++run===5)c+=3;else if(run>5)c++}else{run=1;was=g(b)}}}
for(let y=0;y<n;y++)for(let x=0;x<n;x++){dark+=M[y][x];if(x&&y&&M[y][x]===M[y][x-1]&&M[y][x]===M[y-1][x]&&M[y][x]===M[y-1][x-1])c+=3}return c+Math.floor(Math.abs(dark*20-n*n*10)/(n*n))*10};
let best=0,low=1/0;for(let m=0;m<8;m++){format(m);flip(m);const c=cost();if(c<low){low=c;best=m}flip(m)}format(best);flip(best);
let d='';for(let y=0;y<n;y++)for(let x=0;x<n;x++)if(M[y][x])d+=`M${x+4} ${y+4}h1v1h-1z`;
return`<svg viewBox="0 0 ${n+8} ${n+8}" role="img" aria-label="QR code" shape-rendering="crispEdges"><path fill="#fff" d="M0 0h${n+8}v${n+8}H0z"/><path fill="#000" d="${d}"/></svg>`};
