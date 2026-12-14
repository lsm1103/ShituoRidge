// Continuous character poses sampled from the same clock as hit detection.
const clamp=(v)=>Math.max(0,Math.min(1,v||0));
const ease=x=>{x=clamp(x);return x*x*(3-2*x);};
const mix=(a,b,t)=>a+(b-a)*t;
const roles={
 player:{step:2.25,arm:.43,lean:.14,bob:.038},
 npc:{step:1.46,arm:.25,lean:.03,bob:.021},market:{step:1.50,arm:.29,lean:.02,bob:.024},
 clerk:{step:1.42,arm:.18,lean:.02,bob:.018},survivor:{step:1.65,arm:.29,lean:.11,bob:.023},
 witness:{step:1.68,arm:.28,lean:.05,bob:.025},scout:{step:2.02,arm:.35,lean:.11,bob:.029},
 stone:{step:1.21,arm:.20,lean:.035,bob:.019},echo:{step:1.72,arm:.53,lean:.17,bob:.032},
 boss:{step:1.33,arm:.32,lean:.055,bob:.033}
};
export function motionPose(role,t,travel=0,action={}){
 const r=roles[role]??roles.npc,g=clamp(travel),w=Number.isFinite(action.gaitPhase)?action.gaitPhase:t*Math.PI*2*r.step,p=clamp(action.progress),side=action.variant===1?-1:1;
 const s=Math.sin(w)*g, f=Math.cos(w), breathe=Math.sin(t*2.0+(role.length*.83));
 const out={lift:Math.abs(s)*r.bob+breathe*.006*(1-g),lean:r.lean*g,roll:s*.032,twist:s*.047,head:breathe*.036*(1-g),headPitch:.03,
  lLeg:s*.57,rLeg:-s*.57,lKnee:Math.max(0,f)*g*.69,rKnee:Math.max(0,-f)*g*.69,
  lArm:-s*r.arm,rArm:s*r.arm,lOpen:-.14,rOpen:.14,lElbow:-.14,rElbow:-.14,reach:0};
 const blend=(to)=>Object.assign(out,to);
 if(action.phase==='dodge'){
   const q=Math.sin(Math.PI*ease(p));
   blend({lift:-.31*q,lean:.62*q,roll:.23*q,twist:-.18*q,lLeg:-.69*q,rLeg:.82*q,lKnee:q*1.12,rKnee:q*.54,lArm:-.82*q,rArm:-.72*q,lElbow:-1.27*q,rElbow:-1.29*q});
 } else if(action.phase==='stagger'){
   const q=Math.sin(Math.PI*(.18+.82*p));
   blend({lift:-.145*q,lean:-.38*q,roll:-.13*q,headPitch:.21*q,lArm:-.36*q,rArm:.41*q,lOpen:-.48*q,rOpen:.48*q,lKnee:.23*q,rKnee:.23*q});
 } else if(['wind','active','recover'].includes(action.phase)){
   const heavy=action.type==='heavy'||role==='stone'||role==='boss';
   const roar=action.type==='roar', overhead=heavy&&!roar&&(role!=='boss'||action.type==='double');
   const wind=action.phase==='wind',active=action.phase==='active';
   const up=wind?ease(p):active?1-ease(p/.62):0; const through=wind?0:active?ease(.63+p/.55):1-ease(p);
   const tension=Math.max(up,through), open=roar?.9:overhead?.36:.64;
   blend({lift:-(overhead?.11:.047)*up-.085*through,lean:-.19*up+(roar?.35:.29)*through,
     twist:side*(-.44*up+.61*through),roll:side*(-.08*up+.12*through),headPitch:(roar?-.22:.12)*tension,
     lLeg:-.22*tension,rLeg:.17*tension,lKnee:.25*tension,rKnee:.34*tension,
     rArm:(overhead?-2.27:roar?-1.19:-.58)*up-(overhead?1.05:.94)*through,
     lArm:(overhead?-1.25:roar?-1.19:.34)*up-(overhead?.45:.24)*through,
     lOpen:-.14-open*tension,rOpen:.14+open*(.84*up+.37*through),
     rElbow:-.14-(overhead?.76:1.18)*up-.22*through,lElbow:-.14-.63*tension,
     reach:(roar?.035:.13)*through});
 }
 return out;
}

export function distanceCycle(role,initialX,initialZ){
 let x=initialX,z=initialZ,phase=0;
 const span={player:1.62,stone:1.39,boss:1.58,scout:1.39,echo:1.40,survivor:1.17,witness:1.24}[role]??1.21;
 return (nx,nz)=>{
   const d=Math.hypot(nx-x,nz-z);x=nx;z=nz;
   if(d<.80)phase=(phase+d*Math.PI*2/span)%(Math.PI*2);
   return phase;
 };
}
