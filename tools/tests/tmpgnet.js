/* the proving ground's lanes: graph, stop signs, traffic on the banking, assists following the lanes, navigation inside, in and out */
(async()=>{const o={},wait=ms=>new Promise(r=>setTimeout(r,ms));for(let i=0;i<50&&!MPG.net;i++)await wait(100);
const go=async k=>{typeof k==="string"?setMap(k):resetCar(k);for(let i=0;i<400;i++){await wait(80);mpgTick();mpgHold();if(MPG.surf&&mpgTileOk()&&!MPG.hold&&MPG.nBusy===0&&[...MPG.tiles.values()].every(t=>t.ok))return}};
const C={};for(const n of MPG.net.N){const k=n.kind+"/"+n.ctrl;C[k]=(C[k]||0)+1}o.nodes=C;
await go("mpg_ovalsouth");let n=0,bad=[],w=0;for(const e of MPG.net.E)for(let u=1;u<e.L;u+=6)for(let i=0;i<e.n;i++)for(const d of e.ow?[1]:[1,-1]){const s=d>0?u:e.L-u,p=fpt(e,d,s,laneOff(e,i)),z=ez(e,u);GREF=z+(e.ow?5:0.5);const g=mpgGround(p[0],p[1]);n++;const dz=g.h-z;if(g.mpg===undefined||!e.ow&&Math.abs(dz)>0.6)bad.push(e.name+" "+u+" "+(g.mpg===undefined?"off":dz.toFixed(2)));if(!e.ow)w=Math.max(w,Math.abs(dz))}
o.lanes={pts:n,bad:bad.length,first:bad.filter((_,i)=>i%Math.ceil(bad.length/12)===0),worst:+w.toFixed(2)};mpgStops();o.stops=MPG.stopN;
return JSON.stringify(o)})()
