// revamp: AI driving quality: jumps (a car moves farther in a step than it could drive), U-turns (heading swings round while moving),
// sharp kinks (yaw rate too high for the speed: the lateral g), and where they happen. Runs round the cloverleaf and downtown.
(async()=>{const C=KITMAP.clover;setTrim("camry25",true);const at=(typeof AT!=="undefined"&&AT)||(/at=town/.test(location.search)?"town":"clover");
 if(at==="clover")resetCar({free:true,x:C.c[0]+60,y:C.c[1]+250,h:0});else resetCar({free:true,x:5.5,y:580,h:Math.PI/2});
 st.power=true;st.started=true;st.gear="P";car.vx=0;cars=[];spawnTraffic(170);
 const prev=new Map(),J=new Map(),U=new Map(),K=new Map(),F=new Map(),LAT=[];let n=0;const DT=0.1;
 const near=c=>Math.hypot(c.wx-car.px,c.wy-car.py)<400;
 const DET=[],full=c=>`${c.jn?"JN["+c.jn.mv.t+"] d"+c.jn.d.toFixed(1)+"/"+c.jn.P.L.toFixed(1)+" ":""}e${c.e&&c.e.i} dir${c.dir} s${c.s&&c.s.toFixed(1)}/${c.e&&c.e.L.toFixed(0)} off${c.off&&c.off.toFixed(2)} v${c.v.toFixed(1)} h${c.wh.toFixed(2)} @${c.wx.toFixed(1)},${c.wy.toFixed(1)} ${c.kind}${c.emv?' emv':''}${c.ovt?' ovt':''}${c.stunned>0?' stun':''}`;const tag=(c)=>(c.jn?"jn:":"")+(c.e?(c.e.name||c.e.type||"?"):"-")+(c.e&&c.e.type?"["+c.e.type+"]":"");
 for(let k=0;k<(typeof STEPS!=="undefined"?STEPS:1200);k++){SIMSTEP(DT);
  for(const c of cars){if(c.kind!=="ai"||c.wx===undefined||!near(c))continue;const p=prev.get(c);
   if(p&&p.e===c.e&&p.dir!==c.dir&&!c.jn){const m=tag(c)+" "+(c.wx|0)+","+(c.wy|0)+(c.mv?"":" (no move)");F.set(m,(F.get(m)||0)+1)}
   if(p){const d=Math.hypot(c.wx-p.x,c.wy-p.y),dh=Math.abs(wrapPi(c.wh-p.h)),v=Math.max(c.v,p.v);
    if(d>v*DT*1.6+0.6&&d<30){if(DET.length<8)DET.push("   was "+p.f+"\n   now "+full(c));const m=tag(c)+" "+(c.wx|0)+","+(c.wy|0);J.set(m,(J.get(m)||0)+1)}
    // heading accumulates: count a U-turn when the heading has swung >150 deg within 40 m of driving and the car isn't parking
    p.acc=(p.acc||0)+wrapPi(c.wh-p.h);p.dist=(p.dist||0)+d;if(p.dist>40){p.acc=0;p.dist=0}
    if(d>30){p.acc=0;p.dist=0}if(Math.abs(p.acc)>2.6&&c.v>1){const m=tag(c)+" "+(c.wx|0)+","+(c.wy|0);U.set(m,(U.get(m)||0)+1);p.acc=0;p.dist=0}
    const yr=dh/DT,lat=d>30?0:yr*c.v;if(c.v>4&&lat>6){const m=tag(c)+" "+(c.wx|0)+","+(c.wy|0)+" "+lat.toFixed(1)+"m/s2 v"+c.v.toFixed(0);K.set(m,(K.get(m)||0)+1)}
    if(c.v>4&&d<=30)LAT.push(lat);
    c._p={x:c.wx,y:c.wy,h:c.wh,v:c.v,acc:p.acc,dist:p.dist,e:c.e,dir:c.dir,f:full(c)};prev.set(c,c._p)}else prev.set(c,{x:c.wx,y:c.wy,h:c.wh,v:c.v,e:c.e,dir:c.dir,f:full(c)})}}
 LAT.sort((a,b)=>a-b);const pc=q=>LAT.length?LAT[Math.floor(LAT.length*q)].toFixed(2):"-";
 const top=M=>[...M.entries()].sort((a,b)=>b[1]-a[1]).slice(0,8).map(e=>e[0]+" x"+e[1]).join("\n   ");
 return `${at}: turn-rounds (flip to the other side) ${[...F.values()].reduce((a,b)=>a+b,0)}\n   ${top(F)}\njumps ${[...J.values()].reduce((a,b)=>a+b,0)}\n   ${top(J)}\n${DET.join("\n")}\nU-turns ${[...U.values()].reduce((a,b)=>a+b,0)}\n   ${top(U)}\nharsh yaw (>6 m/s2 lateral) ${[...K.values()].reduce((a,b)=>a+b,0)}\n   ${top(K)}\nlateral accel p50 ${pc(0.5)} p90 ${pc(0.9)} p99 ${pc(0.99)}`})()
