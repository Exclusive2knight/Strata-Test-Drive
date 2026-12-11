/* revamp: the game's road heights (ez) against the kit's drawn road: every vertex near the middle of a kit piece's lanes is compared with the
   height of the road the game drives on there. Cars float (or sink) by the difference */
(async()=>{const J=await kitGet("kitmap_pieces.json");const out=[];let n=0,bad=0,worst=0,wAt="";const by=new Map();
for(const [name,x,y,h,z0] of KITMAP.place){const d=kitShape(J,name);if(!d)continue;const c=Math.cos(h*Math.PI/180),sn=Math.sin(h*Math.PI/180),p=d.p,nn=d.n;
  for(let k=0;k<p.length;k+=3){const ex=p[k]/100,ny=-p[k+2]/100,vz=p[k+1]/100+z0;if(!nn||nn[k+1]/(nn[k+1]>2?127:1)<0.9)continue;const wx=x+ex*c+ny*sn,wy=y-ex*sn+ny*c;
    let best=null;for(const e of edgesNear(wx,wy,20)){if(!e.kit)continue;const q=eProj(e,wx,wy);if(q.u<1||q.u>e.L-1||Math.abs(q.t)>hwOf(e)-0.4||Math.abs(q.t)<mAt(e,q.u)/2+0.4)continue;const z=e.hz?ez(e,q.u):0;if(Math.abs(z-vz)>3)continue;if(!best||Math.abs(z-vz)<Math.abs(best))best=z-vz}
    if(best===null)continue;n++;if(Math.abs(best)>0.12){bad++;const kk=name.split("@")[0];by.set(kk,Math.max(by.get(kk)||0,Math.abs(best)))}if(Math.abs(best)>worst){worst=Math.abs(best);wAt=name+" "+(wx|0)+","+(wy|0)}}}
return `kit lane vertices ${n}: ${bad} more than 0.12 m off the game's road height (worst ${worst.toFixed(2)} m at ${wAt})\n`+[...by].sort((a,b)=>b[1]-a[1]).slice(0,15).map(([k,v])=>k+" "+v.toFixed(2)).join("\n")})()
