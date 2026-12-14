import * as T from 'three'

// 两位卷中守门人与现实的狮将共用骨架，各自有独立的场地招式。
export function duel(scene,hero,state,combat,realm,heightAt,sound){
 const root=new T.Group()
 scene.add(root)
 const zones=[],rings=[]
 let boss=null,next=0,last=0
 for(let i=0;i<7;i++){
  const m=new T.Mesh(new T.RingGeometry(.91,1,52),new T.MeshBasicMaterial({color:0xff7852,transparent:true,depthWrite:false,side:T.DoubleSide}))
  const glow=new T.Mesh(new T.CircleGeometry(1,52),m.material.clone())
  const beam=new T.Mesh(new T.CylinderGeometry(.8,.98,1,24,1,true),m.material.clone())
  m.rotation.x=glow.rotation.x=-Math.PI/2
  const group=new T.Group();group.add(m,glow,beam);group.visible=false;root.add(group)
  rings.push({group,m,glow,beam})
 }
 function spawn(i,x,z,r,delay,color){
  const {group,m,glow,beam}=rings[i]
  for(const v of [m,glow,beam])v.material.color.setHex(color)
  group.position.set(x,heightAt(x,z)+.15,z);group.scale.set(r,1,r);group.visible=true
  zones.push({i,x,z,r,delay,hit:false})
 }
 function reset(){
  zones.length=0;boss=null
  for(const o of rings)o.group.visible=false
 }
 return function(dt){
  if(!state.battling){if(boss)reset();return}
  if(state.mode!=='play')return
  const e=combat.enemies.find(v=>v.type==='boss'&&v.hp>0)
  if(!e){reset();return}
  if(boss!==e){reset();boss=e;next=3;last=0}
  const p=hero.group.position
  const id=realm.active?realm.id:-1
  if((next-=dt)<=0&&!zones.length){
   sound('bell')
   if(id===3){
    // 声浪依次追向玩家身后
    for(let i=0;i<4;i++)spawn(i,p.x,p.z+(i-1)*2.6,1.68,1.45+i*.33,0xb088ff)
   }else if(id===4){
    for(let i=-3;i<=3;i++)spawn(i+3,p.x+2.41*i,p.z,1.55,1.65,0x52dce4)
   }else{
    spawn(0,p.x,p.z,1.9,1.67,0xff6121)
    for(let i=0;i<5;i++){
     const a=i*1.256+last
     spawn(i+1,p.x+3.86*Math.cos(a),p.z+3.86*Math.sin(a),1.25,2.16,0xfdb546)
    }
   }
   next=e.phase===1?8.7:6.3;last+=.7
  }
  for(let j=zones.length-1;j>=0;j--){
   const a=zones[j],{m,glow,beam,group}=rings[a.i]
   a.delay-=dt
   const live=a.delay<=0,fade=live?Math.max(0,1+a.delay*2):1
   m.material.opacity=.91*fade;glow.material.opacity=live?.57*fade:.08+.16*Math.max(0,1-a.delay)
   const h=live?5*fade:.08
   beam.position.y=h*.5;beam.scale.y=h;beam.material.opacity=live?.72*fade:.26
   if(live&&!a.hit){
    a.hit=true
    if(Math.hypot(a.x-p.x,a.z-p.z)<a.r&&state.dodge<=0)combat.hurt(13)
   }
   if(!fade){group.visible=false;zones.splice(j,1)}
  }
  e.signal=zones.length?'地纹将起 · 离开光圈':e.phase===2?'二相 · 连扫后防震地':'看准收势再出手'
 }
}
