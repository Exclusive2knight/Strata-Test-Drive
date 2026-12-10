// revamp: holes in the road: every lane of every road sampled every 2 m at its own height; the drivable floor there must be road (or a
// bridge deck) within 0.35 m of the lane. Lists the worst stretches (falling through, gaps between pieces, missing ramp parts)
(async()=>{const bad=new Map();let n=0,nb=0;
for(const e of EDGES){if(e.type==="rail"||e.type==="path")continue;const nl=e.ow?e.n:e.n*2;
  for(let u=1;u<e.L-1;u+=2){const z=ez(e,u);for(let l=0;l<nl+(e.kit&&e.type==="art"&&!e.ow?1:0);l++){const mm=mAt(e,u),off=l===nl?0:e.ow?(mm/2+(l+0.5)*LANE):(l<e.n?1:-1)*(mm/2+((l%e.n)+0.5)*LANE);const p=ePt(e,u,off);GREF=z;const g=groundAt(p[0],p[1]);n++;
    const ok=g&&/road|deck|bridge|kerb|pave|pad/.test(g.kind||"")&&Math.abs(g.h-z)<0.35;if(!ok){nb++;const k=e.name+" "+e.type+" @"+Math.round(p[0]/10)*10+","+Math.round(p[1]/10)*10;const b=bad.get(k)||{c:0,z:z.toFixed(1),g:g?g.kind+" "+g.h.toFixed(1):"none"};b.c++;bad.set(k,b)}}}}
GREF=0;const L=[...bad.entries()].sort((a,b)=>b[1].c-a[1].c);return `lane samples ${n}, off the road ${nb} in ${L.length} spots\n`+L.slice(0,400).map(([k,b])=>`${k}: ${b.c} (lane z ${b.z}, floor ${b.g})`).join("\n")})()
