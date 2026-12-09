// tai, but when two AI cars overlap for 3 s, dump both cars' state at the moment the overlap began and now (for chasing junction lock-ups)
(async()=>{setTrim("camry25",true);resetCar(STARTS.city);{const M=me(),q=ePt(M.e,M.s,(hwOf(M.e)+(M.e.T.walk||0)+6)*(M.e.ow?1:-1));resetCar({free:true,x:q[0],y:q[1],h:car.psi})}
  st.power=true;st.started=true;st.gear="P";car.vx=0;cars=[];spawnTraffic(170);
  const snap=c=>({id:c.id,e:c.e&&c.e.name,dir:c.dir,s:+(c.s||0).toFixed(1),v:+(c.v||0).toFixed(2),mv:c.mv&&c.mv.t,node:c.mvNode&&[c.mvNode.x|0,c.mvNode.y|0,c.mvNode.ctrl],jn:c.jn?{t:c.jn.mv.t,d:+c.jn.d.toFixed(1),L:+(c.jn.P.L||0).toFixed(1),grp:c.jn.inLeg&&c.jn.inLeg.grp,to:c.jn.mv.e.name}:null,waitT:+(c.waitT||0).toFixed(1),sneak:!!c.sneakN,goC:c.goC,goY:c.goYellow,brk:c.brk,lead:c.lead&&c.lead.who?c.lead.who.id:null,hist:c._h});
  const pairs=new Map();let found=null,over=0;
  for(let k=0;k<3000&&!found;k++){SIMSTEP(0.1);const A=cars.filter(c=>c.kind==="ai"&&c.wx!==undefined);
    for(const c of A){(c._h||(c._h=[])).push([k,c.jn?"J":"R",+(c.v||0).toFixed(1),c.mv&&c.mv.t,c.mvNode&&c.mvNode.ctrl==="signal"?sigState(c.mvNode,c.mvLeg.grp,st.clock)[0]:"",+(c.waitT||0).toFixed(0),c.sneakN?"S":""]);if(c._h.length>40)c._h.shift()}
    const seen=new Set();
    for(const c of A)for(const o of A){if(o.id<=c.id)continue;if(Math.abs((o.wz||0)-(c.wz||0))>2)continue;if((o.wx-c.wx)**2+(o.wy-c.wy)**2>36)continue;
      if(obbSAT(c.wx,c.wy,c.wh,2.2,0.85,o.wx,o.wy,o.wh,2.2,0.85)){over++;const key=c.id+"/"+o.id;seen.add(key);const P=pairs.get(key);if(!P)pairs.set(key,{n:1,a:JSON.stringify([snap(c),snap(o)])});else{P.n++;if(P.n>=30){found={start:P.a,now:JSON.stringify([snap(c),snap(o)]),t:k}}}}}
    for(const k2 of [...pairs.keys()])if(!seen.has(k2))pairs.delete(k2)}
  return found?("LOCK at step "+found.t+"\nSTART "+found.start+"\nNOW "+found.now):"no lock-up, overlaps "+over})()
