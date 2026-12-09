// a water main break on a two-lane street and the crew's whole job (lane closed with cones) during 6 minutes of traffic: nobody stuck, the patch saved
(async()=>{const out=[];setTrim("camry25",true);resetCar(STARTS.city);{const M=me(),q=ePt(M.e,M.s,(hwOf(M.e)+(M.e.T.walk||0)+6)*(M.e.ow?1:-1));resetCar({free:true,x:q[0],y:q[1],h:car.psi})}
  st.power=true;st.started=true;st.gear="P";car.vx=0;cars=[];spawnTraffic(170);UCUT.t=1e9;UCUT.patch=[];
  const E=EDGES.filter(e=>e.kit&&!e.ow&&e.type==="col"&&e.L>150).sort((a,b)=>Math.hypot(eAt(a,a.L/2).x,eAt(a,a.L/2).y)-Math.hypot(eAt(b,b.L/2).x,eAt(b,b.L/2).y));
  const sites=[ucutMake(E[0],E[0].L/2,"water"),ucutMake(E[3],E[3].L/2,"gas")];UCUT.list.push(...sites);out.push("sites on "+sites.map(C=>C.e.name).join(", "));
  let stuck=new Map(),deep=0;for(let k=0;k<3600;k++){SIMSTEP(0.1);ucutTick(0.1);for(const c of cars){if(c.kind==="ai"&&c.idle>60)stuck.set(c,(c.e&&c.e.name)+"@"+(c.wx|0)+","+(c.wy|0));if(c.kind==="ai"&&c.wx!=null){const g=ucutGround(c.wx,c.wy);if(g&&g.kind==="dirt")deep++}}}
  out.push(`after 6 min: sites left ${UCUT.list.length}, patches ${UCUT.patch.length}, cars driven into a hole ${deep}, stuck >60s ${stuck.size} ${[...stuck.values()].slice(0,6).join(" ")}`);return out.join("\n")})()
