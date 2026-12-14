import * as THREE from 'three';
import {makeExpansion} from './terrain-expansion.js';

export function buildChapterWorld(scene,mats={}){
  const root=new THREE.Group(), zones=[], colliders=[], braziers=[], haze=[];
  root.name='狮驼城 · 五更无昼';scene.add(root);
  let seed=816223;
  const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const rr=(a,b)=>a+(b-a)*rnd(), 
        basic=(color,emissive=0,emissiveIntensity=0)=>new THREE.MeshStandardMaterial({color,emissive,emissiveIntensity,roughness:.94}),
        stone=mats.stone||basic(0x655447), earth=mats.ground||basic(0x3d3330), wood=mats.wood||basic(0x52312e), roof=mats.roof||basic(0x363c3e), iron=mats.iron||basic(0x403937);
  const ash=basic(0x4d454a), brick=basic(0x563b3b), black=basic(0x26232e), brass=basic(0x9c8052), moss=basic(0x3c4b45), parchment=basic(0xae8964),
        monk=basic(0x782f32), crimson=basic(0x8a302b,0x681b14,.32),
        amber=basic(0xffb568,0xff6f23,1.25), cold=basic(0x6bdec5,0x69ffd1,.66);
  const unit=new THREE.BoxGeometry(1,1,1), rod=new THREE.CylinderGeometry(1,1,1,7),
        bevel=new THREE.DodecahedronGeometry(1,0), kettle=new THREE.CylinderGeometry(.86,.62,1,10),
        bellShape=new THREE.LatheGeometry([[.04,-.3],[.97,-.31],[.98,-.19],[.84,-.08],[.7,.38],[.56,.65],[.35,.78],[.19,.81],[.17,.9]].map(([x,y])=>new THREE.Vector2(x,y)),14);
  const mDummy=new THREE.Object3D(), cDummy=new THREE.Color();
  const reserved=[[0,-23],[-7,-34],[7,-38],[0,-47],[-8,-64],[8,-70],[0,-82],[-7,-95],[7,-105],[0,-114],[0,-135],[0,-149]];
  const specs=[[-23,-52],[-52,-86],[-86,-119],[-119,-159]];
  for(let i=0;i<specs.length;i++){
    const g=new THREE.Group();g.boxes=new Map();g.userData.zone=i+1;root.add(g);zones.push(g);
  }
  const expansion=makeExpansion(zones,mats);
  const lorePoints=[[10,-31],[-10,-44],[11,-58],[-10,-74],[9,-97],[-9,-108],[2,-144]];
  function xx(g,x,y,z,sx,sy,sz,ry=0,rx=0,rz=0){return [g,x,y,z,sx,sy,sz,ry,rx,rz];}
  function add(g,geom,mat,x,y,z,sx=1,sy=1,sz=1){const m=new THREE.Mesh(geom,mat);m.position.set(x,y,z);m.scale.set(sx,sy,sz);g.add(m);return m;}
  function inst(group,ge,mat,entries){
    if(!entries.length)return;
    const mesh=new THREE.InstancedMesh(ge,mat,entries.length);
    for(let i=0;i<entries.length;i++){
      const [x,y,z,sx,sy,sz,ry=0,rx=0,rz=0,tint]=entries[i];
      mDummy.position.set(x,y,z);mDummy.scale.set(sx,sy,sz);mDummy.rotation.set(rx,ry,rz);mDummy.updateMatrix();mesh.setMatrixAt(i,mDummy.matrix);
      if(tint!==undefined)mesh.setColorAt(i,cDummy.setRGB(tint,tint,tint));
    }
    mesh.receiveShadow=true;mesh.computeBoundingSphere();group.add(mesh);return mesh;
  }
  const q=(g,mat,x,y,z,sx,sy,sz,ry=0,rx=0,rz=0)=>{
    if(!g.boxes.has(mat))g.boxes.set(mat,[]);
    g.boxes.get(mat).push([x,y,z,sx,sy,sz,ry,rx,rz]);
  };
  const clear=(x,z,w,d)=> Math.abs(x)-w/2>=1.65 && reserved.every(([a,b])=>Math.abs(a-x)>=w/2+1.58||Math.abs(b-z)>=d/2+1.58);
  function block(x,z,w,d){
    if(!clear(x,z,w,d))return false;
    colliders.push({x,z,w:w/2+.22,d:d/2+.22});return true;
  }
  function noHit(x,z){return !colliders.some(r=>Math.abs(r.x-x)<r.w&&Math.abs(r.z-z)<r.d);}
  const h=expansion.heightAt;
  function plank(g,x,y,z,w,d,ang=0){q(g,wood,x,y,z,w,.1,d,ang);}
  function flame(g,x,y,z,green=false){
    const stem=add(g,rod,iron,x,y-.34,z,.23,.51,.23);
    const coal=add(g,kettle,brass,x,y-.035,z,.31,.19,.31);
    const f=add(g,bevel,green?cold:amber,x,y+.092,z,.13,.3,.14);
    const lamp=new THREE.PointLight(green?0x6df1bc:0xfa7e42,green?5.5:7,5.8,2);
    lamp.position.set(x,y+.39,z);lamp.visible=false;g.add(lamp);
    braziers.push({z,lamp,f,green});return {stem,coal,f,lamp};
  }
  function roofSpan(g,x,y,z,w,d){
    for(let s of [-1,1]){
      q(g,roof,x,y+.24,z+s*d*.24,w,.21,d*.58,0,s*.31,0);
      q(g,ash,x,y+.015,z+s*d*.48,w+.23,.17,.21);
      for(let j=-3;j<=3;j++)q(g,ash,x+j*w/7,y+.22,z+s*d*.24,.075,.08,d*.56,0,s*.3);
    }
    q(g,ash,x,y+.49,z,w+.28,.18,.19);
    for(let s of [-1,1])q(g,ash,x+s*w*.49,y+.53,z,.38,.11,.21,0,0,s*.43);
  }
  function label(group,x,y,z,s,w=2.3,h=.48){
    const can=document.createElement('canvas');can.width=510;can.height=110;
    const ctx=can.getContext('2d');ctx.fillStyle='#241e22';ctx.fillRect(0,0,510,110);
    ctx.strokeStyle='#ad7948';ctx.lineWidth=4;ctx.strokeRect(9,9,492,92);
    ctx.font='bold 62px "Noto Serif CJK SC","Songti SC",serif';ctx.fillStyle='#ecd3a0';ctx.textBaseline='middle';ctx.textAlign='center';ctx.fillText(s,255,59);
    const a=new THREE.CanvasTexture(can);a.colorSpace=THREE.SRGBColorSpace;
    add(group,new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:a}),x,y,z);
  }
  function facade(g,x,z,w,d,ht,kind=0){
    if(!block(x,z,w,d))return false;
    q(g,ash,x,.18,z,w+.14,.36,d+.13);
    q(g,kind===1?brick:stone,x,.36+ht*.5,z,w,ht,d);
    for(const i of [-1,1]){
      q(g,wood,x+i*(w*.5-.16),.31+ht*.5,z+d*.5+.068,.25,ht+.28,.23);
      q(g,iron,x+i*(w*.5-.16),.51,z+d*.5+.068,.32,.22,.33);
    }
    q(g,wood,x,.37+ht,z+d*.5+.04,w+.24,.2,.28);
    q(g,black,x,1.26,z+d*.5+.045,w*.37,1.8,.13);
    for(let i=-2;i<=2;i++) q(g,wood,x+i*w*.056,1.35,z+d*.5+.12,.058,1.74,.07);
    q(g,brass,x,1.51,z+d*.5+.166,w*.4,.077,.085);
    roofSpan(g,x,ht+.44,z,w+.64,d+.74);
    return true;
  }
  function rack(g,x,z,w=2.55,d=.64,high=2.25){
    if(!block(x,z,w,d))return false;
    for(let s of [-1,1])q(g,wood,x+s*w*.48,high*.5,z,.13,high,.2);
    for(let i=0;i<4;i++){
      const y=i*.52+.3;
      q(g,wood,x,y,z,w,.13,d);
      for(let k=0;k<5;k++){
        const zt=z+rr(-.08,.08), xx=x-w*.43+k*w*.215, t=rr(.12,.3);
        q(g,(i+k)%3?parchment:monk,xx,y+.18,zt,rr(.17,.32),rr(.13,.34),t,rr(-.13,.13),rr(-.14,.05));
      }
    }
    return true;
  }
  function arch(g,z,w=8.8,clearance=3.15,kind=0){
    for(let s of [-1,1]){
      const x=s*w*.47;
      block(x,z,.78,.94);
      q(g,stone,x,.27,z,1.44,.55,1.39);
      q(g,stone,x,clearance*.52,z,.96,clearance*1.03,1.11);
      q(g,wood,x,clearance+.06,z,1.35,.23,1.4);
      q(g,brass,x,.9,z+.58,.1,.58,.025);
    }
    q(g,wood,0,clearance+.19,z,w+.38,.35,1.12);
    q(g,brick,0,clearance+.52,z,w,.23,1.21);
    if(kind===0)roofSpan(g,0,clearance+.7,z,w+1.2,2.76);
    else {
      q(g,iron,0,clearance+.75,z,w+.66,.28,1.5);
      for(let i=-3;i<=3;i++){
        q(g,wood,i*w/8,clearance+.99,z,.27,.27,.52);
        q(g,iron,i*w/8,clearance+.3,z+.624,.075,.76,.075,0,0,-.35);
      }
    }
  }
  function banner(g,x,y,z,len,width,mat){
    const ge=new THREE.PlaneGeometry(width,len,5,10),a=ge.attributes.position;
    for(let i=0;i<a.count;i++){
      const X=a.getX(i),Y=a.getY(i);a.setZ(i,.1*Math.sin(X*13+Y*4)*(1-Y/len));
    }
    ge.computeVertexNormals();
    const m=mat.clone();m.side=THREE.DoubleSide;
    add(g,ge,m,x,y,z);q(g,iron,x,y+len*.5+.055,z,width+.23,.071,.08);
  }
  for(let i=0;i<4;i++){
    const [za,zb]=specs[i],g=zones[i];
    const mid=(za+zb)/2, dep=za-zb;
    const base=add(g,new THREE.PlaneGeometry(32.45,dep+.7,18,16).rotateX(-Math.PI/2),earth,0,-.095,mid);base.receiveShadow=true;
    const pav=[];
    for(let zz=za-.45;zz>zb;zz-=1.13) for(let j=-8;j<=8;j++){
      const x=j*1.87+rr(-.11,.11), t=rr(.59,1.29), center=Math.abs(j)<2;
      if(!center&&rnd()<.23)continue;
      pav.push([x,h(x,zz)-.039,zz+rr(-.15,.15),rr(1.62,1.81),rr(.075,.105),rr(.88,1.08),rr(-.14,.14),rr(-.018,.018),rr(-.018,.018),t]);
    }
    inst(g,unit,stone,pav);
    const berms=[];
    for(let s of [-1,1]){
      for(let z=za-1;z>=zb;z-=3.9){
        const x=s*17.45,height=rr(2.1,5);
        if(!expansion.exitGap(x,z)){
          q(g,i===3?ash:stone,x,height*.47,z,2.57,height,3.91);
          q(g,roof,x,height-.11,z,2.75,.16,4.02);
        }
        const ridge=[s*rr(18.5,24),rr(1.5,6.1),z+rr(-1,1),rr(4.5,8.8),rr(6.8,12.5),rr(2.7,6),rr(-2,2),rr(-.3,.3),rr(-.5,.5),rr(.75,1.18)];
        if(!expansion.exitGap(ridge[0],ridge[2])&&Math.abs(ridge[0])>23.5)berms.push(ridge);
      }
    }
    inst(g,bevel,ash,berms);
    const rubble=[];
    for(let j=0;j<62;j++){
      const x=(j%2?1:-1)*rr(2.2,16),z=rr(zb,za);
      if(!clear(x,z,.2,.2))continue;
      const a=rr(.075,.32);
      rubble.push([x,h(x,z),z,a,a*.48,a*1.6,rr(-3,3),rr(-.6,.6),rr(-.25,.25),rr(.52,1.21)]);
    }
    inst(g,bevel,ash,rubble);
  }

  const market=zones[0];
  arch(market,-26.5,8.4,3.48);
  label(market,0,3.78,-25.89,'空 米 市');
  for(let s of [-1,1]){
    for(const z of [-31,-41,-47]){
      // Make room for the new, east-side lore stone at (10,-31).
      facade(market,s===1&&z===-31?13.85:s*(10.2+(z===-41?2.5:0)),z,4.45,3.6,2.5+(z===-31?.34:0),z===-41?1:0);
    }
  }
  for(const [x,z] of [[-4.6,-30],[4.7,-32.9],[-4.8,-41.5],[5,-44]]){
    if(!block(x,z,1.55,.9)) continue;
    for(let s of [-1,1])q(market,wood,x+s*.62,.9,z,.104,1.8,.124);
    plank(market,x,.93,z,1.7,.87);
    q(market,ash,x,2.03,z,1.77,.087,1.12,0,-.15);
    banner(market,x,1.95,z+.59,.83,.38,monk);
    for(let j=-1;j<=1;j++)add(market,kettle,parchment,x+j*.44,1.08,z,.16,.2,.16);
  }
  flame(market,-3.28,1.3,-28);flame(market,3.1,1.22,-40);flame(market,-2.63,.91,-48,true);
  const archive=zones[1];
  arch(archive,-56,9.4,3.65,1);label(archive,0,4.05,-55.39,'城 籍 房');
  for(const z of [-59,-66,-74,-79]){
    rack(archive,-5.2,z,2.4,.68);rack(archive,5.15,z+.38,2.4,.68);
    rack(archive,-12.6,z-1.18,3.6,.79,2.8);rack(archive,12.4,z-.7,3.9,.76,2.8);
  }
  for(let s of [-1,1]){
    facade(archive,s*13.2,-82,4,2.6,3,1);
    for(const z of [-58.3,-71.8,-81]){q(archive,iron,s*3.4,1.58,z,.12,3.2,.16);q(archive,wood,s*3.4,3.15,z,1.2,.15,.3);}
  }
  for(const z of [-65.4,-76.3]){
    q(archive,wood,0,4.42,z,25,.37,.5);
    for(let i=-4;i<=4;i++)q(archive,iron,i*2.5,3.95,z,.09,.97,.1,0,0,i%2?.3:-.28);
  }
  flame(archive,-2.7,1.19,-61,true);flame(archive,2.64,1.24,-76,true);flame(archive,-1.92,1.02,-83);
  const yard=zones[2];
  arch(yard,-90,10.3,4.15,1);label(yard,0,4.55,-89.4,'无 昼 台');
  for(let s of [-1,1]){
    for(const z of [-95,-108,-114]){
      facade(yard,s*(z===-108?12.3:13.6),z,4.4,3.8,3.05,1);
    }
    for(const z of [-99,-111]){
      const x=s*9.8;
      if(block(x,z,3.3,3.25)){
        const vat=add(yard,kettle,iron,x,1.22,z,1.7,2.05,1.7);
        add(yard,rod,black,x,2.17,z,1.44,.17,1.44);
        q(yard,brick,x,.27,z,3.34,.54,3.31);
        banner(yard,x,2.94,z+1.22,1.23,.46,monk);
      }
    }
  }
  for(const z of [-97.5,-107.5,-116.4]){
    for(let k=-6;k<=6;k++)q(yard,iron,k*.58,5.43+Math.abs(k)*.052,z,.075,.12,.09);
    q(yard,wood,0,5.72,z,21,.27,.3);
  }
  flame(yard,-3.4,1.27,-94);flame(yard,3.42,1.23,-110,true);flame(yard,-2.9,1.26,-116);
  const bell=zones[3];
  arch(bell,-122.5,10.8,4.7,1);label(bell,0,5.09,-121.91,'照 夜 钟');
  const bells=[];
  for(const [x,z,s] of [[-8.8,-129,1.14],[8.5,-133,.97],[-8.1,-142,.86],[8.1,-142,.86]]){
    block(x,z,4.21,3.15);
    for(const shift of [-1,1]){
      q(bell,stone,x+shift*1.77,2.82,z,.68,5.65,1.05);
      q(bell,wood,x+shift*1.77,1.23,z,.86,.22,1.23);
    }
    q(bell,wood,x,4.65,z,4.61,.56,1.09);
    roofSpan(bell,x,5.15,z,5.05,3.4);
    const b=add(bell,bellShape,brass,x,2.84,z,1.16*s,1.77*s,1.16*s); bells.push(b);
    q(bell,iron,x,4.45,z,.1,.91,.1);
  }
  for(let z=-144;z>-157;z-=.87){
    for(let j=-2;j<=2;j++)plank(bell,j*.94,.008,z,.9,.84,rr(-.036,.036));
    for(const s of [-1,1])q(bell,iron,s*2.46,.65,z,.09,.09,.94);
  }
  for(const s of [-1,1]){
    for(let z=-144;z>-157;z-=2.4)q(bell,wood,s*2.47,.52,z,.21,1.04,.25);
    banner(bell,s*4.9,3.67,-138,2.27,.76,crimson);
  }
  flame(bell,-3.25,1.1,-132,true);flame(bell,3.78,1.19,-138);flame(bell,-2.3,.95,-151,true);

  // All silhouettes ride the existing instanced material batches. No new blockers:
  // floors and interaction lanes remain navigable beneath the hanging architecture.
  function beam(g,m,x0,y0,x1,y1,z,t,d){
    const dx=x1-x0,dy=y1-y0;
    q(g,m,(x0+x1)*.5,(y0+y1)*.5,z,Math.hypot(dx,dy)+.018,t,d,0,0,Math.atan2(dy,dx));
  }
  const charred=basic(0x29242a), fossil=basic(0x887467), oxidized=basic(0x53665a,.0,0);
  const witness=basic(0xc28d60,0x623815,.32);
  // 空米市 · 悬名架: a whole row of head-high household placards has been
  // lifted above the street. Their interiors are visibly empty.
  for(const [zi,n,tilt] of [[-35.7,7,-.06],[-44.6,5,.075]]){
    for(const side of [-1,1]){
      const x=side*9;
      q(market,wood,x,5.1,zi,.29,3.85,.31);
      beam(market,iron,x,6.5,side*7.6,7.16,zi,.15,.24);
    }
    beam(market,charred,-9,7.09,9,7.09,zi,.32,.36);
    beam(market,iron,-8.89,6.76,8.89,6.76,zi,.1,.18);
    for(let i=0;i<n;i++){
      const x=(i-(n-1)*.5)*1.56, sign=i%2?1:-1, y=4.55+.22*Math.cos(i*2.4), sy=2.48+.32*Math.sin(i*1.7);
      const theta=tilt+sign*.13, halfW=.52, halfH=sy*.5, W=witness;
      q(market,iron,x,(y+halfH+6.75)*.5,zi,.054,6.75-(y+halfH),.055,0,0,-theta*.47);
      function point(dx,dy){return [x+dx*Math.cos(theta)-dy*Math.sin(theta),y+dx*Math.sin(theta)+dy*Math.cos(theta)];}
      const a=point(-halfW,-halfH),b=point(halfW,-halfH),c=point(halfW,halfH),d=point(-halfW,halfH);
      for(const [u,v] of [[a,b],[b,c],[c,d],[d,a]])beam(market,iron,...u,...v,zi,.09,.11);
      beam(market,W,d[0],d[1],c[0],c[1],zi+.057,.042,.048);
      const qx=x+sign*.19;
      q(market,monk,qx,y+.34,zi+.12,.11,.86,.028,0,0,theta+sign*.09);
    }
  }

  // 城籍房 · 化石排闸: masonry ribs curve over a cold runoff line,
  // like a fossil incorporated into an old administrative machine.
  for(let j=0;j<5;j++){
    const z=-61.5-j*4.07;
    const top= j===2?9.1:7.05-(j%2)*.38;
    for(const side of [-1,1]){
      const rib=[[side*17.23,1.25],[side*15.15,3.39],[side*12.1,4.22],[side*8.6,4.72],
                 [side*5.24,top*.84],[side*2.38,top*.95],[0,top]];
      for(let i=0;i<rib.length-1;i++){
        const a=rib[i],b=rib[i+1], th=.37+.13*(i===1);
        beam(archive,fossil,...a,...b,z,th,.89);
        beam(archive,oxidized,a[0],a[1]-.2,b[0],b[1]-.2,z+.44,.12,.087);
      }
      for(let k=0;k<4;k++){
        const x=side*(9.8+k*.98);
        beam(archive,iron,x,4.45-k*.15,x+side*.78,3.96-k*.2,z,.13,.69);
      }
    }
    q(archive,iron,0,3.84,z,.82,.57,.84,0,0,.38);
    beam(archive,iron,0,4.16,0,top-.11,z,.084,.094);
  }
  for(const side of [-1,1]){
    q(archive,oxidized,side*1.73,.009,-70.7,.15,.023,20.4);
    for(let j=0;j<17;j++){
      const z=-60.9-j*1.19;
      q(archive,iron,side*1.77,.041,z,.45,.055,.068);
      if(j%5===0)q(archive,cold,side*1.72,.025,z+.24,.04,.034,.12);
    }
  }

  // 无昼台 · 倒悬铜炉: silhouette of the precinct's overhead furnace,
  // supplemented by two offset, unreadable window stacks.
  const greatKiln = add(yard,kettle,iron,.42,5.6,-105.6,2.23,2.1,2.17);
  greatKiln.rotation.set(-.11,0,.145);
  const rim = add(yard,rod,brass,.48,4.76,-105.48,1.77,.16,1.77);
  rim.rotation.copy(greatKiln.rotation);
  const shadow=add(yard,rod,charred,.73,4.77,-105.46,1.58,.094,1.6);
  shadow.rotation.copy(greatKiln.rotation);
  for(const x of [-4.9,4.9]){
    q(yard,wood,x,6.04,-105.6,.35,3.15,.44);
    beam(yard,charred,x,7.65,x*.34,6.4,-105.6,.19,.34);
    beam(yard,brass,x*.34,6.4,x*.24,5.54,-105.6,.087,.08);
    for(let j=0;j<4;j++)q(yard,iron,x*1.97,2.5+j*.43,-104.45,.93,.058,.038);
  }
  q(yard,iron,0,7.69,-105.6,13.6,.27,.48);
  for(let j=-3;j<=3;j++){
    const x=.55+j*.36;
    q(yard,monk,x,4.23+Math.abs(j)*.045,-105.21,.053,.88-Math.abs(j)*.16,.047,0,0,.12);
    q(yard,witness,x,4.52,-105.18,.115,.033,.102);
  }

  // 钟楼及峡桥 · 断牒钟: an oversize bronze bell hangs at a slant above
  // the witness bridge. Beyond it, repeated black arches frame a slim sky gap.
  const fallen=add(bell,bellShape,oxidized,.32,5.83,-140.8,2.29,2.95,2.29);
  fallen.rotation.set(.135,.07,-.23);
  for(const [x,z,angle] of [[-2.72,-140.13,-.11],[2.76,-141.9,.16]]){
    banner(bell,x,3.55,z,3.34,.89,charred);
    const tail=bell.children[bell.children.length-1];
    tail.rotation.z+=angle;
  }
  beam(bell,iron,-5.77,8.14,5.77,8.57,-140.8,.36,.52);
  beam(bell,charred,-5.77,2.67,-5.77,8.35,-140.8,.48,1.27);
  beam(bell,charred,5.77,2.67,5.77,8.68,-140.8,.48,1.27);
  for(let i=0;i<3;i++){
    const z=-146.2-i*4.37,w=5.65-i*.63,hg=7.19+i*.83;
    for(const side of [-1,1]){
      const p0=[side*w,0],p1=[side*(w-.52),hg*.42],p2=[side*(w-1.57),hg*.81],p3=[0,hg];
      for(const [a,b] of [[p0,p1],[p1,p2],[p2,p3]])beam(bell,charred,...a,...b,z,1.0,.93);
      beam(bell,iron,p1[0]-side*.34,p1[1]-.16,p2[0]-side*.33,p2[1]-.16,z+.49,.13,.11);
      q(bell,ash,side*(w+.26),1.12,z,1.49,2.25,1.25);
    }
    q(bell,iron,0,hg, z+.04,.66,.43,1.04,0,0,-.26);
  }

  for(const g of zones){
    for(const [material,entries] of g.boxes)inst(g,unit,material,entries);
    delete g.boxes;
  }
  let phase=0,last=-10000;
  function setPhase(index){ phase=Number.isFinite(index)?index:phase; }
  function setZ(z){
    if(!Number.isFinite(z))return;
    // Keep adjacent areas visible, but only the nearest 2-3 active point lights.
    if(Math.abs(z-last)>.75){
      last=z;
      for(let i=0;i<4;i++){
        const [start,end]=specs[i];
        zones[i].visible=z<=start+34 && z>=end-29;
      }
      for(const b of braziers)b.lamp.visible=false;
      for(const b of braziers.filter(b=>Math.abs(z-b.z)<14).sort((a,b)=>Math.abs(z-a.z)-Math.abs(z-b.z)).slice(0,3))
        b.lamp.visible=true;
    }
    const time=performance.now()*.003;
    for(const b of braziers){ if(!b.lamp.visible)continue;const f=Math.sin(time+b.z);
      b.f.scale.y=(.26+.043*f);b.lamp.intensity=(b.green?5.5:7)*(1+.14*f); }
    if(z<-124) for(const b of bells)b.rotation.z=.018*Math.sin(time*.35+(b.position.x*.45)+(phase||0));
  }
  setZ(-16);
  return {
    heightAt:h,
    blocked(x,z){return z<=-23&&(!Number.isFinite(x)||z<expansion.maxDepth||!expansion.walkable(x,z)||!noHit(x,z));},
    xLimit:expansion.xLimit,routes:expansion.routes,landmarks:expansion.landmarks,
    setPhase,setZ,group:root,
    // Construction sanity: numeric center route and mandatory interaction coordinates.
    clearance:[...reserved,...lorePoints].map(([x,z])=>[x,z,noHit(x,z)])
  };
}

