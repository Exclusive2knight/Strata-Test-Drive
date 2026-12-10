/* revamp: kit road pieces overlapping each other: every placed piece's driving surface (faces pointing up, at its height) rasterised at 1 m;
   a cell covered by two pieces less than 2 m apart in height that aren't the same stretch of road is an overlap. Pairs over 6 cells are listed */
(async()=>{const out=[];const J=await kitGet("kitmap_pieces.json"),LAY=KITMAP;const RS=1,R=new Map();let i=-1;const PZ=[];
for(const [name,x,y,h,z0] of LAY.place){i++;const d=kitShape(J,name);if(!d)continue;const c=Math.cos(h*Math.PI/180),sn=Math.sin(h*Math.PI/180),p=d.p,W=[];
  for(let k=0;k<p.length;k+=3){const ex=p[k]/100,ny=-p[k+2]/100;W.push([x+ex*c+ny*sn,y-ex*sn+ny*c,p[k+1]/100+(z0||0)])}
  const I=d.i||d.I;for(let t=0;t<I.length;t+=3){const A=W[I[t]],B=W[I[t+1]],C=W[I[t+2]];
    const ux=B[0]-A[0],uy=B[1]-A[1],uz=B[2]-A[2],vx=C[0]-A[0],vy=C[1]-A[1],vz=C[2]-A[2],nz=ux*vy-uy*vx,nl=Math.hypot(uy*vz-uz*vy,uz*vx-ux*vz,nz);if(nl<1e-6||Math.abs(nz)/nl<0.85)continue;   /* faces pointing up only */
    const x0=Math.min(A[0],B[0],C[0]),x1=Math.max(A[0],B[0],C[0]),y0=Math.min(A[1],B[1],C[1]),y1=Math.max(A[1],B[1],C[1]);if((x1-x0)*(y1-y0)>20000)continue;const zc=(A[2]+B[2]+C[2])/3;
    const s=(P,Q,X)=>(Q[0]-P[0])*(X[1]-P[1])-(Q[1]-P[1])*(X[0]-P[0]);
    for(let gx=Math.floor(x0/RS);gx<=Math.floor(x1/RS);gx++)for(let gy=Math.floor(y0/RS);gy<=Math.floor(y1/RS);gy++){const X=[(gx+0.5)*RS,(gy+0.5)*RS],a=s(A,B,X),b=s(B,C,X),cc=s(C,A,X);if(!((a>=0&&b>=0&&cc>=0)||(a<=0&&b<=0&&cc<=0)))continue;
      const k=gx+","+gy;let L=R.get(k);if(!L){L=[];R.set(k,L)}if(!L.some(q=>q[0]===i))L.push([i,zc])}}}
/* pieces joined end to end share their seam; also skip pairs whose connectors touch (neighbours) */
const PL=LAY.place;const near=(a,b)=>Math.hypot(PL[a][1]-PL[b][1],PL[a][2]-PL[b][2]);const pairs=new Map();
for(const [k,L] of R){if(L.length<2)continue;for(let a=0;a<L.length;a++)for(let b=a+1;b<L.length;b++){if(Math.abs(L[a][1]-L[b][1])>2)continue;const p=L[a][0]<L[b][0]?L[a][0]+"|"+L[b][0]:L[b][0]+"|"+L[a][0];const o=pairs.get(p)||{n:0,k};o.n++;pairs.set(p,o)}}
const J2=new Set();for(const jn of (LAY.joints||[])){if(Array.isArray(jn)&&typeof jn[0]==="number"&&typeof jn[2]==="number")J2.add(Math.min(jn[0],jn[2])+"|"+Math.max(jn[0],jn[2]))}
const L=[...pairs.entries()].filter(([p,o])=>o.n>6).map(([p,o])=>{const [a,b]=p.split("|").map(Number);return {a,b,n:o.n,k:o.k,j:J2.has(p)}}).sort((x,y)=>y.n-x.n);
out.push(`kit cells ${R.size}, piece pairs sharing >6 m2 of surface at one level: ${L.length} (joined neighbours ${L.filter(q=>q.j).length})`);
for(const q of L.filter(q=>!q.j).slice(0,50))out.push(`${q.n} m2  ${PL[q.a][0]} / ${PL[q.b][0]}  at ${q.k.split(",").map(v=>v*RS).join(",")}`);
/* the game's own roads (hand-overs, the airport's) must not run over kit paving except where they meet it at their ends */
let gh=0;const gw=new Map();for(const e of EDGES){if(e.kit||e.type==="rail"||e.type==="path"||e.n<1)continue;const hw=hwOf(e);for(let u=10;u<e.L-10;u+=2)for(let t=-hw+0.5;t<=hw-0.5;t+=1.5){const q=ePt(e,u,t),L=R.get(Math.floor(q[0]/RS)+","+Math.floor(q[1]/RS));if(L&&L.some(v=>Math.abs(v[1]-ez(e,u))<2)){gh++;const k=e.name+" "+e.type;gw.set(k,(gw.get(k)||0)+1)}}}
out.push(`game road samples on kit paving: ${gh} `+JSON.stringify([...gw.entries()].sort((a,b)=>b[1]-a[1]).slice(0,10)));
return out.join("\n")})()
