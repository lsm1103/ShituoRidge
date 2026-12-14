import * as THREE from 'three';

// Heights are authored on the same coordinates used by the controller, not visual-only lifts.
const definitions=[
  ['meal-east','背风米架',1,[[10.5,-27.5,0],[17.7,-28.0,.2],[22.0,-31.0,1.8],[27.9,-36.7,3.45],[26.2,-41.5,3.7],[21.3,-46.2,1.85],[16.8,-47.8,.26],[11.8,-49.6,0]]],
  ['ashes-west','荒炉坡',1,[[-10.9,-28.2,0],[-17.9,-28.2,.13],[-22.2,-31.65,-1.15],[-27.2,-35.44,-2.35],[-26.5,-39.35,-2.23],[-22.7,-42.65,-1.19],[-17.9,-44.5,-.32],[-11.6,-44.6,0]]],
  ['seal-east','照印台',2,[[11,-54.8,0],[17.7,-55.4,.27],[22.5,-59.2,2.1],[28.9,-64.4,5.15],[28.1,-69.65,5.4],[23.7,-73.9,3.6],[18.3,-76.9,.42],[12,-77.5,0]]],
  ['sluice-west','寒水暗渠',2,[[-11.3,-55.1,0],[-17.3,-55.9,-.4],[-23.6,-59.9,-1.39],[-28.5,-65.8,-3.05],[-27.8,-72.2,-3.1],[-22.1,-77.45,-2.08],[-17.7,-81.9,-.39],[-16.3,-84.35,-.16],[-11.35,-84.6,0]]],
  ['kiln-east','黯灯脊',3,[[10.2,-90.5,0],[16.75,-91.6,.16],[22.3,-94.6,1.75],[29.4,-98.85,4.85],[29.8,-104,5.58],[25.65,-109.45,3.75],[19.5,-114,.9],[15.8,-116.55,.14],[10.5,-117.15,0]]],
  ['quarry-west','黑纹石坡',3,[[-10.7,-91.35,0],[-17.79,-91.6,.12],[-22.55,-95.5,.85],[-28.4,-100.2,2.7],[-29.2,-105,2.45],[-25.4,-109.75,1.1],[-19.05,-113.7,.63],[-15.7,-116.5,.19],[-10.3,-117.2,0]]],
  ['gorge-east','断幡悬廊',4,[[10.5,-124.4,0],[17.6,-124.9,1.2],[22.1,-128.5,3.64],[27.7,-132.45,5.7],[26.5,-136.95,5.1],[21.4,-140.49,3.79],[16.2,-142.4,.76],[11,-143.0,0]]],
  ['gorge-west','守桥沉台',4,[[-10.5,-124.25,0],[-17.2,-125.5,-.58],[-22.45,-129.4,-2.1],[-27.5,-133.45,-4.04],[-24.68,-137,-3.35],[-19.15,-140.3,-1.66],[-15.6,-142.65,-.25],[-10.48,-143.8,0]]]
];
const scale=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);
const regions=[[-23,-52],[-52,-86],[-86,-119],[-119,-159]];
export function makeExpansion(groups,mat){
  const routes=definitions.map(([id,title,zone,sampled])=>({
    id,title,zone,list:sampled,points:sampled.map(([x,z])=>[x,z])
  }));
  const perchAt=[4,3,4,3,4,4,3,3];
  const landmarks=routes.map((r,i)=>{const [x,z]=r.list[perchAt[i]];return {id:r.id,title:r.title,zone:r.zone,x,z};});
  function findOn(r,x,z){
    let distance=Infinity,y=0;
    for(let i=1;i<r.list.length;i++){
      const a=r.list[i-1],b=r.list[i],ax=a[0],az=a[1],bx=b[0]-ax,bz=b[1]-az;
      const t=Math.max(0,Math.min(1,((x-ax)*bx+(z-az)*bz)/(bx*bx+bz*bz)));
      const d=(ax+bx*t-x)**2+(az+bz*t-z)**2;
      if(d<distance){distance=d;y=a[2]+(b[2]-a[2])*t;}
    }
    return [Math.sqrt(distance),y];
  }
  const byZone=regions.map((_,i)=>routes.filter(a=>a.zone===i+1));
  function near(x,z){
    let best=Infinity,y=0;
    const zi=z>-52?0:z>-86?1:z>-119?2:3;
    for(const r of byZone[zi]){
      if(r.list[0][0]*x<0)continue;
      const [d,h]=findOn(r,x,z);if(d<best){best=d;y=h;}
    }
    return [best,y];
  }
  function walkable(x,z){
    if(z<-145&&Math.abs(x)>2.93)return false;
    if(Math.abs(x)<=15.95)return true;
    if(Math.abs(x)>32.25)return false;
    return near(x,z)[0]<2.8;
  }
  function baseHeight(x,z){
    return z>-23||z<-148?0:.045*Math.sin((z+23)*.64)*Math.min(1,Math.abs(x)/10)*Math.min(1,(-23-z)/2);
  }
  function heightAt(x,z){
    const base=baseHeight(x,z);
    if(Math.abs(x)<14)return base;
    const [d,ay]=near(x,z);
    const hill=1-scale(2.15,6.9,d), join=scale(14,18,x<0?-x:x);
    return base+(ay*hill) * join;
  }
  function terrainY(x,z){
    const [d]=near(x,z);
    const off=scale(2.7,7.7,d)*scale(15,20.6,Math.abs(x));
    // A carved-out drop beyond the walking shoulder provides a legible boundary.
    return heightAt(x,z)-.04-off*(4.6+1.03*Math.sin(x*.56+z*.39)+.53*Math.cos(z*.74));
  }
  const exitGap=(x,z)=>{
    const [d]=near(x,z);return d<5.45;
  };

  const gStone=mat.stone||new THREE.MeshStandardMaterial({color:0x6a5954,roughness:1});
  const soil=(mat.ground||gStone).clone();soil.vertexColors=true;soil.color.set(0xb0a094);
  const rubbleMat=new THREE.MeshStandardMaterial({color:0x675956,roughness:1});
  const farMat=new THREE.MeshStandardMaterial({color:0x665d64,roughness:1});
  const tileMat=(mat.stone||gStone).clone();tileMat.color.set(0x8e8885);tileMat.roughness=.87;
  const tileOutline=new THREE.Shape();const corners=[[-.47,-.49],[.38,-.47],[.5,-.29],[.46,.37],[.29,.49],[-.33,.47],[-.49,.27],[-.48,-.31]];
  tileOutline.moveTo(...corners[0]);for(const pt of corners.slice(1))tileOutline.lineTo(...pt);tileOutline.closePath();
  const tile=new THREE.ExtrudeGeometry(tileOutline,{depth:1,bevelEnabled:false}).rotateX(-Math.PI/2).translate(0,-.49,0);
  const wood=mat.wood||new THREE.MeshStandardMaterial({color:0x55342c,roughness:.93});
  const light=new THREE.MeshStandardMaterial({color:0xfab171,emissive:0xd9531f,emissiveIntensity:.86,roughness:1});
  const pale=new THREE.MeshStandardMaterial({color:0xaacbc9,emissive:0x416e6c,emissiveIntensity:.7,roughness:1});
  const unit=new THREE.BoxGeometry(1,1,1),rock=new THREE.DodecahedronGeometry(1,0);
  const dummy=new THREE.Object3D(),color=new THREE.Color();
  let seed=1210667;
  const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296),rr=(a,b)=>a+(b-a)*rnd();
  function batch(parent,geo,m,entries){
    if(!entries.length)return;
    const o=new THREE.InstancedMesh(geo,m,entries.length);
    for(let i=0;i<entries.length;i++){
      const [x,y,z,sx,sy,sz,rx=0,ry=0,rz=0,tint=1]=entries[i];
      dummy.position.set(x,y,z);dummy.scale.set(sx,sy,sz);dummy.rotation.set(rx,ry,rz);dummy.updateMatrix();
      o.setMatrixAt(i,dummy.matrix);o.setColorAt(i,color.setScalar(tint));
    }
    o.computeBoundingSphere();parent.add(o);
  }
  function platform(zg,r,index){
    const [za,zb]=regions[r.zone-1], side=Math.sign(r.list[0][0]);
    const pvs=[], pucs=[], pcol=[], ids=[], nx=29,nz=43;
    for(let j=0;j<=nz;j++){
      const z=za+(zb-za)*j/nz;
      for(let i=0;i<=nx;i++){
        const x=side*(14.25+23.75*i/nx), y=terrainY(x,z);
        pvs.push(x,y,z);pucs.push((Math.abs(x)-14)*.075,(z+159)*.09);
        const d=findOn(r,x,z)[0],tone=1-scale(2.2,8.0,d)*.35;
        pcol.push(tone*(.88+rnd()*.2),tone*(.86+rnd()*.2),tone*(.90+rnd()*.17));
        if(j<nz&&i<nx){
          const a=j*(nx+1)+i,b=a+1,c=a+nx+1,d2=c+1;
          if(side>0)ids.push(a,b,c,b,d2,c);else ids.push(a,c,b,b,c,d2);
        }
      }
    }
    const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(pvs,3));
    geo.setAttribute('uv',new THREE.Float32BufferAttribute(pucs,2));geo.setAttribute('color',new THREE.Float32BufferAttribute(pcol,3));
    geo.setIndex(ids);geo.computeVertexNormals();
    zg.add(new THREE.Mesh(geo,soil));
    const floor=[],rubble=[],far=[],warm=[],cold=[],lumber=[];
    for(let j=1;j<r.list.length;j++){
      const A=r.list[j-1],B=r.list[j], dx=B[0]-A[0],dz=B[1]-A[1],l=Math.hypot(dx,dz), nx2=dz/l,nz2=-dx/l, yaw=Math.atan2(dx,dz);
      const slope=Math.atan2(B[2]-A[2],l);
      for(let d=.26;d<l;d+=.76){
        const t=d/l,x=A[0]+dx*t,z=A[1]+dz*t;
        if(Math.abs(x)<15.2)continue;
        for(const e of [-1,0,1]){
          const a=x+nx2*e*1.11,b=z+nz2*e*1.11;
          floor.push([a,heightAt(a,b)-.008,b,rr(.91,1.14),.061,rr(.61,.77),-slope*.92,yaw+rr(-.17,.17),0,rr(.66,1.15)]);
        }
        if((Math.round(d/.76)+j)%4===1){
          const b=side*(j%2||-1), rx=x+nx2*2.2*b, rz=z+nz2*2.2*b,y=heightAt(rx,rz);
          lumber.push([rx,y+.22,rz,.16,.46,.16,0,rr(-1,1),.09,.81]);
          if(j>1)(j%3===0?cold:warm).push([rx,y+.47,rz,.21,.17,.22,0,rr(-1,1),.09,1]);
        }
      }
      if(r.zone===4&&j>1&&j<r.list.length-1){
        for(const side2 of [1,-1]) for(let d=.38;d<l;d+=.9){
          const t=d/l,x=A[0]+dx*t+nx2*side2*2.23,z=A[1]+dz*t+nz2*side2*2.23,y=heightAt(x,z);
          if(Math.abs(x)<16.5)continue;
          lumber.push([x,y+.42,z,.14,.96,.14,0,0,0,.72]);
          lumber.push([x,y+.81,z,.084,.11,.93,-slope,yaw,0,.61]);
        }
      }
    }
    for(let k=0;k<92;k++){
      const x=side*rr(16.8,38),z=rr(zb+1,za-1),d=findOn(r,x,z)[0];
      if(d<3.35||k%3===0&&d<5.3)continue;
      if(Math.abs(x)>31||d>7.3){
        const sx=rr(1.9,4.75),sz=rr(1.9,3.4),sy=rr(4.2,11.0);far.push([x,terrainY(x,z)+sy*.33,z,sx,sy,sz,rr(-.13,.13),rr(-3,3),rr(-.32,.32),rr(.58,1.24)]);
      } else{
        const s=rr(.17,.59);rubble.push([x,terrainY(x,z)+s*.1,z,s,rr(.61,1.45)*s,s*1.3,rr(-1,1),rr(-3,3),0,rr(.73,1.16)]);
      }
    }
    const [wx,wz]=r.list[perchAt[index]];
    const offx=wx+side*.95,offz=wz-.65,wy=heightAt(offx,offz);
    // Unique silhouette and a truly optional point of interest on every loop.
    for(let grain=0;grain<3;grain++){
      const z=offz-(grain-1)*.62,y=heightAt(offx,z);
      rubble.push([offx,y+.12,z,.6,.19,.44,0,.22,0,1.27]);
    }
    if(index%4===0){ // 冻裂梯柱
      lumber.push([offx,wy+1.12,offz,.26,2.34,.25,0,.25,-.13,.73]);
      lumber.push([offx-side*.73,wy+1.89,offz,1.8,.13,.19,.13,.07,.16,.75]);
      warm.push([offx-side*1.47,wy+1.6,offz,.21,.34,.27,.12,0,.1,1]);
    } else if(index%4===1){ // 骨白矮碑
      rubble.push([offx,wy+.87,offz,.62,1.38,.24,0,.87,.14,1.42]);
      cold.push([offx-side*.29,wy+.53,offz+.22,.14,.25,.13,.23,0,0,1]);
    } else if(index%4===2){ // 守印台小楼
      for(let a of [-1,1]){
        lumber.push([offx,wy+.8,offz+a*.63,.15,1.62,.16,0,.12,0,.74]);
        lumber.push([offx+a*.68,wy+1.65,offz,1.47,.18,1.6,0,0,a*.29,.71]);
      }
      cold.push([offx-side*.21,wy+1.18,offz,.26,.38,.26,0,0,0,1]);
    } else{
      rubble.push([offx,wy+.98,offz,.87,1.66,.67,-.2,.12,-.3,1.26]);
      lumber.push([offx-side*.72,wy+1.03,offz,.21,1.83,.21,0,0,.2,.63]);
      warm.push([offx-side*.83,wy+1.34,offz+.18,.17,.32,.22,0,0,.13,1]);
    }
    batch(zg,tile,tileMat,floor);batch(zg,rock,rubbleMat,rubble);batch(zg,rock,farMat,far);batch(zg,unit,wood,lumber);batch(zg,unit,light,warm);batch(zg,unit,pale,cold);
  }
  for(let i=0;i<routes.length;i++)platform(groups[routes[i].zone-1],routes[i],i);
  return {routes,landmarks,walkable,exitGap,heightAt,xLimit:z=>z<-23?32.25:7.5, maxDepth:-157.99};
}
