import * as THREE from 'three';
const swatches={
  player:[0x332f39,0xa7663e,0x781916],npc:[0x374d49,0x886248,0x40352c],
  market:[0x423b40,0xae7e54,0x733a36],clerk:[0x28252b,0xa78558,0x46282c],
  survivor:[0x514941,0x836b55,0x6d604c],witness:[0x263f48,0x8f724f,0x3b4240],
  scout:[0x3b272a,0xa26d44,0x6c2d2a],stone:[0x3c4545,0x917759,0x4d3f36],
  echo:[0x3a323c,0x998779,0x5e455d],boss:[0x302821,0xac7341,0x652e25]
};
export const paletteFor=role=>swatches[role]??swatches.npc;
const c=new Map();
function material(color,metal=0){
 const k=color+'/'+metal;
 if(!c.has(k))c.set(k,new THREE.MeshStandardMaterial({color,roughness:metal?.57:.91,metalness:metal}));
 return c.get(k);
}
const box=new THREE.BoxGeometry(1,1,1),orb=new THREE.SphereGeometry(1,18,10),cyl=new THREE.CylinderGeometry(1,1,1,10);
const flare=new THREE.MeshBasicMaterial({color:0xffb76c});
function place(g,b,m,x,y,z,sx=1,sy=1,sz=1){const o=new THREE.Mesh(b,m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);g.add(o);return o;}
function rod(g,m,x,y,z,r,h){return place(g,cyl,m,x,y,z,r,h,r);}
function cloth(p,m,sections){
 const verts=[],uv=[],ind=[];
 sections.forEach(([y,w,z],j)=>{
  for(let i=0;i<=10;i++){const f=2*i/10-1;verts.push(f*w,y+Math.abs(f)*.025,z-.036*f*f+Math.sin(f*12)*.033 + (j>0?.053:0));uv.push(i/10,j/(sections.length-1));}
  if(j)for(let i=0;i<10;i++){const a=(j-1)*11+i,b=j*11+i;ind.push(a,b,a+1,a+1,b,b+1);}
 });
 for(let i=0;i<=10;i++)verts[verts.length-32+3*i]+=i%3===0?.07:-.035
 const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(verts,3));geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));geo.setIndex(ind);geo.computeVertexNormals();
 const m2=m.clone();m2.side=THREE.DoubleSide;const o=new THREE.Mesh(geo,m2);p.add(o);return o;
}
export function dress(stage,role,h,option={}){
 const [main,trim,accent]=paletteFor(role);const iron=material(0x343337,.55),brass=material(trim,.45),fabric=material(main),red=material(accent),paper=material(0x9e8762),wood=material(0x3c2720);
 const cape=new THREE.Group();cape.position.y=h*.76;stage.add(cape);
 const sash=new THREE.Group();sash.position.y=h*.52;stage.add(sash);
 const head=new THREE.Group();head.name='crown';head.position.y=h*.927;stage.add(head);
 const human=['npc','market','clerk','survivor','witness'].includes(role),boss=role==='boss';
 if(!option.skipBodyDetails){
   if(role!=='survivor'&&role!=='witness'){
     const w=(boss?.24:role==='player'?.176:.15)*h, back=h*(boss?.096:.078);
     cloth(cape,role==='player'||boss?red:fabric,[[.04,w*.71,back],[-.13*h,w,back+.025],[-.37*h,w*.91,back+.162],[-.53*h,w*.67,back+.17]]);
   }
   const belt=place(sash,orb,wood,0,0,0,.152*h,.026*h,.087*h);
   belt.visible=role!=='boss';
   const tie=place(sash,box,brass,.018*h,0,-.085*h,.065*h,.041*h,.016*h);tie.rotation.z=.12;
   if(role==='player'||role==='scout'||role==='clerk'||boss){
      cloth(sash,red,[[.012,.052*h,-.098*h],[-.12*h,.047*h,-.105*h],[-.26*h,.040*h,-.08*h]]);
      if(role==='player'||boss){const mark=place(sash,box,brass,-.07*h,-.13*h,-.113*h,.013*h,.11*h,.009*h);mark.rotation.z=-.20;}
   }
   if(role==='player'){
     place(cape,orb,wood,-.087*h,-.1*h,.162*h,.085*h,.07*h,.041*h);
     for(let j=0;j<4;j++)rod(cape,brass,-.15+j*.052,-.135,.372,.008,.022)
     for(const sign of [-1,1]){
       const loop=place(cape,box,wood,sign*.103,-.081,.236,.043,.45,.027)
       loop.rotation.z=sign*.69
     }
     const m=place(cape,box,brass,-.087*h,-.083*h,.207*h,.097*h,.01*h,.008*h);m.rotation.z=.18;
   }
   if(boss){
     const hauberk=new THREE.Group();hauberk.position.y=h*.70;stage.add(hauberk);
     for(let row=0;row<5;row++)for(let j=-3;j<=3;j++){
       const x=j*h*.035,y=-row*h*.037,z=-h*(.105-.013*Math.abs(j)/3);
       const p=place(hauberk,box,row===0?brass:iron,x,y,z,h*.038,h*.044,h*.022);
       p.rotation.y=-j*.115;p.rotation.z=j*.018;
       if(j%2===0)place(hauberk,orb,brass,x,y+.009*h,z-.012*h,.0034*h,.0042*h,.0042*h);
     }
     for(const sign of [-1,1]){
       const strap=place(hauberk,box,wood,.102*h*sign,.036*h,-.085*h,.025*h,.17*h,.024*h);
       strap.rotation.z=-.25*sign;
     }
   }

 }
 if(!option.skipHead){
   if(role==='clerk'){
     place(head,cyl,iron,0,.038*h,0,.071*h,.049*h,.071*h);
     const wing=place(head,box,iron,0,.035*h,.045*h,.29*h,.015*h,.026*h);wing.rotation.z=.08;
     place(head,box,brass,0,.016*h,-.069*h,.033*h,.019*h,.015*h);
   } else if(role==='npc'||role==='witness'){
     const brim=place(head,cyl,wood,0,.057*h,.002*h,.114*h,.016*h,.114*h);
     place(head,orb,fabric,0,.061*h,0,.074*h,.043*h,.075*h);brim.rotation.z=.06;
   } else if(role==='market'||role==='survivor'){
     place(head,orb,fabric,0,.006*h,.030*h,.086*h,.055*h,.051*h);
     for(const s of [-1,1]){const r=place(head,box,red,s*.073*h,-.048*h,.038*h,.025*h,.118*h,.014*h);r.rotation.z=s*.20;}
   } else {
     if(boss){
       for(const s of [-1,1]){
         for(let i=0;i<7;i++){const a=i*.39-.66;const tuft=place(head,orb,i%3===0?brass:red,s*(.058+.028*Math.cos(a))*h,(Math.sin(a)*.061-.002)*h,.018*h,.044*h,.074*h,.052*h);tuft.rotation.z=-s*(.35+a);}
         const ear=place(head,orb,iron,s*.078*h,.052*h,-.002*h,.036*h,.032*h,.030*h);ear.rotation.z=s*.27;
         place(head,orb,brass,s*.042*h,-.025*h,-.072*h,.056*h,.037*h,.045*h);
         place(head,box,flare,s*.034*h,.008*h,-.102*h,.029*h,.006*h,.012*h).rotation.z=s*.21;
       }
       place(head,orb,iron,0,-.016*h,-.107*h,.035*h,.022*h,.026*h);
       place(head,orb,iron,0,-.060*h,-.064*h,.058*h,.021*h,.053*h);
     }else{
       const mask=place(head,orb,role==='player'?paper:iron,0,-.015*h,-.055*h,.055*h,.052*h,.024*h);mask.rotation.x=-.16;
       for(const side of [-1,1]){
         place(head,box,wood,side*.024*h,.004*h,-.078*h,.025*h,.009*h,.013*h).rotation.z=side*.31;
       }
       const ridge=place(head,orb,brass,0,.019*h,-.071*h,.013*h,.047*h,.022*h);ridge.rotation.x=-.21;
     }
   }
 }
 const shoulderPlates=[];
 if(role==='player')for(const sign of [-1,1]){
   const shell=new THREE.Group();shell.name=sign<0?'left-fitted-shoulder':'right-fitted-shoulder';stage.add(shell);shoulderPlates.push(shell);
   const cuff=place(shell,orb,wood,sign*.010,-.018,.001,.065,.065,.082);cuff.rotation.z=-sign*.24;
   for(let i=0;i<2;i++){
     const p=place(shell,orb,iron,sign*(.008+.011*i),.022-.038*i,-.005,.066-i*.007,.025,.087-i*.009);
     p.rotation.z=-sign*.24;
     place(shell,orb,brass,sign*.050,-.005-.029*i,-.067,.007,.007,.005);
   }
 }
 const props=new THREE.Group();
 const right=new THREE.Group(),left=new THREE.Group(); props.add(right,left); stage.add(props);
 const primary=new THREE.Group(),secondary=new THREE.Group();
 right.add(primary,secondary);
 if(role==='player'||role==='scout'||role==='stone'||boss){
   rod(primary,wood,0,.10,0,boss?.032:.022,boss?1.65:1.38);
   if(role==='player')rod(primary,brass,0,0,0,.023,.092);
   for(const v of [-.57,.54,.63])rod(primary,brass,0,v+.10,0,boss?.038:.027,.046);
   if(boss||role==='stone'){
     place(primary,box,iron,0,.69,0,.16,.42,.08);
     place(primary,box,brass,0,.84,-.02,.22,.12,.09).rotation.z=.16;
   }
   rod(secondary,wood,0,.10,0,.034,.66);
   place(secondary,box,iron,0,.47,0,.24,.18,.18);
   for(const s of [-1,0,1])place(secondary,box,brass,.066*s,.476,-.096,.022,.11,.012);
   secondary.visible=false;
 }
 if(role==='player'||role==='npc'||role==='market'){
   const l=new THREE.Group();l.position.y=-.15;left.add(l);
   rod(l,brass,0,.069,0,.012,.18);rod(l,flare,0,-.04,0,.066,.121);
   rod(l,iron,0,-.112,0,.081,.023);rod(l,iron,0,.025,0,.074,.027);
   for(let i=0;i<6;i++){const a=i*Math.PI/3;rod(l,iron,.068*Math.cos(a),-.042,.068*Math.sin(a),.008,.144);}
 }
 if(role==='clerk')place(right,box,wood,0,-.03,-.052,.14,.226,.047).rotation.x=.2;
 return {head,cape,sash,props,left,right,shoulderPlates,setWeapon(name){if(role==='player'){primary.visible=name!=='seal';secondary.visible=name==='seal';}}};
}
