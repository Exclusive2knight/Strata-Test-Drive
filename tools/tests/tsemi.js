// the Semi gig: a load from one freight terminal to the other: hook the trailer, dock it, get paid
(async()=>{const out=[];setTrim("semi_cascadia_m",true);await new Promise(r=>setTimeout(r,300));st.power=true;st.started=true;
  out.push("terminals "+FRT.list.map(T=>T.name+" "+(T.x|0)+","+(T.y|0)).join(" / "));GIG.online=true;GIG.svc="semi";GIG.offer=null;gigOffer();const O=GIG.offer;out.push("offer "+(O?O.stops.map(s=>s.label).join(" → ")+" $"+O.pay:"none"));
  const cash0=ECON.cash;gigAccept();out.push("job "+(!!GIG.job)+" parked trailer "+(!!TRL.parked));
  const S0=GIG.job.stops[0],P=TRL.parked,cx=P.ax+Math.cos(P.h)*12.8,cy=P.ay+Math.sin(P.h)*12.8;resetCar({free:true,x:cx+Math.cos(P.h)*(B+0.05),y:cy+Math.sin(P.h)*(B+0.05),h:P.h});car.vx=0;
  {const H=trlHitch(P.K),C=trlCoupler(P);out.push("hitch "+H.map(v=>v.toFixed(1))+" coupler "+C.map(v=>v.toFixed(1))+" B "+B+" psi "+car.psi.toFixed(2)+" P.h "+P.h.toFixed(2))}for(let k=0;k<30;k++){SIMSTEP(0.05);trlParkedTick(0.05);gigTick(0.05)}out.push("hooked "+!!(TRL.on&&TRL.on.semi)+" stop "+GIG.job.i);
  {const W=GIG.job.stops[1];if(W.kind==="scale"){const keep={ax:TRL.ax,ay:TRL.ay,h:TRL.h};resetCar({free:true,x:W.x,y:W.y,h:0});car.vx=0;for(let k=0;k<80&&GIG.job.i===1;k++)gigTick(0.05);out.push("weighed "+(GIG.job.lb||0)+" lb, stop "+GIG.job.i)}}
  const S1=GIG.job.stops[GIG.job.i],D=S1.T.doors[S1.door];TRL.ax=D.x+Math.cos(D.h)*3.4;TRL.ay=D.y+Math.sin(D.h)*3.4;TRL.h=D.h;const kx=TRL.ax+Math.cos(D.h)*12.8,ky=TRL.ay+Math.sin(D.h)*12.8;resetCar({free:true,x:kx+Math.cos(D.h)*(B+0.05),y:ky+Math.sin(D.h)*(B+0.05),h:D.h});car.vx=0;
  TRL.ax=D.x+Math.cos(D.h)*3.4;TRL.ay=D.y+Math.sin(D.h)*3.4;TRL.h=D.h;for(let k=0;k<40&&GIG.job;k++){gigTick(0.05)}
  out.push("done "+!GIG.job+" paid "+(ECON.cash-cash0).toFixed(2)+" trailer dropped "+!TRL.on);return out.join("\n")})()
