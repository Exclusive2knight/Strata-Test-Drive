/* revamp: placed models (buildings, trees, poles, street furniture, rails): standing on the ground (or the deck) under them, not floating or
   buried, and not on a lane */
(()=>{const bad=[],kinds={};let n=0;const L=[...(typeof W2P!=="undefined"?W2P:[]).map(o=>["w2",o]),...(typeof LKP!=="undefined"?LKP:[]).map(o=>["lk",o])];
for(const [src,o] of L){n++;const z=o.z??0;GREF=z;const g=groundAt(o.x,o.y);GREF=0;if(g.kind==="water"||/^sig_/.test(o.k))continue;const dz=z-g.h;let why=null;
  if(dz>0.8)why="floating";else if(dz<-1.2)why="buried";else if(g.kind==="road"&&roadDist(o.x,o.y,1)<=-0.5&&!/rail|g_rail|fence|lamp|light|post|sign/i.test(o.k))why="on-road";
  if(why){const k=why+" "+o.k.replace(/_\d+.*$/,"");kinds[k]=(kinds[k]||0)+1;if(bad.length<60)bad.push([o.k,Math.round(o.x),Math.round(o.y),z.toFixed(1),g.kind,g.h.toFixed(1),why])}}
return `models ${n}: misplaced ${Object.values(kinds).reduce((a,b)=>a+b,0)}\n${JSON.stringify(Object.entries(kinds).sort((a,b)=>b[1]-a[1]).slice(0,30))}\n`+bad.slice(0,40).map(b=>b.join(" ")).join("\n")})()
