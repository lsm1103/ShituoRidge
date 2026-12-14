import {procession} from './procession.js'
import {duel} from './duel.js'
import {score} from './score.js'
import {ambience} from './scenery.js'
import {books} from './volumes.js'
import {crossing} from './crossing.js'
import * as THREE from 'three';
import { buildWorld } from './world.js';
import { makeCharacter } from './characters.js';
import { makeMaterials } from './materials.js';
import { buildChapterWorld } from './chapter-world.js';
import {makeCombat} from './chapter-combat.js';
import {areas,bios,steps,waves,endings} from './story.js';
import {investigations,mechanisms} from './rumors.js';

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
  scene.background=new THREE.Color(0x25222b);
  scene.fog=new THREE.FogExp2(0x506875,.015);
  const camera=new THREE.PerspectiveCamera(56,1,.1,205);
  const renderer=new THREE.WebGLRenderer({antialias:!touchMode,powerPreference:'high-performance'});
  renderer.setClearColor(0x25222b);
  renderer.outputColorSpace=THREE.SRGBColorSpace;
  renderer.toneMapping=THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure=1.02;
  renderer.shadowMap.enabled=!touchMode;
  renderer.shadowMap.type=THREE.PCFShadowMap;
  $('scene').append(renderer.domElement);
  const hemisphere=new THREE.HemisphereLight(0xcce3f9,0x827464,1.16);scene.add(hemisphere);
  const moonlight=new THREE.DirectionalLight(0xbadfff,2.5);moonlight.position.set(-16,25,-12);
  moonlight.castShadow=!touchMode;
  Object.assign(moonlight.shadow.camera,{left:-13,right:13,top:13,bottom:-13,near:.5,far:75});
  moonlight.shadow.mapSize.set(1024,1024);moonlight.shadow.bias=-.0009;moonlight.shadow.normalBias=.065;
  scene.add(moonlight,moonlight.target);
  const fill=new THREE.DirectionalLight(0x9da9de,.48);fill.position.set(4,5,14);scene.add(fill);
  const moonMat=new THREE.MeshBasicMaterial({color:0xf5ad79,fog:false,toneMapped:false});
  const moon=new THREE.Mesh(new THREE.SphereGeometry(3.85,32,14),moonMat); moon.position.set(19,17,-68);scene.add(moon);
  const moonHalo=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTexture(),color:0xe58e69,transparent:true,opacity:.4,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}));
  moonHalo.position.copy(moon.position);moonHalo.position.z-=1;moonHalo.scale.set(25,25,1);scene.add(moonHalo);

  const mats=makeMaterials();
  const world=buildWorld(scene,mats);
  // Keep the original opening and gate; clip its large backdrop floor before the expanded city.
  renderer.localClippingEnabled=true;
  const openingFloor=world.group.children[0];
  if(openingFloor?.material)openingFloor.material.clippingPlanes=[new THREE.Plane(new THREE.Vector3(0,0,1),23)];
  world.group.children.forEach(o=>{
    if(o!==openingFloor && o.position.z<-25 && o.geometry?.type==='BufferGeometry')o.visible=false;
  });
  const chapter=buildChapterWorld(scene,mats);
  const realm=crossing(scene,mats)
  const heightAt=(x,z)=>realm.active?realm.height(x,z):z<-23?chapter.heightAt(x,z):world.heightAt(x,z);
  const packs=[];let loadMore=null;
  const actors=[];
  const make=(kind,x,z,role=kind) => {
    const a=makeCharacter(kind,role);
    a.group.position.set(x,heightAt(x,z),z);a.group.castShadow=true;
    scene.add(a.group);actors.push({a,role});for(const m of packs)m.apply(a,role);return a;
  };
  const port= new THREE.BoxGeometry(1,1,1);
  const portcullises=[[-10.65,3,4.02],[-52.1,7,4.3],[-86.15,10,4.6],[-119.18,13,4.18]].map(([z,stage,w])=>{
    const g=new THREE.Group();g.position.z=z;scene.add(g);
    const part=(x,y,w,h,d,mat)=>{const m=new THREE.Mesh(port,mat);m.position.set(x,y,0);m.scale.set(w,h,d);g.add(m);return m;};
    for(let i=-4;i<=4;i++){const b=part(i*w*.115,1.67,.11,3.18,.14,mats.iron);b.rotation.z=.018*i;}
    for(let y of [.34,1.79,3.1])part(0,y,w,.14,.22,mats.wood);
    const seals=part(.16,1.68,.37,.49,.25,mats.wood);seals.rotation.z=.09;
    return {g,stage,z};
  });
  const hero=make('player',0,15);
  const keeper=make('npc',1.4,5.5);
  keeper.group.rotation.y=Math.PI*.86;
  const market=make('npc',-8.4,-34,'market'), clerk=make('npc',.9,-83,'clerk');
  const survivor=make('npc',-.9,-135,'survivor'), witness=make('npc',1.25,-136,'witness');
  market.group.rotation.y=Math.PI*.8;clerk.group.rotation.y=Math.PI;survivor.group.visible=witness.group.visible=false;

  const state={stage:0,route:null,health:100,stamina:100,mode:'intro',attack:0,dodge:0,invuln:0,tonics:2,weapon:'staff',ward:false,cell:false,resolve:false,battled:false,elapsed:0,notes:{}};
  const contact=new THREE.Mesh(new THREE.CircleGeometry(.39,20),new THREE.MeshBasicMaterial({color:0x151118,transparent:true,opacity:.49,depthWrite:false}));contact.rotation.x=-Math.PI/2;scene.add(contact);
  const pos=hero.group.position,dir=new THREE.Vector2(0,-1),dodgeDir=dir.clone(),keys=new Set(),joy={id:null,x:0,y:0};
  let yaw=0,pitch=0,drag=null,t=0,last=performance.now(),toast=0,checkpoint=0,muted=true,audio=null,gait=0,adapt=0,frameCount=0,hasAdapted=false;
  const pennants=procession(scene,glowTexture)
  const fx=ambience({scene,world,hero,pos,glowTexture,mats})
  let recenter=false,shake=0,freeze=0,music=null,manualUntil=0
  moon.visible=moonHalo.visible=false
  const recordKey='lionridge-ledger-save-3';
  const checkSteps=[0,3,7,10,13,14];
  const barrier=new Map([[0,-8.9],[1,-8.9],[2,-8.9],[3,-52],[4,-52],[5,-52],[6,-52],[7,-86],[8,-86],[9,-86],[10,-119],[11,-119],[12,-119]]);
  const timeNames=['引路','领粮','对账','换班','出城'];
  const actorsNamed=[keeper,market,clerk,survivor,witness];
  const setupModels=roles=>import('./chapter-models.js?v=4').then(m=>m.loadModels(roles)).then(m=>{
    if(!m?.apply)return;
    packs.push(m);
    for(let i=actors.length-1;i>=0;i--){const {a,role}=actors[i];if(a.group.parent)m.apply(a,role);else actors.splice(i,1);}
  }).catch(e=>console.warn('角色资源未载入，使用本地替身',e));
  setupModels(['player','npc','scout']).then(()=>setupModels(['market','clerk','stone','survivor','witness']));

  function glowTexture(){
    const c=document.createElement('canvas');c.width=c.height=64;
    const ctx=c.getContext('2d'), grad=ctx.createRadialGradient(32,32,2,32,32,32);
    grad.addColorStop(0,'rgba(255,243,207,.96)');grad.addColorStop(.17,'rgba(255,235,213,.74)');grad.addColorStop(1,'rgba(255,205,190,0)');ctx.fillStyle=grad;ctx.fillRect(0,0,64,64);
    return new THREE.CanvasTexture(c);
  }
  const beacon=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTexture(),color:0xffbb71,transparent:true,opacity:.8,depthWrite:false,blending:THREE.AdditiveBlending}));
  const halo=new THREE.Mesh(new THREE.RingGeometry(.64,.78,42),new THREE.MeshBasicMaterial({color:0xffca79,side:THREE.DoubleSide,transparent:true,opacity:.68,depthWrite:false}));halo.rotation.x=-Math.PI/2;scene.add(beacon,halo);
  const sunDisc=moon, skyLight=moonHalo;

  const landscapeLore={
    'meal-east':['挂在风口的空碗','挂在风口的空碗','一排碗口朝里，下雪时这里没有脚印。最靠城的一只碗底刻着：送粮到背坡，不用敲门。'],
    'ashes-west':['废炉后的户牌','废炉后的户牌','炉口只余凉灰。两块没来得及烧的户牌，一块写当日，一块写来年。名字却相同。'],
    'seal-east':['三面照印台','三面照印台','青石台的三角各有一枚压下的痕。朝山洞、朝官房、朝城门，却没有一面朝着住人的地方。'],
    'sluice-west':['寒渠水尺','寒渠水尺','水尺上刻的不是寸，是时辰。每条刻线边有人补写了一个名字，最后两名字旁的墨未洇开。'],
    'kiln-east':['高处更牌','高处更牌','旧牌写四更拆灯，新牌写不必拆。山下的炉火从来不熄，改的只是允许谁把它看见。'],
    'quarry-west':['石缝里的退工签','石缝里的退工签','石工把退工签塞进缝里：三人下山，两人领工钱。领钱的地方是城籍房，不是石场。'],
    'gorge-east':['断幡缝线','断幡缝线','把幡翻过来，旧字只是请风止息。新一层缝线每一针都穿过同一字，改成了请客留步。'],
    'gorge-west':['桥墩木楔','桥墩木楔','旧楔上有记路的记号，最末一笔留了一道缺口：真有人等你接话时，才把它念完。']
  };
  const loreSites=[
    [-5.1,10,'离乡碑','阿衡的信','“山下牵牛过水，回头——”最后一字被故意空着。这个口令是你们小时候用来认人的。','letter'],
    [10,-31,'米铺门楣','温着的晚粥','三只碗还冒着热气，户牌却刚被揭下。锅边贴着一句话：下一户，待关印。','porridge'],
    [-10,-44,'封门告示','申报人无名','墙上钉着多张同一日的失踪申报。每一张都印着“已按户迁出”，签名处全是空白。','notices'],
    [11,-58,'旁屋暗龛','三方合印','灯下依稀能辨出青狮爪、白象牙、大鹏翎。山洞报数，城籍房记名，城门对外说是转籍。','seals'],
    [-10,-74,'侧廊封墙','成对的编号','墙上划了一排记号，名册上对应着座次。最末的两道记号是新划的，旁边还有极轻的敲门声。','wall'],
    [9,-97,'值夜龛','假死告报','值夜的两个守卫说过同一句话：人已上席。但告报只有一份，传话人也是同一个。','rumor'],
    [-9,-108,'钟下祠','废印与铁镇','姜弥曾试图改过一名逃人的去向，被逼在自己的副簿上补了一方“照旧”印。铁镇还压着那页。','oldseal'],
    [2,-144,'桥碑','山外界石','碑朝城的那一面写着“有人出入”，朝山外却是没有字的新石。','border'],
    ...chapter.landmarks.map(({x,z,id})=>[x,z,...landscapeLore[id],'trail:'+id])
  ];
  const loreMesh=loreSites.map(([x,z])=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:beacon.material.map,color:0x97b6d7,transparent:true,depthWrite:false,opacity:.58,blending:THREE.AdditiveBlending}));s.position.set(x,heightAt(x,z)+1,z);s.scale.set(.6,.6,1);scene.add(s);return s;});
  const questMarks=investigations.map(({at:[x,z]})=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:beacon.material.map,color:0xb9a1ec,transparent:true,depthWrite:false,opacity:.55,blending:THREE.AdditiveBlending}));s.position.set(x,heightAt(x,z)+1.27,z);s.scale.set(.78,.78,1);scene.add(s);return s;});
  function nearInvestigation(){return investigations.find(a=>!state.notes[a.id]&&Math.hypot(a.at[0]-pos.x,a.at[1]-pos.z)<1.8);}
  function solve(a){
    if(!state.notes[a.key]){dialog(a.speaker,a.title,a.intro+'\n\n'+a.missing,[['继续调查']]);return;}
    const list=a.choices.map((c,i)=>[c,()=>{
      if(i!==a.correct){dialog(a.speaker,'这一句对不上','回想你在手记里记录的证据。',[['重看线索',()=>solve(a)],['稍后再说']]);return;}
      dialog(a.speaker,a.title,a.result,[['收入手记',()=>{
        state.notes[a.id]=true;
        if(a.reward==='medicine'){state.health=Math.min(100,state.health+35);state.tonics=Math.min(3,state.tonics+1);}
        writeSave();updateWorld();sound('pick');
      }]]);
    }]);list.push(['离开']);dialog(a.speaker,a.title,a.intro,list);
  }
  function sound(type){
    if(!audio||muted)return;
    const n=audio.currentTime;
    const conf={start:[81,.40,.08,.56],pick:[410,.19,.055,1.5],step:[69,.09,.023,.56],strike:[160,.17,.055,.42],heavy:[89,.27,.11,.45],dodge:[194,.14,.044,.40],hit:[50,.26,.095,.63],hurt:[52,.24,.11,.57],tell:[235,.19,.038,1.2],bell:[128,1.85,.058,.89],ward:[281,.55,.06,1.6],end:[100,.85,.08,.61],tonic:[310,.21,.058,1.4]}[type];
    if(!conf)return;
    const [f,d,vf,r]=conf;
    for(const ratio of type==='bell'?[1,2.72,4.19]:[1]){
      const o=audio.createOscillator(),v=audio.createGain();o.type=type==='hit'?'triangle':'sine';
      o.frequency.setValueAtTime(f*ratio,n);o.frequency.exponentialRampToValueAtTime(f*r*ratio,n+d);
      v.gain.setValueAtTime(vf/ratio,n);v.gain.exponentialRampToValueAtTime(.001,n+d);o.connect(v).connect(audio.destination);o.start(n);o.stop(n+d+.01);
    }
  }
  function toggleSound(){
    muted=!muted;$('music').textContent='音 律　'+(muted?'关':'开');$('sound').setAttribute('aria-pressed',String(!muted));$('sound').textContent=muted?'声音':'静音';
    if(!muted){const Audio=window.AudioContext||window.webkitAudioContext;if(Audio){audio??=new Audio();music??=score(audio);audio.resume().then(()=>sound('start')).catch(()=>{});}}
  }
  function message(s){$('toast').textContent=s;$('toast').hidden=false;toast=2.9;}
  function keyboardReset(){keys.clear();joy.x=joy.y=0;document.querySelector('#joystick>div').style.transform='';}
  function closeDialog(){$('dialog').hidden=true;state.mode='play';}
  function dialog(speaker,title,body,choices){
    state.mode='dialog';keyboardReset();
    $('speaker').textContent=speaker;$('dialogTitle').textContent=title;$('dialogBody').textContent=body;$('choices').replaceChildren();
    for(const [label,fn] of choices){const b=document.createElement('button');b.textContent=label;b.onclick=()=>{closeDialog();fn?.();};$('choices').append(b);}
    $('dialog').hidden=false;
  }
  function chapterAt(z){return z>-23?0:z>-52?1:z>-86?2:z>-119?3:4;}
  const homes=actorsNamed.map(a=>a.group.position.clone())
  function updateWorld(){
    if(!realm.active)actorsNamed.forEach((a,i)=>{if(state.stage!==15)a.group.position.copy(homes[i])})
    const a=realm.active?-1:chapterAt(pos.z);chapter.setPhase?.(a);if((a>=1||realm.active&&realm.id>=2)&&!loadMore)loadMore=setupModels(['echo','boss']);
    survivor.group.visible=!!state.route&&state.route==='rescue'&&a===4;
    witness.group.visible=!!state.route&&state.route!=='deal'&&a===4;
    market.group.visible=a===1;clerk.group.visible=a===2;keeper.group.visible=a===0;
    questMarks.forEach((s,i)=>{s.visible=investigations[i].zone===a&&!state.notes[investigations[i].id];});
    loreMesh.forEach((s,i)=>{s.visible=chapterAt(loreSites[i][1])===a&&!state.notes[loreSites[i][5]];});
  }
  function writeSave(){
    const data={stage:checkpoint,volume:realm.active?[realm.id,realm.step]:null,route:state.route,ward:!!state.ward,cell:!!state.cell,weapon:state.weapon,elapsed:state.elapsed,notes:state.notes};
    try{localStorage.setItem(recordKey,JSON.stringify(data));}catch{}
  }
  function readSave(){
    try{const a=JSON.parse(localStorage.getItem(recordKey));return a&&(checkSteps.includes(a.stage)||books.some(v=>v.stage===a.stage))?a:null;}catch{return null;}
  }
  const starts={0:[0,15],3:[0,-24.3],7:[0,-53.9],10:[0,-87.8],13:[0,-120.9],14:[0,-123]};
  function putHero(x,z){pos.set(x,heightAt(x,z),z);yaw=pitch=0;hero.group.rotation.y=0;dir.set(0,-1);keyboardReset();}
  function restore(stage,data=null){
    realm.leave();combat.reset();
    const persistent=data??{route:state.route,ward:state.ward,cell:state.cell,weapon:state.weapon,elapsed:state.elapsed,notes:state.notes};
    Object.assign(state,{stage,route:persistent.route??null,ward:persistent.ward??false,cell:persistent.cell??false,weapon:persistent.weapon??'staff',elapsed:persistent.elapsed??0,notes:{...(persistent.notes??{})},battled:false,battling:false,resolve:false,health:100,stamina:100,tonics:2,attack:0,dodge:0,invuln:0,mode:'play'});
    checkpoint=stage;putHero(...(starts[stage]??steps[stage].slice(1,3)));
    if(state.notes.vol1)state.tonics=3
    if(data?.volume&&books[data.volume[0]]?.stage===stage)enterVolume(...data.volume)
    $('ending').hidden=true;$('intro').hidden=true;$('hud').hidden=false;$('toast').hidden=true;updateWorld();updateHUD();
  }
  function advance(){
    state.stage++;state.battled=false;state.resolve=false;sound('pick');updateHUD();
  }
  // Save only after arrival in the next section, so a restored position cannot skip a fight.
  function checkpointHere(n){
    checkpoint=n;state.health=100;state.tonics=state.notes.vol1?3:2;state.stamina=100;writeSave();sound('bell');message('灯下歇息：已存档，气血和药已恢复。');
  }
  function move(nx,nz,a=pos,limit=true){
    if(realm.active){if(realm.walk(nx,nz))a.set(nx,heightAt(nx,nz),nz);return}
    const b=barrier.get(state.stage);
    nz=THREE.MathUtils.clamp(nz,-151.5,18);
    if(limit&&b!==undefined&&a.z>=b&&nz<b)nz=b;
    if(limit&&state.stage===2&&state.battling)nz=Math.max(-10.05,nz);
    if(limit&&nz<-52.18&&a.z>=-52.18&&Math.abs(nx)>2.15)return;
    if(limit&&nz<-86.18&&a.z>=-86.18&&Math.abs(nx)>2.35)return;
    if(limit&&nz<-119.18&&a.z>=-119.18&&Math.abs(nx)>2.15)return;
    const bounds=nz>-23?7.5:chapter.xLimit(nz);
    nx=THREE.MathUtils.clamp(nx,-bounds,bounds);
    if(nz>-23){
      if(nz<-10.65&&a.z>=-10.65&&Math.abs(nx)>2.04)return;
      if(nz<-10.65&&nz>-13.45&&Math.abs(nx)>2.04)return;
      if(world.blockers.some(o=>Math.hypot(nx-o.x,nz-o.z)<o.r+.21))return;
    }else if(chapter.blocked(nx,nz))return;
    a.set(nx,heightAt(nx,nz),nz);
  }
  function hasLineOfSight(a,b){
    if(realm.active)return true
    const count=Math.ceil(Math.hypot(a.x-b.x,a.z-b.z)/.35);
    for(let i=1;i<count;i++){const f=i/count,x=a.x+(b.x-a.x)*f,z=a.z+(b.z-a.z)*f;
      if(z<=-23&&chapter.blocked(x,z))return false;
      if(z>-23&&world.blockers.some(o=>Math.hypot(x-o.x,z-o.z)<o.r))return false;
    }return true;
  }
  const combatsLabel={scout:'拦灯小妖',stone:'账门石卫',echo:'伪使 · 狮影',boss:'守簿狮将'};
  const combat=makeCombat({THREE,scene,make,heightAt,move,pos,hero,state,sound,message,hasLineOfSight,impact(p){fx.impact(p);shake=p===pos?.17:.084;freeze=.048},onWin:()=>{
    if(realm.active){state.battling=false;state.battled=true;completeHall();return}
    state.battling=false;state.battled=true;manualUntil=0;recenter=true;message('威胁解除。回到灯标继续。');
  },onLose:()=>{
    state.battling=false;state.mode='dead';keyboardReset();$('ending').hidden=false;$('endingTitle').textContent='名字尚未划去';$('endingBody').textContent='从本段灯位重试。闪开前摇，在对手收势时进攻。';$('restart').textContent='从灯位重试';sound('end');
  }});
  const bossArt=duel(scene,hero,state,combat,realm,heightAt,sound)
  function currentMechanism(){
    const i=state.notes['mechanic'+state.stage];return Number.isInteger(i)?mechanisms[state.stage]?.stations[i]:null;
  }
  function startMechanism(){
    const plan=mechanisms[state.stage];if(!plan)return;
    dialog('查关',plan.name,plan.intro,[['开始查关',()=>{state.notes['mechanic'+state.stage]=0;message('灯标已换到第一处机关。');}],['回去']]);
  }
  function useMechanism(s){
    if(Math.hypot(pos.x-s[0],pos.z-s[1])>2.4){message('先走到当前的机关灯标。');return;}
    const k='mechanic'+state.stage,plan=mechanisms[state.stage];
    dialog('查关 · '+plan.name,s[2],s[3],[['完成这一处',()=>{
      state.notes[k]++;
      if(state.notes[k]>=plan.stations.length){
        state.notes['solved'+state.stage]=true;
        if(state.stage===6)state.battled=true;
        if(state.stage===9||state.stage===11){
          const primary=waves[state.stage].filter(w=>state.stage===9?w.type==='stone':w.type==='echo');
          dialog('侧廊 · '+plan.name,'门闩已开',plan.effect,[['直面残余敌人',()=>beginFight(primary)],['先歇一歇']]);return;
        }
        message(plan.effect);
      }else{message('下一处机关已经标出。');}
    }],['先不动']]);
  }
  function extraChoice(){
    const plan=mechanisms[state.stage];return plan&&state.notes[plan.key]&&!state.notes['solved'+state.stage]?[['利用已查到的线索 · '+plan.name,startMechanism]]:[];
  }
  function beginFight(w=waves[state.stage]){
    if(!w)return;
    if(realm.active){
      for(const e of w)if(e.type==='boss')e.aspect=realm.id
    }
    state.battling=true;combat.start(w);
    message('兵刃将落。看清动作，闪开后再还手。');
  }
  function progressGate(){state.notes.gate=true;advance();}
  function route(name){
    state.route=name;state.battling=false;advance();sound('bell');message(name==='rescue'?'钟响三次，等桥上的人。':name==='expose'?'抄本已送出，去桥头交接。':'你得到了空白通牒。');updateWorld();
  }
  function final(){
    const [title,endingText]=endings[state.route??'deal'];
    const body=endingText+(state.notes.vol4?({rescue:' 入春，阿衡寄来一片柳叶。纸上只写，牛找着了。',expose:' 半年后，九户人带着摹下来的簪痕来认领自己的名字。',deal:' 有人捎来一封信。里面没有字，只有一根解开的缰绳。'})[state.route]:'')+(state.route==='expose'&&state.notes.threeSeals?' 你随副册带出的印记，也把发号施令的人留在了纸上。':'');
    state.mode='end';$('ending').hidden=false;$('hint').hidden=true;keyboardReset();
    $('endingTitle').textContent=title;$('endingBody').textContent=body+' ｜ 今夜行程 '+Math.floor(state.elapsed/60)+' 分 '+String(Math.floor(state.elapsed%60)).padStart(2,'0')+' 秒。';
    $('restart').textContent='重新入城';sound('end');
  }
  function readLore(a){
    const [, ,speaker,title,body,key]=a;
    dialog(speaker,title,body,[['记在手记',()=>{state.notes[key]=true;writeSave();message('手记新增：'+title);}],[ '先不记']]);
  }
  function enterVolume(id,index=0){
    checkpoint=books[id].stage
    realm.enter(id,index)
    state.battled=false;state.battling=false
    const [x,z]=realm.target()
    if(index)putHero(realm.book.path[index-1],z+26);else putHero(x,z+6)
    updateWorld();writeSave()
    message(realm.rule)
  }
  function completeHall(){
    const {id,step,book}=realm
    sound('bell')
    if(step===7){
      state.notes['vol'+id]=true
      realm.leave();combat.reset();state.battled=false;state.health=100;state.tonics=state.notes.vol1?3:2
      putHero(...steps[state.stage].slice(1,3));updateWorld();writeSave()
      message('照夜卷已收 · '+book.reward)
    }else{
      realm.next();state.health=Math.min(100,state.health+38)
      if(step%2===1){state.health=100;state.tonics=state.notes.vol1?3:2}
      writeSave();message('已存档 · '+realm.target()[2])
    }
  }
  function volumeInteract(){
    const {book,step,id}=realm
    const near=realm.near(pos)
    const [title,body,choices,answer]=book.story[step]
    if(step===3){
      if(near<0){message(body+' '+book.story[2][1]);return}
      const result=realm.press(near)
      if(!result){sound('hurt');dialog(book.speaker,'顺序不对，铜扣弹回了原位',book.story[2][1]+'\n'+body,[['再试一次']]);return}
      if(result==='done'){completeHall();return}
      sound('pick');message('已应声 · '+realm.sequence+'/3');return
    }
    if(near<0){message('走近金灯再查探。');return}
    if(step===6){
      dialog(book.speaker,title,body,choices.map((c,i)=>[c,()=>{
        if(i===answer)completeHall()
        else dialog('照夜簿','墨迹散开了',body,[['重新推断',volumeInteract]])
      }]))
      return
    }
    if(step===1||step===4||step===5){
      const wave=book.foes[step===1?0:step===4?1:2]
      const [x,z]=realm.target()
      dialog(book.speaker,title,body,[['迎敌',()=>beginFight(wave.map((type,i)=>({type,x:x+(wave.length===1?0:i?2:-2),z:z-4,elite:id>0&&step===5&&type!=='boss'})))]])
      return
    }
    dialog(book.speaker,title,step===0?body+'\n\n'+realm.rule:body,[[step===7?'收卷 · '+book.reward:'继续追查',()=>{
      completeHall()
      if(step===2)dialog('照夜簿',book.story[3][0],book.story[3][1]+'\n'+body,[['去下一座台']])
    }]])
  }
  function goalDist(){if(realm.active){const [x,z]=realm.target();return Math.hypot(x-pos.x,z-pos.z)}const s=currentMechanism(),[,x,z]=s?[0,...s]:steps[state.stage];return Math.hypot(x-pos.x,z-pos.z);}
  function nearLore(){return loreSites.find(a=>!state.notes[a[5]]&&Math.hypot(a[0]-pos.x,a[1]-pos.z)<1.65);}
  function interact(){
    if(state.mode!=='play')return;
    if(state.battling){message('先闪开敌人的攻击。');return;}
    if(realm.active){volumeInteract();return}
    const m=currentMechanism();if(m){useMechanism(m);return;}
    if(state.stage===12&&state.notes.backForTransfer&&Math.hypot(pos.x-8,pos.z+70)<2.4){
      dialog('城籍房 · 关押图','换门回单还在','那张纸被压在铁闩下，阿衡和阿蓠要接的人都还在名单里。',[['抄下地点',()=>{state.cell=true;state.notes.backForTransfer=false;state.notes.transfer=true;message('现在可以回去鸣三响。');}]]);return;
    }
    if(goalDist()>2.4){const q=nearInvestigation(),a=nearLore();if(q)solve(q);else if(a)readLore(a);else message('靠近金色灯标、蓝色手记或紫色调查点。');return;}
    const id=books.findIndex(b=>b.stage===state.stage)
    if(id>=0&&!state.notes.classic&&!state.notes['vol'+id]){
      const b=books[id]
      dialog('照夜簿 · 卷'+('一二三四五'[id]),b.title,b.intro,[['入卷',()=>enterVolume(id)],['稍后']]);return
    }
    switch(state.stage){
      case 0:dialog('秦录 · 验牒人','你要找谁的名字？','秦录把灯压低了一寸。山风声停了，城里有人在数碗。\n“阿衡？他名字还在吧。你拿灰牌进去，别说是来找人的。过关若问你拿什么当押，就说替我跑差。”',[['记下阿衡的名字',advance]]);break;
      case 1:message('已取得巡山木杖和灰牌。木杖可连续轻击。');state.notes.pass=true;advance();break;
      case 2:
        if(state.battled){dialog('秦录','门开，名字留下','门后的关卒不再问你的来路，只把阿衡的名字抄进另一册。秦录拿灯照了照城道：“走。早点回来。”',[['进雁回关',progressGate]]);break;}
        dialog('关卒','这一回轮到你签字','“宵禁后只有跑差的和领粮的能进。你若说是秦录让来的，就替他接我这一回点验。”关卒抬起手里长灯，脚往前挪了一步。',[['接下点验',beginFight]]);break;
      case 3:checkpointHere(3);advance();break;
      case 4:dialog('阿蓠 · 米铺','粥还热着，人却都走了','“我弟和阿衡早上都在这儿领粮。晚饭前，门上的名字就被刮掉了。”她摊开手，三根粮绳勒着手背。“柜里还有一张半印，拿着能进档房。”',[['去找半印',advance]]);break;
      case 5:dialog('领粮柜','一张开了两次的粮票','票面写“凭此领口粮”，背面印着“凭此划出户籍”。同一方红印压住两个相反的说法。背巷灯忽然灭了两盏。',[['记下关印',()=>{state.notes.sealHalf=true;advance();}]]);break;
      case 6:
        if(state.battled){dialog('阿蓠','我不是来领粮的','“这一次不用给我盖印。”阿蓠从米铺门后走出来，把背巷的闩拨开。她让你先去档房，说她要留着看谁来领那锅粥。',[['穿过背巷',advance]]);break;}
        dialog('背巷','两盏灯，一份命令','两名巡卒在黑暗里对照粮票。一个照着念“未入城”，另一个也念了一遍。他们从两侧下来。',[['护住粮票',()=>beginFight()],...extraChoice()]);break;
      case 7:dialog('城籍房 · 一簿两面','领粮九人，席上九名','翻到当日。左半页写“领粮九人”，右半页写“席上九名”。阿衡的名字在两边，笔迹是同一个人。最后一笔墨未干。',[['抄下暗账',()=>{state.notes.ledger=true;advance();}]]);break;
      case 8:dialog('关押图','去向写成了回执','转运条有姜弥的印，写着“丑正换门，两人活留”。后头绘着侧栏通到鹤背桥的窄道。告报说人都没了，这张纸却还有活人。',[['记牢侧栏，留着救人',()=>{state.cell=true;state.notes.transfer=true;advance();}],['只留暗账，不带关押图',advance]]);break;
      case 9:
        if(state.battled){dialog('姜弥 · 城籍官','谁签了下一张纸？','姜弥退到案后，没有追你。他用镇门铁印压住墨瓶：“我连自己的名字都不敢写。你要撞钟，就带上这颗印。打那副石面，别敲正脸。”',[['拿铁印，进钟楼',()=>{state.weapon='seal';state.notes.iron=true;advance();}]]);break;}
        dialog('姜弥 · 城籍官','有人领粮，账就没错','“山要数，城要人，席上要名字。人活不活，不归我这张纸回答。”他把印扣在桌上。案旁的石卫扶正门板，另一个小妖伏进廊下。',[['拿名册当面对证',()=>beginFight(state.notes.solved9?waves[9].filter(w=>w.type==='stone'):waves[9])],...extraChoice()]);break;
      case 10:dialog('钟楼左廊','照骨灯','灯芯没油，照出的却不是你的影子。照着影子等它露怯，或者等它收势；别认错假的。',[['提灯进入值房',()=>{state.ward=true;state.notes.ward=true;advance();}]]);break;
      case 11:
        if(state.battled){dialog('值房','这一声是换门','墙上标着不同的钟声：一响交班，两响封城，三响换栏。旁边的铜印告诉你，报信筒对着山外。',[['记住钟令',()=>{state.notes.bell=true;advance();}]]);break;}
        dialog('值房','同一张脸回了两次话','廊下传来阿衡的口令，后半句却被念全了。提灯照去，只有一双眼睛是暖的。',[['循声进入廊下',()=>beginFight(state.notes.solved11?waves[11].filter(w=>w.type==='echo'):waves[11])],...extraChoice()]);break;
      case 12:
        if(!state.battled){dialog('守簿狮将','你要城记住谁？','狮将在钟下坐着，铁面上没有表情。他拉紧横着的锁链：“城不怕你带人走，怕纸说人还活着。”',[['迎战守簿狮将',beginFight]]);break;}
        dialog('无昼钟楼','你只来得及办一件事。','桥外有人接应。钟下的侧栏、报信筒和空白通牒都还在。敲钟以后，另一条路就不是原来的路了。',[
          ...(state.cell?[['鸣三响，带阿衡和阿蓠过桥',()=>route('rescue')]]:[]),
          ['送出暗账抄本，让山外知道',()=>route('expose')],
          ['交暗账换通牒，自己出城',()=>route('deal')],
          ...(!state.cell?[['先回档房补抄关押图',()=>{state.notes.backForTransfer=true;message('回城籍房右廊，查看转运记录。');}]]:[])
        ]);break;
      case 13:advance();checkpointHere(14);break;
      case 14:
        if(state.route!=='deal'&&!state.battled){
          const pursuers=state.route==='rescue'?[{type:'scout',x:-1.35,z:-140},{type:'echo',x:1.3,z:-141.5}]:state.notes.threeSeals?[{type:'scout',x:0,z:-141}]:[{type:'stone',x:-1.4,z:-140}];
          dialog(state.route==='rescue'?'侧栏 · 阿蓠':'鹤背桥 · 送信人','桥后有人追来了',
            state.route==='rescue'?'阿蓠把阿衡扶到石栏后，学声的东西沿着侧栏下桥。你留在窄口，让两个人先走。':
            state.notes.threeSeals?'你甩出三方合印。重甲卫士停下来辨认，只剩一名巡卒还要追回纸。':'重甲卫士拄着门板赶过来。两道相反的命令对不上，他干脆只拦拿纸的人。',[['守住桥口',()=>beginFight(pursuers)]]);
          break;
        }
        if(state.route==='rescue')dialog('阿蓠、阿衡','我还欠你一句话','桥心冷风一吹，灯焰横倒。阿衡扶住栏杆，念到熟悉的那一句便停下。阿蓠从另一侧架住他。',[['补上口令，一起走',advance]]);
        else if(state.route==='expose')dialog('山外送信人','纸借我，看完给天下人','他点清页码，把副册收进衣里。桥后的两阵脚步停在同一道门边，各说手里的命令才是真的。',[['交付副册',advance]]);
        else dialog('验牒声','照例，请签名','桥头没有人，验牒的声音从关内传过来。你把通牒举到灯下，那一格字正在慢慢浮出来。',[['不看了，继续走',advance]]);
        break;
      case 15:if(!state.battling)final();break;
    }
  }
  function updateHUD(){
    const [a,, ,baseName,baseObjective]=steps[state.stage], m=currentMechanism(), name=m?.[2]??baseName, objective=m?.[2]??baseObjective;
    $('progress').textContent=String(a+1).padStart(2,'0')+' ／ '+areas[a]+' · '+timeNames[a];
    $('objective').textContent=state.battling?'应敌 · 读招后闪避':objective;
    $('distance').textContent=(state.battling?'':Math.round(goalDist())+' 步 · ')+(state.weapon==='seal'?'铁印':'木杖')+' · 药×'+state.tonics+(state.ward?' · 灯'+(state.wardCooldown>0?Math.ceil(state.wardCooldown)+'息':'就绪'):'');
    $('hp').style.width=Math.max(0,state.health)+'%';$('stam').style.width=Math.max(0,state.stamina)+'%';
    $('healthText').textContent=Math.ceil(state.health);$('staminaText').textContent=Math.floor(state.stamina);
    const enemies=combat.enemies.filter(e=>e.hp>0);
    const g=enemies.sort((a,b)=>(b.type==='boss')-(a.type==='boss')||(a.rig.group.position.distanceTo(pos)-b.rig.group.position.distanceTo(pos)))[0];
    $('enemyHUD').hidden=!g||!state.battling;
    if(g){$('enemyName').textContent=(g.type==='boss'&&realm.active?(realm.id===3?'浮屠 · 吞声影':'长津 · 溺心相'):combatsLabel[g.type])??'狮驼守卒';$('enemyHP').style.width=100*g.hp/(g.maxHp??g.max??g.hp)+'%';$('enemySignal').textContent=g.signal??(g.type==='stone'?'石卫守前，重击打失衡':g.type==='echo'?'照骨灯能破幻影':'');}
    if(realm.active){
      const near=realm.near(pos)>=0
      $('progress').textContent=realm.book.title+'　'+(realm.step+1)+' / 8'
      $('objective').textContent=state.battling?'破敌 · 留意收势':realm.target()[2]
      $('hint').hidden=!near||state.battling||state.mode!=='play'
      $('hint').textContent=(touchMode?'':'E　')+(realm.step===3?'触动机关':'查探')
      if(realm.step===3&&!near&&!state.battling)$('distance').textContent='到三座铜钟前互动 · 手记可查线索'
      $('touchTalk').disabled=state.battling||(!near&&realm.step!==3)
      $('touchWard').disabled=!state.ward;$('touchTonic').disabled=state.tonics<=0;return
    }
    const l=nearLore(), q=nearInvestigation(), retake=state.stage===12&&state.notes.backForTransfer&&Math.hypot(pos.x-8,pos.z+70)<2.4, near=goalDist()<2.4;
    if(state.stage===12&&state.notes.backForTransfer)$('objective').textContent='回城籍房右廊补查转运记录';
    $('hint').hidden=state.mode!=='play'||state.battling||(!near&&!l&&!q&&!retake);
    if(!$('hint').hidden)$('hint').textContent=(touchMode?'':'E　')+(retake?'补抄转运记录':near?name:q?q.title:l[2]);
    $('touchTalk').disabled=state.battling||!near&&!l&&!q&&!retake;$('touchWard').disabled=!state.ward;$('touchTonic').disabled=state.tonics<=0;
  }
  const nav=$('nav');
  const navctx=nav.getContext('2d');
  function drawNav(){
    if(realm.active)return realm.map(navctx,nav.width,nav.height,pos)
    const {width:w,height:h}=nav, back=state.stage===12&&state.notes.backForTransfer,m=currentMechanism(), [,gx,gz]=back?[2,8,-70]:m?[0,...m]:steps[state.stage], from=pos.z+10, spread=42, expanded=pos.z<=-23;
    const unit=(w-18)/(expanded?66:18),px=x=>w/2+x*unit,pz=z=>h-(from-z)*h/spread;
    navctx.clearRect(0,0,w,h);
    navctx.fillStyle=expanded?'rgba(108,94,99,.14)':'rgba(108,94,99,.19)';
    navctx.fillRect(w/2-(expanded?10:4),0,expanded?20:8,h);
    navctx.strokeStyle='#8e7363';navctx.lineWidth=1.5;navctx.beginPath();navctx.moveTo(w/2,0);navctx.lineTo(w/2,h);navctx.stroke();
    if(expanded){
      navctx.lineWidth=3;navctx.lineJoin='round';
      for(const r of chapter.routes){if(!r.points.some(([,z])=>z>from-spread-10&&z<from+10))continue;
        navctx.strokeStyle=r.id.endsWith('east')?'rgba(170,139,107,.8)':'rgba(109,152,158,.75)';
        navctx.beginPath();r.points.forEach(([x,z],i)=>i?navctx.lineTo(px(x),pz(z)):navctx.moveTo(px(x),pz(z)));navctx.stroke();
      }
    }
    const segment=s=>{if(pz(s)>0&&pz(s)<h){navctx.strokeStyle='#ae6a5c';navctx.lineWidth=1;navctx.beginPath();navctx.moveTo(w/2-8,pz(s));navctx.lineTo(w/2+8,pz(s));navctx.stroke();}};
    [-9,-52,-86,-119].forEach(segment);
    function dot(x,z,r,c){navctx.fillStyle=c;navctx.beginPath();navctx.arc(Math.max(7,Math.min(w-7,px(x))),Math.max(6,Math.min(h-6,pz(z))),r,0,Math.PI*2);navctx.fill();}
    loreSites.forEach(([x,z,,,,id])=>{if(Math.abs(z-pos.z)<18&&!state.notes[id])dot(x,z,2.8,'#93aec8');});
    investigations.forEach(({id,at:[x,z]})=>{if(Math.abs(z-pos.z)<18&&!state.notes[id])dot(x,z,3.5,'#b19ad6');});
    dot(gx,gz,4.5,'#e5b479');dot(pos.x,pos.z,4,'#ffead2');
  }
  function showJournal(){
    if(state.mode!=='play'||state.battling)return;
    if(realm.active){
      const {book,step}=realm
      dialog('照夜簿 · '+book.title,book.story[step][0],realm.rule+'\n\n'+book.story.slice(0,step+1).map(([name,line])=>name+'　'+line).join('\n\n'),[['合上']])
      return
    }
    const weapon=books.filter((b,i)=>state.notes['vol'+i]).map(b=>b.reward+'\n').join('')+'巡山木杖：快，连续轻击。\n镇门铁印：重击破势，打完要收手。\n照骨灯：照破伪使，不靠它硬打狮将。';
    const optional=investigations.map(a=>(state.notes[a.id]?'已考证　':'尚未考证　')+a.title).join('\n');
    const found=loreSites.filter(a=>state.notes[a[5]]).map(a=>'「'+a[3]+'」'+a[4]).join('\n\n')||'沿路可查带蓝光的物件，主线无需集齐。';
    dialog('手记','岭上、城中、桥外',weapon+'\n\n已访：'+areas.slice(0,steps[state.stage][0]+1).join('、')+'\n\n'+optional+'\n\n'+found,[...bios.map(([name,body])=>[name,()=>dialog('人物小传',name,body,[['回手记',showJournal],['合上']])]),['合上']]);
  }
  function command(type){
    if(state.mode!=='play')return;
    if(type==='dodge'&&state.dodge<=0){
      const h=(keys.has('KeyD')||keys.has('ArrowRight')?1:0)-(keys.has('KeyA')||keys.has('ArrowLeft')?1:0)+joy.x;
      const f=(keys.has('KeyW')||keys.has('ArrowUp')?1:0)-(keys.has('KeyS')||keys.has('ArrowDown')?1:0)-joy.y;
      if(Math.hypot(h,f)>.08){const co=Math.cos(yaw),si=Math.sin(yaw);dodgeDir.set(h*co-f*si,-h*si-f*co).normalize();}
      else dodgeDir.copy(dir).negate();
    }
    if((type==='light'||type==='heavy')&&state.attack<=0){
      const e=combat.enemies.filter(e=>e.hp>0&&hasLineOfSight(pos,e.rig.group.position)).sort((a,b)=>a.rig.group.position.distanceTo(pos)-b.rig.group.position.distanceTo(pos))[0];
      if(e&&e.rig.group.position.distanceTo(pos)<3.3){
        const p=e.rig.group.position;hero.group.rotation.y=Math.atan2(pos.x-p.x,pos.z-p.z);dir.set(p.x-pos.x,p.z-pos.z).normalize();
      }
    }
    combat.command(type);
  }
  function resize(){
    renderer.setPixelRatio(Math.min(devicePixelRatio||1,hasAdapted?.8:touchMode?1.12:1.25));renderer.setSize(innerWidth,innerHeight,false);camera.aspect=innerWidth/Math.max(1,innerHeight);camera.updateProjectionMatrix();
  }
  window.addEventListener('resize',resize);resize();window.addEventListener('blur',()=>{keyboardReset();if(state.battling&&state.mode==='play')pause()});
  const actionKeys={KeyR:()=>{recenter=true;manualUntil=0;pitch=0},KeyE:interact,KeyJ:()=>command('light'),KeyK:()=>command('heavy'),Space:()=>command('dodge'),KeyQ:()=>command('tonic'),KeyL:()=>command('ward'),Tab:showJournal};
  const motionKeys=new Set(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight']);
  window.addEventListener('keydown',ev=>{
    if(state.mode==='dialog'){
      if(ev.code==='Escape')closeDialog()
      else if(!ev.repeat&&(ev.code==='KeyE'||ev.code==='Enter')&&$('choices').children.length===1){ev.preventDefault();$('choices').firstElementChild.onclick()}
      return
    }
    if(ev.code==='Escape'&&state.mode==='play'){pause();return}
    if(state.mode!=='play'||!(motionKeys.has(ev.code)||actionKeys[ev.code]))return;
    ev.preventDefault();keys.add(ev.code);if(!ev.repeat)actionKeys[ev.code]?.();
  });window.addEventListener('keyup',ev=>keys.delete(ev.code));
  renderer.domElement.addEventListener('pointerdown',e=>{if(state.mode!=='play')return;drag={id:e.pointerId,x:e.clientX,y:e.clientY};renderer.domElement.setPointerCapture(e.pointerId);});
  renderer.domElement.addEventListener('pointermove',e=>{if(drag?.id!==e.pointerId)return;recenter=false;manualUntil=t+4;yaw-=(e.clientX-drag.x)*.006;pitch=THREE.MathUtils.clamp(pitch+(e.clientY-drag.y)*.008,-.55,.85);drag.x=e.clientX;drag.y=e.clientY;});
  for(const e of ['pointerup','pointercancel','lostpointercapture'])renderer.domElement.addEventListener(e,()=>{drag=null;});
  const stick=$('joystick'),input=new THREE.Vector2(),focus=new THREE.Vector3(),camAt=new THREE.Vector3();
  function steer(e){const b=stick.getBoundingClientRect(),x=e.clientX-b.left-b.width/2,y=e.clientY-b.top-b.height/2,len=Math.max(35,Math.hypot(x,y));joy.x=x/len;joy.y=y/len;stick.firstElementChild.style.transform='translate('+joy.x*25+'px,'+joy.y*25+'px)';}
  stick.addEventListener('pointerdown',e=>{joy.id=e.pointerId;stick.setPointerCapture(e.pointerId);steer(e);});stick.addEventListener('pointermove',e=>{if(e.pointerId===joy.id)steer(e);});
  for(const e of ['pointerup','pointercancel','lostpointercapture'])stick.addEventListener(e,()=>{joy.id=null;joy.x=joy.y=0;stick.firstElementChild.style.transform='';});
  for(const [id,c] of Object.entries({touchAttack:'light',touchHeavy:'heavy',touchDodge:'dodge',touchWard:'ward',touchTonic:'tonic'}))$(id).onclick=()=>command(c);
  $('touchTalk').onclick=interact;$('sound').onclick=toggleSound;$('journal').onclick=showJournal;
  $('restart').onclick=()=>{
    const saved=readSave();
    if(state.mode==='dead'){restore(checkpoint,saved);return;}
    fresh(!!state.notes.classic);
  };
  $('help').onclick=()=>{
    if(state.mode!=='play'||state.battling)return;
    dialog('操作','走进灯光，打在收势',touchMode?'左摇杆移动，拖画面转视角。谈互动、击轻击、重重击、闪闪避、灯照影、药回血。':'WASD 或方向键移动，拖动画面转视角。E 互动，J 连续轻击，K 重击，空格闪避，Q 饮药，L 照骨灯，Tab 手记。',[['继续']]);
  };
  function pause(){
    if(state.mode!=='play')return
    dialog('照夜簿','暂歇',realm.active?realm.book.title+' · '+realm.target()[2]:areas[chapterAt(pos.z)],[
      ['继续行路'],['回到最近灯位',()=>{const data=readSave();if(data)restore(data.stage,data)}],
      ['返回卷首',()=>location.reload()]])
  }
  $('pause').onclick=pause
  $('guide').onclick=()=>$('about').showModal()
  $('music').onclick=toggleSound
  for(let i=0;i<48;i++){
    const s=document.createElement('i')
    s.style.cssText='left:'+Math.random()*100+'%;top:'+Math.random()*130+'%;animation-delay:-'+Math.random()*10+'s;animation-duration:'+(5+Math.random()*6)+'s'
    $('ash').append(s)
  }
  function fresh(classic){
    restore(0,{notes:{classic}});writeSave()
    if(!classic)dialog('雁回关 · 夜半','阿衡的信','“山下牵牛过水，回头——”\n信里只夹着半张粮票。阿衡已经三天没回家了。你披上他的旧围巾，去找最后一个见过他的人。',[['循金灯去找秦录']])
  }
  function begin(classic){
    if(readSave()?.stage>0&&window.confirm){if(!window.confirm('开始新旅程会覆盖当前灯位，继续吗？'))return}
    fresh(classic)
  }
  start.onclick=()=>begin(false);$('classic').onclick=()=>begin(true);start.textContent='踏入山道';start.disabled=false;
  if(readSave()?.stage>0){start.className='';$('continue').hidden=false;$('continue').onclick=()=>{const data=readSave();if(data)restore(data.stage,data);};}
  renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();$('runtime').hidden=false;$('runtime').textContent='3D 渲染中断。刷新可从上一盏灯继续。';});
  let stepTime=0,lastRegion=-1;
  function frame(now){
    requestAnimationFrame(frame);
    const wall=Math.max(0,(now-last)/1000),dt=Math.min(.25,wall);last=now;t+=dt;
    music?.(state.battling,realm.active?realm.id:chapterAt(pos.z),muted||document.hidden)
    if(state.mode==='intro')return
    if(freeze>0&&state.battling){freeze-=wall;return}
    if(!hasAdapted&&wall>0&&wall<2){adapt+=wall;frameCount++;if(adapt>2.5){if(frameCount/adapt<26){hasAdapted=true;resize();}else{adapt=0;frameCount=0;}}}
    if(toast>0&&(toast-=dt)<=0)$('toast').hidden=true;
    if((state.mode==='play'||state.mode==='dialog'&&$('dialogTitle').textContent!=='暂歇')&&!document.hidden)state.elapsed+=Math.min(wall,.25)
    gait=0;
    if(state.mode==='play'){

      const sub=Math.max(1,Math.ceil(dt/.036));
      for(let k=0;k<sub&&state.mode==='play';k++){const tick=dt/sub;
      const h=(keys.has('KeyD')||keys.has('ArrowRight')?1:0)-(keys.has('KeyA')||keys.has('ArrowLeft')?1:0)+joy.x;
      const f=(keys.has('KeyW')||keys.has('ArrowUp')?1:0)-(keys.has('KeyS')||keys.has('ArrowDown')?1:0)-joy.y;
      const co=Math.cos(yaw),si=Math.sin(yaw);input.set(h*co-f*si,-h*si-f*co);
      const len=Math.min(1,input.length());
      if(len>.08&&state.dodge===0&&state.attack<=0){
        dir.copy(input).normalize();const a=Math.atan2(-dir.x,-dir.y),d=Math.atan2(Math.sin(a-hero.group.rotation.y),Math.cos(a-hero.group.rotation.y));hero.group.rotation.y+=d*Math.min(1,20*tick);
      }
      if((len>.08||state.dodge>0)&&state.attack<=0){
        const v=state.dodge>0?dodgeDir:dir,r=state.dodge>0?7.25:4.0*len;
        const x=pos.x,z=pos.z;move(x+v.x*r*tick,z);move(pos.x,z+v.y*r*tick);
        if(Math.hypot(x-pos.x,z-pos.z)>.001){gait=state.dodge>0?.7:len;if((stepTime+=tick)>.44){stepTime=0;sound('step');}}
      }
      combat.update(tick,t-dt+tick*(k+1));bossArt(tick)
      }
      if(realm.active)realm.frame(t,pos,state,combat.hurt)
      if(state.stage===15&&pos.z<-147.65&&Math.abs(pos.x)<2.5)final();
      if(!realm.active&&checkSteps.includes(state.stage)&&state.stage!==checkpoint&&state.stage!==14&&Math.abs(pos.z-starts[state.stage][1])<2.6&&chapterAt(pos.z)===steps[state.stage][0])checkpointHere(state.stage);
      updateHUD();drawNav();
    }
    contact.position.set(pos.x,pos.y+.035,pos.z);
    const region=chapterAt(pos.z);
    world.group.visible=pos.z>-51;chapter.group.visible=!realm.active
    if(!realm.active)chapter.setZ?.(pos.z);if(lastRegion!==region){updateWorld();lastRegion=region;}
    hero.setWeapon?.(state.weapon,state.ward);hero.animate(t,gait,state.attackProgress??0,state.motion);
    if(realm.active){
      const role=[keeper,market,clerk,witness,survivor][realm.id]
      const [x,z]=realm.target()
      role.group.visible=!state.battling&&[0,2,6,7].includes(realm.step)
      if(role.group.visible){
       role.group.position.set(x+1.3,heightAt(x,z),z-.74)
       role.group.rotation.y=Math.atan2(x+1.3-pos.x,z-.74-pos.z)
      }
    }
    for(const a of actorsNamed)if(a.group.visible&&a!==survivor&&a!==witness){
      const q=a.group.position,dx=pos.x-q.x,dz=pos.z-q.z;
      if(Math.hypot(dx,dz)<3.65){
        const look=Math.atan2(-dx,-dz),diff=look-a.group.rotation.y;
        a.group.rotation.y+=Math.atan2(Math.sin(diff),Math.cos(diff))*Math.min(1,dt*4.7);
      }
      a.animate(t,0,0);
    }
    const m=realm.active?realm.target():currentMechanism(),[,x,z]=m?[0,...m]:steps[state.stage], y=heightAt(x,z);
    beacon.visible=halo.visible=!(realm.active&&realm.step===3)&&state.mode==='play'&&!state.battling;halo.position.set(x,y+.14,z);halo.scale.setScalar(1+.12*Math.sin(t*3));
    if(state.stage===12&&state.notes.backForTransfer){const y2=heightAt(8,-70);halo.position.set(8,y2+.14,-70);beacon.position.set(8,y2+1.15,-70);}
    else beacon.position.set(x,y+1.15+.18*Math.sin(t*2.1),z);
    beacon.scale.set(1.1,1.1,1)
    if(realm.active)beacon.position.y+=.8
    const targetFog=state.battling?.021:realm.active?.021:region===3?.024:.015
    scene.fog.color.setHex(realm.active?[0x4d6774,0x603833,0x264d50,0x462d4b,0x6c5443][realm.id]:0x324b59)
    for(const {g,stage,z} of portcullises){
      const open=state.stage>=stage;g.position.y+=((open?3.35:0)-g.position.y)*Math.min(1,dt*3);
      g.visible=Math.abs(pos.z-z)<49;
    }
    scene.fog.density+=(targetFog-scene.fog.density)*Math.min(1,dt*2);
    moonlight.intensity+=( (state.battling?2.02:region>=2?2.1:2.4)-moonlight.intensity)*Math.min(1,dt*2);
    if(state.stage>=15&&state.route==='rescue'&&region===4){
      const prevS=survivor.group.position.z,prevW=witness.group.position.z;
      const zGoal=Math.max(-147,Math.min(-135,pos.z+1.4));
      survivor.group.position.z+=(zGoal-survivor.group.position.z)*Math.min(1,dt*1.1);
      witness.group.position.z+=(zGoal+1.1-witness.group.position.z)*Math.min(1,dt*.9);
      survivor.group.rotation.y=witness.group.rotation.y=0;
      survivor.group.position.y=heightAt(survivor.group.position.x,survivor.group.position.z);
      witness.group.position.y=heightAt(witness.group.position.x,witness.group.position.z);
      survivor.animate(t,Math.min(.8,Math.abs(survivor.group.position.z-prevS)/Math.max(.01,dt)/2.4),0);
      witness.animate(t,Math.min(.8,Math.abs(witness.group.position.z-prevW)/Math.max(.01,dt)/2.4),0);
    }else{
      if(survivor.group.visible)survivor.animate(t,0,0);
      if(witness.group.visible)witness.animate(t,0,0);
    }
    sunDisc.position.z=region===0?-68:pos.z-63;skyLight.position.z=sunDisc.position.z-1;
    moonlight.position.set(pos.x-16,pos.y+25,pos.z-15);moonlight.target.position.copy(pos)
    if(recenter&&!state.battling&&!realm.active){
      const delta=Math.atan2(-Math.sin(yaw),Math.cos(yaw));yaw+=delta*Math.min(1,dt*4)
      if(Math.abs(delta)<.01)recenter=false
    }
    if(realm.active&&!drag&&!state.battling&&t>manualUntil){
      const delta=realm.direction(pos.z)-yaw
      yaw+=Math.atan2(Math.sin(delta),Math.cos(delta))*Math.min(1,dt*4)
    }
    if(state.battling&&!drag){
      const e=combat.enemies.filter(e=>e.hp>0).sort((a,b)=>a.rig.group.position.distanceTo(pos)-b.rig.group.position.distanceTo(pos))[0]
      if(e){const p=e.rig.group.position,delta=Math.atan2(pos.x-p.x,pos.z-p.z)-yaw
        if(p.distanceTo(pos)>1.05)yaw+=Math.atan2(Math.sin(delta),Math.cos(delta))*Math.min(1,dt*4.5)}
    }
    const talking=state.mode==='dialog'&&!state.battling&&!['照夜簿','操作','手记','人物小传'].includes($('speaker').textContent)&&actorsNamed.some(a=>a.group.visible&&a.group.position.distanceTo(pos)<4)
    if(!talking){
      const d=state.battling?5.4:realm.active?5.15:4.7,co=Math.cos(yaw),si=Math.sin(yaw);
      focus.set(pos.x,pos.y+(state.battling?1.2:realm.active?1.02:1.48),pos.z);
      camAt.set(pos.x+si*d,pos.y+(state.battling?3.5:realm.active?4.49:2.42)+pitch,pos.z+co*d);
      if(!realm.active){
        for(let i=1;i<=9;i++){
          const x=pos.x+(camAt.x-pos.x)*i/9,z=pos.z+(camAt.z-pos.z)*i/9
          if(z<-23&&chapter.blocked(x,z)||z>-23&&world.blockers.some(o=>Math.hypot(x-o.x,z-o.z)<o.r)){
            camAt.lerp(focus,1-Math.max(.38,(i-1)/9));break
          }
        }
      }
      camAt.y=Math.max(camAt.y,heightAt(camAt.x,camAt.z)+1.08);
      if(camera.position.distanceTo(camAt)>12)camera.position.copy(camAt);else camera.position.lerp(camAt,1-Math.exp(-dt*10));camera.lookAt(focus);
    }
    if(talking){
      const cast=actorsNamed.filter(a=>a.group.visible&&a.group.position.distanceTo(pos)<4)
      if(cast.length&&$('speaker').textContent!=='暂歇'&&$('speaker').textContent!=='手记'){
        const q=cast[0].group.position
        const v=new THREE.Vector3().subVectors(pos,q);v.y=0;v.normalize()
        camAt.set(q.x+v.x*2.6+v.z*1.68,q.y+1.54,q.z+v.z*2.6-v.x*1.68)
        if(camera.position.distanceTo(camAt)>9)camera.position.copy(camAt);else camera.position.lerp(camAt,1-Math.exp(-dt*5))
        camera.lookAt(q.x,q.y+.81,q.z)
      }
    }
    pennants(t,pos,hero,gait)
    fx.update(t,dt,state,camera)
    if(shake>0){camera.position.y+=shake*Math.sin(t*164);shake=Math.max(0,shake-dt*.9)}
    renderer.render(scene,camera);
  }
  requestAnimationFrame(frame);
}
