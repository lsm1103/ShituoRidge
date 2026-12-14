import * as THREE from 'three';
import { buildWorld } from './world.js';
import { makeCharacter } from './characters.js';
import { makeMaterials } from './materials.js';

const $ = id => document.getElementById(id);
const start = $('start');
try { boot(); } catch (err) {
  console.error(err);
  $('runtime').hidden=false;
  $('runtime').textContent='无法启动 3D 场景。请在启用硬件加速的新版 Chrome、Edge 或 Safari 中重新打开。';
  start.textContent='3D 场景不可用';
}

function boot() {
  const touchMode=matchMedia('(pointer: coarse), (max-width: 680px)').matches;
  const scene=new THREE.Scene();
  scene.background=new THREE.Color(0x3d303b);
  scene.fog=new THREE.FogExp2(0x554148,.020);
  const camera=new THREE.PerspectiveCamera(57,1,.1,160);
  const renderer=new THREE.WebGLRenderer({antialias:!touchMode,powerPreference:'high-performance'});
  renderer.setClearColor(0x3d303b);
  renderer.outputColorSpace=THREE.SRGBColorSpace;
  renderer.toneMapping=THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure=1.38;
  renderer.shadowMap.enabled=!touchMode;
  renderer.shadowMap.type=THREE.PCFSoftShadowMap;
  $('scene').append(renderer.domElement);
  const hemisphere=new THREE.HemisphereLight(0xbab0cf,0x5f3e32,1.82);scene.add(hemisphere);
  const moonlight=new THREE.DirectionalLight(0xffb6a0,2.1);moonlight.position.set(-16,25,-12);
  moonlight.castShadow=!touchMode;
  Object.assign(moonlight.shadow.camera,{left:-26,right:26,top:30,bottom:-30,near:.5,far:75});
  moonlight.shadow.mapSize.set(1024,1024);moonlight.shadow.bias=-.0009;moonlight.shadow.normalBias=.065;
  scene.add(moonlight);
  const fill=new THREE.DirectionalLight(0x9da9de,.48);fill.position.set(4,5,14);scene.add(fill);
  const moonMat=new THREE.MeshBasicMaterial({color:0xf5ad79,fog:false,toneMapped:false});
  const moon=new THREE.Mesh(new THREE.SphereGeometry(3.85,32,14),moonMat); moon.position.set(19,17,-68);scene.add(moon);
  const moonHalo=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTexture(),color:0xe58e69,transparent:true,opacity:.4,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}));
  moonHalo.position.copy(moon.position);moonHalo.position.z-=1;moonHalo.scale.set(25,25,1);scene.add(moonHalo);

  const mats=makeMaterials();
  const world=buildWorld(scene,mats);
  const make=(kind,x,z) => {
    const a=makeCharacter(kind);
    a.group.position.set(x,world.heightAt(x,z),z);
    scene.add(a.group);return a;
  };
  const hero=make('player',0,15);
  const keeper=make('npc',1.4,5.5);
  keeper.group.rotation.y=Math.PI*.86;
  const guards=[
    {a:make('guard',-3.4,-4.5),x:-3.4,z:-4.5,hp:2,wind:0,cd:.4,kind:0,flash:0},
    {a:make('guard',3.4,-5),x:3.4,z:-5,hp:2,wind:0,cd:.8,kind:1,flash:0},
  ];

  const ledgerX=-3.4, ledgerZ=1.4;
  const ledger=new THREE.Group();
  const pedestal=new THREE.Mesh(new THREE.BoxGeometry(.87,.69,.69),mats.wood);pedestal.position.y=.345;ledger.add(pedestal);
  const cover=new THREE.Mesh(new THREE.BoxGeometry(.54,.08,.37),new THREE.MeshStandardMaterial({color:0xa34f42,roughness:.65,metalness:.1}));cover.position.y=.76;cover.rotation.y=.23;ledger.add(cover);
  const pages=new THREE.Mesh(new THREE.BoxGeometry(.49,.055,.33),new THREE.MeshStandardMaterial({color:0xe4b988,roughness:1}));pages.position.y=.714;pages.rotation.y=.23;ledger.add(pages);
  ledger.position.set(ledgerX,world.heightAt(ledgerX,ledgerZ),ledgerZ);scene.add(ledger);

  const markerTexture=glowTexture();
  function decal(color,r) {
    const o=new THREE.Mesh(new THREE.RingGeometry(r*.77,r,36),new THREE.MeshBasicMaterial({color,transparent:true,opacity:.5,depthWrite:false,side:THREE.DoubleSide}));
    o.rotation.x=-Math.PI/2;scene.add(o);return o;
  }
  const marker=decal(0xffcc8b,1.05);
  const lightSprite=new THREE.Sprite(new THREE.SpriteMaterial({map:markerTexture,color:0xffba77,transparent:true,opacity:.68,depthWrite:false,blending:THREE.AdditiveBlending}));
  scene.add(lightSprite);
  guards.forEach(g=>g.ring=decal(0xef7353,1.37));

  const motes=new THREE.BufferGeometry();const pts=new Float32Array(90*3);
  let seed=8332;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
  for(let i=0;i<pts.length;i+=3){pts[i]=(rand()-.5)*31;pts[i+1]=.8+rand()*7;pts[i+2]=17-rand()*44;}
  motes.setAttribute('position',new THREE.BufferAttribute(pts,3));
  const embers=new THREE.Points(motes,new THREE.PointsMaterial({color:0xf5a271,map:markerTexture,transparent:true,opacity:.50,size:.11,depthWrite:false,blending:THREE.AdditiveBlending}));scene.add(embers);

  const state={stage:0,route:null,health:100,stamina:100,mode:'intro',dialogReturn:'play',attack:0,dodge:0,invuln:0,gate:false};
  let yaw=0, pitch=0, drag=null, target=null, toastTime=0, audio=null, muted=true, stepAccum=0;
  let t=0, last=performance.now(), pos=hero.group.position, perfElapsed=0, perfFrames=0, hasAdapted=false;
  const keys=new Set(), joy={id:null,x:0,y:0}, direction=new THREE.Vector2(0,-1), focus=new THREE.Vector3(), camAt=new THREE.Vector3();
  const labels=[
    ['问路','沿山道找守灯人'],
    ['暗账','拾起驿台上的暗账'],
    ['过关','去城门前找查账守卫'],
    ['选择','穿过城门，抵达城内灯标'],
  ];
  const tasks=[
    {x:1.4,z:5.5,name:'与守灯人交谈'},
    {x:ledgerX,z:ledgerZ,name:'拾取暗账'},
    {x:0,z:-6.8,name:'应对守卫'},
    {x:0,z:-19.0,name:'进入城中'},
  ];
  const angles=new THREE.Vector2(), up=new THREE.Vector3();

  function glowTexture(){
    const c=document.createElement('canvas');c.width=c.height=64;const ctx=c.getContext('2d');const g=ctx.createRadialGradient(32,32,0,32,32,32);
    g.addColorStop(0,'rgba(255,250,230,0.9)');g.addColorStop(.17,'rgba(255,235,220,0.62)');g.addColorStop(1,'rgba(255,205,190,0)');
    ctx.fillStyle=g;ctx.fillRect(0,0,64,64);return new THREE.CanvasTexture(c);
  }
  function sound(type) {
    if(!audio||muted)return;
    const n=audio.currentTime, o=audio.createOscillator(), v=audio.createGain();
    const conf={start:[73,.38,.13],pick:[410,.15,.06],step:[58,.09,.035],strike:[115,.16,.09],dodge:[150,.17,.042],hit:[47,.22,.11],end:[116,.65,.10]}[type];
    if(!conf)return;
    o.type=type==='hit'?'triangle':'sine';o.frequency.setValueAtTime(conf[0],n);
    o.frequency.exponentialRampToValueAtTime(conf[0]*(type==='pick'?1.44:.56),n+conf[1]);v.gain.setValueAtTime(conf[2],n);v.gain.exponentialRampToValueAtTime(.001,n+conf[1]);o.connect(v).connect(audio.destination);o.start(n);o.stop(n+conf[1]+.015);
  }
  function toggleSound(){
    muted=!muted;$('sound').setAttribute('aria-pressed',String(!muted));$('sound').textContent=muted?'声音':'静音';
    if(!muted){const Audio=window.AudioContext||window.webkitAudioContext;if(Audio){audio??=new Audio();audio.resume().then(()=>sound('start')).catch(()=>{});}}
  }
  function init(){
    state.mode='play';$('intro').hidden=true;$('hud').hidden=false;$('ending').hidden=true;
    updateHUD(); resize();
  }
  function updateHUD(){
    const [label,val]=labels[state.stage], item=tasks[state.stage];
    $('progress').textContent='第 '+String(state.stage+1).padStart(2,'0')+' 幕 ／ '+label;
    $('objective').textContent=(state.stage===3&&state.route==='keeper'&&guards.some(g=>g.hp>0))?'绕开或击退守卫，再穿过城门':val;
    $('distance').textContent=Math.round(Math.hypot(item.x-pos.x,item.z-pos.z))+' 步';
    $('hp').style.width=state.health+'%';$('stam').style.width=state.stamina+'%';
    $('healthText').textContent=Math.ceil(state.health);$('staminaText').textContent=Math.floor(state.stamina);
  }
  function message(s){$('toast').textContent=s;$('toast').hidden=false;toastTime=2.2;}
  function showDialog(speaker,title,body,choices){
    state.dialogReturn=state.mode;state.mode='dialog';keys.clear();joy.x=joy.y=0;
    $('speaker').textContent=speaker;$('dialogTitle').textContent=title;$('dialogBody').textContent=body;
    $('choices').replaceChildren();
    choices.forEach(([label,fn])=>{
      const b=document.createElement('button');b.textContent=label;b.onclick=()=>{closeDialog();fn?.();};$('choices').append(b);
    });
    $('dialog').hidden=false;
  }
  function closeDialog(){$('dialog').hidden=true;state.mode=state.dialogReturn;state.dialogReturn='play';}
  function finish(success){
    state.mode='end';$('ending').hidden=false;$('hint').hidden=true;keys.clear();
    $('endingTitle').textContent=success?(state.route==='keeper'?'账不归城':'城门照旧'):'山道无声';
    $('endingBody').textContent=success?(state.route==='keeper'?'你带着暗账进了城，守灯人趁守卫离岗离开了山道。下一笔账，该记在谁头上？':'守卫收下账册，亲手替你打开城门。身后的灯熄了。你进了城，但守灯人再没有跟来。'):'山路仍在，前面是狮驼城。记住守卫亮起的红圈，闪开以后再出手。';
    sound('end');
  }
  function reset(){
    Object.assign(state,{stage:0,route:null,health:100,stamina:100,mode:'play',attack:0,dodge:0,invuln:0,gate:false});
    yaw=0;pitch=0;pos.set(0,world.heightAt(0,15),15);hero.group.rotation.y=0;
    guards.forEach((g,i)=>{g.hp=2;g.wind=0;g.cd=.65;g.flash=0;g.a.group.visible=true;g.a.group.position.set(g.x,world.heightAt(g.x,g.z),g.z);});
    ledger.visible=true;$('ending').hidden=true;$('toast').hidden=true;updateHUD();
  }
  function interact(){
    if(state.mode!=='play')return;
    const goal=tasks[state.stage];
    if(Math.hypot(pos.x-goal.x,pos.z-goal.z)>2.5){message('再走近一点。');return;}
    if(state.stage===0){
      showDialog('守灯人','这账，城里不认','驿台上那本暗账，记的是这些日子再没回村的人。我能不能逃，全看你把账交给谁。过了这道门，守卫就认你是自己人。',[
        ['先取暗账，再决定。',()=>{state.stage=1;message('暗账在山道左侧的驿台。');}],
      ]);
    } else if(state.stage===1){
      state.stage=2;ledger.visible=false;sound('pick');message('已取得暗账。去城门前见守卫。');
    } else if(state.stage===2){
      showDialog('城门守卫','留账，还是留人？','上头在找一本不该出现的簿子。你交出来，我当没看见你；你若偏要带过去，那边两位就得查一查。',[
        ['交出暗账，给自己换一条路。',()=>{state.route='trade';state.gate=true;state.stage=3;message('守卫放行。过城门，走到灯标。');}],
        ['护住暗账，替守灯人引开守卫。',()=>{state.route='keeper';state.gate=true;state.stage=3;message('守卫开始追来。闪避或挥击，也可以直接冲过城门。');}],
      ]);
    } else finish(true);
    updateHUD();
  }

  function attack(){
    if(state.mode!=='play'||state.attack>0||state.dodge>0)return;
    if(state.stamina<16){message('气力不足。');return;}
    state.stamina-=16;state.attack=.38;sound('strike');
    if(state.route!=='keeper')return;
    for(const g of guards){
      const gp=g.a.group.position;const len=Math.hypot(gp.x-pos.x,gp.z-pos.z);
      if(g.hp>0&&len<2.15){g.hp--;g.wind=0;g.cd=.75;g.flash=.22;if(!g.hp){g.a.group.visible=false;message('守卫倒地，继续向城门走。');}else message('击退守卫。');}
    }
  }
  function dodge(){
    if(state.mode!=='play'||state.dodge>0||state.attack>0)return;
    if(state.stamina<30){message('气力不足。');return;}
    state.stamina-=30;state.dodge=.32;state.invuln=.35;sound('dodge');
  }

  function move(nx,nz,a=pos,limit=true){
    nx=THREE.MathUtils.clamp(nx,-7.5,7.5);
    nz=THREE.MathUtils.clamp(nz,-20.1,17.4);
    if(limit&&!state.gate&&nz<-8.9)nz=-8.9;
    if(limit&&nz<-10.65&&a.z>=-10.65&&Math.abs(nx)>2.04)nz=-10.65;
    if(limit&&a.z<-10.65&&a.z>-13.45&&Math.abs(nx)>2.04)nx=Math.sign(nx)*2.04;
    if(world.blockers.some(o=>Math.hypot(nx-o.x,nz-o.z)<o.r+.21))return;
    a.set(nx,world.heightAt(nx,nz),nz);
  }
  function animateGuard(g,dt){
    const a=g.a, gp=a.group.position;
    const active=state.mode==='play'&&state.route==='keeper'&&g.hp>0;
    g.ring.visible=active&&g.wind>0;
    if(!g.hp)return;
    let walking=0, swinging=0;
    if(active){
      const dx=pos.x-gp.x,dz=pos.z-gp.z,d=Math.hypot(dx,dz);
      a.group.rotation.y=Math.atan2(-dx,-dz);
      g.cd=Math.max(0,g.cd-dt);
      if(g.wind>0){
        g.ring.position.set(gp.x,gp.y+.035,gp.z);
        g.ring.material.opacity=.4+(1-g.wind/.66)*.4;
        g.wind-=dt;
        if(g.wind<=0){g.cd=.85;swinging=1;if(d<1.75&&state.invuln===0){state.health=Math.max(0,state.health-25);state.invuln=.4;sound('hit');message('被守卫击中。');if(state.health===0)finish(false);}}
      }else if(d<1.55&&g.cd<=0){g.wind=.66;}
      else if(d>1.1&&d<12.5&&gp.z>-12.5){const k=(1.52+g.kind*.13)*dt/d;move(gp.x+dx*k,gp.z+dz*k,gp,false);walking=.6;}
      if(g.flash>0)g.flash=Math.max(0,g.flash-dt);
    }
    a.animate(t,walking,Math.max(swinging,g.wind>0?.25:0));
  }
  function resize(){const w=innerWidth,h=innerHeight;renderer.setPixelRatio(Math.min(devicePixelRatio||1,hasAdapted?.85:touchMode?1.2:1.4));renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();}
  window.addEventListener('resize',resize);resize();
  window.addEventListener('blur',()=>{keys.clear();joy.x=joy.y=0;});
  window.addEventListener('keydown',ev=>{
    const code=ev.code;
    if(!['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','KeyE','KeyJ','Space','Escape'].includes(code))return;
    if(state.mode==='dialog'){if(code==='Escape'){closeDialog();}return;}
    if(state.mode!=='play')return;
    ev.preventDefault();keys.add(code);
    if(!ev.repeat){if(code==='KeyE')interact();else if(code==='KeyJ')attack();else if(code==='Space')dodge();}
  });
  window.addEventListener('keyup',ev=>keys.delete(ev.code));
  renderer.domElement.addEventListener('pointerdown',e=>{if(state.mode!=='play')return;drag={id:e.pointerId,x:e.clientX,y:e.clientY};renderer.domElement.setPointerCapture(e.pointerId);});
  renderer.domElement.addEventListener('pointermove',e=>{if(drag?.id!==e.pointerId)return;yaw-=(e.clientX-drag.x)*.006;pitch=THREE.MathUtils.clamp(pitch+(e.clientY-drag.y)*.008,-.75,.9);drag.x=e.clientX;drag.y=e.clientY;});
  for(const event of ['pointerup','pointercancel','lostpointercapture'])renderer.domElement.addEventListener(event,()=>{drag=null;});
  const stick=$('joystick');
  function steer(e){
    const b=stick.getBoundingClientRect(),x=e.clientX-b.left-b.width/2,y=e.clientY-b.top-b.height/2,len=Math.max(35,Math.hypot(x,y));
    joy.x=x/len;joy.y=y/len;stick.firstElementChild.style.transform='translate('+joy.x*28+'px,'+joy.y*28+'px)';
  }
  stick.addEventListener('pointerdown',e=>{joy.id=e.pointerId;stick.setPointerCapture(e.pointerId);steer(e);});
  stick.addEventListener('pointermove',e=>{if(e.pointerId===joy.id)steer(e);});
  for(const ev of ['pointerup','pointercancel','lostpointercapture'])stick.addEventListener(ev,()=>{joy.id=null;joy.x=joy.y=0;stick.firstElementChild.style.transform='';});
  $('touchTalk').onclick=interact;$('touchAttack').onclick=attack;$('touchDodge').onclick=dodge;
  $('sound').onclick=toggleSound;$('restart').onclick=reset;
  $('help').onclick=()=>showDialog('操作','沿灯走，不必急着动手。',touchMode?'左侧圆盘移动，拖动画面看四周。靠近发光目标用「谈」，遇守卫可用「闪」和「击」。':'WASD 或方向键移动，拖动转视角。E 互动，J 挥击，空格闪避。红圈是守卫出手预警。',[['继续']]);
  renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();$('runtime').hidden=false;$('runtime').textContent='浏览器的 3D 渲染已中断。请刷新页面后重试。';});
  start.onclick=init;start.textContent='踏入山道';start.disabled=false;

  function frame(now){
    requestAnimationFrame(frame);
    const elapsed=Math.max(0,(now-last)/1000);const dt=Math.min(.15,elapsed);last=now;t+=dt;
    if(!hasAdapted&&elapsed<.9){perfElapsed+=elapsed;perfFrames++;if(perfFrames>20&&perfElapsed>1.9&&perfFrames/perfElapsed<25){hasAdapted=true;renderer.shadowMap.enabled=false;resize();}}
    let gait=0;
    if(toastTime>0){toastTime-=dt;if(toastTime<=0)$('toast').hidden=true;}
    if(state.mode==='play'){
      state.attack=Math.max(0,state.attack-dt);state.dodge=Math.max(0,state.dodge-dt);state.invuln=Math.max(0,state.invuln-dt);
      if(!state.attack&&!state.dodge)state.stamina=Math.min(100,state.stamina+26*dt);
      const right=(keys.has('KeyD')||keys.has('ArrowRight')?1:0)-(keys.has('KeyA')||keys.has('ArrowLeft')?1:0)+joy.x;
      const forward=(keys.has('KeyW')||keys.has('ArrowUp')?1:0)-(keys.has('KeyS')||keys.has('ArrowDown')?1:0)-joy.y;
      const co=Math.cos(yaw),si=Math.sin(yaw);
      angles.set(right*co-forward*si,-right*si-forward*co);
      const len=Math.min(1,angles.length());
      if(len>.065){
        angles.normalize();direction.copy(angles);
        const desired=Math.atan2(-direction.x,-direction.y);
        const diff=Math.atan2(Math.sin(desired-hero.group.rotation.y),Math.cos(desired-hero.group.rotation.y));
        hero.group.rotation.y+=diff*Math.min(1,20*dt);
      }
      if((len>.065||state.dodge>0)&&state.attack===0){
        const scale=state.dodge>0?7.7:3.45*len;
        const oldx=pos.x,oldz=pos.z;
        move(pos.x+direction.x*scale*dt,pos.z);
        move(pos.x,pos.z+direction.y*scale*dt);
        if(Math.hypot(pos.x-oldx,pos.z-oldz)>0.001){gait=state.dodge?1:len;stepAccum+=dt;if(stepAccum>.43){stepAccum=0;sound('step');}}
      }
      target=tasks[state.stage];
      const near=Math.hypot(pos.x-target.x,pos.z-target.z)<2.5;
      $('hint').hidden=!near;$('hint').textContent=(touchMode?'': 'E　')+target.name;
      $('touchTalk').disabled=!near;
      if(state.stage===3&&pos.z<-18.1&&Math.abs(pos.x)<2.1)finish(true);
      updateHUD();
    }
    hero.animate(t,gait,state.attack>0?Math.sin(Math.PI*state.attack/.38):0);
    keeper.animate(t,0,0);
    guards.forEach(g=>animateGuard(g,dt));
    const goal=tasks[state.stage],gy=world.heightAt(goal.x,goal.z);
    marker.visible=state.mode!=='end';lightSprite.visible=marker.visible;
    marker.position.set(goal.x,gy+.045,goal.z);marker.scale.setScalar(1+.12*Math.sin(t*3));marker.material.opacity=.46+.19*Math.sin(t*3);
    lightSprite.position.set(goal.x,gy+(state.stage===0?1.91:1.1)+.14*Math.sin(t*2.6),goal.z);lightSprite.scale.set(.42,.42,1);
    embers.position.x=Math.sin(t*.3)*.7;embers.position.y=Math.sin(t*.52)*.24;
    if(state.mode==='intro'){
      camera.position.set(-7+Math.sin(t*.19)*.6,5.85,11+Math.cos(t*.21)*.6);camera.lookAt(1.2,2.5,-14);
    } else {
      const cdist=touchMode?5.1:4.7, caY=Math.cos(yaw),saY=Math.sin(yaw);
      focus.set(pos.x,pos.y+1.28,pos.z);camAt.set(pos.x+saY*cdist,pos.y+2.95+pitch, pos.z+caY*cdist);
      camAt.y=Math.max(camAt.y,world.heightAt(camAt.x,camAt.z)+1.1);
      if(camera.position.distanceTo(camAt)>11)camera.position.copy(camAt);
      else camera.position.lerp(camAt,1-Math.exp(-dt*9));
      camera.lookAt(focus);
    }
    renderer.render(scene,camera);
  }
  requestAnimationFrame(frame);
}
