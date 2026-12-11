/* revamp: anything solid (sign posts, barriers, parapets, poles, walls) standing in a lane at the lane's own height, on any road at any level
   (tcoll looks at the ground level only and lets long thin walls pass) */
(()=>{const seen=new Set(),bad=[];for(const L of COLL.g.values())for(const o of L){if(seen.has(o))continue;seen.add(o);if(o.tree)continue;
  const pts=o.t==="b"?(()=>{const c=Math.cos(o.h),s=Math.sin(o.h),R=[[o.x,o.y]];for(const f of [-0.8,0.8])R.push([o.x+c*o.hl*f,o.y+s*o.hl*f]);return R})():[[o.x,o.y]];
  for(const [x,y] of pts){let hit=null;for(const e of edgesNear(x,y,12)){const q=eProj(e,x,y);if(q.u<(e.p0||0)+1||q.u>e.L-(e.p1||0)-1)continue;if(e.gap&&q.u>e.gap[0]-2&&q.u<e.gap[1]+2)continue;
      const m2=mAt(e,q.u)/2,a=Math.abs(q.t),in_=m2>0.8?m2+0.4:0,out_=m2+e.n*LANE+auxW(e,q.u,q.t)-0.4;if(a<in_||a>out_)continue;if(e.ow&&m2>0.8&&Math.sign(q.t)!==Math.sign(laneOff(e,0)||-1))continue;
      const n=q.u<e.L/2?e.a:e.b;if(n&&Math.hypot(n.x-x,n.y-y)<(n.pr||0)+hwOf(e)+3)continue;   /* inside a junction box */
      const zr=e.hz||e.kitZ?ez(e,q.u):0;if(o.z0!==undefined&&(o.z0>zr+1.5||o.z1<zr+0.2))continue;if(o.z0===undefined&&zr>2)continue;hit=[e.name,e.type,Math.round(q.u),+q.t.toFixed(1)];break}
    if(hit){bad.push([o.what||(o.t==="c"?"post r"+o.r:"box"),Math.round(x),Math.round(y),...hit]);break}}}
const by={};for(const b of bad){const k=b[0];by[k]=(by[k]||0)+1}
return "solid things in lanes: "+bad.length+" of "+seen.size+"\n"+JSON.stringify(by)+"\n"+bad.slice(0,40).map(b=>b.join(" ")).join("\n")})()
