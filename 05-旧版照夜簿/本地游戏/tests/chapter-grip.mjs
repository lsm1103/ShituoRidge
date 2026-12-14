import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as T from 'three';
import {GLTFLoader} from '../dist/vendor/addons/loaders/GLTFLoader.js';
import {fitActor} from '../dist/chapter-models.js';
globalThis.self=globalThis;
globalThis.createImageBitmap=async()=>({width:1,height:1,close(){}});
const b=readFileSync(new URL('../dist/models/v3/player.glb',import.meta.url));
const asset=await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
const root=new T.Group(),scene=new T.Scene();root.position.set(3,1,-4);scene.add(root);
const rig={group:root};
assert(fitActor(asset,rig,'player'));
const stage=root.getObjectByName('rendered-actor'),grip=root.getObjectByName('right-hand-weapon'),socket=root.getObjectByName('WeaponR');
assert(grip&&socket,'grip socket and rendered weapon');
const l=root.getObjectByName('left-fitted-shoulder'),r=root.getObjectByName('right-fitted-shoulder');
const sL=root.getObjectByName('LeftArm'),sR=root.getObjectByName('RightArm');
const world=o=>o.getWorldPosition(new T.Vector3());
let frames=0,t=0;
for(const yaw of [0,Math.PI*.37,Math.PI,5.2]){
 root.rotation.y=yaw;
 for(const [type,variant] of [['light',0],['light',1],['light',2],['heavy',0]]){
  for(const phase of ['wind','active','recover'])for(let k=0;k<=10;k++){
   rig.animate((t+=.024),0,0,{type,variant,phase,progress:k*.1});
   scene.updateMatrixWorld(true);
   assert(world(grip).distanceTo(world(socket))<.0001,'grip centered on actual animated socket');
   assert(world(l).distanceTo(world(sL))<.04 && world(r).distanceTo(world(sR))<.04,'plates anchored to shoulder joints');
   if(phase==='active'){
    const tip=grip.localToWorld(new T.Vector3(0,.76,0));
    const front=new T.Vector3(0,0,-1).applyQuaternion(root.getWorldQuaternion(new T.Quaternion()));
    assert(tip.sub(world(root)).dot(front)>.31,JSON.stringify({type,variant,k,yaw,d:tip.dot(front),a:grip.localToWorld(new T.Vector3(0,1,0)).sub(world(grip)).dot(front)}));
    assert(grip.localToWorld(new T.Vector3(0,1,0)).sub(world(grip)).dot(front)>.30,'striking end oriented forward');
   }
   frames++;
  }
 }
}
rig.setWeapon('seal');assert.equal(grip.children[0].visible,false);assert.equal(grip.children[1].visible,true);
console.log('PASS',frames,'actual glTF rig poses: shoulders, exact grip socket, forward impact, weapon swap');
