import * as THREE from 'three';
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const Y=V(0,1,0);
const at=(p,a)=>({p,a});
const idle=at([.151,.510,-.085],[.12,.96,-.23]);
// Points are in the actor's space, facing -Z. The unit vector is the direction
// from the grip to the striking end, not from the wrist to the elbow.
const swings={
  0:[at([.242,.651,-.008],[.89,.25,-.17]),at([.192,.674,-.191],[.77,.15,-.69]),at([.109,.644,-.263],[-.06,.04,-1]),at([.008,.602,-.211],[-.73,.02,-.69])],
  1:[at([.039,.642,-.139],[-.87,.08,-.49]),at([.070,.664,-.240],[-.60,.15,-.83]),at([.156,.626,-.274],[.11,.09,-.99]),at([.187,.603,-.222],[.63,.13,-.78])],
  2:[at([.227,.769,-.055],[.69,.70,.03]),at([.167,.734,-.226],[.52,.30,-.78]),at([.117,.611,-.290],[.03,-.23,-.97]),at([.068,.526,-.215],[-.39,-.47,-.79])],
  heavy:[at([.206,.895,-.022],[.26,.80,.55]),at([.138,.782,-.213],[.20,.48,-.86]),at([.124,.629,-.293],[.05,-.32,-.95]),at([.125,.501,-.208],[-.04,-.65,-.76])]
};
const dodge=at([.230,.568,-.152],[.48,.8,-.37]);
const ease=x=>{x=THREE.MathUtils.clamp(x,0,1);return x*x*(3-2*x);};
export function weaponTrack(action,height,pose={},out={}){
 const p=out.p??=V(0,0,0), a=out.a??=V(0,0,0);
 let prev=idle,next=idle,t=0;
 if(action?.phase==='dodge'){next=dodge;t=Math.sin(Math.PI*THREE.MathUtils.clamp(action.progress,0,1));}
 else if(action?.phase&&['wind','active','recover'].includes(action.phase)){
   const [loaded,entry,impact,follow]=swings[action.type==='heavy'?'heavy':action.variant]??swings[0];
   const q=THREE.MathUtils.clamp(action.progress,0,1);
   if(action.phase==='wind'){
     if(q<.64){prev=idle;next=loaded;t=ease(q/.64);}
     else{prev=loaded;next=entry;t=ease((q-.64)/.36);}
   }else if(action.phase==='active'){
     if(q<.46){prev=entry;next=impact;t=ease(q/.46);}
     else{prev=impact;next=follow;t=ease((q-.46)/.54);}
   }else{prev=follow;next=idle;t=ease(q);}
 }
 p.set(...prev.p.map((v,i)=>v+(next.p[i]-v)*t)).multiplyScalar(height);
 a.set(...prev.a.map((v,i)=>v+(next.a[i]-v)*t)).normalize();
 if(!action){p.z+=.082*(pose.rArm??0);p.y+=.032*Math.abs(pose.rArm??0);}
 return out;
}

// Short, geometry-only finger curl. Keep wrist and palm root fixed; move the
// distal skin around the model's exported grip socket without adding a rig.
export function curlGrip(visual,hand,socket){
 if(!hand||!socket||socket.parent!==hand)return;
 const center=socket.position, v=V(0,0,0);
 visual.traverse(mesh=>{
   if(!mesh.isSkinnedMesh||mesh.material?.name!=='Skin')return;
   const id=mesh.skeleton.bones.indexOf(hand);if(id<0)return;
   const skin=mesh.geometry.attributes.skinIndex,weights=mesh.geometry.attributes.skinWeight;
   const geo=mesh.geometry.clone(),p=geo.attributes.position;
   for(let i=0;i<p.count;i++){
     const w=[weights.getX(i),weights.getY(i),weights.getZ(i),weights.getW(i)];
     const j=[skin.getX(i),skin.getY(i),skin.getZ(i),skin.getW(i)];
     const power=j.reduce((sum,x,k)=>sum+(x===id?w[k]:0),0);
     if(power<.45)continue;
     v.fromBufferAttribute(p,i);mesh.localToWorld(v);hand.worldToLocal(v);
     const len=v.y-center.y-.003;if(len<=0)continue;
     const theta=Math.min(2.83,len/.039),r=THREE.MathUtils.clamp(v.x-center.x+.028,.025,.060);
     v.x-=r*(1-Math.cos(theta))*power;
     v.y-=Math.max(0,len-.041*Math.sin(theta))*power;
     hand.localToWorld(v);mesh.worldToLocal(v);p.setXYZ(i,v.x,v.y,v.z);
   }
   p.needsUpdate=true;geo.computeVertexNormals();mesh.geometry=geo;
 });
}

