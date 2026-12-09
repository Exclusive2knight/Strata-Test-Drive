// passing zones (kit RURAL2P stretches, e.pz): a driver stuck behind a slow car overtakes it in the other lane and moves back in
(async()=>{const out=[];const E=EDGES.filter(e=>e.pz&&e.L>1200);out.push("passing-zone edges "+E.length);if(!E.length)return out;
  const e=E[0];resetCar({free:true,x:WORLD.x0+50,y:WORLD.y0+50,h:0});st.power=true;st.started=true;st.gear="P";car.vx=0;cars=[];
  const slow=newCar(e,1,200,0),fast=newCar(e,1,150,0);slow.vf=0.35;slow.v0=e.lim/2.237*0.35;slow.v=slow.v0;fast.pers={k:"normal"};cars.push(slow,fast);
  let passed=false,minD=1e9,outT=0;
  for(let k=0;k<500;k++){SIMSTEP(0.1);if(fast.e!==e||slow.e!==e)break;const d=Math.hypot(fast.wx-slow.wx,fast.wy-slow.wy);minD=Math.min(minD,d);if(d<6&&out.length<12)out.push([k,d.toFixed(1),(fast.s-slow.s).toFixed(1),fast.off.toFixed(2),slow.off.toFixed(2),fast.offT.toFixed(2),!!fast.ovt,fast.v.toFixed(1),slow.v.toFixed(1)].join(" "));if(fast.ovt)outT+=0.1;if(fast.s>slow.s+12&&!fast.ovt&&Math.abs(fast.off-slow.off)<1){passed=true;break}}
  out.push(`passed ${passed} after pulling out ${outT.toFixed(1)} s, closest ${minD.toFixed(1)} m, fast at ${fast.s|0} slow at ${slow.s|0}, lim ${e.lim}`);
  // with an oncoming car close, nobody pulls out
  cars=[];const s2=newCar(e,1,200,0),f2=newCar(e,1,150,0),on=newCar(e,-1,e.L-420,0);s2.vf=0.35;s2.v0=e.lim/2.237*0.35;s2.v=s2.v0;f2.pers={k:"normal"};cars.push(s2,f2,on);let early=false;
  for(let k=0;k<60;k++){SIMSTEP(0.1);if(f2.ovt)early=true}
  out.push("pulled out with an oncoming car 300 m away: "+early);return out})()
