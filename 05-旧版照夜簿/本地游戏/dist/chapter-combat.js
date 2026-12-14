const DATA = {
  scout:{name:'巡灯小妖',hp:45,posture:36,speed:2.05,range:1.92,damage:13,wind:.55,active:.16,recover:.72,tint:0xfa9b60},
  stone:{name:'账门石卫',hp:90,posture:45,speed:1.30,range:2.35,damage:20,wind:.85,active:.20,recover:.90,tint:0xe7ac64},
  echo:{name:'伪使',hp:65,posture:41,speed:2.30,range:2.12,damage:15,wind:.68,active:.18,recover:.68,tint:0xbea4ff},
  boss:{name:'守簿狮将',hp:285,posture:85,speed:1.66,range:2.72,damage:18,wind:.74,active:.20,recover:.85,tint:0xff774e},
};
const LIGHT = [
  {damage:13,posture:8,cost:7,wind:.17,active:.12,recover:.24,range:2.38},
  {damage:15,posture:9,cost:8,wind:.19,active:.12,recover:.27,range:2.47},
  {damage:21,posture:13,cost:11,wind:.27,active:.14,recover:.38,range:2.64},
];
const HEAVY={damage:30,posture:27,cost:23,wind:.55,active:.17,recover:.55,range:2.76};
const ROAR={motion:'roar',wind:.95,active:.22,recover:1.75,range:3.48,damage:16,all:true,color:0xee7658};
const DOUBLE={motion:'double',wind:.46,active:.16,recover:1.05,range:2.50,damage:13,color:0xff5351};
const DODGE=.52;
const facing=(dx,dz)=>Math.atan2(-dx,-dz);
const distance=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
const decay=(x,dt)=>Math.max(0,(x||0)-dt);
const isIron=w=>['iron','seal','iron-seal','镇门铁印','铁印'].includes(w);
const isLamp=w=>['lamp','lantern','照骨灯','骨灯'].includes(w);

/**
 * Coordinates are world-space X/Z, forward is local -Z. Caller owns movement,
 * input mapping, checkpoint values and HUD. Update only on unpaused play frames.
 */
