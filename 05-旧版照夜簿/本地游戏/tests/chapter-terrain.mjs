import assert from 'node:assert/strict';
import * as THREE from '../dist/vendor/three.module.js';
import {buildChapterWorld} from '../dist/chapter-world.js';
import {steps} from '../dist/story.js';
globalThis.document={createElement:()=>({getContext:()=>new Proxy({},{get:()=>()=>{}})})};
const w=buildChapterWorld(new THREE.Scene());
let n=0,len=0,min=1e3,max=-1e3;
assert.equal(w.routes.length,8);assert.equal(w.landmarks.length,8);
for(const r of w.routes){
 for(let i=1;i<r.points.length;i++){
  const [ax,az]=r.points[i-1],[bx,bz]=r.points[i];
  const span=Math.hypot(bx-ax,bz-az);len+=span;
  const nseg=Math.ceil(span/.25);let prev=null;
  for(let q=0;q<=nseg;q++){
   const k=q/nseg,x=ax+(bx-ax)*k,z=az+(bz-az)*k;
   assert(!w.blocked(x,z),r.id+' '+x+' '+z);
   assert(Math.abs(x)<=w.xLimit(z));
   const y=w.heightAt(x,z);
   if(prev!==null)assert(Math.abs(y-prev)<.35,r.id+' discontinuity');
   prev=y;min=Math.min(y,min);max=Math.max(y,max);n++;
  }
 }
}
for(const p of w.landmarks)assert(!w.blocked(p.x,p.z),p.title);
for(const [,x,z] of steps)if(z<-23)assert(!w.blocked(x,z),'original objective: '+x+' '+z);
assert(w.blocked(10,-148)&&!w.blocked(0,-148),'bridge stays narrow');
assert(w.blocked(35,-96)&&w.xLimit(-100)>=31,'terrain edge stops travel');
assert(len>340&&max-min>8);
console.log('PASS '+n+' route samples, '+len.toFixed(1)+'m side routes, '+(max-min).toFixed(2)+'m height range; landmarks, objectives and boundary');