export function makeArmGrip(stage,shoulder,elbow,hand,socket,weapon,height){
 if(!shoulder||!elbow||!hand||!socket||socket.parent!==hand)return null;
 const world=o=>o.getWorldPosition(V(0,0,0));
 const a=world(shoulder).distanceTo(world(elbow)),b=world(elbow).distanceTo(world(hand));
 if(a<.02||b<.02)return null;
 const socketInv=socket.quaternion.clone().invert();
 const scale=hand.getWorldScale(V(0,0,0)).y/stage.getWorldScale(V(0,0,0)).y;
 const gripOffset=socket.position.clone().multiplyScalar(scale);
 const q=new THREE.Quaternion(), d=new THREE.Quaternion(), parent=new THREE.Quaternion(), stageQ=new THREE.Quaternion(), armQ=new THREE.Quaternion();
 const s=V(0,0,0),target=V(0,0,0),to=V(0,0,0),pole=V(0,0,0),bend=V(0,0,0),cur=V(0,0,0),want=V(0,0,0);
 const track={};weapon.name='right-hand-weapon';
 const aim=(bone,child,end)=>{
   bone.getWorldPosition(cur);want.copy(end).sub(cur).normalize();
   child.getWorldPosition(to).sub(cur).normalize();
   d.setFromUnitVectors(to,want);bone.getWorldQuaternion(armQ).premultiply(d);
   bone.parent.getWorldQuaternion(parent).invert();bone.quaternion.copy(armQ).premultiply(parent);
   bone.updateWorldMatrix(false,true);
 };
 return (action,pose)=>{
   weaponTrack(action,height,pose,track);
   q.setFromUnitVectors(Y,track.a);
   stage.getWorldQuaternion(stageQ);
   const handLocal=q.clone().multiply(socketInv);
   target.copy(gripOffset).applyQuaternion(handLocal).negate().add(track.p);
   stage.localToWorld(target);
   shoulder.getWorldPosition(s);
   to.copy(target).sub(s);
   const len=THREE.MathUtils.clamp(to.length(),Math.abs(a-b)+.007,a+b-.011);
   const line=to.normalize().clone();
   target.copy(s).addScaledVector(line,len);
   pole.set(height*.46,height*.68,height*.115);stage.localToWorld(pole).sub(s);
   pole.addScaledVector(line,-pole.dot(line));
   if(pole.lengthSq()<.0001)pole.set(1,0,0).addScaledVector(line,-line.x);
   pole.normalize();
   const along=(a*a-b*b+len*len)/(2*len);
   bend.copy(s).addScaledVector(line,along).addScaledVector(pole,Math.sqrt(Math.max(0,a*a-along*along)));
   aim(shoulder,elbow,bend);aim(elbow,hand,target);
   hand.parent.getWorldQuaternion(parent).invert();
   hand.quaternion.copy(stageQ).multiply(handLocal).premultiply(parent);
   hand.updateWorldMatrix(false,true);
   weapon.position.copy(socket.getWorldPosition(cur));stage.worldToLocal(weapon.position);
   weapon.quaternion.copy(q);
 };
}
