/* revamp: where AI traffic actually drives. Traffic is spawned round every interchange and town in turn (90 s each); every car's
   position is checked against the ground under it: on grass or a sidewalk, or more than 0.5 m off the road's height (sinking through
   or floating), is listed by road. Overlapping cars at merges are counted too */
(async()=>{const C0=[0,-400];const spots=[];for(const n of NODES)if(n.kind==="x"&&n.ctrl==="merge"&&!spots.some(s=>Math.hypot(s[0]-n.x,s[1]-n.y)<900))spots.push([n.x,n.y]);
if(KITMAP.clover)spots.push(KITMAP.clover.c);if(KITMAP.town)spots.push([KITMAP.town.x,KITMAP.town.y]);if(KITMAP.city2)spots.push([KITMAP.city2.x,KITMAP.city2.y]);spots.push([0,0]);
const bad=new Map(),ov=new Map();let n=0,nb=0,no=0;
for(const [sx,sy] of spots){resetCar({free:true,x:sx,y:sy,h:0});st.power=true;st.started=true;st.gear="P";car.vx=0;cars=[];spawnTraffic(110);
  for(let k=0;k<900;k++){SIMSTEP(0.1);if(k%5)continue;const A=cars.filter(c=>c.kind==="ai"&&c.wx!==undefined&&c.e);
    for(const c of A){if(c.parked||c.stat)continue;n++;const z=c.wz||0;GREF=z;const g=groundAt(c.wx,c.wy);GREF=0;const k_=g&&g.kind||"none";
      if(!/road|deck|bridge|kerb|pad/.test(k_)||Math.abs(g.h-z)>0.5){nb++;const key=(c.e.name)+" "+c.e.type+(c.jn?" (turning)":"")+" @"+Math.round(c.wx/20)*20+","+Math.round(c.wy/20)*20;const o=bad.get(key)||{c:0,g:k_+" "+(g?g.h.toFixed(1):"")+" car z "+z.toFixed(1)};o.c++;bad.set(key,o)}
      for(const o of A){if(o===c||Math.abs((o.wz||0)-z)>2||Math.hypot(o.wx-c.wx,o.wy-c.wy)>5)continue;if(obbSAT(c.wx,c.wy,c.wh,2.2,0.85,o.wx,o.wy,o.wh,2.2,0.85)){no++;const key=c.e.name+"/"+o.e.name+" @"+Math.round(c.wx/20)*20+","+Math.round(c.wy/20)*20;ov.set(key,(ov.get(key)||0)+1)}}}}}
const out=[`${spots.length} places, ${n} car positions: ${nb} off the road surface, ${no/2} overlapping`];
[...bad.entries()].sort((a,b)=>b[1].c-a[1].c).slice(0,40).forEach(([k,o])=>out.push(`  off: ${k}: ${o.c} (${o.g})`));
[...ov.entries()].sort((a,b)=>b[1]-a[1]).slice(0,25).forEach(([k,v])=>out.push(`  overlap: ${k}: ${v/2}`));return out.join("\n")})()
