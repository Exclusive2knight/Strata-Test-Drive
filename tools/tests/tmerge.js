// revamp: freeway merges. Traffic runs for 5 minutes around an interchange; a car on an entrance or exit ramp must never sit inside the
// freeway's through lanes (it should run along the acceleration / deceleration lane beside them), and every car that leaves or joins
// the freeway is counted. Reports samples of ramp cars on through-lane pavement, how deep in, and where.
(async()=>{const M0=NODES.filter(n=>n.ctrl==="merge");if(!M0.length)return "no merge nodes";const n0=M0[0];
  setTrim("camry25",true);resetCar({free:true,x:n0.x+120,y:n0.y+120,h:0});st.power=true;st.started=true;st.gear="P";car.vx=0;cars=[];spawnTraffic(170);
  const FW=EDGES.filter(e=>e.type==="fwyc"||e.type==="xway");let bad=0,samp=0,deep=0,where=new Map(),exits=0,joins=0;const prev=new Map(),lastP=new Map();let jumps=0,jumpMax=0,jw=new Map();
  for(let k=0;k<3000;k++){SIMSTEP(0.1);
    for(const c of cars){if(c.kind!=="ai"||c.wx===undefined)continue;const was=prev.get(c),now=c.e&&c.e.type;if(was&&now&&was!==now){if((was==="fwyc"||was==="xway")&&now==="ramp")exits++;if(was==="ramp"&&(now==="fwyc"||now==="xway"))joins++}if(now)prev.set(c,now);{const L=lastP.get(c);if(L){const d=Math.hypot(c.wx-L[0],c.wy-L[1])-Math.abs(c.v||0)*0.1;if(d>1.5&&d<30&&(now==="ramp"||was==="ramp")){jumps++;jumpMax=Math.max(jumpMax,d);const key=Math.round(c.wx/50)*50+","+Math.round(c.wy/50)*50;jw.set(key,(jw.get(key)||0)+1)}}lastP.set(c,[c.wx,c.wy])}
      if(!c.e||c.e.type!=="ramp"||c.jn)continue;samp++;
      for(const f of FW){if(Math.hypot((f.a.x+f.b.x)/2-c.wx,(f.a.y+f.b.y)/2-c.wy)>f.L/2+60)continue;const p=eProj(f,c.wx,c.wy);if(p.u<1||p.u>f.L-1)continue;
        const lo=f.ow&&f.m>0?f.m/2:0,hi=lo+f.n*LANE;if(f.ow&&f.m>0&&p.t<-lo-0.8&&p.t>-hi+0.8){bad++;const d=Math.min(-lo-p.t,p.t+hi);deep=Math.max(deep,d);const key=Math.round(c.wx/50)*50+","+Math.round(c.wy/50)*50;where.set(key,(where.get(key)||0)+1);break}}}}
  return `ramp-car samples ${samp}, inside through lanes ${bad} (deepest ${deep.toFixed(1)} m in), exits ${exits}, joins ${joins}, sideways jumps at ramps ${jumps} (biggest ${jumpMax.toFixed(1)} m)\n`+[...jw].slice(0,6).map(([k,v])=>"jump "+k+" x"+v).join("  ")+"\n"+[...where].sort((a,b)=>b[1]-a[1]).slice(0,8).map(([k,v])=>k+" x"+v).join("  ")})()
