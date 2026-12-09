// the road surface simulation (SURF): rain runs off and pools, tyres throw it aside and aquaplane in it, it freezes below 31F, snow settles and tyres pack ruts
(async()=>{const out=[];resetCar({free:true,x:-204,y:30,h:1.57});st.power=true;st.started=true;car.vx=0;st.wx=true;
 setWeather("rain",true);WX.w=1;out.push("wxOn "+wxOn()+" active "+surfActive());const t0=performance.now();for(let k=0;k<1200;k++){wtrTick(0.05);surfTick(0.05)}
 const N=SURF.N;let maxw=0,wet=0,deep=0,road=0,nan=0;for(let k=0;k<N*N;k++){if(SURF.b[k]!==SURF.b[k]){nan++;continue}if(SURF.rd[k])road++;maxw=Math.max(maxw,SURF.w[k]);if(SURF.w[k]>0.0005)wet++;if(SURF.w[k]>0.005)deep++}
 out.push(`60 s of rain: ${((performance.now()-t0)/1200).toFixed(2)} ms/step, paved cells ${road}, unsampled ${nan}, max ${(maxw*1000).toFixed(1)} mm, wet ${wet}, >5mm ${deep}, total ${SURF.stats.tot.toFixed(3)} m3`);
 // drive through it
 let aq=0;car.vx=30;for(let k=0;k<60;k++){surfTick(0.05);const m=surfMu(car.px,car.py,30);if(m&&m.aq)aq++;car.px+=Math.cos(car.psi)*1.5;car.py+=Math.sin(car.psi)*1.5}out.push("spray particles "+SURF.sp.length+", aquaplane samples "+aq);
 // freeze
 st.tempF=20;for(let k=0;k<600;k++){surfTick(0.05)}let ic=0;for(let k=0;k<N*N;k++)if(SURF.ice[k]>0.0004)ic++;out.push("after 30 s at 20F: icy cells "+ic);
 // snow
 st.tempF=24;setWeather("snow",true);WX.w=1;WXR.snow=0.8;for(let k=0;k<400;k++){wtrTick(0.05);surfTick(0.05)}let sn=0,mx=0;for(let k=0;k<N*N;k++){if(SURF.sn[k]>0.02)sn++;mx=Math.max(mx,SURF.sn[k])}out.push("snow cells "+sn+" max "+(mx*100).toFixed(1)+" cm");
 car.vx=8;for(let k=0;k<40;k++){surfTick(0.05);car.px+=Math.cos(car.psi)*0.4;car.py+=Math.sin(car.psi)*0.4}let pk=0;for(let k=0;k<N*N;k++)if(SURF.pk[k]>0.5)pk++;out.push("packed rut cells "+pk);
 st.tempF="auto";return out})()
