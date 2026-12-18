/* Exchange Plaza garage: from the B1 aisle round the helix down to B2 (issue #196). Logs wall hits; it must reach B2 (-7.2). TRIM env: window.TT */
(async()=>{const out=[];const S=SITES.find(s=>s.k==="ugarage"),W=(X,Z)=>[S.cx+X,S.cy-Z];siteLoad(S);for(let k=0;k<200&&!S.m;k++)await new Promise(r=>setTimeout(r,250));if(!S.m)return "no garage";
for(const tr of (window.TT||["camry_se","ram_2500_lar"])){setTrim(tr,true);cars.length=0;const WH=[];const _c2=window.crashFx;window.crashFx=function(v,w){if(v>0.3)WH.push(`${w} @X${(car.px-S.cx).toFixed(1)},Z${(S.cy-car.py).toFixed(1)} z${(car.zb||0).toFixed(2)}`);return _c2.apply(this,arguments)};
  const p0=W(36.5,10);resetCar({free:true,x:p0[0],y:p0[1],h:Math.PI/2,z:-3.6});car.vx=0;st.power=true;sys.epb=false;st.gear="D";st.started=true;
  const path=[[36.5,6.5],[36.02,3.76],[34.63,1.36],[32.5,-0.43],[29.89,-1.38],[27.11,-1.38],[24.5,-0.43],[22.37,1.36],[20.98,3.76],[20.5,6.5],[20.98,9.24],[22.37,11.64],[24.5,13.43],[27.11,14.38],[29.89,14.38],[32.5,13.43],[34.63,11.64],[36.02,9.24],[36.5,6.5],[36.5,-3]].map(p=>W(p[0],p[1]));let i=0,ok=false,t0=0,zmin=9;
  SIM(60,tt=>{t0=tt;const p=path[i];if(Math.hypot(p[0]-car.px,p[1]-car.py)<2.2){if(i<path.length-1)i++;else{ok=true;return false}}const a=wrapPi(Math.atan2(path[i][1]-car.py,path[i][0]-car.px)-car.psi);inp.steerT=inp.steer=clamp(-a*2,-1,1);
    inp.thrT=inp.thr=car.vx<2.5?0.3:0;inp.brkT=inp.brk=car.vx>3.5?0.3:0;zmin=Math.min(zmin,car.zb)});
  window.crashFx=_c2;out.push(`${tr} W${(BODY_HW*2).toFixed(2)} L${(BODY_HL*2).toFixed(2)}: ${ok?"made it":"STUCK at wp "+i} in ${t0.toFixed(0)} s · X${(car.px-S.cx).toFixed(1)},Z${(S.cy-car.py).toFixed(1)} z ${car.zb.toFixed(2)} min ${zmin.toFixed(2)} · hits ${WH.length} ${WH.slice(0,4).join(" | ")}`)}
return out.join("\n")})()