export function makeCombat({THREE,scene,make,heightAt,move,pos,hero,state,sound=()=>{},message=()=>{},impact=()=>{},onWin=()=>{},onLose=()=>{},hasLineOfSight=()=>true}) {
  const enemies=[];
  let active=false,won=false,lost=false,action=null,buffer=null,combo=0,comboLeft=0,regenDelay=0,wardFx=null,wardCD=0,wardWind=0;
  const indicatorGeom=new THREE.RingGeometry(.88,1,36);
  const solidGeom=new THREE.CircleGeometry(1,36);
  const flareGeom=new THREE.SphereGeometry(.09,8,6);
  const radius=(object,n)=>{object.scale.set(n,n,1);};
  function ring(color,solid=false){
    const material=new THREE.MeshBasicMaterial({color,transparent:true,opacity:.5,side:THREE.DoubleSide,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3});
    const mesh=new THREE.Mesh(solid?solidGeom:indicatorGeom,material);
    mesh.rotation.x=-Math.PI/2;mesh.visible=false;scene.add(mesh);return mesh;
  }
  const wardRing=ring(0xace8dc);
  const pulse=ring(0xffdeaf);
  let pulseLeft=0,pulseRadius=1;
  function cleanup(e){
    scene.remove(e.rig.group,e.ring,e.area);
    e.ring.material.dispose();
    e.area.material.dispose();
    e.flare.material.dispose();
  }
  function normalizeState(){
    state.health=Number.isFinite(state.health)?state.health:100;
    state.stamina=Number.isFinite(state.stamina)?state.stamina:100;
    state.tonics=Number.isFinite(state.tonics)?state.tonics:2;
    state.attack=0;state.attackProgress=0;state.motion=null;state.dodge=0;state.invuln=0;state.wardCooldown=0;
  }
  function reset(){
    enemies.forEach(cleanup);enemies.length=0;
    active=won=lost=false;action=null;buffer=null;combo=comboLeft=regenDelay=wardCD=wardWind=pulseLeft=0;
    wardFx=null;wardRing.visible=pulse.visible=false;normalizeState();
  }
  function start(wave){
    const safe=Array.isArray(wave)?wave:[];
    reset();
    for(const [i,s] of safe.entries()){
      const base=DATA[s.type];const def=s.elite?{...base,hp:Math.round(base.hp*1.42),speed:base.speed*1.18}:base;
      if(!def||!Number.isFinite(s.x)||!Number.isFinite(s.z))continue;
      const rig=make('guard',s.x,s.z,s.type);
      if(!rig?.group)continue;
      rig.group.visible=true;
      if(s.aspect){
        const color=s.aspect===3?0xb799ff:0x50e6df
        const crown=new THREE.Group();crown.position.set(0,1.91,.52);rig.group.add(crown)
        for(let j=0;j<3;j++){
          const hoop=new THREE.Mesh(new THREE.TorusGeometry(.91+j*.082,.013,6,60),new THREE.MeshBasicMaterial({color}))
          hoop.rotation.y=(j-1)*.56;crown.add(hoop)
        }
      }
      if(s.elite)rig.group.scale.multiplyScalar(1.14);
      const g=rig.group.position;
      g.set(s.x,heightAt(s.x,s.z),s.z);
      rig.group.rotation.y=facing(pos.x-g.x,pos.z-g.z);
      const hitRing=ring(def.tint),hitArea=ring(def.tint,true);
      const flare=new THREE.Mesh(flareGeom,new THREE.MeshBasicMaterial({color:def.tint,transparent:true,opacity:.9,depthWrite:false}));
      flare.position.y=s.type==='boss'?2.86:s.type==='stone'?2.56:s.type==='echo'?.85:2.12;
      flare.visible=false;rig.group.add(flare);
      enemies.push({def,type:s.type,rig,x:s.x,z:s.z,hp:def.hp,maxHp:def.hp,posture:0,flash:0,cd:.30+i*.16,mode:'idle',phase:1,attacks:0,ring:hitRing,area:hitArea,flare});
    }
    active=enemies.length>0;
    return active;
  }
  function spend(n){
    if(state.stamina+1e-5<n){message('气力不足');return false;}
    state.stamina=Math.max(0,state.stamina-n);regenDelay=.65;return true;
  }
  function hurt(n){
    if(lost||state.invuln>0)return false;
    if(state.dodge>=DODGE-.34&&state.dodge<=DODGE-.055){
      if(state.dodge>DODGE-.2){state.stamina=Math.min(100,state.stamina+22);message('险避 · 气力返还');sound('ward');state.invuln=.3}
      return false;
    }
    state.health=Math.max(0,state.health-n);state.invuln=.42;
    impact(pos);sound('hurt');
    if(state.health===0){
      lost=true;active=false;buffer=null;action=null;state.attack=state.attackProgress=state.dodge=0;state.motion=null;
      for(const e of enemies){e.ring.visible=e.area.visible=e.flare.visible=false;}
      onLose();
    } else {message(active?'受击 · 看清出招再反击':'机关触发 · 闪避或绕行');}
    return true;
  }
  function beginAction(type){
    const idx=type==='light'&&comboLeft>0?combo:0;
    const base=type==='light'?LIGHT[idx]:HEAVY;
    if(!spend(base.cost))return false;
    const iron=type==='heavy'&&isIron(state.weapon);
    const recovery=base.recover+(iron?.12:0);
    action={type,variant:idx,...base,posture:base.posture+(iron?10:0)+(state.notes?.vol2&&type==="heavy"?8:0),recover:recovery,elapsed:0,total:base.wind+base.active+recovery,hit:new Set()};
    state.attack=action.total;state.attackProgress=0;state.motion={type,variant:idx,phase:'wind',progress:0};
    buffer=null;combo=type==='light'?(idx+1)%LIGHT.length:0;comboLeft=0;
    sound('strike');return true;
  }
  function command(type){
    if(lost||state.health<=0||state.mode==='end'||state.mode==='intro'||state.mode==='dialog')return false;
    if(type==='tonic'){
      if(action||state.dodge>0||state.tonics<=0||state.health>=100)return false;
      state.tonics--;state.health=Math.min(100,state.health+35);sound('pick');message('药汤 · 恢复 35 点气血');return true;
    }
    if(type==='ward'){
      if(!(state.ward||isLamp(state.weapon))||action||state.dodge>0||wardCD>0||wardWind>0)return false;
      wardWind=.35;wardCD=state.notes?.vol3?4:state.notes?.borrowedVoice?6:9;state.wardCooldown=wardCD;sound('pick');return true;
    }
    if(type==='dodge'){
      if(state.dodge>0||wardWind>0)return false;
      if(action&&action.elapsed<action.wind+action.active)return false;
      if(!spend(state.notes?.vol0?17:22))return false;
      action=null;buffer=null;combo=comboLeft=0;state.attack=state.attackProgress=0;state.dodge=DODGE;state.motion={phase:'dodge',progress:0};
      sound('dodge');return true;
    }
    if(type!=='light'&&type!=='heavy'||state.dodge>0||wardWind>0)return false;
    if(action){
      if(action.total-action.elapsed>.16)return false;
      buffer={type};return true;
    }
    return beginAction(type);
  }
  function strike(a){
    const forwardX=-Math.sin(hero.group.rotation.y),forwardZ=-Math.cos(hero.group.rotation.y);
    for(const e of enemies){
      if(e.hp<=0||a.hit.has(e))continue;
      const g=e.rig.group.position,dx=g.x-pos.x,dz=g.z-pos.z,d=Math.hypot(dx,dz);
      if(d>a.range||d>.28&&(dx*forwardX+dz*forwardZ)/d<.28||!hasLineOfSight(pos,g))continue;
      a.hit.add(e);
      let dmg=a.damage;
      if(e.type==='stone'&&e.mode!=='recover'&&e.mode!=='stagger'){
        const yaw=e.rig.group.rotation.y;
        const guarded=d>.01&&(dx*Math.sin(yaw)+dz*Math.cos(yaw))/d>.42;
        if(guarded){dmg=Math.max(1,Math.round(dmg*.35));message('石卫护住正面 · 绕侧或用重击破势');}
      }
      e.hp=Math.max(0,e.hp-dmg);e.posture+=a.posture;e.flash=.19;
      impact(g);sound('hit');pulseLeft=.22;pulseRadius=a.range;
      if(!e.hp){e.mode='dead';e.ring.visible=e.area.visible=e.flare.visible=false;e.rig.group.visible=false;}
      else if(e.posture>=e.def.posture){e.posture=0;e.mode='stagger';e.time=e.type==='boss'?1.05:1.45;e.ring.visible=e.area.visible=e.flare.visible=false;message(e.def.name+'失势 · 反击');}
    }
  }
  function aim(e){
    const g=e.rig.group.position,dx=pos.x-g.x,dz=pos.z-g.z;
    e.face=facing(dx,dz);e.rig.group.rotation.y=e.face;
  }
  function beginEnemyAttack(e,attack){
    e.attack=attack; e.mode='wind';e.time=attack.wind;e.maxWind=attack.wind;e.hit=false;
    aim(e);sound('start');
  }
  function healthPhase(e){
    if(e.type==='boss'&&e.phase===1&&e.hp<=e.maxHp*.60){
      e.phase=2;e.mode='stagger';e.time=1.16;e.attacks=0;e.ring.visible=e.area.visible=e.flare.visible=false;
      message('狮将震怒 · 注意第二次亮眼与地面暗纹');sound('start');return true;
    }
    return false;
  }
  function enemyHit(e){
    const a=e.attack,g=e.rig.group.position,dx=pos.x-g.x,dz=pos.z-g.z,d=Math.hypot(dx,dz);
    if(e.hit||d>a.range||(!a.all&&d>.32&&(-Math.sin(e.face)*dx-Math.cos(e.face)*dz)/d<.12)||!hasLineOfSight(g,pos))return;
    e.hit=true;hurt(a.damage);
  }
  function indicators(e){
    const epos=e.rig.group.position;
    const winding=e.mode==='wind',hot=e.mode==='active';
    e.ring.visible=winding||hot;e.area.visible=hot;e.flare.visible=winding;
    if(!winding&&!hot)return;
    const a=e.attack, p=winding?1-e.time/e.maxWind:1;
    const color=a.color||e.def.tint;
    for(const v of [e.ring,e.area]){v.position.set(epos.x,epos.y+.058,epos.z);radius(v,a.range);v.material.color.setHex(color);}
    e.ring.material.opacity=hot?.91:.45+p*.43;
    e.area.material.opacity=hot?.21:0;
    e.flare.material.color.setHex(color);e.flare.material.opacity=.58+p*.4;e.flare.scale.setScalar(1+p*.65);
  }
  function walk(e,dt,t,d){
    const g=e.rig.group.position,dx=pos.x-g.x,dz=pos.z-g.z;
    if(d<.001)return 0;
    let sx=dx/d,sz=dz/d;
    if(e.type==='echo'){
      const side=.42*Math.sin(t*2.25+e.x);
      const tmp=sx; sx+=sz*side; sz-=tmp*side;
    }
    if(d<e.def.range*.74)return 0;
    for(const other of enemies){
      if(other===e||other.hp<=0)continue;
      const q=other.rig.group.position,ds=Math.hypot(q.x-g.x,q.z-g.z);
      if(ds<.90&&ds>.001){sx+=(g.x-q.x)/ds*.59;sz+=(g.z-q.z)/ds*.59;}
    }
    const prevX=g.x,prevZ=g.z,k=e.def.speed*dt;
    move(g.x+sx*k,g.z+sz*k,g,false);
    if(Math.hypot(g.x-prevX,g.z-prevZ)<.001){
      move(g.x+sx*k,g.z,g,false);move(g.x,g.z+sz*k,g,false);
    }
    return Math.hypot(g.x-prevX,g.z-prevZ)>.001?.65:0;
  }
  function updateEnemy(e,dt,t){
    if(e.hp<=0||lost)return;
    const g=e.rig.group.position,d=distance(g,pos),m=e.mode;
    let stride=0,swing=0;
    e.posture=decay(e.posture,dt*1.6);e.cd=decay(e.cd,dt);e.flash=decay(e.flash,dt);
    if(healthPhase(e)){
      e.rig.animate?.(t,0,0,{phase:'stagger',progress:0});return;
    }
    if(m==='idle'){
      aim(e);
      const threats=enemies.filter(q=>q.hp>0&&(q.mode==='wind'||q.mode==='active')).length;
      if(d<e.def.range*.88&&e.cd===0&&threats<2&&hasLineOfSight(g,pos)){
        e.attacks++;
        e.wantsDouble=e.type==='boss'&&e.phase===2&&e.attacks%2===1;
        beginEnemyAttack(e,e.type==='boss'&&e.phase===2&&!e.wantsDouble?ROAR:e.def);
      } else if(d>e.def.range*.74&&d<18){stride=walk(e,dt,t,d);}
    } else if(m==='wind'){
      e.time-=dt;swing=.16+(1-Math.max(0,e.time)/e.maxWind)*.26;
      if(e.time<=0){e.mode='active';e.time=e.attack.active;enemyHit(e);swing=1;sound('strike');}
    } else if(m==='active'){
      enemyHit(e);e.time-=dt;swing=Math.max(0,e.time/e.attack.active);
      if(e.time<=0){
        if(e.wantsDouble){e.wantsDouble=false;beginEnemyAttack(e,DOUBLE);}
        else{e.mode='recover';e.time=e.attack.recover;}
      }
    } else if(m==='recover'||m==='stagger'){
      e.time-=dt;
      if(e.time<=0){e.mode='idle';e.cd=.20;}
    }
    if(!lost){
      indicators(e);
      const duration={wind:e.maxWind,active:e.attack?.active,recover:e.attack?.recover,stagger:1.45}[e.mode];
      e.rig.animate?.(t,stride,swing,{phase:e.mode,progress:duration?Math.max(0,1-e.time/duration):0,type:e.attack?.motion,variant:e.attacks%2, speed:stride?e.def.speed:0});
    }
  }
  function update(dt,t){
    if(lost)return;
    dt=Math.min(.075,Math.max(0,Number(dt)||0));
    state.invuln=decay(state.invuln,dt);state.dodge=decay(state.dodge,dt);
    regenDelay=decay(regenDelay,dt);comboLeft=decay(comboLeft,dt);wardCD=decay(wardCD,dt);
    state.wardCooldown=wardCD;
    if(!action)state.motion=state.dodge>0?{phase:'dodge',progress:1-state.dodge/DODGE}:null;
    if(regenDelay===0)state.stamina=Math.min(100,state.stamina+22*dt);
    if(action){
      const a=action,previous=a.elapsed;
      a.elapsed+=dt;state.attack=Math.max(0,a.total-a.elapsed);
      const n=a.elapsed, phase=n<a.wind?'wind':n<a.wind+a.active?'active':'recover';
      state.motion={type:a.type,variant:a.variant,phase,progress:phase==='wind'?n/a.wind:phase==='active'?(n-a.wind)/a.active:(n-a.wind-a.active)/a.recover};
      state.attackProgress=a.elapsed<a.wind?.32*(a.elapsed/a.wind):a.elapsed<a.wind+a.active?.95:Math.max(0,1-(a.elapsed-a.wind-a.active)/a.recover);
      if(a.elapsed>=a.wind&&previous<a.wind+a.active)strike(a);
      if(a.elapsed>=a.total){
        action=null;state.attack=state.attackProgress=0;state.motion=null;
        comboLeft=a.type==='light'?.39:0;
        const next=buffer;buffer=null;if(next)beginAction(next.type);
      }
    }
    if(wardWind>0){
      wardWind=decay(wardWind,dt);
      if(wardWind===0){
        wardFx={x:pos.x,z:pos.z,left:2.5};
        wardRing.position.set(pos.x,pos.y+.07,pos.z);
        for(const e of enemies){
          if(e.type==='echo'&&e.hp>0&&distance(pos,e.rig.group.position)<3.3){
            e.mode='stagger';e.time=1.50;e.ring.visible=e.area.visible=e.flare.visible=false;
          }
        }
        message('照骨灯 · 破除伪使幻影');sound('pick');
      }
    }
    if(wardFx){
      wardFx.left=decay(wardFx.left,dt);wardRing.visible=wardFx.left>0;
      radius(wardRing,3.3*(1+.025*Math.sin(t*12)));wardRing.material.opacity=.30+Math.min(.3,wardFx.left*.18);
      if(!wardFx.left)wardFx=null;
    }
    pulseLeft=decay(pulseLeft,dt);pulse.visible=pulseLeft>0;
    if(pulse.visible){pulse.position.set(pos.x,pos.y+.075,pos.z);radius(pulse,pulseRadius);pulse.material.opacity=pulseLeft*1.4;}
    if(!active)return;
    for(const e of enemies)updateEnemy(e,dt,t);
    if(!lost&&!won&&enemies.every(e=>e.hp<=0)){won=true;active=false;onWin();}
  }
  return {hurt,start,update,command,reset,enemies};
}

