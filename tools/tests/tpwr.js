// power grid: every circuit out (dark traffic lights = all-way stops) for 3 minutes of traffic, then a pole knocked down and the crew's repair
(async()=>{const out=[];setTrim("camry25",true);resetCar(STARTS.city);{const M=me(),q=ePt(M.e,M.s,(hwOf(M.e)+(M.e.T.walk||0)+6)*(M.e.ow?1:-1));resetCar({free:true,x:q[0],y:q[1],h:car.psi})}
  st.power=true;st.started=true;st.gear="P";car.vx=0;cars=[];spawnTraffic(170);
  out.push("substations "+PWR.subs.length+", poles "+PWR.poles.length);
  PWR.subs.forEach((S,i)=>PWR.down.set(i,{until:(st.clock||0)+1e6,why:"test"}));
  let over=0,stuck=new Map();for(let k=0;k<1800;k++){SIMSTEP(0.1);gridTick(0.1);if(k%5===0){const A=cars.filter(c=>c.kind==="ai"&&c.wx!==undefined);for(const c of A)for(const o of A){if(o.id<=c.id||(o.wx-c.wx)**2+(o.wy-c.wy)**2>36)continue;if(Math.abs((o.wz||0)-(c.wz||0))>2)continue;if(obbSAT(c.wx,c.wy,c.wh,2.2,0.85,o.wx,o.wy,o.wh,2.2,0.85))over++}}
    for(const c of cars)if(c.kind==="ai"&&c.idle>60)stuck.set(c,(c.e&&c.e.name)+"@"+(c.wx|0)+","+(c.wy|0))}
  const dark=NODES.filter(n=>n.ctrl==="signal"&&n.sigOv==="dark").length,sig=NODES.filter(n=>n.ctrl==="signal").length;
  out.push(`all out 3 min: ${dark}/${sig} signals dark, overlaps ${over}, stuck >60s ${stuck.size} ${[...stuck.values()].slice(0,6).join(" ")}`);
  PWR.down.clear();SIMSTEP(0.1);gridTick(0.1);out.push("back on: dark "+NODES.filter(n=>n.ctrl==="signal"&&n.sigOv==="dark").length);
  const P=PWR.poles.find(p=>p.e.type==="road");gridPoleDown(P);const n0=PWR.dl.length,c0=cars.filter(c=>c.kind==="cone"&&c.inv).length,o0=gridOut(P.x,P.y);st.clock+=500;SIMSTEP(0.1);gridTick(0.1);
  out.push(`pole down at ${P.x|0},${P.y|0}: outage ${o0}, downed lines ${n0}, lane blocks ${c0}; after the crew: outage ${gridOut(P.x,P.y)}, lines ${PWR.dl.length}`);
  return out.join("\n")})()
