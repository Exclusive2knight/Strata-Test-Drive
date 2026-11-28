// spec test 13 (determinism): 5 minutes of driving the proving-ground loop with a changing load and a trailer, from a fixed seed and a simulated clock.
// Run it twice in fresh pages (sh tools/tests/twt3.sh); the two hashes must match. AI traffic is left out: its cars load their models over the network,
// and the order they arrive in is not under the seed.
(async()=>{const LB=0.45359237;if(!MODELS[TRIMS.f150_xlt.model])await loadModel(TRIMS.f150_xlt.model);
let sd=20261128;Math.random=()=>((sd=(Math.imul(sd,1664525)+1013904223)>>>0)/4294967296);
Object.assign(WXR,{wind:[0,0],spd:0,dir:1,base:3,gt:0,g:0,gT:0,off:[0,0]});st.clock=12;window.startSound=()=>false;let T=1e7;performance.now=()=>T;Date.now=()=>1764300000000+T;const _s=SIMSTEP;window.SIMSTEP=dt=>{T+=dt*1000;_s(dt)};
setTrim("f150_xlt",true);cars=[];window.NOSEMI=1;const X=TCL[2]+20,Y0=TC.y0+25;resetCar({free:true,x:X,y:Y0,h:Math.PI/2});st.power=true;st.started=true;st.gear="D";car.vx=0;acc=0;if(car.bt)car.bt.fill(30);Object.assign(car.hyb,{onT:0,offT:0});sys.stillT=0;sys.parkOnT=0;   /* timers left over from the real frames before the test */
st.cargoAt="bed";car.cargo=900*LB;let h=0;const mix=v=>{h=(Math.imul(h^Math.round(v*1e4),2654435761)>>>0)};
for(let k=0;k<15000;k++){const t=k*0.02,ph=((t/12)|0)%2;   // 12 s north, 12 s back south, like a shuttle run up and down the lane
  const want=ph?-Math.PI/2:Math.PI/2,turn=Math.abs(wrapPi(car.psi-want))>0.3;
  inp.thrT=turn?0.15:0.4;inp.brkT=0;inp.steerT=clamp(-wrapPi(car.psi-want)*1.5-(turn?0:(car.px-X)*0.15*(ph?-1:1)),-1,1);
  if(k===6000)car.cargo=200*LB;if(k===9000){trlSet("utility",true);TRL.tp=0.1}SIMSTEP(0.02);if(k%250===0){mix(car.px);mix(car.py);mix(car.vx);mix(WT.M);mix(WT.front);mix(car.th);mix(car.phi)}}
return `T13 hash ${h} · after 5 min: x ${car.px.toFixed(4)} y ${car.py.toFixed(4)} v ${car.vx.toFixed(4)} · weight ${(WT.M/LB).toFixed(2)} lb, front ${(WT.front/LB).toFixed(2)} lb, trailer ${TRL.on?TRL_KINDS[TRL.kind].name:"none"} · crashes ${hits}`})()
