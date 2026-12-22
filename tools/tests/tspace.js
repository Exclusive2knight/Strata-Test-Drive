// revamp: how well AI drivers space themselves out on the freeway. 3 minutes of traffic round an interchange. Reports following distances in
// seconds, hard braking, cars sitting side by side, average speed, overlaps, and how many horns went off (at you / at each other)
(async()=>{const fw=t=>t==="fwyc"||t==="xway",M0=NODES.filter(n=>n.ctrl==="merge"&&n.legs&&n.legs.some(l=>l.e.type==="ramp")&&n.legs.some(l=>fw(l.e.type)));if(!M0.length)return "no merge nodes";const n0=M0[Math.min(2,M0.length-1)];
  setTrim("camry25",true);resetCar({free:true,x:n0.x+120,y:n0.y+120,h:0});st.power=true;st.started=true;st.gear="P";car.vx=0;st.aiWreck=false;if(typeof JAM!=="undefined")JAM.zones=[];cars=[];spawnTraffic(170);
  const H=[];let hard=0,n=0,sp=0,side=0,ov=0,lc=0,crawl=0;const lp=new Map();window.HONKN=[0,0];
  for(let k=0;k<1800;k++){SIMSTEP(0.1);if(k<200||k%5)continue;const A=cars.filter(c=>c.kind==="ai"&&c.e&&!c.jn&&fw(c.e.type)&&c.wx!==undefined);
    for(const a of A){n++;sp+=a.v*2.23694;if(a.v<6.7)crawl++;if((a.ax||0)<-4)hard++;const li=laneIdx(a);if(lp.has(a)&&lp.get(a)!==li)lc++;lp.set(a,li);let g=1e9,al=false;
      for(const b of A){if(a===b||a.e!==b.e||a.dir!==b.dir)continue;const d=b.s-a.s,gp=d-((a.len||CARLEN)+(b.len||CARLEN))/2;if(laneIdx(b)===li){if(d>0&&gp<g)g=gp;if(gp<-0.5&&d>=0&&Math.abs(a.off-b.off)<1.5)ov++}else if(Math.abs(laneIdx(b)-li)===1&&Math.abs(d)<5)al=true}
      if(al)side++;if(a.v>12&&g<120)H.push(g/a.v)}}
  H.sort((a,b)=>a-b);const q=p=>H.length?H[Math.floor(p*(H.length-1))].toFixed(2):"-";
  return `freeway samples ${n}, average ${(sp/Math.max(1,n)).toFixed(0)} mph, crawling ${(crawl/n*100).toFixed(1)}%\nfollowing gap (seconds): 5% ${q(.05)}, 25% ${q(.25)}, median ${q(.5)}; under 1 s ${(H.filter(x=>x<1).length/Math.max(1,H.length)*100).toFixed(1)}%\nhard braking ${(hard/n*100).toFixed(2)}%, side by side ${(side/n*100).toFixed(1)}%, lane changes ${lc}, overlaps ${ov}\nhorns: at you ${HONKN[0]}, at each other ${HONKN[1]}`})()
