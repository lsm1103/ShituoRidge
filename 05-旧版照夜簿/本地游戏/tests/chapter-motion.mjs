import assert from 'node:assert/strict';
import {distanceCycle,motionPose} from '../dist/chapter-motion.js';
const walking={gaitPhase:.92};
const walk=motionPose('player',1,1,walking),still=motionPose('player',1,0,walking);
assert(walk.lLeg>0&&walk.rLeg<0&&walk.lKnee>0);
assert.equal(still.lLeg,0);
assert.notEqual(motionPose('stone',1,1,walking).lArm,motionPose('scout',1,1,walking).lArm);
const wind={phase:'wind',type:'heavy',progress:.9};
const hit={phase:'active',type:'heavy',progress:.72};
assert(motionPose('player',0,0,wind).rArm<-1.8);
assert(motionPose('player',0,0,hit).reach>.09);
assert(motionPose('player',0,0,{phase:'dodge',progress:.5}).lift<-.25);
assert(motionPose('stone',0,0,{phase:'stagger',progress:.4}).lean<-.25);
assert.notEqual(motionPose('boss',0,0,{...wind,type:'roar'}).rArm,motionPose('boss',0,0,{...wind,type:'double'}).rArm);
for(const role of ['player','npc','clerk','market','witness','survivor','scout','stone','echo','boss']){
 for(const phase of ['wind','active','recover','dodge','stagger','idle']){
  for(let i=0;i<=60;i++){
   assert(Object.values(motionPose(role,i/40,.75,{phase,progress:i/60})).every(Number.isFinite));
  }
 }
}
const cycle=distanceCycle('player',0,0);
assert.equal(cycle(0,0),0);
const a=cycle(0,.4);assert(a>1);
assert.equal(cycle(0,.4),a);assert.equal(cycle(3,3),a);assert.notEqual(cycle(3,3.4),a);
console.log('PASS motion stances, distance-linked cadence, retreat/teleport reset and finite transforms');
