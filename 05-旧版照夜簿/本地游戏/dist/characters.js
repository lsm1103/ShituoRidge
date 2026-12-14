import * as THREE from 'three';
import {distanceCycle,motionPose} from './chapter-motion.js';

const palettes = {
  player: { cloth:0x272d37, dark:0x141720, scarf:0x922f2e, trim:0x9e7752, metal:0x4c575d, mask:0xd3a977, eye:0xff972e, skin:0x846c58 },
  npc: { cloth:0x354d4c, dark:0x202e30, scarf:0xb08a58, trim:0x987652, metal:0x50453e, mask:0x998169, eye:0x453d2d, skin:0x998169 },
  guard: { cloth:0x633533, dark:0x281c24, scarf:0x833e3b, trim:0x9d6341, metal:0x53464a, mask:0x735352, eye:0xff7531, skin:0x583b40 },
};
const townPalettes={
  market:{cloth:0x41454a,dark:0x292530,scarf:0x9e5c43,trim:0x8b6747,metal:0x454746,skin:0xa87960,eye:0x180e10,mask:0xb68d61},
  clerk:{cloth:0x30252c,dark:0x1e171e,scarf:0x63282a,trim:0xad8b55,metal:0x4e4045,skin:0xb78968,eye:0x2d1a17,mask:0x89614c},
  survivor:{cloth:0x4b463e,dark:0x282721,scarf:0x74634e,trim:0x897960,metal:0x434740,skin:0xb48c6e,eye:0x2d211a,mask:0x907456},
  witness:{cloth:0x294049,dark:0x151f29,scarf:0x8e734e,trim:0x7a9b90,metal:0x35484e,skin:0xa17859,eye:0x1d1414,mask:0x897460}
};
const materials = {};
function material(key,c,glow=false) {
  if (!materials[key]) materials[key] = new THREE.MeshStandardMaterial({color:c,roughness:glow?.56:.9,metalness:/metal|trim/.test(key)?.42:0,flatShading:false, ...(glow?{emissive:c,emissiveIntensity:1.2}:{})});
  return materials[key];
}
let weave=null;
function fabric(){
  if(weave)return weave;
  const c=document.createElement('canvas');c.width=c.height=128;const ctx=c.getContext('2d');const id=ctx.createImageData(128,128);
  for(let y=0;y<128;y++)for(let x=0;x<128;x++){const i=(y*128+x)*4,n=208+((Math.imul(x+71,y+18)^Math.imul(x+39,y+41))%20)-((x%4===0||y%4===0)?18:0);
    id.data.set([n,n-2,n-3,255],i);}
  ctx.putImageData(id,0,0);weave=new THREE.CanvasTexture(c);weave.colorSpace=THREE.SRGBColorSpace;weave.wrapS=weave.wrapT=THREE.RepeatWrapping;weave.anisotropy=4;
  return weave;
}
const g = {
  cube: new THREE.BoxGeometry(1,1,1),
  sphere: new THREE.SphereGeometry(1,24,15),
  rock: new THREE.IcosahedronGeometry(1,0),
  ring: new THREE.TorusGeometry(1,.15,5,12),
};
const tapers = new Map();
function tapered(top,bottom,sides=8) {
  const key=[top,bottom,sides].join('/');
  if (!tapers.has(key)) tapers.set(key,new THREE.CylinderGeometry(top,bottom,1,sides));
  return tapers.get(key);
}
function put(parent,geom,mat,x,y,z,sx=1,sy=1,sz=1) {
  const m=new THREE.Mesh(geom,mat);m.position.set(x,y,z);m.scale.set(sx,sy,sz);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;
}
function pivot(parent,x,y,z) { const o=new THREE.Group();o.position.set(x,y,z);parent.add(o);return o; }
const box=(p,m,x,y,z,a,b,c)=>put(p,g.cube,m,x,y,z,a,b,c);
const oval=(p,m,x,y,z,a,b,c)=>put(p,g.sphere,m,x,y,z,a,b,c);
function rod(parent,mat,a,b,r1,r2) {
  const u=new THREE.Vector3(...a),v=new THREE.Vector3(...b),d=v.clone().sub(u);
  const o=put(parent,tapered(r2,r1,7),mat,...u.addScaledVector(d,.5).toArray(),1,d.length(),1);
  o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());
  return o;
}
function panel(parent,mat,points,depth=.025) {
  const s=new THREE.Shape();s.moveTo(...points[0]);for(const p of points.slice(1))s.lineTo(...p);s.closePath();
  return put(parent,new THREE.ExtrudeGeometry(s,{depth,steps:1,bevelEnabled:false}),mat,0,0,0);
}

