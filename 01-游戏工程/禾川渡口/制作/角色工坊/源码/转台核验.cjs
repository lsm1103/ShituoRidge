"use strict";
// 本地数据和控制逻辑自检。这里只记录绘制参数，不替代在显卡和浏览器中观察成像。
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),assert=require("node:assert/strict");
const dir=path.resolve(__dirname,"../查看");
const read=f=>fs.readFileSync(path.resolve(dir,f),"utf8");
const html=read("角色工坊.html");
const exists=f=>{assert(fs.existsSync(path.resolve(dir,f.split("#")[0])),f+" 不存在")};
const images=new Set(),used=new Set();
class Tag{
 constructor(name="div"){this.tagName=name.toUpperCase();this.children=[];this.clientWidth=860;this.clientHeight=820;this.dataset={};this.classList={toggle(){},add(){},remove(){},contains(){return false}};this.hidden=false;this.props={}}
 append(...v){this.children.push(...v)}
 replaceChildren(...v){this.children=[...v]}
 remove(){this.removed=true}
 querySelector(name){return this.props[name]||(this.props[name]=new Tag())}
 getBoundingClientRect(){return {top:0,bottom:99,width:100,height:100}}
 addEventListener(){}
 click(){return this.onclick?.({target:this})}
 setAttribute(name,v){this.props[name]=v}
 get lastElementChild(){return this.children.at(-1)}
 showModal(){this.open=true}
 close(){this.open=false}
 getContext(type){assert.equal(type,"webgl2");return gl}
}
const ids=Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)].map(m=>[m[1],new Tag()]));
for(const m of html.matchAll(/data-m="([^"]+)"/g)){const b=new Tag("button");b.dataset.m=m[1];ids.mode.append(b)}
const nav=[1,2,3,4].map(()=>new Tag("button")),file=new Tag();
let nextScript;
const document={
 body:new Tag("body"),head:{append:tag=>{nextScript=tag.src}},
 querySelectorAll:s=>s==="dialog"?[ids.zoomed,ids.check]:s===".filters button"?nav:[],
 querySelector:s=>s===".file"?file:null,
 getElementById:k=>{assert(ids[k],k+" 缺少控件");return ids[k]},createElement:n=>new Tag(n),addEventListener(){}
};
let count=0,faces=null,meta=null,temp=null,pivot,rot,matData=[],shading=0,draws=0;
const valid=a=>{for(const x of a)if(!Number.isFinite(x))throw Error('非有限值')};
const gl=new Proxy({
 NO_ERROR:0,getError:()=>0,getShaderParameter:()=>true,getProgramParameter:()=>true,
 createBuffer:()=>({}),createShader:()=>({}),createProgram:()=>({}),createTexture:()=>({}),
 getUniformLocation:(p,n)=>n,
 bufferData:(t,data)=>{
  if(t===gl.ELEMENT_ARRAY_BUFFER){
    faces=data;
    assert.equal(faces.length,meta.n.reduce((a,b)=>a+b,0));
    for(let i=0;i<data.length;i++)assert(data[i]>=0&&data[i]<meta.v,meta.name+" 三角形索引越界")
  }else matData.push(data)
 },
 uniform3fv:(p,v)=>{valid(v);if(p==='pivot')pivot=v},uniform4fv:(p,v)=>valid(v),
 uniform2f:(p,x,y)=>{valid([x,y]);if(p==='yaw')rot=[x,y]},
 texSubImage2D:(...args)=>{temp=args.at(-1);valid(temp);assert.equal(temp.length,meta.bones*12)},
 drawElements:(mode,n,t,offset)=>{
   assert(faces&&temp&&rot&&pivot);
   assert(n>0&&n%3===0&&offset>=0&&offset%4===0&&offset/4+n<=faces.length);
   draws++
 }
},{get:(o,p)=>p in o?o[p]:typeof p==="string"&&p===p.toUpperCase()?p:()=>{}});
const context={window:{devicePixelRatio:1,addEventListener(){}},document,location:{hash:""},console,Image:Tag,
 matchMedia:()=>({matches:false}),atob,Blob,Response,DecompressionStream,Uint8Array,Int8Array,Int16Array,Int32Array,Float32Array,
 ResizeObserver:class{observe(){}},requestAnimationFrame:()=>1,cancelAnimationFrame(){},performance};
