// revamp: Settings > Sound > Traffic horns: 0 never, 1 only at you, 2 everyone (counts the tones that would play)
(async()=>{const c=cars.find(q=>q.kind==="ai")||newCar(EDGES[0],1,20,0);c.wx=car.px+5;c.wy=car.py;const o=[],b0=beep;let n=0;const ctx=au.ctx;if(!au.ctx)au.ctx={currentTime:0};beep=()=>{n++};
  for(const m of [0,1,2])for(const y of [0,1]){st.aiHorn=m;AIH.t=-99;n=0;aiHonk(c,0.3,y);o.push(`${["off","at you","everyone"][m]} / ${y?"at you":"at another car"}: ${n?"honks":"silent"}`)}
  beep=b0;au.ctx=ctx;st.aiHorn=1;st.tab="sound";openDrawer();const B=document.querySelector('[data-aihorn="0"]');B.click();return o.join("\n")+`\nclicking Off sets ${st.aiHorn}, saved ${localStorage.getItem("strata.aihorn")}`})()
