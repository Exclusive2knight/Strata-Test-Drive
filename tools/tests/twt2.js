// weights part 2: SSF and rollover (spec test 8), heavy-truck axle limits and the scale ticket (9), momentum in a two-car hit (11),
// work loads that change as you work (12), determinism (13b). Prints PASS / FAIL lines.
(async()=>{const o=[],P=(ok,s)=>o.push((ok?"PASS ":"FAIL ")+s),g=9.81,LB=0.45359237;
const reset=(x,y,h)=>{car.zw=null;car.th=car.phi=car.thd=car.phid=0;car.vzb=0;resetCar({free:true,x,y,h});car.zw=null;car.vx=0;inp.steer=0;inp.steerT=0;inp.thrT=0;inp.brkT=0;inp.thr=0;inp.brk=0};
const X=TCL[2]+20,Y0=TC.y0+25;Object.assign(WXR,{wind:[0,0],spd:0,base:0,gt:0,g:0,gT:0,off:[0,0]});
const use=async k=>{if(!MODELS[TRIMS[k].model])try{await loadModel(TRIMS[k].model)}catch(e){};setTrim(k,true);cars=[];st.power=true;st.started=true;sys.epb=false;st.gear="P";st.cargoKg=0;st.dummies=0;st.roofKg=0;st.cargoAt="auto";car.cargo=0};
// ---- 8: SSF = track / (2 h) per class, and the tipping model: a sedan slides, a van with a heavy roof load lifts its wheels further
{const rows=[];for(const k of ["camry25","chv_silverado_1500_lt","ford_transit_pv","chv_tahoe_lt"]){if(!TRIMS[k])continue;await use(k);reset(X,Y0,Math.PI/2);SIM(1);wtTick();rows.push([k,WT.ssf,TRACK/(2*WT.h)])}
 const ok1=rows.every(r=>Math.abs(r[1]-r[2])<1e-6)&&rows[0][1]>1.3&&rows.slice(1).every(r=>r[1]<rows[0][1]);
 const jturn=(k,roof,mph)=>{st.roofKg=roof;reset(X,Y0,Math.PI/2);st.gear="D";SIM(1);let mx=0,rolled=false;
   SIM(30,()=>{inp.thrT=car.vx<mph*0.447?1:0;inp.steerT=clamp(-(car.px-X)*0.2-wrapPi(car.psi-Math.PI/2)*1.2,-1,1);if(car.vx>=mph*0.447)return false});
   let ay=0;SIM(3,()=>{inp.thrT=0.2;inp.steerT=1;mx=Math.max(mx,car.tip||0);ay=Math.max(ay,Math.abs(car.ay));if(car.rolled){rolled=true;return false}});const ssf=WT.ssf;st.roofKg=0;return {mx,rolled,ssf,ay:ay/g}};
 await use("camry25");const s0=jturn("camry25",0,50);await use("ford_transit_pv");const v0=jturn("ford_transit_pv",0,45),v1=jturn("ford_transit_pv",900,45);
 // tilt-table check of the tipping model: hold a steady sideways pull just under and just over the car's own threshold (g * SSF, less the lean shift)
 const tilt=(k,roof)=>{st.roofKg=roof;reset(X,Y0,Math.PI/2);SIM(1);wtTick();const SP=TRIMS[st.trim].sus,T2=TRACK/2,h=WT.h;car.phi=0;const thr=g*T2/h,go=f=>{car.tip=0;car.tipd=0;car.rolled=false;car.disabled=false;let mx=0;for(let i=0;i<400;i++){car.ay=f*thr;car.phi=0;rollTick(0.005,10,SP);mx=Math.max(mx,car.tip)}return {mx,rolled:car.rolled}};
   const lo=go(0.95),hi=go(1.15);car.tip=0;car.tipd=0;car.rolled=false;car.disabled=false;st.roofKg=0;return {thr:thr/g,lo,hi}};
 await use("camry25");const ta=tilt("camry25",0);await use("ford_transit_pv");const tb=tilt("ford_transit_pv",900);await use("chv_tahoe_lt");const tc=tilt("chv_tahoe_lt",0);
 let td={thr:9,lo:{rolled:false},hi:{rolled:true}};if(TRIMS.wk_van_m){await use("wk_van_m");st.cargoAt="seat";car.cargo=1100;td=tilt("wk_van_m",250);car.cargo=0}
 const ok2=!ta.lo.rolled&&ta.lo.mx===0&&ta.hi.rolled&&!tb.lo.rolled&&tb.hi.rolled&&tb.thr<ta.thr&&tc.thr<ta.thr&&td.thr<ta.thr&&!td.lo.rolled&&td.hi.rolled;
 P(ok1&&ok2&&!s0.rolled&&!v0.rolled&&v1.ssf<v0.ssf,`T8 tilt table: Camry tips at ${ta.thr.toFixed(2)} g (95%: lift ${(ta.lo.mx*57.3).toFixed(1)}°, 115%: rolled ${ta.hi.rolled}); Tahoe at ${tc.thr.toFixed(2)} g; loaded box van (2,425 lb inside, 550 lb on the roof rack) at ${td.thr.toFixed(2)} g (95%: rolled ${td.lo.rolled}, 115%: ${td.hi.rolled}); Transit with 1,980 lb on the roof at ${tb.thr.toFixed(2)} g (95%: rolled ${tb.lo.rolled}, 115%: rolled ${tb.hi.rolled}) · `+`SSF (track / 2h): `+rows.map(r=>`${r[0]} ${r[1].toFixed(2)}`).join(", ")+` · 50 mph J-turn, Camry: peak ${s0.ay.toFixed(2)} g, wheel-lift ${(s0.mx*57.3).toFixed(1)}°, rolled ${s0.rolled} · 45 mph J-turn, Transit empty SSF ${v0.ssf.toFixed(2)} lift ${(v0.mx*57.3).toFixed(1)}° rolled ${v0.rolled}; peak ${v0.ay.toFixed(2)} g; with 1,980 lb on the roof SSF ${v1.ssf.toFixed(2)} peak ${v1.ay.toFixed(2)} g lift ${(v1.mx*57.3).toFixed(1)}° rolled ${v1.rolled} (on dry flat pavement the tyres slide before the threshold, as in NHTSA's tests)`)}
// ---- 9: the semi's three axle groups against the federal limits, and the tandem slide
{const L={tractor:19000,trailer:14500,cargo:46500,xc:23.5};const sl=htSlideFor(L),a=sl.r,b=htAxles({...L,kt:35,fw:sl.fw}),tkB=scaleTicketRig(b),tkA=scaleTicketRig(a),
  f=r=>`steer ${Math.round(r.steer)}, drive ${Math.round(r.drive)}, trailer ${Math.round(r.trailer)}, gross ${Math.round(r.gross)}`;
 const sum=Math.abs(a.steer+a.drive+a.trailer-a.gross)<1,heavy=htAxles({...L,cargo:52000,kt:41});
 P(sum&&a.gross===80000&&!a.over.length&&!tkA.over.length&&tkB.over.includes("Trailer tandem")&&heavy.over.includes("gross"),`T9 80,000 lb rig (19,000 tractor, 14,500 van, 46,500 cargo): slide set to ${sl.kt} ft, fifth wheel ${sl.fw} ft ahead of the drive tandem: ${f(a)} lb, scale says ${tkA.over.length?"OVER "+tkA.over:"within limits"} · tandem slid to 35 ft: ${f(b)}, scale flags ${tkB.over.join(", ")||"nothing"} · 85,500 lb: over ${heavy.over.join(", ")}`)
 // AI semis: gross from tare + cargo, never over 80,000; heavier pulls less
 const cs=[];for(let i=0;i<200;i++){const c={semi:{t:"freightliner_cascadia_sleeper",r:i%3?"dryvan":"reefer"},pers:{a:0.65,b:2.2}};htAssign(c);cs.push(c)}
 const maxG=Math.max(...cs.map(c=>c.semi.ax.gross)),minG=Math.min(...cs.map(c=>c.semi.ax.gross)),lo=cs.find(c=>c.semi.ax.gross===minG),hi=cs.find(c=>c.semi.ax.gross===maxG);
 P(maxG<=80000&&lo.pers.a>hi.pers.a,`T9b 200 AI semis: gross ${Math.round(minG)}–${Math.round(maxG)} lb; empty pulls ${lo.pers.a.toFixed(2)} m/s², loaded ${hi.pers.a.toFixed(2)} m/s²; illegal axle groups ${cs.filter(c=>c.semi.ax.over.length).length}`)
 // the scale: a ticket whose axles add up to the car's weight
 await use("chv_silverado_1500_lt");car.cargo=500*LB;scaleSet();reset(SCALE.x,SCALE.y,Math.PI/2);st.gear="P";SIM(6,()=>{inp.brkT=1});car.vx=0;scaleTick(0.1);SCALE.last=0;let tk=null;SCALE.cb=[t=>tk=t];for(let i=0;i<20;i++)scaleTick(0.1);
 const want=(WT.M)/LB,dbg=`car ${car.px.toFixed(1)},${car.py.toFixed(1)} v ${car.vx.toFixed(2)} scale ${SCALE.x},${SCALE.y} walk ${st.walk} t ${SCALE.t.toFixed(1)}`;P(tk&&Math.abs(tk.gross-want)/want<0.01,`T9c scale ticket: ${tk?tk.rows.map(r=>r[0]+" "+Math.round(r[1])).join(", "):"no ticket "+dbg} lb; truck + driver + 500 lb is ${Math.round(want)} lb`)}
// ---- 10: an EV's and a hybrid's energy over the same city loop with and without 800 lb (energy = engine output + battery output, regen counted back)
{const vT=t=>{const c=t%22;return c<8?13.4*c/8:c<14?13.4:c<20?13.4*(20-c)/6:0};   // a speed trace: 0-30 mph in 8 s, 6 s cruise, 6 s down to a stop, 2 s stopped
 const loop=(kg)=>{reset(X,Y0,Math.PI/2);car.cargo=kg;const H=car.hyb;H.soc=0.7;st.gear="D";SIM(0.5);let E=0;const y0=car.py;
   SIM(66,(t)=>{E+=((H.Pe||0)+(H.Pb||0))*0.02;const e=vT(t+0.6)-car.vx;inp.thrT=clamp(e*0.8+(vT(t+0.6)>0.1?0.08:0),0,1);inp.brkT=clamp(-e*0.5,0,1);inp.steerT=clamp(-(car.px-X)*0.2-wrapPi(car.psi-Math.PI/2)*1.2,-1,1)});
   return {E,d:car.py-y0}};
 const out=[];let ok=true;
 for(const [k,kind] of [["m3_lrrwd","EV"],["camry25","hybrid"]]){if(!TRIMS[k])continue;await use(k);const a=loop(0),b=loop(800*LB);const ua=a.E/a.d,ub=b.E/b.d,drop=1-ua/ub,mr=800/(WT.curb/LB);
   ok=ok&&drop>0.03&&drop<mr;out.push(`${k} (${kind}, +800 lb = +${(mr*100).toFixed(0)}% mass): ${(ua*1609/3.6e6*1000).toFixed(0)} → ${(ub*1609/3.6e6*1000).toFixed(0)} Wh/mi, range −${(drop*100).toFixed(1)}%`)}
 P(ok&&out.length===2,"T10 city speed trace (0-30 mph in 8 s, 6 s cruise, 6 s stop, ×3): "+out.join(" · ")+" (EPA rule of thumb: about 1-2% per 100 lb in stop-and-go)")}
// ---- 11: momentum in a car-to-car hit: my Δp equals minus theirs, within 5%
{await use("chv_silverado_1500_lt");reset(X,Y0,Math.PI/2);car.cargo=(6000-4594-180)*LB;SIM(1);wtTick();car.vx=15;car.vy=0;car.r=0;const m=WT.M,mO=3200*LB,p0=m*car.vx,psi=car.psi,n=[Math.cos(psi),Math.sin(psi)],cp=[car.px+n[0]*2.3,car.py+n[1]*2.3];
 const R=hitResponse(n,0.01,cp,[0,0],mO,0.25),dpMe=m*car.vx-p0,dpO=R.j/1;   // the other body gets +j along n
 const e=Math.abs(dpMe+dpO)/Math.abs(dpO),vO=dpO/mO,eM=Math.abs(m*15-(m*car.vx+mO*vO))/(m*15);
 const sevO=2*m/(m+mO);P(e<0.05&&eM<0.05&&Math.abs(R.sev/sevO-mO/m)<0.01,`T11 ${Math.round(m/LB)} lb pickup at 15 m/s (33.6 mph) into a stopped ${Math.round(mO/LB)} lb car: my Δp ${dpMe.toFixed(0)}, theirs ${dpO.toFixed(0)} N·s (off ${(e*100).toFixed(2)}%), total momentum kept within ${(eM*100).toFixed(2)}%; pickup ends at ${car.vx.toFixed(2)} m/s (Δv ${(15-car.vx).toFixed(2)}), car at ${vO.toFixed(2)} m/s (Δv ${vO.toFixed(2)}): Δv ratio ${(vO/(15-car.vx)).toFixed(3)} vs mass ratio ${(m/mO).toFixed(3)}; damage severity pickup ×${R.sev.toFixed(2)}, car ×${sevO.toFixed(2)}`)}
// ---- 12: work loads change as you work
{const out=[];let ok=true;
 if(TRIMS.wk_dump_m){await use("wk_dump_m");reset(X,Y0,Math.PI/2);SIM(0.2);eqTick(0.02);wtTick();const full=WT.M,r0=WT.rear;EQ.dumpT=1;for(let i=0;i<400;i++)eqTick(0.02);wtTick();const empt=WT.M;ok=ok&&full-empt>5000&&WT.rear<r0;out.push(`dump truck ${Math.round(full/LB)} → ${Math.round(empt/LB)} lb after tipping (rear axle ${Math.round(r0/LB)} → ${Math.round(WT.rear/LB)})`);EQ.dumpT=0;for(let i=0;i<400;i++)eqTick(0.02)}
 if(TRIMS.wk_garbage_m){await use("wk_garbage_m");reset(X,Y0,Math.PI/2);SIM(0.2);eqTick(0.02);wtTick();const a=WT.M;for(let s=0;s<5;s++){car.vx=0;for(let i=0;i<260;i++)eqTick(0.02);car.vx=5;eqTick(0.02)}car.vx=0;wtTick();ok=ok&&WT.M-a>(5*150-1)*LB&&WT.M-a<(5*400+1)*LB;out.push(`garbage truck after 5 stops +${Math.round((WT.M-a)/LB)} lb`)}
 if(TRIMS.wk_plow_m){await use("wk_plow_m");reset(X,Y0,Math.PI/2);SIM(0.2);eqTick(0.02);wtTick();const a=WT.M;EQ.salt=true;car.vx=13.4;for(let i=0;i<Math.round(1609.34/13.4/0.02);i++)eqTick(0.02);car.vx=0;wtTick();const d=(a-WT.M)/LB;ok=ok&&Math.abs(d-300)<6;out.push(`salt truck: 1 mile spreading drops ${d.toFixed(0)} lb (300 lb/lane-mile)`);EQ.salt=false}
 P(ok&&out.length===3,"T12 "+out.join(" · "))}
// ---- 14: tires over their rating, a blowout on a low tire, part weights and the weight-reduction tune
{await use("f150_xlt");reset(X,Y0,Math.PI/2);st.cargoAt="bed";car.cargo=3800*LB;SIM(1);SAFE.tp=[35,35,35,35];wtTick();wtFxTick(0.02);wtTick();const over=WTX.worst,warn=!!(WT.warn&64);
 const F=faultOf();F.flat=-1;SAFE.tp=[35,35,26,26];car.vx=31;let tBlow=null;for(let i=0;i<7200&&tBlow==null;i++){wtFxTick(1);if(F.flat>=0)tBlow=i}F.flat=-1;try{faultSave()}catch(e){}SAFE.tp=[35,35,35,35];car.vx=0;car.cargo=0;wtFxTick(0.02);
 await use("camry25");reset(X,Y0,Math.PI/2);st.dummies=3;SIM(0.5);const t=tuneCur(),save=t.wp;t.wp={};wtPartsRefresh();wtTick();const a=WT.M;t.wp={wr2:1,lw:1};wtPartsRefresh();wtTick();const b=WT.M;t.wp=save||{};wtPartsRefresh();st.dummies=0;
 P(over>1&&warn&&tBlow!=null&&Math.abs((a-b)/LB-(210+32+2*180))<3,`T14 F-150 with 3,800 lb in the bed: rear tire at ${Math.round(over*100)}% of its rating (warning ${warn}); at 70 mph on 26 psi rear tires it blew out after ${tBlow!=null?Math.round(tBlow/60)+" min":"never"} · Camry with 3 passengers, stage 2 weight reduction + forged wheels: ${Math.round(a/LB)} → ${Math.round(b/LB)} lb (−210 −32 lb, and 2 rear passengers can't ride)`)}
// ---- 7b: the loaded-semi table for spec test 7
{const rows=[35000,60000,80000].map(lb=>[lb,htPerf(lb)]);P(rows[2][1].t60>rows[0][1].t60*1.6&&rows[2][1].stop>rows[0][1].stop&&Math.abs(rows[2][1].stop-292)<30,"T7 semi (455 hp): "+rows.map(([lb,r])=>`${lb.toLocaleString("en-US")} lb: 0-60 ${r.t60.toFixed(0)} s, 60-0 ${r.stop.toFixed(0)} ft`).join(" · ")+" (CDL manual at 55 mph: 32 ft lag + 216 ft braking, scaled to 60 mph about 292 ft)")}
// ---- 13: AI mass math for 100 cars
{const cs=[];for(let i=0;i<100;i++)cs.push({mdl:["camry","f150","rav4"][i%3],kind:"ai",id:i});const n=2000,t0=performance.now();let z=0;for(let k=0;k<n;k++)for(const c of cs)z+=tmMass(c,null);const ms=(performance.now()-t0)/n;
 P(ms<0.2,`T13 AI mass for 100 cars: ${(ms*1000).toFixed(1)} µs per frame (budget 200 µs)`)}
return o.join("\n")})()
