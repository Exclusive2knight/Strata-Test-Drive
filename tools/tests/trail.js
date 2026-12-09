// the kit world's railroad: a level crossing's gates come down before the train, the AI queues at them and nobody is on the track
// while the train goes through; then the gates lift and traffic moves on
(async()=>{const out=[];if(!TRAIN.xing||!TRAIN.xing.length)return ["no crossings"];out.push("crossings "+TRAIN.xing.length+", loop "+(TRAIN.pts.L/1000).toFixed(1)+" km");
  resetCar({free:true,x:WORLD.x0+50,y:WORLD.y0+50,h:0});st.power=true;st.started=true;st.gear="P";car.vx=0;
  const x=TRAIN.xing[1];xingMeasure(x);cars=[];xingApp(x,1,0,0);const E_=x.re.e,u=x.re.u;const a=newCar(E_,1,Math.max(5,u-260),0),b=newCar(E_,-1,Math.max(5,E_.L-u-260),0);cars.push(a,b);TRAIN.s=x.s-700;let onTrack=0,queued=0,downSeen=false,upAfter=false,hits0=hits;
  for(let k=0;k<900;k++){SIMSTEP(0.1);trainTick(0.1);const d=((x.s-TRAIN.s)%TRAIN.pts.L+TRAIN.pts.L)%TRAIN.pts.L;
    if(x.down)downSeen=true;if(downSeen&&!x.down)upAfter=true;
    const tr=d<40||d>TRAIN.pts.L-TRAIN.len-10;   /* the train is on the crossing */
    for(const c of cars){if(c.kind!=="ai"||c.wx===undefined)continue;const dd=Math.hypot(c.wx-x.x,c.wy-x.y);if(tr&&dd<4)onTrack++;if(x.down&&dd<40&&c.v<0.5)queued=Math.max(queued,1)}if(k%100===0)out.push([k,d|0,x.down,a.s|0,a.v.toFixed(1),b.s|0,b.v.toFixed(1)].join(' '))
    if(upAfter&&k>700)break}out.push('a passed '+(a.s>u+20)+' b passed '+(b.s>E_.L-u+20));
  out.push(`gates down ${downSeen}, up again ${upAfter}, cars waited ${!!queued}, AI on the crossing with the train there: ${onTrack} samples, crashes ${hits-hits0}`);return out})()