export function makeCharacter(kind='player',role=kind) {
  if(!palettes[kind]) kind='player';
  const C=townPalettes[role]??palettes[kind], player=kind==='player', human=kind==='npc', beast=kind==='guard';
  const m=Object.fromEntries(Object.entries(C).map(([n,c])=>[n,material(role+n,c,n==='eye'&&!human)]));
  if(!m.cloth.map){m.cloth.map=fabric();m.scarf.map=fabric();m.cloth.needsUpdate=m.scarf.needsUpdate=true;}
  const group=new THREE.Group();group.name=kind;group.scale.setScalar(beast?1.26:human?.94:1);
  const core=pivot(group,0,0,0);core.name='procedural-body';const head=pivot(core,0,1.49,-.012);
  const torso=put(core,tapered(.31,.22,8),m.cloth,0,1.10,0,1,.51,.67);torso.rotation.y=Math.PI/8;
  oval(core,m.dark,0,1.28,0,.285,.155,.205);
  put(core,tapered(.218,.26),m.dark,0,.87,0,1,.17,.68);
  put(core,tapered(.235,.245),m.trim,0,.885,0,1,.060,.76);
  const buckle=box(core,m.metal,0,.885,-.180,.11,.103,.037);buckle.rotation.z=Math.PI/4;
  box(core,m.trim,0,.885,-.203,.041,.048,.022).rotation.z=Math.PI/4;
  const tails=[];
  for (const side of [-1,1]) {
    const robe=pivot(core,.113*side,.884,0);
    const shape=[[-.16,.02],[.16,.02],[.19,-.31],[.09,-.48],[-.16,-.42]];
    panel(robe,m.cloth,shape,.026).position.z=.11;
    panel(robe,m.cloth,shape,.02).position.z=-.145;
    panel(robe,m.trim,[[-.145,-.39],[.10,-.445],[.168,-.32],[.18,-.333],[.11,-.472],[-.14,-.418]],.01).position.z=-.153;
    tails.push(robe);
  }
  const front=panel(core,m.scarf,[[-.083,0],[.083,0],[.072,-.36],[0,-.408],[-.073,-.36]],.022);front.position.set(0,.859,-.193);
  const spine=panel(core,m.scarf,[[-.102,0],[.112,0],[.098,-.32],[-.068,-.41],[-.115,-.33]],.03);spine.position.set(.038,1.289,.176);
  const shoulder=pivot(core,0,1.26,0);
  put(shoulder,tapered(.136,.148,9),m.scarf,0,.123,-.016,1,.085,.92);
  const trailing=pivot(shoulder,.055,.11,.08);
  panel(trailing,m.scarf,[[-.075,0],[.075,0],[.064,-.30],[.008,-.386],[-.05,-.29]],.018).rotation.x=-.16;
  for(const s of [-1,1]){
    const chord=rod(core,m.trim,[s*.235,1.245,-.148],[-s*.127,.939,-.162],.012,.011);
    chord.castShadow=false;
    if(beast){ 
      const chest=box(core,m.metal,s*.120,1.145,-.175,.172,.21,.065);chest.rotation.z=s*.17;chest.rotation.y=s*.18;
      const slash=box(core,m.trim,s*.115,1.187,-.218,.094,.016,.017);slash.rotation.z=s*.34;
    }
  }
  if(player) {
    const pack=oval(core,m.dark,.004,1.100,.188,.185,.222,.090);pack.rotation.z=.13;
    rod(core,m.trim,[-.20,.955,.250],[.16,1.30,.242],.019,.019);
    const charm=put(core,g.ring,m.trim,-.192,1.058,.243,.037,.047,.027);charm.rotation.z=.2;
    box(core,m.scarf,-.193,.981,.252,.033,.095,.012).rotation.z=-.07;
  } 
  const legs=[],arms=[];
  for(const s of [-1,1]){
    const leg=pivot(core,.132*s,.795,0);
    put(leg,tapered(.102,.088),m.dark,0,-.22,0,1,.43,.93);
    put(leg,tapered(.093,.073),m.metal,0,-.523,-.008,1,.23,.92);
    box(leg,m.trim,0,-.421,-.07,.153,.036,.047);
    const foot=oval(leg,m.dark,0,-.704,-.039,.094,.087,.145);
    foot.rotation.y=s*.11;
    legs.push(leg);

    const arm=pivot(core,(beast?.32:.278)*s,1.229,.001);
    const sleeve=put(arm,tapered(.115,.086,7),m.cloth,.033*s,-.144,.00,1,.311,1);
    sleeve.rotation.z=s*.12;
    put(arm,tapered(.093,.073,7),m.metal,.046*s,-.336,-.006,1,.15,.96);
    oval(arm,m.skin,.048*s,-.443,-.013,.064,.084,.057);
    if(!human){
      const plate=put(arm,g.rock,m.metal,.040*s,-.014,-.013,beast?.177:.131,.104,.151);
      plate.rotation.z=s*.24;
      box(arm,m.trim,.042*s,-.046,-.117,.12,.020,.023).rotation.z=s*.23;
      if(beast) put(arm,g.rock,m.trim,.128*s,.047,-.015,.072,.119,.070).rotation.z=s*.3;
    }
    arms.push(arm);
  }
  if(player){
    const lantern= pivot(arms[0],-.047,-.479,-.028);
    rod(lantern,m.trim,[0,.025,0],[0,-.097,0],.012,.012);
    const light=material('lanternwarm',0xe7913b,true);
    put(lantern,tapered(.050,.041,6),light,0,-.115,0,1,.071,1);
    put(lantern,tapered(.067,.05,6),m.metal,0,-.075,0,1,.025,1);
    put(lantern,tapered(.05,.057,6),m.metal,0,-.155,0,1,.023,1);
  }
  const held=pivot(arms[1],.050,-.445,-.015);
  const staff=pivot(held,0,0,0),seal=pivot(held,0,0,0);
  if(player){
    rod(staff,m.dark,[0,-.76,.16],[.12,.70,-.16],.030,.036);
    for(const d of [-.65,-.54,.43,.54,.63]){
      const u=d+.045;rod(staff,m.trim,[.045+d*.08,d,-d*.22],[.045+u*.08,u,-u*.22],.042,.041);
    }
    rod(seal,m.dark,[0,-.44,.09],[.09,.29,-.06],.037,.043);
    const headSeal=box(seal,m.metal,.091,.34,-.075,.23,.24,.18);headSeal.rotation.z=.12;
    for(const i of [-1,0,1])box(seal,m.trim,.09+i*.053,.353,-.178,.025,.134,.019);
    const jade=material('player-jade',0x617f75);
    for(const s of [-1,1]){
      for(let n=0;n<7;n++){
        const angle=s*(.14+n*.31), cx=Math.sin(angle)*.235,cz=Math.cos(angle)*.169;
        for(let j=0;j<3;j++){
          const scale=box(core,j===2?m.metal:m.dark,cx,.97+j*.076,cz,.083,.105,.031);
          scale.rotation.y=angle;scale.rotation.x=-.17;
          const pin=oval(core,jade,cx*1.09,.988+j*.076,cz*1.14,.008,.009,.009);pin.castShadow=false;
        }
      }
      for(let i=0;i<6;i++){
        const part=oval(arms[s>0?1:0],i%2?m.dark:m.metal,s*(.031+i*.012),-.002-i*.039,.008,.13-i*.009,.041,.146-i*.006);
        part.rotation.z=s*.31;
      }
      for(let i=0;i<4;i++)box(legs[s>0?1:0],m.trim,0,-.43-i*.037,-.072,.142-i*.011,.012,.021);
    }
    const hood=oval(head,m.dark,0,.028,.044,.189,.214,.157);hood.scale.z=.156;
    const band=rod(head,m.trim,[-.128,.092,-.107],[.128,.092,-.107],.015,.014);band.rotation.z=.03;
  }
  if(human) {
    const ledger=box(arms[1],m.trim,.047,-.412,-.06,.162,.175,.053);ledger.rotation.set(-.08,.03,-.15);
    box(arms[1],m.dark,.048,-.407,-.09,.139,.148,.019).rotation.z=-.15;
  }
  oval(head,m.dark,0,0,.016,.166,.201,.146);
  if(human){
    if(role==='market'||role==='survivor'){
      oval(head,m.dark,0,.103,.081,.144,.134,.128);
      oval(head,m.dark,.026,.186,.103,.089,.091,.073);
      for(const side of [-1,1])rod(head,m.scarf,[side*.12,.058,.086],[side*.161,-.17,.085],.027,.007);
    }else if(role==='clerk'){
      box(head,m.dark,0,.134,.025,.36,.069,.26);
      box(head,m.dark,.133,.144,.039,.43,.024,.064).rotation.z=.08;
    }
    oval(head,m.skin,0,-.022,-.098,.116,.138,.070);
    const cap=put(head,tapered(.055,.172,8),m.cloth,0,.125,.015,1,.146,.94);cap.rotation.y=Math.PI/8;
    put(head,tapered(.170,.172,10),m.trim,0,.076,0,1,.033,.97);
    oval(head,m.dark,0,-.110,-.145,.088,.066,.041);
    oval(head,m.dark,-.035,-.140,-.133,.045,.055,.033);
    oval(head,m.dark,.035,-.140,-.133,.045,.055,.033);
    for(const s of [-1,1]) {
      oval(head,m.skin,.115*s,-.03,-.064,.032,.055,.03);
      box(head,m.eye,s*.045,-.002,-.163,.041,.007,.012).rotation.z=s*.15;
    }
  } else if(player) {
    // Copper-rimmed birdlike wooden mask, with an ivory keystone and paired cloth ties.
    oval(head,m.mask,0,.008,-.105,.131,.154,.084);
    const brow=box(head,m.trim,0,.092,-.178,.192,.028,.031);brow.rotation.z=-.04;
    const keystone=put(head,g.rock,m.trim,0,-.051,-.185,.045,.102,.071);keystone.rotation.x=.17;
    for (const s of [-1,1]) {
      box(head,m.dark,s*.062,.025,-.177,.072,.033,.020).rotation.z=s*.28;
      box(head,m.eye,s*.060,.026,-.19,.033,.009,.011).rotation.z=s*.28;
      oval(head,m.trim,s*.136,-.02,-.086,.025,.036,.037);
      // Split crow-like hood points remain readable when seen from behind.
      rod(head,m.dark,[s*.098,.098,.043],[s*.117,.231,.066],.071,.007);
      rod(head,m.scarf,[s*.141,-.026,.022],[s*.164,-.147,.073],.012,.006);
    }
  } else {
    oval(head,m.skin,0,.049,.027,.191,.195,.158);
    oval(head,m.mask,0,-.039,-.126,.141,.096,.091);
    oval(head,m.dark,0,-.039,-.205,.070,.040,.024);
    for(const s of [-1,1]){
      const brow=oval(head,m.metal,s*.088,.047,-.127,.091,.033,.053);brow.rotation.z=s*.28;
      oval(head,m.eye,s*.086,.022,-.168,.035,.012,.012).rotation.z=s*.23;
      const horn=[s*.137,.106,.027],mid=[s*.186,.215,.058],tip=[s*.224,.252,.015];
      rod(head,m.dark,horn,mid,.048,.028);rod(head,m.trim,mid,tip,.027,.005);
      rod(head,m.trim,[s*.112,-.103,-.155],[s*.131,-.035,-.195],.023,.004);
    }
    oval(head,m.dark,0,-.122,-.082,.13,.084,.098);
  }

  const cycle=distanceCycle(role,group.position.x,group.position.z);
  function animate(time,moving=0,attack=0,action=null) {
    const f=motionPose(role,time,moving,{...action,gaitPhase:cycle(group.position.x,group.position.z)});
    core.position.y=f.lift;
    core.rotation.set(f.lean,f.twist,f.roll);
    shoulder.rotation.z=-f.roll*.6;
    shoulder.rotation.y=-f.twist*.18;
    head.rotation.y=f.head-f.twist*.30;
    head.rotation.x=f.headPitch-f.lean*.33;
    legs[0].rotation.x=f.lLeg; legs[1].rotation.x=f.rLeg;
    arms[0].rotation.set(f.lArm,0,f.lOpen); arms[1].rotation.set(f.rArm,0,f.rOpen);
    trailing.rotation.x=-.20-moving*.40+Math.sin(time*3.6)*.065;
    tails[0].rotation.x=f.lLeg*.35; tails[1].rotation.x=f.rLeg*.35;
  }
  animate(0);
  return {group,animate,setWeapon(name){staff.visible=player&&name!=='seal';seal.visible=player&&name==='seal';}};
}