vm.createContext(context);
const run=s=>vm.runInContext(s,context);
for(const f of ["名录.js","转台.js","浏览.js"])run(read(f));
const list=run('名录'),model=run('model');
async function test(){
 assert.equal(list.length,18);
 for(let i=0;i<4;i++){
  nav[i].click();
  assert.equal(run('matching().length'),[18,7,8,3][i]);
 }
 nav[0].click();
 for(const p of list){
  run('setMode("still");pick(名录['+p.idx+'])');
  assert.equal(ids.hero.textContent,p.name);
  exists(ids.source.href);exists(ids.art.href);
  assert.equal(ids.wardrobe.children.length,p.suits.length);
  for(let j=0;j<p.suits.length;j++){
   run('setMode("still")');ids.wardrobe.children[j].click();
   assert.equal(run('wear'),j);
   const controls=run('controls()');
   for(let i=0;i<controls.length;i++){
    ids.shots.children[i].click();
    let src=ids.mainImg.src;exists(src);images.add(src);
    assert(src.includes(p.name+'·'+controls[i][1]));
    const header=fs.readFileSync(path.resolve(dir,src)).subarray(0,24);
    assert.equal(header.readUInt32BE(0),0x89504e47);
    assert(header.readUInt32BE(16)>=640&&header.readUInt32BE(20)>=680)
   }
   ids.mode.children[2].click();
   assert.equal(ids.triptych.children.length,3);
   for(const fig of ids.triptych.children){exists(fig.children[0].src);assert(images.has(fig.children[0].src))}
  }
  if(process.argv.includes("已出图")&&p.idx>14)continue;
  matData=[];nextScript=null;
  ids.mode.children[1].click();
  assert.equal(nextScript,'转台/'+p.name+'.js');
  const dispatch=context.window.上台;
  context.window.上台=(m,s)=>{meta=m;return dispatch(m,s)};
  await run(read(nextScript));context.window.上台=dispatch;
  assert.equal(model.meta?.name,p.name);
  assert.equal(meta.frames,p.frames);
  assert(meta.bones>=p.bones);assert.equal(meta.n.length,p.suits.length+1);
  assert.equal(meta.palms.length,meta.ms);assert.equal(meta.ms,Math.floor((meta.frames-1)/meta.step)+1);
  const [co,norm,col,joints,weights]=matData;
  for(let v=0;v<meta.v;v++){
   let sum=0;
   for(let k=4*v;k<4*v+4;k++){
    assert(joints[k]<meta.bones);sum+=weights[k]
   }
   assert(sum>=253&&sum<=257,p.name+" 权重无效")
  }
  for(let j=0;j<p.suits.length;j++){
   ids.wardrobe.children[j].click();assert.equal(model.wear,j+1);
   for(const b of ids.shots.children)b.click();
   for(let k=0;k<meta.clips.length;k++){
    ids.clips.children[k].click();
    ids.nextFrame.click();assert.equal(model.pose,model.range[0]+1);
    ids.backFrame.click();assert.equal(model.pose,model.range[0]);
    for(const side of [0,1]){
     const h=side?"右手":"左手";ids.shots.children.find(b=>b.textContent===h).click();
     for(let frame=model.range[0];frame<=model.range[1];frame++){
      model.seek(frame);
      if((frame-1)%meta.step===0)assert(pivot.every((v,n)=>Math.abs(v-meta.palms[(frame-1)/meta.step][side][n])<1e-6))
     }
    }
   }
   count++
  }
  if(p.idx<2){ids.clips.children[2].click();assert.equal(model.pose,p.idx?89:36);assert.equal(model.currentAim,'手部')}
  ids.restore.click();assert.equal(model.currentAim,'全身');used.add(meta.name);
  console.log(p.name,p.suits.length+" 套",meta.v+" 顶点",meta.frames+" 帧","通过");
 }
 ids.review.click();assert(ids.check.open);
 for(const fig of ids.actual.children)exists(fig.children[0].src);
 assert.equal(ids.cases.children.length,6);
 for(let i=0;i<6;i++){
  ids.cases.children[i].click();exists(ids.pair.src);
  assert.equal(ids.openPose.hidden,i>=3);
  const [key,title,pair]=run('复核.同帧['+i+']');
  assert(ids.pair.src.endsWith('/'+key+'.png')&&ids.pair.alt.includes(title));
  assert(ids.pairCount.textContent.includes(pair.replace("×","与")));
  ids.enlargePair.click();assert(ids.zoomed.open);ids.zoomed.close()
 }
 for(const [i,actor,frame] of [[0,0,39],[2,0,102],[1,1,164],[0,0,39]]){
  ids.review.click();ids.cases.children[i].click();ids.openPose.click();
  assert.equal(run("person.idx"),actor);assert.equal(run("view"),"live");
  if(run("follow")){
   const dispatch=context.window.上台;
   context.window.上台=(m,s)=>{meta=m;return dispatch(m,s)};
   await run(read(nextScript));context.window.上台=dispatch
  }
  assert.equal(model.pose,frame);assert.equal(model.currentAim,i===2?'右手':'手部');
  assert(!ids.check.open)
 }
 run('location.hash="#动作复核";start()');assert(ids.check.open);ids.check.close();
 if(!process.argv.includes("已出图")){
  for(const m of html.matchAll(/(?:href|src)="([^"]+)"/g))exists(m[1]);
  assert.equal(count,45);assert.equal(used.size,18);
  const lines=[...images].map(s=>path.basename(s)).sort();
  fs.writeFileSync(path.resolve(dir,"../校验/实渲目录.txt"),lines.join("\n")+"\n")
 }
 console.log("载入",used.size,"人",count,"套","定妆图",images.size,"张","绘制参数检查",draws,"次");
}
test().catch(e=>{console.error(e.stack.slice(0,1050));process.exitCode=1});
