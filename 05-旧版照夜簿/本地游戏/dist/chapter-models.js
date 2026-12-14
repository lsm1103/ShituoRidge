import {carve} from './scenery.js'
import * as THREE from 'three';
import { GLTFLoader } from './vendor/addons/loaders/GLTFLoader.js';
import { clone } from './vendor/addons/utils/SkeletonUtils.js';
import {distanceCycle,motionPose} from './chapter-motion.js';
import {dress,paletteFor} from './chapter-costume.js?v=4';
import {curlGrip,makeArmGrip} from './chapter-grip.js';

const MODELS = {
  player:{file:'v3/player.glb',alt:'v3/guard.glb',height:1.77,skipHead:true},
  npc:{file:'v3/survivor.glb',height:1.70},
  market:{file:'v3/witness.glb',height:1.63},
  clerk:{file:'v3/clerk.glb',alt:'v3/witness.glb',height:1.77},
  survivor:{file:'v3/player.glb',height:1.68},
  witness:{file:'v3/witness.glb',height:1.77},
  stone:{file:'v3/guard.glb',height:2.13},
  scout:{file:'v3/guard.glb',height:1.83},
  echo:{file:'v3/beast.glb',height:1.46,quadruped:true},
  boss:{file:'v3/boss.glb',alt:'v3/guard.glb',height:2.43,skipHead:true},
};
const abs=path=>new URL(path,import.meta.url).href;
const loader=new GLTFLoader(),loading=new Map(),applied=new WeakSet();
function preload(file){
 if(!loading.has(file))loading.set(file,loader.loadAsync(abs('./models/'+file)).catch(e=>{console.warn('角色素材无法加载：',file,e);return null;}));
 return loading.get(file);
}

