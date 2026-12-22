/* four minutes of the proving ground's own traffic: overlaps, stuck cars, height over the road, sudden moves */
(async()=>{const wait=ms=>new Promise(r=>setTimeout(r,ms));for(let i=0;i<80&&!MPG.net;i++)await wait(100);
setMap("mpg_infieldhandling");for(let i=0;i<400;i++){await wait(60);mpgTick();mpgHold();if(MPG.surf&&mpgTileOk()&&!MPG.hold)break}
const spots=["mpg_infieldhandling","mpg_eastbanking","mpg_operations","mpg_mountainascent"],o={runs:[]};EV.t=1e9;
for(const k of spots){setMap(k);for(let i=0;i<200;i++){await wait(60);mpgTick();mpgHold();if(mpgTileOk()&&!MPG.hold)break}
 {const M=me();const q=ePt(M.e,M.dir>0?M.s:M.L-M.s,(M.e.W+5)*-M.dir);const g=groundAt(q[0],q[1]);resetCar({free:true,x:q[0],y:q[1],h:car.psi,z:g.h+0.5})}
 st.started=true;st.power=true;st.gear="P";cars=[];TOD.t=0;let over=0,jump=0,off=0,mx=0,sum=0,ns=0,ids=new Set(),roads=new Set(),still=new Map(),stuck=0,vmax=0;const last=new Map();
 for(let t=0;t<60;t+=0.05){SIMSTEP(0.05);const A=cars.filter(c=>c.kind==="ai");mx=Math.max(mx,A.length);sum+=A.length;ns++;
  for(const c of A){ids.add(c.id);const e=c.jn?c.jn.mv.e:c.e;roads.add(e.name);vmax=Math.max(vmax,c.v);const l=last.get(c);if(l&&Math.hypot(c.wx-l[0],c.wy-l[1])>c.v*0.05+1.2)jump++;last.set(c,[c.wx,c.wy]);if(Math.round(t*20)%20===0){GREF=c.wz+0.8;const g=groundAt(c.wx,c.wy);if(e.mpg&&Math.hypot(c.wx-car.px,c.wy-car.py)<400&&(Math.abs(g.h-c.wz)>0.4||g.kind==="grass"))off++;if(c.v<0.2){still.set(c,(still.get(c)||0)+1);if(still.get(c)===30){stuck++;(o.stuckAt=o.stuckAt||[]).push(e.name+" "+(c.wx|0)+","+(c.wy|0)+(c.jn?" jn":""))}}else still.set(c,0);
    for(const d of A)if(d.id>c.id&&Math.abs(d.wx-c.wx)<6&&Math.abs(d.wy-c.wy)<6&&Math.abs(d.wz-c.wz)<2&&obbSAT(c.wx,c.wy,c.wh,2.2,0.85,d.wx,d.wy,d.wh,2.2,0.85)){over++;(o.ov=o.ov||[]).push(e.name+" "+(c.wx|0)+","+(c.wy|0))}}}}
 o.runs.push({k,max:mx,avg:+(sum/ns).toFixed(1),seen:ids.size,over,jump,off,stuck,vmax:+vmax.toFixed(1),roads:[...roads].slice(0,9)})}
if(o.ov)o.ov=o.ov.slice(0,6);return JSON.stringify(o)})()
