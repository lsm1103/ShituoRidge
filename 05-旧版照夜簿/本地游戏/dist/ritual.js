// 五条路各有自己的通行法则。碰撞和提示共用同一个动画时钟。
import * as T from 'three'
export const rules=[
 '寻金菱过雪桥，绕开烧红的木板。',
 '河灯会沿栈道逆流而上。往两侧让，或闪避穿过。',
 '铜印落下前，脚下会亮起红圈。留意下一块落印处。',
 '紫色声障封路。靠近后用照骨灯破障，也可以闪避穿过。',
 '水面有三缕归魂，触碰青火可回血。朱火会夺走气血。'
]
export function rite({n,root,profile,book,material,hallZ}){
 const list=[]
 function mesh(geometry,color){
  const o=new T.Mesh(geometry,material(color,true));o.userData.owned=true;root.add(o);return o
 }
 for(let i=0;i<7;i++){
  for(let j=0;j<(n===3?1:3);j++){
   const z=hallZ(i)-11-4*j
   const m=mesh(n===1?new T.OctahedronGeometry(.83,1):n===2?new T.BoxGeometry(3.85,2.6,1.68):n===3?new T.TorusGeometry(2.85,.09,8,40):new T.OctahedronGeometry(.45,0),n===1?0xff8a32:n===2?0x7b301c:n===3?0xd895ff:0x6effe1)
   const ring=mesh(new T.RingGeometry(.77,1,32),n===3?0xb147eb:n===4?0x47ffd5:0xff3b1a)
   ring.rotation.x=-Math.PI/2
   if(n===3){
    for(let k=1;k<7;k++){
     const echo=mesh(new T.TorusGeometry(k*.41,.016,5,40),0x935bdf)
     m.add(echo)
    }
   }
   const flare=n===4?mesh(new T.OctahedronGeometry(.57,1),0xff440e):null
   list.push({i,j,z,m,ring,flare,spent:false,cooldown:0})
  }
 }
 let lastWard=0
 return function(t,pos,state,hurt){
  const lamp=state.wardCooldown>lastWard+.5
  lastWard=state.wardCooldown
  for(const s of list){
   const {i,j,m,ring,flare}=s
   if(s.spent)continue
   let z=s.z,x=0,dx=.98,dz=.77,live=true
   if(n===1){
    const u=(t*.206+j/3+i*.17)%1
    z=hallZ(i)-21+u*12
    x=Math.sin(t*1.7+j*2+i)*2.28
   }
   if(n===2){
    const cycle=(t*.34+i*.3+j*.23)%1
    live=cycle>.6&&cycle<.82
    x=(i+j)%2?1:-1;dx=1.95;dz=.95
    ring.material.color.setHex(cycle<.32?0x44281c:live?0xffa11d:0xff3812)
    m.scale.y=1;m.rotation.y=0
    m.position.y=profile(book,z).y+1.32+4*clamp((Math.abs(cycle-.71)-.11)*8)
   }
   if(n===3){z-=4;dx=3.2;dz=.6}
   const p=profile(book,z)
   m.position.x=p.x+x;m.position.z=z
   if(n!==2)m.position.y=p.y+1+.16*Math.sin(t*3+j)
   if(n===3)m.rotation.z=t
   else if(n!==2)m.rotation.y=t*1.72
   ring.scale.set(dx,dz,1);ring.position.set(m.position.x,p.y+.16,z)
   if(n===3&&lamp&&Math.abs(z-pos.z)<4.6){
    m.visible=ring.visible=false;s.spent=true;continue
   }
   const close=Math.abs(pos.z-z)<dz
   if(n===4){
    m.position.x=p.x+Math.sin(j*2+i)*1.88;ring.position.x=m.position.x
    flare.position.set(p.x+2.32*Math.sin(t*1.88+j),p.y+.7,z)
    if(close&&Math.abs(pos.x-m.position.x)<.83&&m.visible&&state.mode==='play'){
      state.health=Math.min(100,state.health+9);ring.visible=m.visible=false
    }
   }
   if(state.mode==='play'&&live&&close&&Math.abs(pos.x-(flare??m).position.x)<dx&&state.dodge<=0&&t>s.cooldown){
     if(hurt(12+n))s.cooldown=t+1.3
   }
  }
 }
}
const clamp=v=>Math.max(0,Math.min(1,v))

// 卷中证物，均安置在廊柱内侧
export function relics({n,box,mats,red,gold,bronze,x,y,z,i}){
 const {wood,stone,iron}=mats
 const side=i%2?-1:1
 const a=x+side*6.8
 if(n===0){
  for(const s of [-1,1])box(wood,a+s*.76,y+.65,z,.13,.14,5.8)
  box(red,a,y+1.43,z,1.56,1.57,1.89)
  for(const s of [-1,1])for(const k of [-1,1])box(bronze,a+.78*s,y+1.52,z+k*.94,.11,1.98,.11)
  for(let k=0;k<4;k++)box(wood,a,y+2.24+k*.11,z,2.22-k*.36,.14,2.32-k*.29)
  box(gold,a,y+2.84,z,.17,.24,.17)
  for(let j=-4;j<=4;j++)box(j%2?wood:bronze,a+.12*j,y+1.67,z+.961,.065,.65,.052)
 }else if(n===1){
  box(wood,a,y+.87,z,3.71,.18,1.71)
  for(const s of [-1,1]){
   box(wood,a+1.67*s,y+1.66,z,.17,3.44,.17)
   box(gold,a+1.35*s,y+2.53,z,.29,.62,.31)
  }
  box(red,a,y+3.26,z,4.4,.22,2.71)
  for(let j=0;j<7;j++)box(stone,a+j*.39-1.16,y+1,z,.26,.19,.33)
 }else if(n===2){
  for(let k=0;k<6;k++){
   box(wood,a,y+k*.62+.08,z,4.52,.14,.94)
   for(let j=-4;j<=4;j++){
    const h=.32+.12*Math.cos(j+k)
    box(j%3?bronze:red,a+j*.44,y+k*.62+.16+h*.5,z,.38,h,.82)
    box(iron,a+j*.44,y+k*.62+.16+h*.5,z+.42,.05,h,.04)
   }
  }
  for(const s of [-1,1])box(wood,a+2.18*s,y+1.64,z,.18,3.3,1)
 }else if(n===3){
  for(let k=0;k<11;k++){
   const h=2+Math.sin(k*1.7+i)*1.6
   box(bronze,a+k*.34-1.7,y+h/2,z,.21,h,.21)
   box(gold,a+k*.34-1.7,y+h,z,.22,.13,.22)
  }
 }else{
  for(const s of [-1,1]){
   box(wood,a+s*1.09,y+1.64,z,.14,3.32,.14)
   box(red,a+s*.77,y+2.07,z,.47,2.12,.08)
   for(let j=0;j<4;j++)box(gold,a+s*.77,y+1.47+j*.36,z+.054,.17,.17,.04,.72)
  }
  box(bronze,a,y+3.2,z,2.85,.15,.23)
 }
}
