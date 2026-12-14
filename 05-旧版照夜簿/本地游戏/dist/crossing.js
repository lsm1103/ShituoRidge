import {rite,relics,rules} from './ritual.js'
import * as T from 'three'
import {carve,palace} from './scenery.js'
import {books} from './volumes.js'

const base=-310,span=30
const clamp=T.MathUtils.clamp
const hallZ=i=>base-i*span
function profile(book,z){
 const u=clamp((base-z)/span,0,7),i=Math.min(6,Math.floor(u)),d=(u-i)*span
 const t=clamp((d-9)/12,0,1),lerp=a=>a[i]*(1-t)+a[i+1]*t
 return {x:lerp(book.path),y:lerp(book.height),half:t>0&&t<1?3.15:9.4,i,d}
}
export function crossing(scene,mats){
 let book=null,n=-1,step=0,sequence=0,root=null,marks=[],traps=[],barrier,stamp=''
 const signs=[];let ritual=null
 function leave(){
  if(root){
   scene.remove(root)
   root.traverse(o=>{if(o.userData.owned){o.geometry.dispose();if(o.isSprite){o.material.map.dispose();o.material.dispose()}}})
   for(const m of signs)m.dispose()
  }
  ritual=null;root=null;book=null;traps=[];marks=[];signs.length=0;sequence=0
 }
 function enter(id,index=0){
  leave();book=books[id];n=id;step=index;root=new T.Group();scene.add(root)
  const batches=new Map(),dummy=new T.Object3D()
  function material(color,glow=false){
   const m=glow?new T.MeshBasicMaterial({color}):new T.MeshStandardMaterial({color})
   signs.push(m);return m
  }
  const gold=material(book.color,true),red=material(0x891d11),bronze=material(0x986134)
  function box(m,x,y,z,w,h,d,angle=0){
   if(!batches.has(m))batches.set(m,[])
   dummy.position.set(x,y,z);dummy.rotation.y=angle;dummy.scale.set(w,h,d);dummy.updateMatrix()
   batches.get(m).push(dummy.matrix.clone())
  }
  function label(x,y,z,word){
   const c=document.createElement('canvas');c.width=c.height=128;const ctx=c.getContext('2d')
   ctx.fillStyle='#151610';ctx.fillRect(8,8,112,112);ctx.strokeStyle='#d4a96b';ctx.lineWidth=3;ctx.strokeRect(10,10,108,108)
   ctx.font='bold 84px serif';ctx.textAlign='center';ctx.fillStyle='#ffe5ac';ctx.fillText(word,64,94)
   const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace
   const m=new T.Sprite(new T.SpriteMaterial({map}));m.userData.owned=true;m.position.set(x,y,z);m.scale.setScalar(1.5);root.add(m);marks.push(m)
  }
  for(let i=0;i<8;i++){
   const x=book.path[i],z=hallZ(i),y=book.height[i]
   box(mats.stone,x,y-10.2,z,19,20,18.6)
   relics({n,box,mats,red,gold,bronze,x,y,z,i})
   for(const sign of [-1,1]){
    box(mats.stone,x+sign*10.25,y-9.14,z+2,2.13,18,3.72)
    for(let j=0;j<6;j++){
     const w=1.2+j*.21
     box(mats.stone,x+sign*10.25,y-1.16+j*.16,z+2,w,.19,w)
    }
   }
   for(let r=-4;r<=4;r++)for(let s=-4;s<=4;s++)box(i===3?mats.wood:mats.stone,x+2.1*r,y-.13,z+2*s,2.09,.26,1.99)
   for(const a of [-1,1]){
    for(let r=-4;r<=4;r++){
     box(mats.stone,x+9.27*a,y+.47,z+r*2,.39,1,.4)
     box(bronze,x+9.27*a,y+1,z+r*2,.47,.11,.47)
     if(r%2===0)box(gold,x+9.27*a,y+1.22,z+r*2,.17,.32,.17)
    }
    box(mats.wood,x+9.27*a,y+.67,z,.21,.19,17)
    for(const b of [-1,1]){
     box(mats.stone,x+6.25*a,y+.36,z+b*8.92,6,.75,.43)
     box(bronze,x+6.25*a,y+.76,z+b*8.92,6,.085,.53)
    }
    const X=x+a*4.3
    box(red,X,y+3,z-8, .54,6.2,.54)
    for(const h of [.24,.6,4.62,5.1,5.88])box(bronze,X,y+h,z-8,.68,.17,.68)
    box(mats.wood,X,y+5.44,z-8,2.15,.35,1.4)
    box(gold,X-a*.86,y+4.04,z-8,.48,.89,.48)
    box(red,X-a*.86,y+3.36,z-8,.068,.5,.067)
    if(n===0||n===4)carve(root,'松',x+10.25*a,y-.46,z+2,1.45,i+a)
    if(n===1||n===3)palace(root,x+17*a,y-6,z,1.08,n===1?2:4,a*.14)
    if(n===2||n===3)carve(root,n===2?'狮':'钟',x+12.5*a,y+4,z-5,2.24,-a*1.22)
    if(n===2)for(let j=0;j<6;j++){
     box(mats.iron,x+13*a,y+1,z+j*3-7,.25,39,.25)
     box(red,x+13*a,y+4,z+j*3-7,1.64,4,.34)
    }
    if(n===1)for(let j=0;j<6;j++)box(gold,x+a*(8+j*.97),y+3.7+j*.55,z-2,.34,.62,.34)
   }
   box(mats.wood,x,y+5.66,z-8,12,.39,.84);box(bronze,x,y+5.95,z-8,12.7,.17,.98)
   if(i===3)book.story[3][2].forEach((v,j)=>{
    const [dx,dz]=pedestals[j];label(x+dx,y+2.44,z+dz,v)
    carve(root,'钟',x+dx,y+.28,z+dz,.64)
    box(bronze,x+dx,y+.14,z+dz,1.47,.28,1.47)
   })
   if(i===7){palace(root,x,y-1,z-19,2.1,4);carve(root,'狮',x,y+4,z-9.35,2.34)}
   if(i%2===0&&n!==2)carve(root,'狮',x,y+5.74,z-8,.68)
   if(i===7)break
   const dx=book.path[i+1]-x,angle=-Math.atan2(dx,12),len=Math.hypot(dx,12)
   for(let j=0;j<32;j++){
    const Z=z-9-(j+.5)*12/32,p=profile(book,Z)
    box(n===2?mats.iron:mats.wood,p.x,p.y-.25,Z,6.52,.5,.366)
    for(const s of [-1,1]){
     box(bronze,p.x+3.19*s,p.y+.77,Z,.14,.12,len/30,angle)
     if(j%4===0)box(mats.wood,p.x+3.19*s,p.y+.4,Z,.18,1.23,.18)
    }
   }
   if(n===0)for(let j=0;j<3;j++){
    const Z=z-11-j*4,p=profile(book,Z),safe=(j*(n%2+1)+i+n)%3-1
    for(let k=-1;k<=1;k++){
     const X=p.x+k*2
     if(k===safe){box(gold,X,p.y+.16,Z,.62,.045,.62,Math.PI/4);continue}
     const m=new T.Mesh(new T.BoxGeometry(1.82,.064,1.14),material(0xf54218,true));m.userData.owned=true
     m.position.set(X,p.y+.18,Z);root.add(m)
     traps.push({m,i,j,k,y:p.y})
    }
   }
  }
  if(n>0)ritual=rite({n,root,profile,book,material,hallZ})
  for(const [m,list] of batches){
   const o=new T.InstancedMesh(new T.BoxGeometry(),m,list.length);o.userData.owned=true
   list.forEach((matrix,i)=>o.setMatrixAt(i,matrix));o.receiveShadow=true;o.castShadow=list.length<400;root.add(o)
  }
  barrier=new T.Group();root.add(barrier)
  for(let j=-6;j<=6;j++){
    const bar=new T.Mesh(new T.BoxGeometry(.16,3.7,.17),j%2?mats.wood:bronze)
    bar.userData.owned=true;bar.position.x=j*.51;barrier.add(bar)
  }
  for(let j of [-1,0,1]){
    const bar=new T.Mesh(new T.BoxGeometry(6.5,.18,.25),red);bar.userData.owned=true
    bar.position.y=j*1.39;barrier.add(bar)
  }
  carve(barrier,'狮',0,.32,.18,.55)
  
  if(n===1||n===4)boxWater()
  function boxWater(){
   const sea=new T.Mesh(new T.PlaneGeometry(180,320),material(n===1?0x163540:0x385560));sea.rotation.x=-Math.PI/2;sea.position.set(0,-5.2,base-110);sea.userData.owned=true;root.add(sea)
  }
 }
 const pedestals=[[-6,1],[0,-5],[6,1]]
 function target(){
  const [title,,,order]=book.story[step]
  return [book.path[step],hallZ(step),step===3?title+' · '+sequence+'/3':title]
 }
 function walk(x,z){
  const p=profile(book,z)
  return Math.abs(x-p.x)<p.half&&z<=base+8.7&&z>=hallZ(step)-8
 }
 function near(pos){
  if(step===3)return pedestals.findIndex(([x,z])=>Math.hypot(pos.x-book.path[3]-x,pos.z-hallZ(3)-z)<2.1)
  const [x,z]=target();return Math.hypot(pos.x-x,pos.z-z)<2.4?0:-1
 }
 function press(i){
  const answer=book.story[3][3]
  if(+answer[sequence]!==i){sequence=0;return false}
  return ++sequence===3?'done':true
 }
 function frame(t,pos,state,hurt){
  ritual?.(t,pos,state,hurt)
  barrier.position.set(book.path[step],book.height[step]+1.8,hallZ(step)-8);barrier.visible=step!==7
  marks.forEach((m,j)=>m.material.color.setHex(book.story[3][3].slice(0,sequence).includes(''+j)?0x56ff92:0xffffff))
  for(const {m,i,j,k,y} of traps){
   const live=n===0||Math.sin(t*(1.7+n*.32)+i+j*2+(n===3?k*3:0))>-.32
   m.material.color.setHex(live?0xff4013:0x592323)
   m.position.y=y+(live?.24:.08)
   if(state.mode==='play'&&live&&Math.abs(pos.z-m.position.z)<.62&&Math.abs(pos.x-m.position.x)<.99&&state.dodge<=0&&state.invuln<=0&&stamp!==m.uuid){
    stamp=m.uuid;hurt(11+n*2)
   }
  }
 }
 function map(c,w,h,pos){
  const at=(x,z)=>[w/2+x*1.76,h-28-(pos.z-z)*2.5]
  c.clearRect(0,0,w,h);c.beginPath();c.lineWidth=9;c.strokeStyle='#98714e'
  book.path.forEach((x,i)=>{c.lineTo(...at(x,hallZ(i)))})
  c.stroke()
  function dot(x,z,r,color){c.fillStyle=color;c.beginPath();c.arc(...at(x,z),r,0,Math.PI*2);c.fill()}
  book.path.forEach((x,i)=>dot(x,hallZ(i),14,'#655249'))
  if(step===3)pedestals.forEach(([x,z])=>dot(book.path[step]+x,hallZ(step)+z,4,'#ffd287'))
  else dot(...target().slice(0,2),5,'#ffd287')
  dot(pos.x,pos.z,4,'white')
 }
 return {enter,leave,target,near,press,frame,walk,map,next(){step++},height:(x,z)=>profile(book,z).y,
  get rule(){return rules[n]},get active(){return !!book},get book(){return book},get step(){return step},get id(){return n},get sequence(){return sequence},direction(z){const a=profile(book,z+1),b=profile(book,z-5);return Math.atan2(a.x-b.x,6)}}
}
