// revamp: cars standing still. Traffic runs 4 minutes downtown; for every car that has been stopped (speed under 0.05 m/s) for more than
// 3 s, how far its body moves and turns while it stays stopped. Reports the worst cases (should be ~0)
(async()=>{setTrim("camry25",true);resetCar({free:true,x:-925,y:20,h:0});st.power=true;st.started=true;st.gear="P";car.vx=0;st.aiWreck=false;cars=[];spawnTraffic(150);
  const S=new Map();let worst=[],n=0,moved=0;
  for(let k=0;k<2400;k++){SIMSTEP(0.1);
    for(const c of cars){if(c.kind!=="ai"||c.wx===undefined)continue;let r=S.get(c);
      if(c.v<0.05){if(!r||r.go){r={t:0,x:c.wx,y:c.wy,h:c.wh,z:c.wz||0,go:false,mx:0,mh:0};S.set(c,r)}r.t+=0.1;if(r.t>3){const d=Math.hypot(c.wx-r.x,c.wy-r.y),dh=Math.abs(wrapPi(c.wh-r.h));if(d>r.mx)r.mx=d;if(dh>r.mh)r.mh=dh}}
      else if(r&&!r.go){r.go=true;n++;if(r.mx>0.05||r.mh>0.02){moved++;worst.push([+r.mx.toFixed(2),+(r.mh*57.3).toFixed(1),Math.round(r.t),c.e&&c.e.name,Math.round(c.wx),Math.round(c.wy),c.jn?"jn":"",c.sepT>0?"sep":""])}}}}
  worst.sort((a,b)=>b[0]-a[0]);return `stops ${n}, moved while stopped ${moved}\n`+worst.slice(0,10).map(w=>JSON.stringify(w)).join("\n")})()
