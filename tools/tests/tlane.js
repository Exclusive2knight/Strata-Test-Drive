// things standing in traffic lanes: every small solid object (pole, post, sign, gantry leg, booth...) is checked against every road's lanes
// at its height. Prints the count and where; it should be 0. Shoulders, medians, turn bays and intersections (45 m from a node) don't count.
(async()=>{await new Promise(r=>setTimeout(r,15000));const seen=new Set(),bad=[];
for(const G of [COLL.g,COLL.gN])if(G)for(const a of G.values())for(const o of a)seen.add(o);
const inLanes=(e,p)=>{const u=p.u,t=p.t;if(e.ow){const sh=shiftOf(e,u),lo=loOf(e.n),a=sh+lo*LANE-LANE/2,b=sh+(lo+e.n-1)*LANE+LANE/2;return [Math.min(a,b),Math.max(a,b)]}
  const m=mAt(e,u);return [Math.max(0,m)/2,m/2+e.n*LANE]};   // (a negative median: a narrow road whose lanes overlap)
for(const o of seen){if(o.car||o.rwX||o.toll||/barrier|cone|drum|barrel|arrow board|work zone|crash cushion/.test(o.what||""))continue;   // road work closes its lanes on purpose
  const R=o.t==="c"?o.r:Math.min(o.hl,o.hw);if(R>3)continue;
  for(const e of edgesNear(o.x,o.y,40)){if(!e.n||e.type==="lot"||e.type==="drive"||e.type==="dirt")continue;const p=eProj(e,o.x,o.y),eg=e.type==="xway"||e.type==="ramp"?3:45;if(!p||p.u<eg||p.u>e.L-eg)continue;
    const [a,b]=inLanes(e,p),t=e.ow?p.t:Math.abs(p.t);if(!(t+R>a+0.7&&t-R<b-0.7))continue;   // any part of it more than 0.7 m into a lane
    const zr=o.z0!=null?[o.z0,o.z1]:collZr(o),rz=ez(e,p.u);if(zr[1]<rz+0.3||zr[0]>rz+4)continue;
    bad.push(`${o.what||o.t} (${o.t==='c'?'r '+o.r:o.hl+'×'+o.hw}) at ${o.x.toFixed(0)},${o.y.toFixed(0)} in ${e.name} (t ${p.t.toFixed(1)}, lanes ${a.toFixed(1)}..${b.toFixed(1)})`);break}}
return `${bad.length?"FAIL":"PASS"} objects in traffic lanes: ${bad.length} of ${seen.size} colliders\n`+bad.slice(0,60).join("\n")})()
