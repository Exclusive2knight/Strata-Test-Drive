// revamp: on-ramps and freeway flow. Traffic runs for 4 minutes round an interchange. Reports how fast cars are going as they join the
// freeway from an on-ramp (mph, against the freeway limit), the freeway's average speed and how much of it crawls below 15 mph, how many
// samples show a car sliding sideways faster than it could steer at a crawl, and the lane split on 3-lane freeway stretches
(async()=>{const M0=NODES.filter(n=>n.ctrl==="merge"&&n.legs&&n.legs.some(l=>l.e.type==="ramp")&&n.legs.some(l=>l.e.type==="fwyc"||l.e.type==="xway"));if(!M0.length)return "no merge nodes";const n0=M0[Math.min(2,M0.length-1)];
  setTrim("camry25",true);resetCar({free:true,x:n0.x+120,y:n0.y+120,h:0});st.power=true;st.started=true;st.gear="P";car.vx=0;st.aiWreck=false;if(typeof JAM!=="undefined")JAM.zones=[];cars=[];spawnTraffic(170);
  const fw=t=>t==="fwyc"||t==="xway",prev=new Map();let js=[],jl=[],fs=0,fn=0,crawl=0,slide=0,samp=0,lanes=[0,0,0],stopFw=0;
  let ovl=0;for(let k=0;k<2400;k++){SIMSTEP(0.1);if(k%5===0){const A=cars.filter(c=>c.kind==="ai"&&c.wx!==undefined&&c.e&&(fw(c.e.type)||c.e.type==="ramp"||c.jn));for(let i=0;i<A.length;i++)for(let j=i+1;j<A.length;j++){const a=A[i],b=A[j];if(Math.abs(a.wx-b.wx)>6||Math.abs(a.wy-b.wy)>6||Math.abs((a.wz||0)-(b.wz||0))>1.5)continue;const H=obbSAT(a.wx,a.wy,a.wh,(a.len||CARLEN)/2-0.2,(a.wid||1.9)/2-0.15,b.wx,b.wy,b.wh,(b.len||CARLEN)/2-0.2,(b.wid||1.9)/2-0.15);if(H&&H.d>0.05)ovl++}}
    for(const c of cars){if(c.kind!=="ai"||c.wx===undefined||!c.e)continue;const now=c.e.type,was=prev.get(c);
      if(was==="ramp"&&fw(now)){js.push(c.v*2.23694);jl.push(c.e.lim)}prev.set(c,c.jn?was:now);
      if(!c.jn){samp++;if(c.v<3&&Math.abs(c.offV||0)>0.05&&Math.abs(c.offV||0)>0.25*Math.max(c.v,0.05))slide++}
      if(fw(now)&&!c.jn){fn++;fs+=c.v*2.23694;if(c.v<6.7)crawl++;if(c.v<0.3)stopFw++;if(c.e.n===3){const li=laneIdx(c);if(li>=0&&li<3)lanes[li]++}}}}
  const avg=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:0,lt=lanes.reduce((a,b)=>a+b,0)||1;
  return `joins ${js.length}: speed at the merge ${avg(js).toFixed(0)} mph (limit ${avg(jl).toFixed(0)}), slowest ${js.length?Math.min(...js).toFixed(0):"-"}\n`+
    `freeway: average ${(fs/Math.max(1,fn)).toFixed(0)} mph, crawling <15 mph ${(crawl/Math.max(1,fn)*100).toFixed(1)}%, stopped ${(stopFw/Math.max(1,fn)*100).toFixed(1)}%\n`+
    `overlapping cars on the freeway and ramps: ${ovl}\nsliding sideways at a crawl: ${slide} of ${samp} samples\nlanes (right, middle, left): ${lanes.map(v=>(v/lt*100).toFixed(0)+"%").join(" ")}`})()
