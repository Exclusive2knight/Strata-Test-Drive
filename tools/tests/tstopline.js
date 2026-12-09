// revamp: where traffic waits at the new world's lights and stop signs: cars stopped on a red or a stop, how far short of the junction piece's
// edge (its painted stop bar is just inside it). Inside the piece (in the crosswalk) is what this catches
(async()=>{resetCar({free:true,x:0,y:470,h:-1.57});st.power=true;st.started=true;st.gear="P";car.vx=0;cars=[];spawnTraffic(140);let inside=0,ok=0,worst=0,where="";
for(let k=0;k<1200;k++){SIMSTEP(0.1);if(k%10)continue;for(const c of cars){if(c.kind!=="ai"||!c.e||c.jn||Math.abs(c.v||0)>0.3)continue;const dir=c.dir||1,n=dir>0?c.e.b:c.e.a;if(!n||n.kind!=="x"||!n.legs)continue;
  const l=n.legs.find(l=>l.e===c.e&&(l.end===1)===(dir>0));if(!l||!(l.r>0))continue;const P=c.e.pts0;if(!P)continue;const cp=l.end===0?P[1]:P[P.length-2],reach=Math.hypot(cp[0]-n.x,cp[1]-n.y),d=Math.hypot(c.wx-n.x,c.wy-n.y)-2.3;   /* front bumper */
  if(d>reach+12)continue;if(d<reach-3.5){inside++;if(reach-d>worst){worst=reach-d;where=c.e.name+" "+(c.wx|0)+","+(c.wy|0)}}else ok++}}
return `stopped at junctions: ${ok} at the line, ${inside} past it (worst ${worst.toFixed(1)} m in, ${where})`})()
