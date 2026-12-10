/* revamp: the road as a car feels it. 1) along every lane every 1 m: the floor under the lane must not jump more than 0.2 m between samples
   (a lip or a drop between pieces). 2) a car dropped on every ramp, bridge and raised road every 25 m, 1.5 s of physics: it must stay on it */
(async()=>{const out=[];const st1=new Map();let n=0;
for(const e of EDGES){if(e.type==="rail"||e.type==="path")continue;const nl=e.ow?e.n:e.n*2;
  for(let l=0;l<nl;l++){let prev=null;
    for(let u=2;u<e.L-2;u+=1){const mm=mAt(e,u),off=e.ow?(mm/2+(l+0.5)*LANE):(l<e.n?1:-1)*(mm/2+((l%e.n)+0.5)*LANE),z=ez(e,u),p=ePt(e,u,off);GREF=z;const g=groundAt(p[0],p[1]);n++;if(!g||Math.abs(g.h-z)>0.6){prev=null;continue}
      if(prev!==null&&Math.abs(g.h-prev)>0.2){const k=e.name+" "+e.type+" @"+Math.round(p[0]/10)*10+","+Math.round(p[1]/10)*10;const o=st1.get(k)||{c:0,d:0};o.c++;o.d=Math.max(o.d,Math.abs(g.h-prev));st1.set(k,o)}prev=g.h}}}
GREF=0;out.push(`lane samples ${n}, steps over 0.2 m in ${st1.size} spots`);[...st1.entries()].sort((a,b)=>b[1].d-a[1].d).slice(0,25).forEach(([k,o])=>out.push(`  ${k}: ${o.c} steps, worst ${o.d.toFixed(2)} m`));
/* the drop test */
let tries=0,fell=[];st.power=true;st.started=true;
for(const e of EDGES){if(!(e.type==="ramp"||e.kitZ||e.br||e.kspan))continue;if(e.type==="rail")continue;
  for(let u=12;u<e.L-12;u+=25){const z=ez(e,u),off=e.ow?(e.m/2+0.5*LANE):(e.m/2+0.5*LANE),p=ePt(e,u,off);if(e.gap&&u>e.gap[0]-5&&u<e.gap[1]+5)continue;tries++;
    resetCar({free:true,x:p[0],y:p[1],h:p[2],z:z});car.vx=0;car.vy=0;st.gear="N";
    for(let k=0;k<15;k++)SIMSTEP(0.1);const cz=car.zb??car.z??0;if(Math.abs(cz-z)>0.8||Math.hypot(car.px-p[0],car.py-p[1])>6)fell.push(`${e.name} ${e.type} @${p[0]|0},${p[1]|0} road ${z.toFixed(1)} car ${(+cz).toFixed(1)}`)}}
out.push(`dropped a car on raised roads and ramps ${tries} times: ${fell.length} didn't stay on`);fell.slice(0,25).forEach(f=>out.push("  "+f));
return out.join("\n")})()
