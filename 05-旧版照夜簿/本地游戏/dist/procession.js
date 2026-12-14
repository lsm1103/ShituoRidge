import * as T from 'three'

// 风幡与灯影。风从峡谷沿斜坡吹来，固定上沿，逐排衰减。
function silk(){
 const c=document.createElement('canvas');c.width=160;c.height=512
 const ctx=c.getContext('2d')
 ctx.fillStyle='#882517';ctx.fillRect(0,0,160,512)
 ctx.strokeStyle='#d79c57';ctx.lineWidth=4;ctx.strokeRect(13,10,134,476)
 ctx.strokeRect(20,18,120,462)
 ctx.textAlign='center';ctx.font='bold 84px serif';ctx.fillStyle='#e1b56c'
 ;[...'狮驼城'].forEach((v,i)=>ctx.fillText(v,80,155+i*104))
 for(let i=0;i<970;i++){
   ctx.fillStyle=i%2?'#33161044':'#e6b27933'
   ctx.fillRect(160*Math.random(),512*Math.random(),1+Math.random()*5,.7+Math.random())
 }
 const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace
 return tex
}
export function procession(scene,glowTexture){
 const cloth=new T.PlaneGeometry(1.06,4.3,8,20),fabric=new T.MeshStandardMaterial({map:silk(),side:T.DoubleSide,roughness:.93})
 const group=new T.Group();scene.add(group)
 const position=cloth.attributes.position
 const poles=new T.MeshStandardMaterial({color:0x3a2219})
 const pole=new T.CylinderGeometry(.057,.074,7.8,8)
 const lights=new T.SpriteMaterial({color:0xff7a24,map:glowTexture(),transparent:true,opacity:.62,depthWrite:false,blending:T.AdditiveBlending})
 for(const side of [-1,1]){
  for(const [x,z,angle] of [[5.73,-8,.16],[7,-26,.38],[5.66,-49,.37],[6,-82,.18],[6.4,-115,.19],[6,-128,.3]]){
   const staff=new T.Mesh(pole,poles)
   staff.position.set(side*x,3.72,z);group.add(staff)
   const cross=staff.clone();cross.position.set(side*(x-.64),7.31,z);cross.scale.y=.22;cross.rotation.z=Math.PI/2;group.add(cross)
   const banner=new T.Mesh(cloth,fabric);banner.position.set(side*(x-.65),5.18,z);banner.rotation.y=side*angle
   banner.castShadow=true;group.add(banner)
  }
  for(let j=0;j<2;j++){
   const light=new T.Sprite(lights);light.position.set(side*(j?4.82:2.74),j?2.74:2.92,-9.88)
   light.scale.setScalar(j?1.24:3.36);group.add(light)
  }
 }
 const ribbon=new T.Mesh(new T.PlaneGeometry(.1,1.3,3,16),new T.MeshStandardMaterial({color:0x8a1e12,side:T.DoubleSide}))
 ribbon.position.set(-.083,1.52,.175);ribbon.geometry.translate(0,-.65,0)
 const edge=ribbon.geometry.attributes.position
 return (t,pos,hero,gait)=>{
  if(!ribbon.parent)hero.group.add(ribbon)
  for(let i=0;i<edge.count;i++){
   const p=Math.floor(i/4)/16
   edge.setXYZ(i,(i%4-1.5)*.038-p*(.41+.16*Math.sin(6*p-t*4)),-p*(.72-.35*gait)+.11*p*Math.cos(p*8-t*4),p*(.84+gait*.36)+(i%4)*.012)
  }
  edge.needsUpdate=true;ribbon.geometry.computeVertexNormals()
  group.visible=pos.z>-200
  if(!group.visible)return
  group.children.forEach(o=>o.visible=Math.abs(o.position.z-pos.z)<34)
  for(let i=0;i<position.count;i++){
   const p=Math.floor(i/9)/20,a=i%9
   position.setZ(i,p*(.55+.42*Math.sin(t*2-p*6))+.09*Math.sin(a*1.3+p*4-t))
   position.setX(i,(a-4)*.1325+p*(.33+.24*Math.sin(t*1.84-p*5)))
   position.setY(i,2.15-p*4.3+(p===1&&a%3===0?.21:0))
  }
  position.needsUpdate=true;cloth.computeVertexNormals()
 }
}
