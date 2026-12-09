// revamp: the cloverleaf (I-38 over M-59). Traffic spawned round it for 3 minutes: cars on its loops and outer ramps, overlaps, stuck cars,
// and how far off the ground anyone ends up (a car on a loop must ride the deck, never fall through or float)
(async()=>{const C=KITMAP.clover;setTrim("camry25",true);resetCar({free:true,x:C.c[0]+60,y:C.c[1]+250,h:0});st.power=true;st.started=true;st.gear="P";car.vx=0;cars=[];spawnTraffic(170);
let over=0,ol=new Map(),stuck=new Map(),loopCars=new Set(),outerCars=new Set(),m59=new Set(),dz=0,dzAt="";const near=c=>Math.hypot(c.wx-C.c[0],c.wy-C.c[1])<C.r+150;
for(let k=0;k<1800;k++){SIMSTEP(0.1);if(k%5)continue;const A=cars.filter(c=>c.kind==="ai"&&c.wx!==undefined);
  for(const c of A){if(!near(c))continue;if(c.e&&c.e.type==="ramp")(c.e.lim===25?loopCars:outerCars).add(c);if(c.e&&c.e.name==="M-59")m59.add(c);
    if(c.e&&!c.jn){GREF=c.wz||0;const g=groundAt(c.wx,c.wy);const d=Math.abs((c.wz||0)-g.h);if(d>dz){dz=d;dzAt=`${c.e.name} ${(c.wx|0)},${(c.wy|0)} z ${(c.wz||0).toFixed(1)} ground ${g.h.toFixed(1)}`}}
    for(const o of A){if(o===c||Math.abs((o.wz||0)-(c.wz||0))>2||Math.hypot(o.wx-c.wx,o.wy-c.wy)>6)continue;if(obbSAT(c.wx,c.wy,c.wh,2.2,0.85,o.wx,o.wy,o.wh,2.2,0.85)){over++;const nm=(c.e&&c.e.name)+"/"+(o.e&&o.e.name)+"~"+(c.wx|0)+","+(c.wy|0);ol.set(nm,(ol.get(nm)||0)+1)}}
    if(c.idle>60)stuck.set(c,(c.e&&c.e.name)+" ("+(c.wx|0)+","+(c.wy|0)+")")}}
GREF=0;return `3 min near the cloverleaf: ${loopCars.size} cars took a loop, ${outerCars.size} an outer ramp, ${m59.size} drove M-59\noverlaps ${over/2} ${[...ol.keys()].slice(0,6).join(", ")}\nstuck >60s: ${stuck.size} ${[...stuck.values()].slice(0,6).join(", ")}\nworst height off the road ${dz.toFixed(2)} m (${dzAt})`})()
