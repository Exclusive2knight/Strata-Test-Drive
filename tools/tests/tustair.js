/* Exchange Plaza garage stair cores (issue #197): a car must NOT climb (or drop into) the stairs beside the glass lifts on B2, B1 or the plaza;
   the stair box itself never stops a person on foot (the importer's own walls inside the stairwell still stop them part-way, same as before). Prints how far into each stairwell the car got and the highest/lowest height it reached. */
(async()=>{const out=[];const S=SITES.find(s=>s.k==="ugarage"),W=(X,Z)=>[S.cx+X,S.cy-Z];siteLoad(S);for(let k=0;k<200&&!S.m;k++)await new Promise(r=>setTimeout(r,250));if(!S.m)return "no garage";
setTrim("camry_se",true);cars.length=0;
// [name, model X start, Z, floor height]: each drives east (+X) into a stairwell entrance
const C=[["west core B2",-27,48,-7.2],["west core B1",-27,48,-3.6],["west core B1 (down flight)",-27,51.5,-3.6],["west core plaza",-27,51.5,0],
         ["east core B2",-1,48,-7.2],["east core B1",-1,48,-3.6],["east core plaza",-1,51.5,0]];
let bad=0;
for(const [nm,X,Z,y] of C){const p=W(X,Z);resetCar({free:true,x:p[0],y:p[1],h:0,z:y});GREF=y+0.5;car.vx=0;st.power=true;sys.epb=false;st.gear="D";st.started=true;
  let xmax=-99,zmax=-99,zmin=99;SIM(9,()=>{inp.steerT=inp.steer=0;inp.thrT=inp.thr=car.vx<3?0.35:0;inp.brkT=inp.brk=0;xmax=Math.max(xmax,car.px-S.cx);zmax=Math.max(zmax,car.zb);zmin=Math.min(zmin,car.zb)});
  const x0=X<-10?-22:4,into=xmax+BODY_HL-x0,climbed=zmax-y>0.4||y-zmin>0.4;if(climbed||into>0.6)bad++;
  out.push(`${nm}: front ${into.toFixed(2)} m into the stairwell, height ${zmin.toFixed(2)}..${zmax.toFixed(2)} (floor ${y}) ${climbed||into>0.6?"<-- GOT ONTO THE STAIRS":"blocked"}`)}
// on foot: B1 west core, walk east up the flight towards the landing (-1.8); info only
{const p=W(-23.5,48);resetCar({free:true,x:W(-27,44)[0],y:W(-27,44)[1],h:0,z:-3.6});st.walk={x:p[0],y:p[1],z:-3.6,h:0,v:0,ph:0,P:{skin:0,shirt:1,sc:1},cyBase:0};look.yaw=0;
  const f0=FOOT.jy;FOOT.jy=1;let zmax=-99,xm=-99;for(let t=0;t<4;t+=0.02){walkUpdate(0.02);zmax=Math.max(zmax,st.walk.z);xm=Math.max(xm,st.walk.x-S.cx)}FOOT.jy=f0;
  out.push(`on foot, B1 west core: reached X ${xm.toFixed(1)}, height up to ${zmax.toFixed(2)} (info: the same as without the stair box)`);st.walk=null}
out.push(bad?`FAIL (${bad})`:"OK");return out.join("\n")})()
