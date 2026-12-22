// revamp: AI cars must turn smoothly. Traffic runs 3 minutes round the mall and downtown; counts steps where a car's heading jumps by more
// than 12 degrees in 0.1 s (a snap) or it moves more than 25 degrees off the way it's pointing (sliding sideways), and where they happen
(async()=>{const X=MALL&&MALL.cx?MALL.cx:-925,Y=MALL&&MALL.cy?MALL.cy:0;setTrim("camry25",true);resetCar({free:true,x:X+60,y:Y-380,h:0});st.power=true;st.started=true;st.gear="P";car.vx=0;st.aiWreck=false;cars=[];spawnTraffic(160);
  const P=new Map();let snap=0,side=0,n=0;const W=new Map();
  for(let k=0;k<1800;k++){SIMSTEP(0.1);
    for(const c of cars){if(c.kind!=="ai"||c.wx===undefined)continue;const p=P.get(c);P.set(c,[c.wx,c.wy,c.wh,c.jn?1:0,c.e&&c.e.type]);if(!p||c.v<1.5)continue;n++;
      const dh=Math.abs(wrapPi(c.wh-p[2])),mx=c.wx-p[0],my=c.wy-p[1],md=Math.hypot(mx,my);
      const key=(c.jn?"jn ":"")+(p[3]!==(c.jn?1:0)?"enter/leave ":"")+(c.e?c.e.type:"")+" @"+Math.round(c.wx/40)*40+","+Math.round(c.wy/40)*40;
      if(dh>0.21){snap++;W.set("snap "+key,(W.get("snap "+key)||0)+1)}
      if(md>0.15&&md<8){const a=Math.abs(wrapPi(Math.atan2(my,mx)-c.wh));if(a>0.44&&a<2.7){side++;W.set("side "+key,(W.get("side "+key)||0)+1)}}}}
  return `samples ${n}, heading snaps ${snap}, sliding sideways ${side}\n`+[...W].sort((a,b)=>b[1]-a[1]).slice(0,12).map(x=>x.join(" x")).join("\n")})()
