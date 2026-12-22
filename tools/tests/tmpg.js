/* the Michigan Proving Ground: every route's middle line must have a drivable surface at its own height, and a car must be able to
   follow the oval at speed, the underpass, a grade and a trail without falling through or hitting anything */
(async()=>{const out={},wait=ms=>new Promise(r=>setTimeout(r,ms)),go=async k=>{typeof k==="string"?setMap(k):resetCar(k);for(let i=0;i<400;i++){await wait(100);mpgTick();mpgHold();if((typeof k!=="string"&&!mpgIn(car.px,car.py)&&MPG.surf||MPG.surf&&mpgTileOk())&&!MPG.hold&&MPG.nBusy===0&&[...MPG.tiles.values()].every(t=>t.ok))return true}return false};
out.load=await go("mpg_ovalsouth");
const csv=(await (await fetch("tools/tests/mpg_lines.json")).json());let n=0,bad=[],worst=0;
for(const [nm,pts] of csv)for(let i=0;i<pts.length;i++){const [X,Y,Z]=pts[i];GREF=MPG.z+Y+0.4;const g=mpgGround(MPG.cx+X,MPG.cy-Z),d=g.h-MPG.z-Y;n++;worst=Math.max(worst,Math.abs(d));if(Math.abs(d)>0.25||g.kind==="grass")bad.push(nm+"@"+i+" "+d.toFixed(2)+" "+g.kind)}
out.route={n,bad:bad.length,first:bad.slice(0,6),worst:+worst.toFixed(2)};
const line=nm=>csv.find(c=>c[0]===nm)[1].map(p=>[MPG.cx+p[0],MPG.cy-p[2],MPG.z+p[1]]);
const follow=async(k,nm,off,v,secs)=>{await go(k);if(!nm){let b=1e9;for(const [n_,P] of csv)for(const p of P){const d=Math.hypot(MPG.cx+p[0]-car.px,MPG.cy-p[2]-car.py,3*(MPG.z+p[1]-car.zb));if(d<b){b=d;nm=n_}}}const L=line(nm);let i=0,b=1e9;L.forEach((p,q)=>{const d=Math.hypot(p[0]-car.px,p[1]-car.py);if(d<b){b=d;i=q}});
  const nx=L[(i+1)%L.length],fw=Math.cos(Math.atan2(nx[1]-L[i][1],nx[0]-L[i][0])-car.psi)>0?1:-1;car.vx=v;st.gear="D";st.aeb=false;st.lka=false;st.power=true;st.started=true;sys.epb=false;cars=[];const h0=hits.length??hits;let zmin=1e9,zmax=-1e9,dmax=0,roll=0,fall=0,D=0,min=1e9;
  let U_=0;const N=L.length,cl=Math.hypot(L[0][0]-L[N-1][0],L[0][1]-L[N-1][1])<30,at=q=>cl?L[((q%N)+N)%N]:L[clamp(q,0,N-1)];
  for(let t=0;t<secs;t+=0.02){let g=0;while(g++<60){const a=at(i),c=at(i+fw);if(Math.hypot(c[0]-car.px,c[1]-car.py)<Math.hypot(a[0]-car.px,a[1]-car.py))i+=fw;else break}
    let j=i,ac=0;const la=8+Math.abs(car.vx)*0.45;while(ac<la&&Math.abs(j-i)<400){const a=at(j),c=at(j+fw);ac+=Math.hypot(c[0]-a[0],c[1]-a[1]);j+=fw}const a=at(j-fw),c=at(j),h=Math.atan2(c[1]-a[1],c[0]-a[0]),tx=c[0]-Math.sin(h)*off,ty=c[1]+Math.cos(h)*off;
    const Ld=Math.max(6,Math.hypot(tx-car.px,ty-car.py)),e=wrapPi(Math.atan2(ty-car.py,tx-car.px)-car.psi),rd=2*car.vx*Math.sin(e)/Ld,er=rd-(car.r||0);U_=clamp(U_-er*1.2*0.02,-1,1);inp.steerT=clamp(U_-er*0.8,-1,1);inp.thrT=clamp((v-car.vx)*0.4+0.15,0,1);inp.brkT=car.vx>v+2?0.3:0;const x0=car.px,y0=car.py;SIMSTEP(0.02);D+=Math.hypot(car.px-x0,car.py-y0);
    mpgTick();if((t*50|0)%25===0)await wait(1);
    if(!cl&&(i<=2&&fw<0||i>=N-3&&fw>0))break;const p=at(i),z=car.zb;zmin=Math.min(zmin,z);zmax=Math.max(zmax,z);roll=Math.max(roll,Math.abs(car.phi||0));const o=Math.hypot(p[0]-car.px,p[1]-car.py);dmax=Math.max(dmax,o);GREF=z;const gg=groundAt(car.px,car.py);if(Math.abs(gg.h-z)>1.2||!isFinite(z))fall++}
  return {nm,D:Math.round(D),v:+car.vx.toFixed(1),z:[+zmin.toFixed(1),+zmax.toFixed(1)],offMax:+dmax.toFixed(1),bodyRoll:+(roll*57.3).toFixed(1),fall,crashed:car.crashed,hits:(hits.length??hits)-h0,tiles:MPG.tiles.size}};
out.oval=await follow("mpg_ovalsouth","Banked oval",-3,45,60);
out.under=await follow("mpg_underpass",null,0,14,20);
out.grade=await follow("mpg_mountainascent","Main grade",-1.8,12,20);
out.trail=await follow("mpg_hiddenlake","Hidden Lake circuit",0,11,20);
/* the road in: from the county road's turnoff, and the last stretch over the join onto Fisher Road */
{const E1=EDGES.find(e=>e.mpgRd===1),E2=EDGES.find(e=>e.mpgRd===2),ln=[];for(const e of [E1,E2])for(let u=0;u<e.L-(e===E2?11:0);u+=4){const q=eAt(e,u);ln.push([q.x-MPG.cx,ez(e,u)-MPG.z,MPG.cy-q.y])}for(const q of csv.find(c=>c[0]==="Fisher Road")[1].slice(1))ln.push(q);csv.push(["in",ln]);
 let bad=0,w=0,no=0;for(let i=1;i<ln.length;i++){const a=ln[i-1],b=ln[i],d=Math.hypot(b[0]-a[0],b[2]-a[2]);if(d>0.5)w=Math.max(w,Math.abs(b[1]-a[1])/d);GREF=b[1]+MPG.z+0.4;const g=groundAt(MPG.cx+b[0],MPG.cy-b[2]);if(!/road/.test(g.kind))no++;if(Math.abs(g.h-b[1]-MPG.z)>0.15)bad++}
 let side=0,sw=0;for(let u=0;u<E2.L-20;u+=7)for(const t of [-30.2,-29.8,-9,9,29.8,30.2]){const p=ePt(E2,u,t),p2=ePt(E2,u,t*1.01);GREF=60;const d=Math.abs(groundAt(p[0],p[1]).h-groundAt(p2[0],p2[1]).h);sw=Math.max(sw,d);if(d>0.35)side++}
 out.roadLine={pts:ln.length,offRoad:no,heightOff:bad,maxGrade:+w.toFixed(3),vergeSteps:side,vergeWorst:+sw.toFixed(2)};
 const at=(e,u)=>{const q=fpt(e,1,u,laneOff(e,0));return {x:q[0],y:q[1],h:q[2],z:ez(e,u)+0.3,free:true}};
 out.roadIn=await follow(at(E1,40),"in",-1.8,22,40);out.gate=await follow(at(E2,E2.L-420),"in",-1.8,18,36)}
/* the signs: each plate box once, none on top of another; how many solid parts */
{let n=0,dup=0;const seen=new Set();for(let i=0;i<12;i++)for(let j=0;j<8;j++){const d=await (await fetch(`props/mpg/t_${i}_${j}.json`)).json();for(const b of d.bx)if(b[7]){n++;const k=b.map(v=>v.toFixed(2)).join();if(seen.has(k))dup++;seen.add(k)}}out.signs={parts:n,dup,tex:!!(MPG.tex.find(t=>t&&t===TXTX["props/mpg/signs.jpg"]||t===TXTX["props/mpg/signs_2k.jpg"])||{}).t}}
setMap("city");NAV.dest=null;navTo({name:"x",x:MPG.cx,y:MPG.cy});out.nav=NAV.dest?[NAV.dest.name,Math.round((navPoints(me())||[]).reduce((a,p,i,A)=>i?a+Math.hypot(p[0]-A[i-1][0],p[1]-A[i-1][1]):0,0))]:null;navTo(null);
let t0=performance.now();for(let i=0;i<20000;i++)groundAt(car.px+(i%7)*0.3,car.py+(i%5)*0.3);out.groundUs=+((performance.now()-t0)/20).toFixed(2);
return JSON.stringify(out,null,1)})()
