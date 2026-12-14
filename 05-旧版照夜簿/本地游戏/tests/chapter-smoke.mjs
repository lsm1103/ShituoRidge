import assert from 'node:assert/strict';
let raf,timestamp=performance.now(),events={};
const gradient={addColorStop(){}};
const context=new Proxy({}, {get(_o,k){
  if(k==='createImageData'||k==='getImageData')return(w,h)=>({data:new Uint8ClampedArray(w*h*4),width:w,height:h});
  if(k==='createRadialGradient'||k==='createLinearGradient')return()=>gradient;
  if(k==='measureText')return()=>({width:16});
  return()=>{};
}});
class Element{
  constructor(){this.children=[];this.style={};this.width=128;this.height=160;this.hidden=true;}
  get firstElementChild(){return this.children[0]??(this.children[0]=new Element());}
  append(...c){this.children.push(...c);}
  replaceChildren(...c){this.children=c;}
  setAttribute(){}
  addEventListener(){}
  getContext(){return context;}
}
const nodes=new Map(), store=new Map();
Object.assign(globalThis,{
  Element,document:{getElementById:id=>{if(!nodes.has(id))nodes.set(id,new Element());return nodes.get(id);},querySelector:()=>new Element(),createElement:()=>new Element()},
  innerWidth:1360,innerHeight:860,devicePixelRatio:1,matchMedia:()=>({matches:false}),localStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)},
  requestAnimationFrame:f=>{raf=f;},window:{addEventListener:(k,f)=>{events[k]=f;}}
});
const q=id=>nodes.get(id);
await import('../dist/chapter.js');
const {game:g}=globalThis;
const {steps,waves}=await import('../dist/story.js');
const {investigations,mechanisms}=await import('../dist/rumors.js');
assert(g,'Game boot');assert.equal(q('start').disabled,false);
const tick=(d=.033)=>{timestamp+=d*1000;raf(timestamp);};
const within=(x,z)=>Math.hypot(g.pos.x-x,g.pos.z-z);
const warp=(x,z)=>g.pos.set(x,g.pos.y,z); // Test fixture; gameplay movement is tested separately.
const interact=()=>events.keydown({code:'KeyE',preventDefault(){}});
function pick(label){const b=q('choices').children.find(b=>b.textContent.includes(label));assert(b,`option ${label}, at ${g.state.stage}`);b.onclick();}
function atStage(){const [,x,z]=steps[g.state.stage];warp(x,z);tick();interact();}
function fight(){
  assert.equal(g.state.battling,true);
  const stats={ticks:0,marks:new Set()};
  // Exercise live health, chase, attacks, phase change and stagger with a simple fighter.
  for(let i=0;i<2200&&g.state.battling;i++){
    const enemies=g.combat.enemies.filter(e=>e.hp>0).sort((a,b)=>a.rig.group.position.distanceTo(g.pos)-b.rig.group.position.distanceTo(g.pos));
    const e=enemies[0];if(!e)break;
    const p=e.rig.group.position,d=within(p.x,p.z);stats.marks.add(e.mode);
    if(g.state.health<52&&g.state.tonics>0)g.command('tonic');
    if(g.state.health>0&&g.state.attack<=0&&g.state.dodge<=0){
      if(e.type==='echo'&&d<3&&e.mode==='wind')g.command('ward');
      if(e.mode==='wind'&&e.time<.18&&d<e.attack.range&&g.state.stamina>=22)g.command('dodge');
      else if(d<2.56&&(!['wind','active'].includes(e.mode)||g.state.stamina>68))g.command(e.type==='stone'||e.type==='boss'?'heavy':'light');
      else if(d>1.85){const k=.112/d;g.move(g.pos.x+(p.x-g.pos.x)*k,g.pos.z+(p.z-g.pos.z)*k);}
    }
    tick();stats.ticks++;
  }
  assert.equal(g.state.mode,'play',`died in test; stage ${g.state.stage}`);
  assert.equal(g.state.battled,true,`encounter timed out in test; stage ${g.state.stage}`);
  assert(stats.marks.has('wind')||stats.marks.has('active'));
  return stats;
}
function tryAll(route,full=false){
  if(full){q('start').onclick();pick('循金灯')}
  else q('classic').onclick();
  function visit(id){if(full)runBook(id,books[id])}
  const oldZ=g.pos.z;
  events.keydown({code:'KeyW',preventDefault(){}});for(let i=0;i<22;i++)tick();events.keyup({code:'KeyW'});
  assert(g.pos.z<oldZ-1,'W input movement');
  atStage();pick('记下阿衡');atStage();visit(0);atStage();pick('接下点验');fight();atStage();pick('进雁回关');
  assert.equal(g.state.stage,3);
  atStage();assert.equal(g.checkpoint(),3);atStage();pick('去找半印');atStage();pick('记下关印');visit(1);
  if(route==='rescue'){
    warp(10,-31);tick();interact();pick('记在手记');
    warp(...investigations[0].at);tick();interact();pick('共用一道盖印');pick('收入手记');
    atStage();pick('利用已查到的线索');pick('开始查关');
    for(const [x,z] of mechanisms[6].stations){warp(x,z);tick();interact();pick('完成这一处');}
    assert(g.state.notes.solved6);
  }else{atStage();pick('护住粮票');fight();}
  atStage();pick('穿过背巷');
  warp(0,-54);tick();atStage();assert.equal(g.checkpoint(),7);pick('抄下暗账');
  atStage();pick(route==='rescue'?'记牢侧栏':'只留暗账');visit(2);atStage();pick('拿名册');fight();atStage();pick('拿铁印');
  warp(0,-88);tick();atStage();assert.equal(g.checkpoint(),10);pick('提灯');
  atStage();pick('循声');fight();atStage();pick('记住钟令');
  visit(3);atStage();pick('迎战');const boss=g.combat.enemies[0];fight();assert.equal(boss.phase,2);
  atStage();
  const option={rescue:'鸣三响',expose:'送出暗账',deal:'交暗账换通牒'}[route];
  if(route!=='rescue')assert(!q('choices').children.some(x=>x.textContent.includes('鸣三响')));
  pick(option);atStage();
  assert.equal(g.checkpoint(),14);
  const saved=JSON.parse([...store.values()][0]);assert.equal(saved.route,route);assert.equal(saved.stage,14);
  g.restore(14,saved);visit(4);
  atStage();
  if(route!=='deal'){pick('守住桥口');fight();atStage();}
  pick({rescue:'补上口令',expose:'交付副册',deal:'不看了'}[route]);
  const [,endX,endZ]=steps[15];warp(endX,endZ);tick();
  assert.equal(g.state.mode,'end');assert(q('endingTitle').textContent.includes({rescue:'桥上还有',expose:'没有烧掉',deal:'你的名字'}[route]));
  console.log(`PASS chapter ${route}: battles, save, bridge branch, ending`);
}
for(const route of ['rescue','expose','deal'])tryAll(route);
// Test a reload using the same save data used by the visible continue button.
q('classic').onclick();warp(0,-8.85);g.move(0,-9.2);assert(g.pos.z>=-8.9);
const copy=JSON.parse([...store.values()][0]);assert.equal(copy.stage,0);
g.restore(14,{stage:14,route:'rescue',ward:true,weapon:'seal',notes:{}});
assert.equal(g.state.route,'rescue');
assert(g.state.health===100&&g.state.tonics===2);
console.log('PASS checkpoint restore and unopened-gate collision');

