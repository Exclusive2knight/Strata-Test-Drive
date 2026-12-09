// the new gigs: line crew (restore an outage), water crew (run a main-break job), earthworks (haul buckets)
(async()=>{const out=[];setTrim("wk_bucket_m",true);await new Promise(r=>setTimeout(r,300));st.power=true;st.started=true;GIG.online=true;const tp=(x,y)=>{resetCar({free:true,x,y,h:0});car.vx=0};
  PWR.down.set(2,{until:(st.clock||0)+9999,why:"storm damage"});GIG.svc="line";GIG.offer=null;gigOffer();let O=GIG.offer;out.push("line offer: "+(O?O.stops[0].label+" $"+O.pay:"none"));let c0=ECON.cash;gigAccept();tp(O.stops[0].x,O.stops[0].y);
  for(let k=0;k<1200&&GIG.job;k++)gigTick(0.05);out.push("line done "+!GIG.job+" power back "+!gridOut(PWR.subs[2].x,PWR.subs[2].y)+" paid "+(ECON.cash-c0).toFixed(0));
  setTrim("wk_vacuum_m",true);st.power=true;st.started=true;GIG.svc="water";GIG.offer=null;gigOffer();O=GIG.offer;out.push("water offer: "+(O?O.stops[0].label+" $"+O.pay:"none"));c0=ECON.cash;gigAccept();tp(O.stops[0].x+8,O.stops[0].y+8);
  for(let k=0;k<2400&&GIG.job;k++){gigTick(0.05);ucutTick(0.05)}out.push("water done "+!GIG.job+" paid "+(ECON.cash-c0).toFixed(0)+" sites left "+UCUT.list.length);
  GIG.svc="earth";GIG.offer=null;gigOffer();O=GIG.offer;out.push("earth offer: "+(O?O.stops[0].label+" $"+O.pay:"none"));c0=ECON.cash;gigAccept();const Y=MACH.yard;tp(Y.x,Y.y-40);gigTick(0.05);Y.heap.n+=O.stops[0].n;gigTick(0.05);out.push("earth done "+!GIG.job+" paid "+(ECON.cash-c0).toFixed(0));
  return out.join("\n")})()
