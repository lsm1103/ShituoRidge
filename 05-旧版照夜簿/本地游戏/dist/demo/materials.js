import * as THREE from 'three';

// Painted from seeded marks, not from image files. Coordinates wrap across every edge.
const SIZE = 256;
function rng(seed) {
  return () => {
    seed |= 0; seed = seed + 0x6D2B79F5 | 0;
    let n = Math.imul(seed ^ seed >>> 15, 1 | seed);
    n = n + Math.imul(n ^ n >>> 7, 61 | n) ^ n;
    return ((n ^ n >>> 14) >>> 0) / 4294967296;
  };
}
const ink = (rgb, a = 1) => `rgba(${rgb.map(Math.round).join(',')},${a})`;
const shade = (rgb, offset) => rgb.map(x => Math.max(0, Math.min(255, x + offset)));
function tile(seed, base, draw) {
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = SIZE;
  const c = canvas.getContext('2d'), random = rng(seed);
  c.fillStyle = ink(base); c.fillRect(0, 0, SIZE, SIZE);
  const wrap = (x, y, radius, paint) => {
    for (const ox of [-SIZE, 0, SIZE]) for (const oy of [-SIZE, 0, SIZE]) {
      const a = x + ox, b = y + oy;
      if (a + radius < 0 || b + radius < 0 || a - radius > SIZE || b - radius > SIZE) continue;
      paint(a, b);
    }
  };
  const line = (x,y,dx,dy,width,color) => wrap(x,y,Math.max(Math.abs(dx),Math.abs(dy))+width,(a,b)=>{
    c.lineWidth=width;c.strokeStyle=color;c.beginPath();c.moveTo(a,b);c.lineTo(a+dx,b+dy);c.stroke();
  });
  const fleck = (x,y,rx,ry,color) => wrap(x,y,Math.max(rx,ry),(a,b)=>{
    c.fillStyle=color;c.beginPath();c.ellipse(a,b,rx,ry,-.37,0,Math.PI*2);c.fill();
  });
  const wash = (count, colors, min, max, alpha) => {
    for (let i=0;i<count;i++) {
      const x=random()*SIZE,y=random()*SIZE,r=min+random()*(max-min),rgb=colors[i%colors.length];
      wrap(x,y,r,(a,b)=>{
        const g=c.createRadialGradient(a,b,0,a,b,r);
        g.addColorStop(0,ink(rgb,alpha));g.addColorStop(1,ink(rgb,0));
        c.fillStyle=g;c.fillRect(a-r,b-r,2*r,2*r);
      });
    }
  };
  const grain = (count, colors, power=1) => {
    for (let i=0;i<count;i++) {
      const x=random()*SIZE,y=random()*SIZE,rx=.23 + random()*power,ry=.17+random()*power*.56;
      fleck(x,y,rx,ry,ink(colors[i%colors.length],.09+random()*.22));
    }
  };
  draw(c,random,wrap,line,fleck,wash,grain);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.anisotropy = 4;
  return texture;
}
function earth() {
  return tile(779, [112,82,58],(c,r,w,l,f,wash,g)=>{
    wash(58,[[51,45,37],[164,117,72],[119,112,73],[89,59,43]],9,42,.52);
    for(let i=0;i<460;i++) {
      const x=r()*SIZE,y=r()*SIZE,a=.36+r()*3.8,b=a*(.21+r()*.56);
      f(x+1,y+1,a,b,ink([37,30,28],.35+r()*.25));
      f(x,y,a,b,ink(shade([154,121,84],r()*48-30),.4+r()*.28));
    }
    for(let i=0;i<160;i++){const x=r()*SIZE,y=r()*SIZE; l(x,y,r()*5,r()*3-1,.61,ink([196,146,101],.32));}
    g(6200,[[33,24,20],[218,166,106],[154,141,97]],1.18);
  });
}
function masonry() {
  return tile(121, [49,51,51], (c,r,w,l,f,wash,g)=>{
    for(let j=0;j<4;j++) for(let i=0;i<4;i++) {
      const x=i*64+(j%2)*32,y=j*64;
      const color=shade([102,105,99],r()*26-13);
      const chamfer=2+Math.floor(r()*5);
      w(x,y,83,(a,b)=>{
        c.fillStyle=ink([34,39,41]);c.fillRect(a,b,64,64);
        c.fillStyle=ink(color);c.beginPath();c.moveTo(a+chamfer,b+2);c.lineTo(a+60,b+2);
        c.lineTo(a+63,b+chamfer);c.lineTo(a+61,b+60);c.lineTo(a+chamfer,b+62);
        c.lineTo(a+1,b+58);c.lineTo(a+2,b+6);c.closePath();c.fill();
        const tone=c.createLinearGradient(a,b,a+40,b+64);
        tone.addColorStop(0,ink([221,214,180],.24));tone.addColorStop(.46,ink([155,160,155],0));
        tone.addColorStop(1,ink([17,23,27],.31));c.fillStyle=tone;c.fill();
        c.strokeStyle=ink([192,185,163],.45);c.lineWidth=1.3;c.beginPath();
        c.moveTo(a+chamfer,b+4);c.lineTo(a+60,b+4);c.stroke();
      });
    }
    wash(48,[[74,64,48],[36,44,51],[129,127,86]],5,24,.31);
    for(let i=0;i<240;i++){const x=r()*SIZE,y=r()*SIZE; l(x,y,1+r()*7,-2+r()*3,.45+r(),ink([49,53,53],.23+r()*.29));}
    g(6000,[[212,202,172],[34,40,48],[126,118,92]],1.1);
  });
}
function timber() {
  return tile(692, [105,62,47],(c,r,w,l,f,wash,g)=>{
    wash(45,[[158,78,49],[44,28,23],[114,76,51],[193,127,71]],6,38,.49);
    for(let i=0;i<340;i++) {
      const x=r()*SIZE,y=r()*SIZE,length=13+r()*85;
      l(x,y,(r()-.5)*4,length,.3+r()*1.6,ink(i%4===0?[207,133,83]:[38,25,21],.1+r()*.35));
    }
    for(let i=0;i<9;i++) {
      const x=r()*SIZE,y=r()*SIZE;
      for(let j=0;j<3;j++) w(x,y,21,(a,b)=>{
        c.strokeStyle=ink([46,29,22],.39-j*.08);c.lineWidth=.82;c.beginPath();
        c.ellipse(a,b,2+j*1.8,7+j*3.9,.13,0,Math.PI*2);c.stroke();
      });
    }
    g(3400,[[192,142,102],[72,37,24],[152,87,56]],.79);
  });
}
function tileRoof() {
  return tile(38,[63,72,74],(c,r,w,l,f,wash,g)=>{
    for(let j=0;j<8;j++) for(let i=0;i<8;i++) {
      const x=i*32+(j%2)*16,y=j*32,z=shade([78,86,84],r()*22-11);
      w(x,y,56,(a,b)=>{
        c.fillStyle=ink([31,36,37]);c.fillRect(a,b,32,32);
        const g=c.createLinearGradient(a,b,a+32,b);
        g.addColorStop(0,ink(shade(z,-26)));g.addColorStop(.25,ink(shade(z,16)));
        g.addColorStop(.49,ink(shade(z,8)));g.addColorStop(1,ink(shade(z,-30)));
        c.fillStyle=g;c.beginPath();c.moveTo(a+2,b+2);c.lineTo(a+29,b+2);c.lineTo(a+30,b+29);
        c.quadraticCurveTo(a+16,b+34,a+2,b+29);c.closePath();c.fill();
        c.strokeStyle=ink([145,153,145],.43);c.lineWidth=1;c.beginPath();c.moveTo(a+4,b+27);
        c.quadraticCurveTo(a+17,b+30,a+27,b+27);c.stroke();
      });
    }
    wash(46,[[44,48,45],[105,111,76],[45,57,66]],6,22,.38);
    g(3700,[[165,170,149],[29,31,33],[91,120,110]],.82);
  });
}
function forged() {
  return tile(918,[81,82,76],(c,r,w,l,f,wash,g)=>{
    wash(66,[[22,29,32],[114,91,61],[132,119,88],[71,52,37]],3,35,.46);
    for(let i=0;i<175;i++){
      const x=r()*SIZE,y=r()*SIZE,a=.35+r()*2.3,b=a*(.2+r()*.65);
      f(x,y,a,b,ink([36,40,40],.31+r()*.38));
      if(i%4===0)l(x,y,4+r()*13,-2+r()*2,.41,ink([189,168,135],.38));
    }
    g(5900,[[44,53,56],[171,159,127],[102,77,54]],1.15);
  });
}
export function makeMaterials() {
  const ground=earth(),stone=masonry(),wood=timber(),roof=tileRoof(),iron=forged();
  ground.repeat.set(9,9); stone.repeat.set(2,2); roof.repeat.set(2,2);
  const make = (map, roughness, metalness=0) => new THREE.MeshStandardMaterial({map,roughness,metalness});
  return {
    ground:make(ground,.96), stone:make(stone,.89), wood:make(wood,.83),
    roof:make(roof,.86), iron:make(iron,.76,.25),
  };
}
