import * as THREE from 'three';

export function buildWorld(scene, mats = {}) {
  const world = new THREE.Group();
  world.name = '狮驼岭 · 雁回关';
  scene.add(world);
  let seed = 98233;
  const rnd = () => ((seed = (1664525 * seed + 1013904223) >>> 0) / 4294967296);
  const range = (a,b) => a + (b-a) * rnd();
  const mat = (color, roughness = .97) => new THREE.MeshStandardMaterial({ color, roughness });
  const stone = mats.stone || mat(0x57534a);
  const ground = mats.ground || mat(0x50463b);
  const timber = mats.wood || mat(0x53322b);
  const roofMat = mats.roof || mat(0x2d3538);
  const iron = mats.iron || mat(0x34332e);
  const clay = mat(0x2d2426), road = mats.stone ? mats.stone.clone() : mat(0x62574a);
  if (mats.stone) road.color.set(0x8f9295);
  road.roughness=.72;
  const brass = mat(0xa28254,.79), tileEdge = mat(0x374146);
  const paper = new THREE.MeshStandardMaterial({color:0xe47734, emissive:0xff4711, emissiveIntensity:1.4, roughness:1});
  const dimPaper = new THREE.MeshStandardMaterial({color:0x98836a,emissive:0x301708,emissiveIntensity:.9,roughness:1});
  const dark = mat(0x1d1718);
  const rocks = [0x474249,0x5b4c49,0x38373d,0x69574c,0x50434a].map(c=>mat(c));
  const mountain = [0x423942,0x4b434c,0x504550].map(c=>mat(c));
  const unit = new THREE.BoxGeometry(1,1,1);
  const blockers = [];
  const make = (geometry, material, x,y,z, sx=1,sy=1,sz=1, group=world) => {
    const m = new THREE.Mesh(geometry,material);
    m.position.set(x,y,z);
    m.scale.set(sx,sy,sz);
    group.add(m);
    return m;
  };
  const box = (material,x,y,z,w,h,d,group=world) => make(unit,material,x,y,z,w,h,d,group);
  const cylinder = new THREE.CylinderGeometry(1,1,1,8);
  const limb = (a,b,r,material,group=world) => {
    const A=new THREE.Vector3(...a), B=new THREE.Vector3(...b), delta=B.clone().sub(A);
    const p=A.clone().add(B).multiplyScalar(.5);
    const mesh=make(cylinder,material,p.x,p.y,p.z,r,delta.length(),r,group);
    mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),delta.normalize());
    return mesh;
  };
  const heightAt=(x,z) => {
    const sides = Math.max(0,Math.min(1,(Math.abs(x)-5.2)/5.3));
    return .07*Math.sin(z*.5)*Math.sin(x*.6) + sides * (.33+.26*Math.sin(z*.42+x*.6)) + .02*Math.cos(z*.25);
  };
  const terrain = new THREE.PlaneGeometry(116,130,100,104).rotateX(-Math.PI/2).translate(0,0,-18);
  const tp = terrain.attributes.position, colors=[];
  const c0=new THREE.Color(0xffffff), c1=new THREE.Color(0xc4a69c);
  for(let i=0;i<tp.count;i++) {
    const x=tp.getX(i),z=tp.getZ(i), near=Math.min(1,Math.max(0,(Math.abs(x)-10)/14));
    const rough=near*(.6*Math.sin(x*.31+z*.23)+.47*Math.sin(z*.49)*Math.cos(x*.62));
    tp.setY(i,heightAt(x,z)+rough-.05);
    const c=c0.clone().lerp(c1,.27+rnd()*.35+(Math.abs(x)>13?.28:0));
    colors.push(c.r,c.g,c.b);
  }
  terrain.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));terrain.computeVertexNormals();
  const floorMat=ground.clone();floorMat.vertexColors=true;
  const floor=make(terrain,floorMat,0,0,0);floor.receiveShadow=true;

  const slabShape=new THREE.Shape();
  const corners=[[-.46,-.5],[.35,-.49],[.50,-.34],[.46,.37],[.29,.5],[-.33,.48],[-.5,.30],[-.49,-.34]];
  slabShape.moveTo(...corners[0]);for(const v of corners.slice(1))slabShape.lineTo(...v);slabShape.closePath();
  const slate=new THREE.ExtrudeGeometry(slabShape,{depth:1,bevelEnabled:false}).rotateX(-Math.PI/2).translate(0,-.5,0);
  const slabMesh=new THREE.InstancedMesh(slate,road,175);
  const dummy=new THREE.Object3D();
  const tint=new THREE.Color();
  let si=0;
  const setSlab=(x,z,w,d,h=.09) => {
    dummy.position.set(x,heightAt(x,z)-.025,z);dummy.scale.set(w,h,d);
    dummy.rotation.set(range(-.037,.037),range(-.17,.17),range(-.035,.035));dummy.updateMatrix();
    slabMesh.setMatrixAt(si,dummy.matrix);slabMesh.setColorAt(si,tint.setScalar(range(.75,1.21)));si++;
  };
  for(let n=0;n<38;n++){
    const z=20-n*1.15;
    for(let j=-1;j<=1;j++) setSlab(j*1.21+range(-.065,.065),z+range(-.13,.13),range(1.03,1.19),range(.92,1.13));
    if(n%2===0)for(let s of [-1,1])setSlab(s*2.18+range(-.07,.07),z,range(.31,.5),range(.69,.98),.14);
  }
  slabMesh.count=si;slabMesh.receiveShadow=true; world.add(slabMesh);

  function crag(x,z,h,w,d,material,phase=0) {
    const pos=[], ids=[], sides=8;
    const rings=[[-.6,1.05],[.11,1],[.53,.84],[.79,.6],[1,.21]];
    const drift=range(-.33,.33), yaw=range(0,Math.PI);
    const sideShape=Array.from({length:sides},()=>range(.75,1.25));
    for(let j=0;j<rings.length;j++){
      const [t,sz]=rings[j];
      for(let k=0;k<sides;k++){
        const a=yaw+k/sides*6.28318, amp=sideShape[k]*sz*range(.91,1.11);
        pos.push(Math.cos(a)*w*amp+drift*w*t,h*t+range(-.09,.09)*h,Math.sin(a)*d*amp+phase*t*d);
      }
    }
    for(let j=0;j<4;j++) for(let k=0;k<sides;k++){
      const a=j*sides+k,b=j*sides+(k+1)%sides;ids.push(a,a+sides,b,b,a+sides,b+sides);
    }
    for(let k=1;k<sides-1;k++)ids.push(32,32+k+1,32+k);
    const raw=new THREE.BufferGeometry();raw.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));raw.setIndex(ids);
    const geo=h>2.1?raw:raw.toNonIndexed();if(geo!==raw)raw.dispose();geo.computeVertexNormals();
    const m=make(geo,material,x,heightAt(x,z)-.18,z);m.receiveShadow=true;
    return m;
  }
  for(const s of [-1,1]){
    for(let i=0;i<15;i++){
      const z=range(-36,23), x=s*range(8.6,17.1), h=range(3.4,13.5);
      crag(x,z,h,range(1.3,3.1),range(1.2,3.3),rocks[i%rocks.length],range(-.32,.32));
    }
    for(let i=0;i<13;i++){
      const x=s*range(14,35), z=range(-60,2);
      crag(x,z,range(10,25),range(2.7,6.2),range(2.6,6.8),mountain[i%3],range(-.23,.23));
    }
    for(let i=0;i<9;i++){
      const x=s*range(4.9,8.4),z=range(-10,18);
      if(Math.abs(z-5)<2&&s===1) continue;
      const m=crag(x,z,range(.45,2),range(.55,1.35),range(.49,1.23),rocks[i%5]);
      if(i%3===0) blockers.push({x,z,r:.8});
      m.castShadow=true;
    }
  }
  for(let i=0;i<8;i++) crag(range(-31,31),range(-75,-58),range(9,30),range(3.8,9),range(3.4,8), mountain[i%3]);
  const scree=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1,1),rocks[2],62);
  for(let i=0;i<62;i++){
    const s=i%2?-1:1,z=range(-17,17),x=s*range(3.20,6.65),r=range(.12,.72);
    dummy.position.set(x,heightAt(x,z)-.16,z);dummy.scale.set(r*range(.77,1.8),r*.48,r*range(.6,1.45));
    dummy.rotation.set(range(-.45,.45),range(-3,3),range(-.45,.45));dummy.updateMatrix();
    scree.setMatrixAt(i,dummy.matrix);scree.setColorAt(i,tint.setScalar(range(.73,1.21)));
  }
  world.add(scree);
  const rubbleGeom=new THREE.DodecahedronGeometry(1,0);
  const rubble = new THREE.InstancedMesh(rubbleGeom,stone,180);
  for(let i=0;i<180;i++){
    const x=(i%2?-1:1)*range(2,11),z=range(-35,25),r=range(.08,.33);
    dummy.position.set(x,heightAt(x,z),z);dummy.scale.set(r,range(.38,.72)*r,r*range(.82,1.8));
    dummy.rotation.set(range(-1.4,1.4),range(0,6.28),range(-1.4,1.4));dummy.updateMatrix();
    rubble.setMatrixAt(i,dummy.matrix);rubble.setColorAt(i,tint.setScalar(range(.52,1.16)));
  }
  world.add(rubble);
  
  function sweepRoof(group,w,d,y,steep=1) {
    const rp=[],ri=[],ruv=[],steps=20,rows=6;
    for(let zi=0;zi<=rows;zi++){
      const t=zi/rows*2-1;
      for(let i=0;i<=steps;i++){
        const u=i/steps*2-1;
        const flare=Math.pow(Math.abs(u),7)*(.38+.27*Math.abs(t));
        const yy=y+steep*(1.17*Math.pow(1-Math.abs(t),1.8)+flare);
        rp.push(u*w/2,yy,t*d/2*(1+.08*Math.pow(Math.abs(u),3)));
        ruv.push(i/steps,zi/rows);
      }
    }
    for(let j=0;j<rows;j++)for(let i=0;i<steps;i++){
      const a=j*(steps+1)+i; ri.push(a,a+steps+1,a+1,a+1,a+steps+1,a+steps+2);
    }
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(rp,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(ruv,2));g.setIndex(ri);g.computeVertexNormals();
    const rmat=roofMat.clone(); rmat.side=THREE.DoubleSide;
    make(g,rmat,0,0,0,1,1,1,group).castShadow=true;
    for (const iz of [0,Math.floor(rows/2),rows]) {
      const curve=[];
      for (let i=0;i<=steps;i++) {
        const at=(iz*(steps+1)+i)*3; curve.push(new THREE.Vector3(rp[at],rp[at+1]+.06,rp[at+2]));
      }
      make(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(curve),23,iz===rows/2?.092:.074,5,false),tileEdge,0,0,0,1,1,1,group);
    }
    for(let i=1;i<steps;i+=2){
      const curve=[];
      for(let j=0;j<=rows;j++){
        const at=(j*(steps+1)+i)*3;curve.push(new THREE.Vector3(rp[at],rp[at+1]+.025,rp[at+2]));
      }
      make(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(curve),8,.026,4,false),tileEdge,0,0,0,1,1,1,group);
    }
  }
  function lantern(group,x,y,z,s=.75,luminous=true){
    const g=new THREE.Group();g.position.set(x,y,z);g.scale.setScalar(s);group.add(g);
    const li=make(new THREE.LatheGeometry([[0,.48],[.21,.42],[.36,.19],[.36,-.15],[.22,-.37],[0,-.42]].map(([x,y])=>new THREE.Vector2(x,y)),10),luminous?paper:dimPaper,0,0,0,1,1,1,g);
    li.material.side=THREE.DoubleSide;
    box(iron,0,.48,0,.29,.11,.28,g);
    box(iron,0,-.39,0,.28,.066,.28,g);
    limb([0,.51,0],[0,1.08,0],.022,iron,g);
    limb([0,-.45,0],[0,-.75,0],.037,brass,g);
    for(let k=0;k<7;k++){
      const a=k/7*6.283;
      const c=Math.cos(a),s=Math.sin(a);
      limb([c*.19,.38,s*.19],[c*.363,.01,s*.363],.016,timber,g);
      limb([c*.363,.01,s*.363],[c*.21,-.36,s*.21],.016,timber,g);
    }
    return g;
  }
  function plaque(group, words, x,y,z,w,h) {
    const cn=document.createElement('canvas');cn.width=768;cn.height=224;
    const ctx=cn.getContext('2d');
    ctx.fillStyle='#1b161b';ctx.fillRect(0,0,768,224);
    ctx.strokeStyle='#99734a';ctx.lineWidth=10;ctx.strokeRect(11,11,746,202);
    ctx.strokeStyle='#5f493a';ctx.lineWidth=3;ctx.strokeRect(24,24,720,176);
    ctx.fillStyle='#e0bb77';ctx.font='bold 118px "Noto Serif CJK SC","Noto Sans CJK SC","Songti SC","SimSun",serif';
    ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(words,384,117);
    const map=new THREE.CanvasTexture(cn);map.colorSpace=THREE.SRGBColorSpace;map.anisotropy=4;
    const m=new THREE.MeshStandardMaterial({map, emissive:0x3d291b,emissiveIntensity:.35,roughness:.8});
    make(new THREE.PlaneGeometry(w,h),m,x,y,z,1,1,1,group);
  }

  const gate=new THREE.Group();gate.position.set(0,0,-12);world.add(gate);
  for(let s of [-1,1]){
    for(let i=0;i<5;i++){
      const x=s*(3.8+i*1.62);
      box(stone,x,1.48,0,1.68,2.96,1.18,gate).receiveShadow=true;
      box(tileEdge,x,3.01,0,1.72,.19,1.35,gate);
      box(stone,x,3.26,-.13,.57,.39,.72,gate);
    }
    const x=s*2.72;
    blockers.push({x,z:-12,r:.83});
    box(stone,x,.26,0,1.04,.52,1.15,gate);
    box(timber,x,2.45,0,.59,4.65,.64,gate).castShadow=true;
    box(iron,x,.72,.036,.68,.28,.72,gate);
    box(iron,x,3.71,.04,.74,.19,.75,gate);
    box(stone,s*3.41,3.79,-.12,.58,1.45,.95,gate);
    box(timber,s*3.23,4.45,0,.91,.24,2.22,gate);
    limb([x,3.52,.29],[s*3.55,4.54,.87],.09,timber,gate);
    const lanternX=s*2.08;
    lantern(gate,lanternX,3.38,.88,.78);
    const lamp=new THREE.PointLight(0xff713e,15,8.5,2);
    lamp.position.set(lanternX,2.99,1.09);gate.add(lamp);
  }
  for(let i=0;i<3;i++)box(timber,0,4.34+i*.19,0,6.22+i*.5,.19,1.07+i*.65,gate);
  box(dark,0,4.12,.48,2.6,.7,.19,gate);
  plaque(gate,'狮 驼 城',0,4.12,.585,2.53,.65);
  sweepRoof(gate,7.8,3.45,4.83,1.03);
  // The opening stays usable; the rampart is solid only to either side.
  for(let s of [-1,1])for(let i=0;i<4;i++)blockers.push({x:s*(3.93+1.63*i),z:-12,r:.88});

  function watchtower(x,z,scale) {
    const g=new THREE.Group();g.position.set(x,heightAt(x,z),z);g.scale.setScalar(scale);world.add(g);
    box(stone,0,1.1,0,2.18,2.2,1.8,g);
    box(timber,0,2.7,0,2.37,1.08,1.8,g);
    box(iron,0,2.35,0,2.51,.17,2.01,g);
    for(const ix of [-.74,0,.74]) box(dark,ix,2.77,.915,.22,.45,.025,g);
    sweepRoof(g,3.17,2.6,3.21,.67);
    return g;
  }
  watchtower(-6.9,-12.6,1.34);watchtower(6.9,-12.6,1.3);
  watchtower(-4.5,-24,.89);watchtower(4.65,-26.5,1.0);watchtower(-8.6,-37,1.19);watchtower(8,-35.5,1.25);
  for(const [x,z,s] of [[-3.6,12,1],[3.5,8,-1],[-3.8,-4,1],[3.8,-5,-1],[-2.6,-17,1],[2.7,-18,-1]]){
    const y=heightAt(x,z);
    box(stone,x,y+.11,z,.48,.22,.38);
    limb([x,y+.12,z],[x,y+2.47,z],.071,timber);
    limb([x,y+2.48,z],[x+s*.66,y+2.48,z],.066,timber);
    lantern(world,x+s*.58,y+1.94,z,.53);
    if(z>0){
      const l=new THREE.PointLight(0xff884f,8,5.7,2);l.position.set(x+s*.6,y+1.86,z+.08);world.add(l);
    }
  }
  // A split, bare tree and small roadside stone cairns anchor the approach.
  for(const [x,z,H] of [[-6.45,5,4.8],[5.7,15,3.2],[7.1,-2,4],[-5.8,-7,3.5]]){
    const y=heightAt(x,z);
    const bend=range(-.36,.36);
    limb([x,y,z],[x+.14,y+H*.58,z-.06],.17,timber);
    limb([x+.14,y+H*.58,z-.06],[x+bend,y+H,z+.04],.12,timber);
    for(let i=0;i<5;i++){
      const h=y+H*range(.48,.82),dx=range(-1.48,1.48),dz=range(-.8,.8);
      const a=[x+.12,h,z],b=[x+dx*.55,h+range(.47,.92),z+dz*.55],c=[x+dx,h+range(1.0,1.37),z+dz];
      limb(a,b,.072,timber);limb(b,c,.039,timber);
      limb(b,[b[0]+dx*.32,b[1]+.23,b[2]-dz*.34],.027,timber);
    }
    blockers.push({x,z,r:.46});
  }
  function grass(x,z,w,h){
    const y=heightAt(x,z)-.02;
    const pos=[];
    for(let i=0;i<6;i++){
      const a=range(0,6.28), r=range(.08,w), p=range(.03,.085), ht=range(.5,1.2)*h;
      const c=Math.cos(a),s=Math.sin(a);
      pos.push(x+c*r-s*p,y,z+s*r+c*p,x+c*r+s*p,y,z+s*r-c*p,x+c*(r+ht*.42),y+ht,z+s*(r+ht*.42));
    }
    return pos;
  }
  const gp=[];
  for(let i=0;i<200;i++){
    const x=(i%2?-1:1)*range(2.73,10.2),z=range(-28,23);
    gp.push(...grass(x,z,range(.1,.41),range(.2,.5)));
  }
  const gg=new THREE.BufferGeometry();gg.setAttribute('position',new THREE.Float32BufferAttribute(gp,3));gg.computeVertexNormals();
  const grassMat=mat(0x68604a);grassMat.side=THREE.DoubleSide;make(gg,grassMat,0,0,0);
  // Stone tablets and frayed flags along the controlled thoroughfare.
  for(const [x,z] of [[-2.85,10],[3.04,0],[-3.1,-7]]){
    const y=heightAt(x,z);
    box(stone,x,y+.18,z,.86,.35,.47);
    const tablet=box(stone,x,y+.69,z,.63,.9,.19);
    tablet.rotation.y=range(-.18,.18);
    for(let i=0;i<4;i++) box(clay,x,y+.94-i*.13,z+.108,range(.21,.39),.018,.016);
  }
  const silk=mat(0x672e2c);silk.side=THREE.DoubleSide;
  for(const [x,z] of [[-2.6,-12.1],[2.6,-12.1],[3.4,-3.9]]){
    const y=heightAt(x,z);
    const b=make(new THREE.PlaneGeometry(.52,1.9,4,7),silk,x,y+2.64,z+.86);
    b.rotation.y=range(-.16,.16);
    const a=b.geometry.attributes.position;
    for(let i=0;i<a.count;i++){const u=a.getX(i),v=a.getY(i);a.setZ(i,.105*Math.sin(8*u+3*v)*(1.0-v));}
    b.geometry.computeVertexNormals();
    limb([x-.31,y+3.65,z+.86],[x+.31,y+3.65,z+.86],.046,iron);
  }
  return {heightAt,blockers,group:world,gate};
}