function canonical(name){
 return name.toLowerCase().replace(/^mixamorig[0-9]*[:_.-]?/,'').replace(/[^a-z0-9]+/g,'');
}
const centers={head:['head','head01','headbone'],spine:['spine02','chest','upperchest','spine01','spine','spine1','spine2','spine05','spine04']};
const aliases={
 Arm:['upperarm','uparm','arm','shoulderarm'], Elbow:['lowerarm','forearm','elbow'],
 Leg:['upperleg','upleg','thigh','legupper'], Knee:['lowerleg','calf','shin','knee','leglower','leg'],
 Hand:['hand','wrist'], Foot:['foot','ankle']
};
function findDriver(visual,stage){
 const bones=new Map();
 visual.traverse(o=>{if(o.isBone)bones.set(canonical(o.name),o);});
 const find=(...ns)=>ns.map(n=>bones.get(n)).find(Boolean);
 const get=(part,side)=>{const short=side[0];return find(...aliases[part].flatMap(n=>[n+short,short+n,side+n,n+side,n+'01'+short,n+'01'+side,n+'02'+short,n+'02'+side]));};
 const d={};
 const px=new THREE.Vector3(1,0,0),py=new THREE.Vector3(0,1,0),pz=new THREE.Vector3(0,0,1);
 const qStage=stage.getWorldQuaternion(new THREE.Quaternion());
 const plan=(bone,aimChild=null)=>{
  if(!bone)return null;
  const p=bone.parent.getWorldQuaternion(new THREE.Quaternion()).invert();
  const transform=qStage.clone().premultiply(p);
  let base=bone.quaternion.clone();
  if(aimChild){
   const from=aimChild.getWorldPosition(new THREE.Vector3()).sub(bone.getWorldPosition(new THREE.Vector3())).normalize().applyQuaternion(p);
   const down=new THREE.Vector3(0,-1,0).applyQuaternion(transform);
   if(from.dot(down)<.82)base.premultiply(new THREE.Quaternion().setFromUnitVectors(from,down));
  }
  const x=px.clone().applyQuaternion(transform),y=py.clone().applyQuaternion(transform),z=pz.clone().applyQuaternion(transform);
  const q1=new THREE.Quaternion(),q2=new THREE.Quaternion(),q3=new THREE.Quaternion();
  return (a=0,b=0,c=0)=>bone.quaternion.copy(q1.setFromAxisAngle(z,c)).multiply(q2.setFromAxisAngle(y,b)).multiply(q3.setFromAxisAngle(x,a)).multiply(base);
 };
 for(const [prefix,side] of [['l','left'],['r','right']]){
   const arm=get('Arm',side),elbow=get('Elbow',side),leg=get('Leg',side),knee=get('Knee',side);
   d[prefix+'Arm']=plan(arm,elbow);d[prefix+'Elbow']=plan(elbow);d[prefix+'Leg']=plan(leg);d[prefix+'Knee']=plan(knee);
   d[prefix+'ShoulderJoint']=arm;d[prefix+'ElbowJoint']=elbow;
   d[prefix+'Hand']=get('Hand',side);d[prefix+'Foot']=get('Foot',side);
 }
 d.head=plan(find(...centers.head));d.spine=plan(find(...centers.spine));
 d.ready=Boolean(d.lArm&&d.rArm&&d.lLeg&&d.rLeg);
 return d;
}
export function fitActor(data,rig,role,style=MODELS[role]){
 const vis=clone(data.scene);
 const stage=new THREE.Group();stage.name='rendered-actor';
 const turn=new THREE.Group(), fitted=new THREE.Group();
 fitted.rotation.y=style.yaw??Math.PI;
 fitted.add(vis);turn.add(fitted);stage.add(turn);
 fitted.updateMatrixWorld(true);
 const box=new THREE.Box3().setFromObject(fitted,true),size=box.getSize(new THREE.Vector3()),c=box.getCenter(new THREE.Vector3());
 if(!Number.isFinite(size.y)||size.y<.03)return false;
 const h=style.height,ratio=h/size.y;turn.scale.setScalar(ratio);fitted.position.set(-c.x,-box.min.y,-c.z);
 if(role==='boss')turn.scale.x*=1.15;
 if(role==='stone')turn.scale.x*=1.07;
 if(style.quadruped)vis.userData.beast=true;
 const [main,trim,accent]=paletteFor(role),paintCache=new Map();
 function paint(source){
  if(!paintCache.has(source)){
   const mat=source.clone(),n=(source.name??'').toLowerCase();
   // Leave photographed skin, eyes and teeth intact. Scope recoloring to garments.
   if(role==='boss'){
     mat.color?.multiply(new THREE.Color(0xa08068));
   }
   if(style.quadruped){
     mat.color?.multiply(new THREE.Color(0x9c7b9f));
     if(mat.emissiveIntensity!==undefined){mat.emissive?.setHex(0x28182c);mat.emissiveIntensity=.34;}
   }
   if(/boot|cape|shirt|cloth|pants|trouser|sleeve|drape|mhclo|wrap|tunic|coat|outfit|armor|robe/.test(n)){
    const color=/wrap|drape|cape|shirt/.test(n)?accent:/armor|plate/.test(n)?trim:main;
    mat.color?.lerp(new THREE.Color(color),mat.map?.20:.68);
    if('roughness' in mat)mat.roughness=Math.max(.67,mat.roughness);
   }
   paintCache.set(source,mat);
  }
  return paintCache.get(source);
 }
 vis.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;
     o.material=Array.isArray(o.material)?o.material.map(paint):paint(o.material);}});
 stage.scale.setScalar(1/Math.max(.01,Math.abs(rig.group.scale.y)));rig.group.add(stage);
 rig.group.updateMatrixWorld(true);
 const d=style.quadruped?{}:findDriver(vis,stage);
 const styleBits=dress(stage,role,h,{skipBodyDetails:!['player','boss'].includes(role),skipHead:style.skipHead||style.quadruped});
 if(role==='player'){
   carve(styleBits.head,'笠',0,.078,0,1.06).rotation.x=-.057
   const scarf=new THREE.Mesh(new THREE.TorusGeometry(.152,.042,8,28),new THREE.MeshStandardMaterial({color:0x741817}))
   scarf.rotation.x=1.36;scarf.rotation.y=.22;scarf.position.y=-.12;styleBits.head.add(scarf)
 }
 if(role==='boss')carve(styleBits.head,'狮',0,.01,-.11,.228,Math.PI)
 const socket=role==='player'?vis.getObjectByName('WeaponR'):null;
 if(socket)curlGrip(vis,d.rHand,socket);
 const grip=socket&&makeArmGrip(stage,d.rShoulderJoint,d.rElbowJoint,d.rHand,socket,styleBits.right,h);
 const shoulderMounts=['l','r'].map((k,i)=>{
   const joint=d[k+'ShoulderJoint'], piece=styleBits.shoulderPlates[i];
   if(!piece||!joint)return null;
   const rest=joint.getWorldQuaternion(new THREE.Quaternion()).premultiply(stage.getWorldQuaternion(new THREE.Quaternion()).invert()).invert();
   return {joint,piece,rest,i};
 }).filter(Boolean);
 const cycle=distanceCycle(role,rig.group.position.x,rig.group.position.z);
 const mix=new THREE.AnimationMixer(vis);
 const clips=data.animations??[];
 const gaitClip=clips.find(c=>/^walk$/i.test(c.name));
 const gaitAction=gaitClip&&!d.ready?mix.clipAction(gaitClip):null;
 if(gaitAction)gaitAction.reset().play();
 let jaw=null; if(style.quadruped)vis.traverse(o=>{if(o.isBone&&/^jaw/i.test(o.name))jaw=o;});
 const jawBase=jaw?.quaternion.clone(),jawRotation=new THREE.Quaternion(),jawAxis=new THREE.Vector3(1,0,0);
 let filtered=0,then=null;
 const current=new THREE.Vector3(),worldHand=new THREE.Quaternion(),stageInv=new THREE.Quaternion(),restHands={};
 for(const [k,part] of [['l','left'],['r','right']]){
  const thing=styleBits[part],joint=d[k+'Hand'];
  if(joint){
   stageInv.copy(stage.getWorldQuaternion(new THREE.Quaternion())).invert();
   restHands[k]=joint.getWorldQuaternion(new THREE.Quaternion()).premultiply(stageInv).invert();
  }else thing.position.set(k==='l'?-.16*h:.16*h,.48*h,-.021*h);
 }
 const baseAnimate=rig.animate, oldSet=rig.setWeapon;
 rig.setWeapon=(name,ward)=>{oldSet?.(name,ward);styleBits.setWeapon(name);};
 rig.animate=(t,moving=0,legacy=0,action=null)=>{
   const delta=then==null?0:Math.max(0,Math.min(.08,t-then));then=t;
   filtered+=(moving-filtered)*(1-Math.exp(-delta*(moving?16:22)));
   const phase=cycle(rig.group.position.x,rig.group.position.z);
   const pose=motionPose(role,t,filtered,{...action,gaitPhase:phase});
   const fight=action&&action.phase!=='idle';
   stage.position.set(0,pose.lift/rig.group.scale.y,-pose.reach/rig.group.scale.y);
   stage.rotation.set(pose.lean,pose.twist*.47,pose.roll);
   if(style.quadruped){
     const q=THREE.MathUtils.clamp(action?.progress??0,0,1),wind=action?.phase==='wind',hit=action?.phase==='active';
     const crouch=wind?Math.sin(q*Math.PI*.5):hit?.32*(1-q):0;
     stage.position.y=-.16*crouch/rig.group.scale.y+pose.lift*.45/rig.group.scale.y;
     stage.position.z=-(hit?.26*Math.sin(q*Math.PI)+.14:wind?-.12*crouch:pose.reach)/rig.group.scale.y;
     stage.rotation.x=-.13*crouch+(hit?.22:0);
     if(jaw)jaw.quaternion.copy(jawBase).multiply(jawRotation.setFromAxisAngle(jawAxis,(wind?.35*q:hit?.52*(1-q):0)));
   }
   if(gaitAction){gaitAction.time=(phase/(Math.PI*2))*gaitClip.duration;gaitAction.setEffectiveWeight(fight?0:filtered);mix.update(0);}
   d.lArm?.(pose.lArm,0,pose.lOpen);d.rArm?.(pose.rArm,0,pose.rOpen);
   d.lElbow?.(pose.lElbow);d.rElbow?.(pose.rElbow);
   d.lLeg?.(pose.lLeg);d.rLeg?.(pose.rLeg);
   d.lKnee?.(pose.lKnee);d.rKnee?.(pose.rKnee);
   d.spine?.(-pose.lean*.37,pose.twist*.35,-pose.roll*.2);d.head?.(pose.headPitch-pose.lean*.36,pose.head-pose.twist*.18);
   styleBits.cape.rotation.x=-.09-filtered*.27-.055*Math.sin(phase)*filtered+.05*Math.sin(t*2.72);
   styleBits.cape.rotation.y=pose.twist*.20-.058*Math.sin(phase)*filtered;
   styleBits.sash.rotation.x=pose.lLeg*.37+.053*Math.sin(t*3.5);
   styleBits.head.rotation.y=pose.head-pose.twist*.12;
   stage.updateMatrixWorld(true);
   grip?.(action,pose);
   stageInv.copy(stage.getWorldQuaternion(worldHand)).invert();
   for(const {joint,piece,rest,i} of shoulderMounts){
     piece.position.copy(joint.getWorldPosition(current));stage.worldToLocal(piece.position);
     piece.quaternion.copy(joint.getWorldQuaternion(worldHand)).premultiply(stageInv).multiply(rest);
     const mirror=i===0?-1:1;
     current.set(mirror*.018,.017,-.003).applyQuaternion(piece.quaternion);
     piece.position.add(current);
   }
   for(const [k,part] of [['l','left'],['r','right']]){
    const thing=styleBits[part],joint=d[k+'Hand'];
    if(!joint||(k==='r'&&grip))continue;
    joint.getWorldPosition(current);
    thing.position.copy(stage.worldToLocal(current));
    thing.quaternion.copy(joint.getWorldQuaternion(worldHand)).premultiply(stageInv).multiply(restHands[k]);
    if(k==='r')thing.rotateZ(role==='player'?.26:.15);
   }
 };
 rig.animate(0);
 const body=rig.group.getObjectByName('procedural-body');
 if(body)body.visible=false;
 else if(!d.ready&&!gaitAction){rig.animate=baseAnimate;rig.group.remove(stage);return false;}
 return true;
}
export async function loadModels(roles=Object.keys(MODELS)){
 const entries=await Promise.all(roles.filter(r=>MODELS[r]).map(async role=>{
  const style=MODELS[role];
  return [role,await preload(style.file)||(style.alt?await preload(style.alt):null)];
 }));
 const cached=new Map(entries);
 return {available:entries.filter(([,data])=>data).map(([role])=>role),
  apply(rig,role){
   if(!cached.get(role)||!rig?.group||applied.has(rig))return false;
   if(!fitActor(cached.get(role),rig,role))return false;
   applied.add(rig);return true;
  }};
}