const {books}=await import('../dist/volumes.js')
const save=()=>JSON.parse([...store.values()][0])
function transit(x,z){
 const dx=x-g.pos.x,dz=z-g.pos.z
 const num=Math.ceil(Math.hypot(dx,dz)/.11)
 for(let i=0;i<num;i++){
   g.move(g.pos.x+dx/num,g.pos.z)
   g.move(g.pos.x,g.pos.z+dz/num)
 }
 assert(within(x,z)<.1,'卷内行走受阻 '+[g.pos.x,g.pos.z,x,z])
}
function runBook(id,b){
 const {realm}=g
 assert.equal(g.state.stage,b.stage)
 atStage();pick('入卷');tick()
 assert.equal(realm.id,id)
 for(let i=0;i<8;i++){
   assert.equal(realm.step,i)
   assert.deepEqual(save().volume,[id,i])
   const [x,z]=realm.target()
   if(i>0){
     const prev=b.path[i-1]
     transit(prev,z+21.1)
     transit(x,z+8.9)
   }
   transit(x,z);tick()
   if(i===1&&id===0){
     g.combat.hurt(100)
     assert.equal(g.state.mode,'dead')
     q('restart').onclick();tick()
     assert.equal(realm.step,1)
     transit(b.path[0],z+21.1);transit(x,z+8.9);transit(x,z)
   }
   if(i===3){
     for(const j of b.story[i][3]){
       const [a,d]=[[-6,1],[0,-5],[6,1]][j]
       transit(x+a,z+d);interact()
     }
   }else{
     interact()
     if([1,4,5].includes(i)){pick('迎敌');fight()}
     else if(i===6)pick(b.story[i][2][b.story[i][3]])
     else if(i===7)pick('收卷')
     else {pick('继续追查');if(i===2)pick('去下一座台')}
   }
   if(i===3){const data=save();g.restore(data.stage,data);tick()}
 }
 assert(!realm.active&&g.state.notes['vol'+id])
 assert.equal(save().volume,null)
 assert.equal(g.state.stage,b.stage)
 console.log('通过卷中战斗、机关、读档、出卷',b.title)
}

for(const route of ['rescue','expose','deal'])tryAll(route,true)
