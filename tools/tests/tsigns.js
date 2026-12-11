/* revamp: every roadside sign: standing on the ground (or the deck) under it, not floating or buried, and not in a lane */
(()=>{const bad=[],kinds={};let n=0;for(const s of SGN.list){n++;GREF=s.z;const g=groundAt(s.x,s.y);GREF=0;const dz=s.z-g.h;let why=null;
  if(Math.abs(dz)>0.6)why=(dz>0?"floating ":"buried ")+dz.toFixed(1);
  else if(g.kind==="road"){for(const e of edgesNear(s.x,s.y,12)){const q=eProj(e,s.x,s.y);if(q.u<0||q.u>e.L)continue;const m2=mAt(e,q.u)/2,a=Math.abs(q.t);if(a>m2+0.6&&a<m2+e.n*LANE-0.3){why="in a lane of "+e.name;break}}}
  if(why){bad.push([s.k||"?",Math.round(s.x),Math.round(s.y),s.z.toFixed(1),g.kind,why]);const k=why.split(" ")[0];kinds[k]=(kinds[k]||0)+1}}
return `signs ${n}: ${bad.length} misplaced ${JSON.stringify(kinds)}\n`+bad.slice(0,40).map(b=>b.join(" ")).join("\n")})()
