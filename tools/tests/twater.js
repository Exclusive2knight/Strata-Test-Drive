// revamp: roads in the water. Every road sampled every 4 m: its pavement must stay clear of rivers and lakes, except over a kit bridge span (e.kspan)
(()=>{const out=[];let n=0;for(const e of EDGES){const hw=(e.m>0?e.m/2:0)+e.n*LANE+2;for(let u=0;u<=e.L;u+=4){n++;if(e.kspan&&u>e.kspan[0]&&u<e.kspan[1])continue;const p=eAt(e,u),d=w2WaterD(p.x,p.y,80);
  if(d<hw){out.push(`${e.type}:${e.name}#${e.i} at ${p.x.toFixed(0)},${p.y.toFixed(0)} (${d.toFixed(1)} m from the water)`);u+=60}}}
  return `${n} samples, ${out.length} in or at the water\n`+out.slice(0,20).join("\n")})()
