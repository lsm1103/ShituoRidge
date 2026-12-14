import * as T from 'three'
import {GLTFLoader} from './vendor/addons/loaders/GLTFLoader.js'

const ready=typeof Image==='undefined'?Promise.resolve(null):new GLTFLoader().loadAsync('./art/ridge.glb').then(({scene})=>{
 scene.traverse(o=>{
  if(!o.isMesh)return
  o.receiveShadow=true;o.castShadow=o.material.name!=="叶"
  if(o.material.name==='灯'){o.material.emissive.setHex(0xff7623);o.material.emissiveIntensity=2.6}
 })
 return scene
}).catch(console.error)
export function carve(group,name,x,y,z,k=1,angle=0){
 const root=new T.Group()
 root.position.set(x,y,z);root.scale.setScalar(k);root.rotation.y=angle;group.add(root)
 ready.then(src=>{if(src)root.add(src.getObjectByName(name).clone())})
 return root
}
export function palace(group,x,y,z,k,tiers,angle=0){
 for(let i=0;i<tiers;i++){
  carve(group,'楼',x,y,z,k,angle)
  y+=k*4.75;k*=.84
 }
}
export function ambience({scene,world,hero,pos,glowTexture,mats}){
 const town=new T.Group();scene.add(town)
 for(const sign of [-1,1]){
  for(let i=0;i<7;i++){
   const z=12-i*4.6,x=sign*(7.1+Math.sin(i*41+sign)*1.45)
   carve(town,'松',x,world.heightAt(x,z)-.3,z,.74+Math.sin(i)*.26,i)
  }
  palace(town,sign*10,1,-17,1.05,3,sign*.09)
  carve(town,'狮',sign*4.3,2.45,-10.15,1.05,-sign*.23)
  for(let i=0;i<5;i++){
   const z=-30-i*31
   palace(town,sign*(19+i%2*5),3,z,1.38,3+i%2,sign*.34)
   carve(town,'松',sign*8,0,z+5,1.7,i)
  }
 }
 palace(town,0,6.1,-17,.86,2)
 carve(town,'狮',0,18,-42,5.1)
 carve(town,'钟',0,5,-117,2.23)
 carve(town,'狮',0,12,-125,4.7)
 const sky=new T.Mesh(new T.SphereGeometry(164,64,32),new T.MeshBasicMaterial({side:T.BackSide,fog:false,toneMapped:false,color:0x899fa8,depthWrite:false}))
 sky.rotation.y=Math.PI/2-.26
 sky.renderOrder=-100
 if(typeof Image!=='undefined')new T.TextureLoader().load('./art/sky.jpg',m=>{m.repeat.set(-1,.78);m.offset.set(1,.3);m.colorSpace=T.SRGBColorSpace;sky.material.map=m;sky.material.color.setHex(0xffffff);sky.material.needsUpdate=true;scene.add(sky)})
 const sparks=new T.BufferGeometry(),points=new Float32Array(3*540)
 for(let i=0;i<points.length;i++)points[i]=Math.random()*30-15
 sparks.setAttribute('position',new T.BufferAttribute(points,3))
 const flecks=new T.Points(sparks,new T.PointsMaterial({color:0xffb453,size:.098,map:glowTexture(),transparent:true,blending:T.AdditiveBlending,depthWrite:false}))
 scene.add(flecks)
 const flame=new T.PointLight(0xff9142,4,5,2);scene.add(flame)
 const fog=new T.Group(),map=glowTexture();scene.add(fog)
 for(let i=0;i<26;i++){
  const o=new T.Sprite(new T.SpriteMaterial({map,color:0xaecfde,transparent:true,opacity:.13,depthWrite:false,blending:T.AdditiveBlending}))
  o.scale.set(20+i%4*6,2+i%6,1);fog.add(o)
 }
 const arc=new T.Mesh(new T.RingGeometry(1.22,1.47,46,1,0,2.52),new T.MeshBasicMaterial({color:0xffbc61,blending:T.AdditiveBlending,transparent:true,depthWrite:false,side:T.DoubleSide}))
 hero.group.add(arc);arc.position.y=1.06;arc.rotation.x=-1.3
 const burst=new T.Group();scene.add(burst)
 const mat=new T.MeshBasicMaterial({color:0xffc171,transparent:true,depthWrite:false,blending:T.AdditiveBlending})
 for(let i=0;i<25;i++){
  const s=new T.Mesh(new T.BoxGeometry(.022,.022,.21),mat);s.rotation.set(Math.random()*6,Math.random()*6,0);burst.add(s)
 }
 let ttl=0
 return {
  impact(p){burst.position.copy(p);burst.position.y+=1.15;ttl=.29},
  update(t,dt,state,camera){
   town.visible=pos.z>-200
   town.children.forEach(o=>o.visible=Math.abs(o.position.z-pos.z)<48)
   sky.position.copy(camera.position)
   flame.position.set(pos.x-.6,pos.y+1.47,pos.z+.48);flame.intensity=1.46+.3*Math.sin(t*7)
   flecks.position.set(pos.x,pos.y+3,pos.z);flecks.rotation.y=t*.047
   for(let i=1;i<points.length;i+=3)points[i]=(points[i]+15+dt*(.43+i%7*.11))%30-15
   sparks.attributes.position.needsUpdate=true
   fog.children.forEach((o,i)=>o.position.set(pos.x+Math.sin(i*34+t*.09)*13,pos.y-.8+i%5*.65,Math.floor((pos.z+i*3)/78)*78-i*3+39))
   const a=state.motion
   arc.visible=a?.phase==='active'||(a?.phase==='recover'&&a.progress<.29)
   if(arc.visible){
    const q=a.phase==='active'?a.progress:.99+a.progress*3
    arc.rotation.z=.1+(q-.4)*(a.variant===1?-1:1);arc.scale.setScalar(a.type==='heavy'?1.54:1.31)
    arc.material.opacity=.62*Math.min(1,2-q)
   }
   ttl-=dt;burst.visible=ttl>0
   if(burst.visible){mat.opacity=ttl/.29;burst.children.forEach((o,i)=>{o.position.set(0,0,0);o.translateZ((.29-ttl)*(i%8+2));o.position.y-=4*(.29-ttl)**2})}
  }
 }
}
