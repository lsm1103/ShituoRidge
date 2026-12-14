// 五声音阶、余响与战鼓。只在玩家开启声音后生成。
export function score(ctx){
 const out=ctx.createGain(),delay=ctx.createDelay(),echo=ctx.createGain()
 out.gain.value=.3;out.connect(ctx.destination);out.connect(delay)
 delay.delayTime.value=.38;echo.gain.value=.31;delay.connect(echo);echo.connect(delay);echo.connect(ctx.destination)
 const noise=ctx.createBuffer(1,ctx.sampleRate*2,ctx.sampleRate)
 const data=noise.getChannelData(0)
 for(let i=0;i<data.length;i++)data[i]=Math.random()*2-1
 const wind=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),air=ctx.createGain()
 wind.buffer=noise;wind.loop=true;filter.type='bandpass';filter.frequency.value=360;air.gain.value=.093
 wind.connect(filter).connect(air).connect(out);wind.start()
 function note(f,d,v,percussion=false){
  const now=ctx.currentTime,o=ctx.createOscillator(),g=ctx.createGain()
  o.type=percussion?'sine':'triangle'
  o.frequency.setValueAtTime(f,now)
  if(percussion)o.frequency.exponentialRampToValueAtTime(43,now+.25)
  g.gain.setValueAtTime(0,now);g.gain.linearRampToValueAtTime(v,now+.018);g.gain.exponentialRampToValueAtTime(.0001,now+d)
  o.connect(g).connect(out);o.start();o.stop(now+d)
 }
 let i=0,next=0
 const melody=[0,7,10,7,12,14,17,14,12,7,5,2,0,-5,-2,-5]
 return (battle,zone,mute)=>{
  const now=ctx.currentTime
  out.gain.setTargetAtTime(mute?0:.32,now,.07);if(now<next||mute)return
  const f=146.83*2**((melody[(i+zone*3)%16])/12)
  if(i%4!==3){note(f,2.9,.14);note(f*2.001,1.05,.054);note(f*3,.59,.029)}
  if(i%4===0)note(73.41,4,.19)
  if(battle){note(i%2?106:149,.42,i%2?.25:.58,true)}
  filter.frequency.setTargetAtTime(302+Math.cos(i*.9)*100,now,.5)
  next=now+(battle?.39:i%4===3?1.73:.84);i++
 }
}
