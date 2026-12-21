(async()=>{const out=[];
const prep=(trim,start,v)=>{setTrim(trim,true);ADP.k=null;resetCar(STARTS[start]);cars=[];st.power=true;sys.epb=false;st.gear="D";st.acc=false;st.pilot=false;st.aeb=true;st.lka=true;st.bsm=true;st.elk=true;st.esa=true;st.hazard=false;st.signal=0;car.vx=v;hits=0;LOG.length=0;inp.thrT=0;inp.brkT=0;inp.steerT=0;EV.t=1e9;for(const x of EV.list)x.t=0;sys.lead=null;sys.gap=null;sys.leadT=0;sys.accState="off";car.windF=0;sys.stillT=0;sys.hold=false;sys.aebBrake=0;sys.lkaHold=0;sys.pilotLC=null;sys.elkT=0;sys.elkCool=0;sys.esa=null;sys.nagStop=null;sys.handsT=0;sys.accResHold=false;sys.accStopT=0;sys.apStrike=false;sys.summon=null;sys.p2p=null;sys.pa=null;try{fsdReset()}catch(e){}};
const drv=()=>{const M=me(),e=M.off-laneOf(M.off)*LANE,he=wrapPi(car.psi-M.h);inp.steerT=clamp(0.08*e+0.6*he,-0.1,0.1)};   /* a driver holding the lane */
const esaRun=(trim,v)=>{prep(trim,"hwy",v);placeTest("esa");const M=me(),side=laneOf(M.off)<M.hi?1:-1;let got=null,steer=false,mt=99;
  SIM(14,t=>{inp.thrT=0.35;if(!steer&&sys.ttc<2.9&&sys.ttc>0.5)steer=t;inp.steerT=steer&&t-steer<1.1?-0.22*side:steer?0:0;if(steer&&t-steer>1.1)drv();if(sys.esa&&!got)got={...sys.esa};mt=Math.min(mt,sys.ttc)});inp.steerT=0;
  return `${trim} @${Math.round(v*MPH)} mph: ESA ${got?(got.inLane?"in-lane":"lane change"):"no"} hits ${hits} | ${LOG.map(l=>l.split("· ").pop()).slice(0,3).join(" / ")+` minTTC ${mt.toFixed(2)}`}`};
// 1-4 evasive steering windows
out.push("ESA Volvo "+esaRun("ex30_tm",20));
out.push("ESA Volvo "+esaRun("ex30_tm",31));
out.push("ESA Toyota "+esaRun("camry25",20));
out.push("ESA Tesla "+esaRun("ty_lrawd",20));
// 5 Volvo Run-off Road Mitigation: drift with lane keeping off
prep("ex30_tm","hwy",24.6);st.lka=false;placeTest("drift");SIM(10,t=>{inp.thrT=0.25});out.push(`ELK Volvo drift: ${LOG.slice(0,3).join(" / ")} off ${car.offroad}`);
// 6 Toyota TSS 3.0 hands-off: Emergency Driving Stop
prep("camry25","hwy",26);act("pilot");SIM(1,()=>{});sys.handsT=24;let haz=false;SIM(20,t=>{if(st.hazard)haz=true});out.push(`Toyota EDSS: v ${car.vx.toFixed(1)} pilot ${st.pilot} epb ${sys.epb} hazards ${haz} | ${LOG.filter(l=>/stopped|hands/.test(l)).join(" / ")}`);
// 7 Tesla Autosteer hands-off: slows to a stop with flashers, strike
prep("ty_lrawd","hwy",26);act("pilot");SIM(1,()=>{});sys.handsT=54;haz=false;SIM(20,t=>{if(st.hazard)haz=true});out.push(`Tesla: v ${car.vx.toFixed(1)} pilot ${st.pilot} strike ${sys.apStrike} hazards ${haz}`);
// 8 Honda ACC Low-Speed Follow waits for you; a tap resumes
prep("acc_exl","hwy",20);placeTest("slow");let c=cars.find(x=>x.kind==="test");act("acc");st.accSet=24;let stopped=false,moved=false,resumed=false;
SIM(40,t=>{drv();if(t>12&&t<22){c.v0=0;c.v=Math.max(0,c.v-4*0.02)}else if(t>=22){c.v0=12}if(car.vx<0.2&&t>12)stopped=true;if(stopped&&t<30&&car.vx>2)moved=true;if(t>=30&&t<30.2)inp.thrT=0.2;else inp.thrT=0;if(t>31&&car.vx>3)resumed=true});
out.push(`Honda stop&go: stopped ${stopped} moved-by-itself ${moved} resumed-after-tap ${resumed} hits ${hits}`);
// 9 Toyota LTA lets go while you signal (no Lane Change Assist)
prep("camry25","hwy",26);act("pilot");SIM(2,()=>{});st.signal=-1;st.signalT=0;SIM(1,()=>{});out.push(`Toyota signal: state ${sys.pilotState} lcm ${sys.lcm}`);st.signal=0;
// 10 Hyundai HDA2 lane change on the signal
prep("hy_ioniq5_lim","hwy",28);act("pilot");SIM(2,()=>{});const l0=laneOf(me().off),M0=me();st.signal=l0<M0.hi?-1:1;st.signalT=0;SIM(10,t=>{sys.handsT=0});out.push(`HDA2 signal LC: lane ${l0} -> ${laneOf(me().off)} state ${sys.pilotState} lcm ${sys.lcm}`);
// 11 AI horns: driving normally in traffic with cruise, then waiting at red lights in town: nobody should honk
{let n=0,why=[];const o=aiHonk;window.aiHonk=(c,d)=>{n++;why.push((c.pers&&c.pers.k||"?")+"@"+Math.round(Math.hypot(c.wx-car.px,c.wy-car.py))+"m");};try{prep("camry25","hwy",26);try{spawnTraffic(25)}catch(e){}act("pilot");SIM(20,t=>{sys.handsT=0});prep("camry25","city",12);try{spawnTraffic(25)}catch(e){}act("pilot");SIM(20,t=>{sys.handsT=0;if(sys.accResHold)sys.accRES=true})}finally{window.aiHonk=o}
 out.push(`AI horns while you drive normally: ${n} ${why.slice(0,5).join(" ")}`)}
return out.join("\n")})()
