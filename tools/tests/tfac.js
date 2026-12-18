// revamp: the highway facilities (rest area, weigh station, toll plaza): traffic spawned round each for 2 minutes. Cars that go through,
// overlaps, stuck cars, and how far off the facility's surface anyone ends up (on its lanes a car must ride the model's pavement)
(async()=>{const out=[];setTrim("camry25",true);
 for(const F of FAC.list){const S=SITES.find(q=>q.fac===F.key);resetCar({free:true,x:F.x+Math.cos(F.a)*220,y:F.y+Math.sin(F.a)*220,h:0});st.power=true;st.started=true;st.gear="P";car.vx=0;cars=[];spawnTraffic(150);
  siteLoad(S);for(let i=0;i<200&&!S.m;i++)await new Promise(r=>setTimeout(r,50));
  const thru=new Set(),ramps=new Set();let over=0,dz=0,dzAt="",booth=0,bAt="";const stuck=new Map();
  for(let k=0;k<1200;k++){SIMSTEP(0.1);if(k%5)continue;const A=cars.filter(c=>c.kind==="ai"&&c.wx!==undefined);
   for(const c of A){const e=c.jn?c.jn.mv.e:c.e;if(e&&e.fac===F.key){if(e.site)thru.add(c);else ramps.add(c)}
    if(c.e&&c.e.fac===F.key&&c.e.site&&!c.jn){GREF=c.wz||0;const g=groundAt(c.wx,c.wy);const d=Math.abs((c.wz||0)-g.h);if(d>dz){dz=d;dzAt=`${(c.wx|0)},${(c.wy|0)} z ${(c.wz||0).toFixed(2)} ground ${g.h.toFixed(2)} ${g.kind}`}}
    if(c.e&&c.e.fac===F.key&&c.idle>40)stuck.set(c,(c.e.name)+" ("+(c.wx|0)+","+(c.wy|0)+")");
    if(F.toll){const [X,Z]=siteXZ(S,c.wx,c.wy);if(X>S.x0&&X<S.x1&&Math.abs(Z)<4){thru.add(c);const L=[-5.4,-1.8,1.8,5.4,8.4];const dm=Math.min(...L.map(l=>Math.abs(X-l)));if(dm<1.38){booth=(booth||0)+1;bAt=`${X.toFixed(2)}`}}}
    for(const o of A){if(o===c||Math.hypot(o.wx-c.wx,o.wy-c.wy)>6||c.id>o.id)continue;if(obbSAT(c.wx,c.wy,c.wh,2.2,0.85,o.wx,o.wy,o.wh,2.2,0.85)&&(c.e&&c.e.fac||o.e&&o.e.fac||F.toll&&Math.hypot(c.wx-F.x,c.wy-F.y)<200))over++}}}
  GREF=0;out.push(`${F.name}: ${ramps.size} took its ramps, ${thru.size} went through, overlaps ${over}, stuck ${stuck.size} ${[...stuck.values()].slice(0,3).join(", ")}, worst height ${dz.toFixed(2)} m (${dzAt}), model ${S.m?"loaded":"NOT loaded"}${F.toll?`, brushed a booth island ${booth} (${bAt})`:""}`)}
 return out.join("\n")})()
