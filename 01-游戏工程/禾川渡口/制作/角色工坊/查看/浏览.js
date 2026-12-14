"use strict";
const by=id=>document.getElementById(id),asText=(id,v)=>by(id).textContent=v;
const pad=v=>String(v).padStart(2,'0'),path=(p,kind)=>'../实渲/'+p.name+'·'+kind+'.png';
const all=['全部','人','妖','群演'],letters='甲乙丙丁戊己庚辛壬癸';
let filter='全部',person,view='still',wear=0,shot=0,last=0,liveTarget=0,loadId=0,livePerson=-1,tag=null;
const model=new 转台(by('model'),(f,playing)=>{
 by('time').value=f;
 asText('step',f+' / '+by('time').max);
 asText('play',playing?'暂停':'播放')
});
function btn(label,fn,active=false){
 const b=document.createElement('button');b.textContent=label;b.onclick=fn;
 b.classList.toggle('chosen',active);b.setAttribute('aria-pressed',String(active));return b
}
function showLarge(src,alt){
 by('zoomimg').src=src;by('zoomimg').alt=alt;by('zoomed').querySelector('p').textContent=alt;
 by('zoomed').showModal()
}
for(let d of document.querySelectorAll("dialog")){
 d.querySelector('.x').onclick=()=>d.close();
 d.onclick=e=>{if(e.target===d)d.close()}
}
by('zoomimg').onclick=()=>by('zoomed').close();
let follow=null;
function syncPose(){
 if(!follow||!model.meta||follow.actor!==person.idx)return;
 const {clip,frame,aim}=follow;follow=null;
 setClip(clip,model.meta.clips[clip][1]+frame-1);liveAim(aim)
}
function compareAt(i){
 const [id,title,group,no,n,before,after]=复核.同帧[i],img=by('pair');
 img.src='../校验/同帧/'+id+'.png';img.alt=title+' · 第 '+no+' 帧，左侧修前，右侧修后';
 const notes={
  举铃:'右手收指提绳，左手停在胸前，留出铜铃的摆动空间。',
  蓝补丁:'左手指腹沿蓝补丁落下，手腕避开右袖的翻边。',
  步行与起跳:'右手从衣摆外侧掠过，能看见指尖和裤腿的轮廓。',
  船客1:'船客把两只手分放在膝上，手臂不再交叉。',
  撑篙:'上手离开笠沿，双手沿着同一根篙错开握住。',
  核账:'两只手分别托住册子两边。这个角度能看见册底的手指。'
 };
 asText('pairCount',group.replace('×','与')+'相交　'+before+' 帧 → '+after+' 帧　／　共 '+n+' 帧');
 asText('pairDetail',notes[id]);
 by('enlargePair').onclick=()=>showLarge(img.src,img.alt);
 const open=by('openPose');open.hidden=i>=3;
 open.onclick=()=>{
  if(i>=3)return;
  const actor=id==='蓝补丁'?1:0;
  by('check').close();setMode('still');pick(名录[actor]);
  follow={actor,clip:i===2?1:0,frame:no,aim:i===2?'右手':'手部'};
  setMode('live')
 };
 [...by('cases').children].forEach((b,j)=>{b.classList.toggle('chosen',i===j);b.setAttribute('aria-pressed',String(i===j))})
}
by('review').onclick=()=>{
 model.play(false);
 const section=by("actual"); 
 if(!section.children.length){
  复核.同帧.forEach((sample,i)=>by('cases').append(btn(sample[1],()=>compareAt(i))));
  for(const title of ['40-提铃','33-指尖与补丁','41-虎口与提绳','34-袖口转折','35-双手扶担','36-撑伞','38-手与膝','39-手与篙','37-船客坐姿','42-手与工钱册']){
   let fig=document.createElement('figure'),img=new Image(),t=document.createElement('figcaption');
   t.textContent=title.slice(3);img.alt=t.textContent;img.loading='lazy';img.width=1600;img.height=900;img.src='../../../实机记录/角色复核/实机/'+title+'.png';
   img.onclick=()=>showLarge(img.src,img.alt);
   img.tabIndex=0;img.setAttribute('role','button');img.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();img.click()}};
   fig.append(img,t);section.append(fig)
  }
  for(const [title,items] of [['动作',复核.动作],['慢看',复核.慢看],['接触',复核.接触]]){
   if(!items.length)continue;
   const header=document.createElement('h3');
   const count=items.reduce((n,x)=>n+x[1],0);
   header.textContent=({动作:'游戏骨骼与衣装　·　每秒 30 帧',慢看:'握铃和扯袖　·　每秒 120 帧',接触:'场景里的扁担和油纸伞　·　每秒 30 帧'})[title]+'　／　'+count.toLocaleString('zh-CN')+' 帧';
   by('stats').append(header);
   for(let [label,n,bad] of items){
    let cell=document.createElement('span'),b=document.createElement('b');
    b.textContent=label;cell.append(b,n+' 帧 · 检出 '+bad+' 帧');by('stats').append(cell)
   }
  }
  const fmt=(tag,a)=>a?tag+'共 '+a[0]+' 组、'+a[1].toLocaleString('zh-CN')+' 帧，检出 '+a[2]+' 帧。':'';
  asText('extraCheck',fmt('主裤面的自交检查',复核.屈膝)+fmt('人物与场景的相交检查',复核.场景));
  asText('wardrobeCheck',(复核.衣装||'')+(复核.裤面||''));
 }
 compareAt(person.idx===1?1:0);
 if(!by('check').open)by('check').showModal();
 by('check').scrollTop=0
};
function matching(){return 名录.filter(a=>filter==='全部'||(filter==='群演'?a.type.endsWith('群'):a.type===filter))}
function list(scroll=false){
 const block=by("names");block.replaceChildren();
 asText('count',pad(matching().length));
 let active;
 for(let a of matching()){
  if(filter==='全部'&&[4,9,15].includes(a.idx)){
   let d=document.createElement('div');d.className='divider';d.textContent=a.idx===4?'禾川 · 盐号与县衙':a.idx===9?'狮驼岭 · 山中诸妖':'群演 · 共用形体';block.append(d)
  }
  let b=btn('',()=>pick(a),a===person);
  b.classList.add("person");b.classList.toggle('long',a.name.length>4);
  b.innerHTML='<img loading="lazy" src="'+path(a,'脸24')+'" alt=""><span>'+a.name+'<small>'+a.title+'</small></span>';
  b.setAttribute('aria-label',a.name+'，'+a.title);block.append(b);if(a===person)active=b
 }
 document.querySelectorAll('.filters button').forEach((b,i)=>{
  b.disabled=!名录.find(p=>i===0||(i===3?p.type.endsWith('群'):p.type===all[i]));
  b.classList.toggle('chosen',filter===all[i]);b.setAttribute('aria-pressed',String(filter===all[i]))
 });
 if(active&&scroll){
  if(matchMedia('(max-width:870px)').matches){block.scrollLeft=active.offsetLeft-block.clientWidth*.42}
  else{
   let div=by('roster'),r=div.getBoundingClientRect(),a=active.getBoundingClientRect();
   if(a.top<r.top||a.bottom>r.bottom)div.scrollTop+=a.top-r.top-r.height*.333
  }
 }
}
document.querySelectorAll('.filters button').forEach((b,i)=>b.onclick=()=>{
 filter=all[i];let rows=matching();
 if(!rows.includes(person)&&rows.length)pick(rows[0]);else list()
});
function pick(p){
 if(!p)return;
 by('proof').href='原画对照.html#'+p.name;
 follow=null;person=p;wear=0;shot=0;last=0;liveTarget=0;
 if(!matching().includes(p))filter='全部';
 const url='#'+encodeURIComponent(p.name);if(location.hash!==url)location.hash=url;
 const large=p.name.length>4;
 document.title=p.name+' · 角色工坊 · 第九声';
 asText('serial','人物 '+pad(p.idx+1)+'　／　'+p.title);asText('hero',p.name);asText('mobile',p.name);
 by('hero').classList.toggle('long',large);asText('idtag',p.type.endsWith('群')?'群演':p.type);
 asText('bio',p.bio);asText('look',p.look);asText('notes',p.note);
 by('source').href='../模型/'+p.name+'.blend';by('art').href='../../../../../02-设计资料/美术与故事/角色卡/'+p.name+'.html';
 by('source').setAttribute('aria-label','打开'+p.name+'的模型源文件');
 document.querySelector('.file').scrollTop=0;
 list(true);drawWardrobe();setMode(view)
}
function drawWardrobe(){
 let t=by('wardrobe');t.replaceChildren();t.classList.toggle('many',person.suits.length>2);
 person.suits.forEach((s,i)=>{
  let b=btn('',()=>{
   const label=controls()[shot]?.[0];wear=i;shot=Math.max(0,controls().findIndex(k=>k[0]===label));
   drawWardrobe();redraw()
  },i===wear);b.innerHTML='<span>'+letters[i]+'</span>'+s;t.append(b)
 });
 by('spec').innerHTML=[person.bones+' 根骨骼',person.pieces+' 个部件',person.frames+' 帧'].map(x=>'<span>'+x+'</span>').join('')
}
function turn(inc){
 const a=matching();pick(a[(a.indexOf(person)+inc+a.length)%a.length])
}
by('prev').onclick=()=>turn(-1);by('next').onclick=()=>turn(1);
function start(){
 let s;try{s=decodeURIComponent(location.hash.slice(1))}catch{}
 const p=名录.find(k=>k.name===s)||名录[0];if(p!==person)pick(p);
 if(s==='动作复核')by('review').click()
}
window.addEventListener('hashchange',start);
function controls(){
 const p=person;
 const base=wear?letters[wear]:'';
 const a=[['全身',wear?base+'全身-29':'全身31'],['正面',base+'全身0'],['侧面',base+'全身90'],['背面',base+'全身180'],['半身',wear?base+'半身-22':'半身21']];
 if(!wear)a.push(['面部','脸24']);
 if(wear&&(wear>1||p.extras.includes('乙手25')))a.push(['手部',base+'手25']);
 if(!wear){
  if(p.idx<2)a.push(['手部','手17'],[p.idx===0?'举铃':'扯袖','动半身25'],[p.idx===0?'握铃近景':'扯袖近景','动手17'],[p.idx===0?'腾空':'挥手','换全身23']);
  else a.push(['手部','手17'])
 }
 if(p.extras.includes(base+'脚38'))a.push(['脚部',base+'脚38']);
 if(!wear&&p.extras.includes('换脚38'))a.push(['腾空近景','换脚38']);
 if(wear===1&&p.extras.includes('乙动手17'))a.push([p.idx===0?'握铃近景':'扯袖近景','乙动手17']);
 return a
}
function updateStill(){
 const a=controls();let i=Math.min(shot,a.length-1);
 const box=by('shots');box.replaceChildren();
 for(const [k,[label]] of a.entries())box.append(btn(label,()=>{shot=k;updateStill()},k===i));
 const img=by('mainImg');
 img.src=path(person,a[i][1]);img.alt=person.name+' · '+person.suits[wear]+' · '+a[i][0];
 img.onclick=()=>showLarge(img.src,img.alt);
 asText('credit','模型实渲　／　'+a[i][0]);
 asText('hint','点画面看大图　·　左右方向键切换角色')
}
function multi(){
 const block=by('triptych');block.replaceChildren();by('shots').replaceChildren();
 for(const [label,id] of controls().slice(1,4)){
  const fig=document.createElement('figure'),img=new Image(),cap=document.createElement('figcaption');
  cap.textContent=label;img.alt=person.name+' · '+person.suits[wear]+' · '+label;img.src=path(person,id);
  img.onclick=()=>showLarge(img.src,img.alt);fig.append(img,cap);block.append(fig)
 }
 asText('credit','同镜头　／　'+person.suits[wear]);asText('hint','各角度按同一比例渲染，点任意一面放大')
}
function setClip(i,frame){
 if(!model.meta)return;
 model.play(false);const clips=model.meta.clips,n=model.meta.frames;
 model.range=[clips[i][1],i+1<clips.length?clips[i+1][1]-1:n];
 by('time').min=model.range[0];by('time').max=model.range[1];model.seek(frame||model.range[0]);liveAim('全身');
 [...by('clips').children].forEach((x,k)=>x.classList.toggle('chosen',k===i))
}
function initClip(){
 const clips=by('clips');clips.replaceChildren();
 model.meta.clips.forEach(([c],i)=>clips.append(btn(c,()=>setClip(i),!i)));
 if(person.idx<2){
  const t=person.idx===0;
  clips.append(btn('看握姿',()=>{setClip(0,t?36:89);liveAim('手部')}));
  clips.lastElementChild.textContent=t?'停在握铃':'停在扯袖';
  clips.append(btn(t?'停在腾空':'停在挥手',()=>setClip(1,t?240:282)))
 }
 setClip(0);by("motion").hidden=false
}
function highlightAim(title){
 for(let b of by('shots').children){
  let hit=b.textContent===title;b.classList.toggle('chosen',hit);b.setAttribute('aria-pressed',String(hit))
 }
}
function liveAim(title){model.focus(title);highlightAim(title)}
function textError(){
 by('msg').hidden=false;asText('msg','当前浏览器无法载入转台，请用定妆图或打开模型源文件。');
 by("motion").hidden=true
}
window.上台=async(meta,data)=>{
 if(view!=='live'||meta.idx!==person.idx||liveTarget!==meta.idx)return;
 const ticket=loadId;let cancelled=()=>ticket!==loadId||view!=='live';
 try{
  await model.load(meta,data,cancelled);
  if(cancelled())return;
  livePerson=meta.idx;model.wear=wear+1;by('msg').hidden=true;initClip();syncPose()
 }catch(e){console.error(e);if(!cancelled())textError()}
};
function live(){
 by('shots').replaceChildren();
 for(let title of ['全身','正面','侧面','背面','面部','手部','左手','右手','脚部'])by('shots').append(btn(title,()=>liveAim(title),title==='全身'));
 asText('credit',person.idx<2?'游戏动作　／　逐帧查看':'造型预览　／　呼吸与转头');
 asText('hint','拖动旋转　·　滚轮缩放　·　右键拖动平移　·　双击复位');
 if(livePerson===person.idx&&model.meta){model.wear=wear+1;by('motion').hidden=false;model.draw();highlightAim(model.currentAim||'全身');syncPose();return}
 const ticket=++loadId;
 if(tag)tag.remove();
 model.drop();livePerson=-1;liveTarget=person.idx;
 by('msg').hidden=false;asText('msg','正在载入'+person.name+'的模型…');by("motion").hidden=true;
 tag=document.createElement('script');tag.src='转台/'+person.name+'.js';
 tag.onerror=()=>{if(loadId===ticket)textError()};document.head.append(tag)
}
function nudge(d){
 if(!model.meta)return;
 model.play(false);model.seek(Math.round(model.pose)+d)
}
by('backFrame').onclick=()=>nudge(-1);by('nextFrame').onclick=()=>nudge(1);
by('play').onclick=()=>model.play(!model.playing);
by('time').oninput=()=>{model.play(false);model.seek(+by('time').value)};
by('more').onclick=()=>model.mag(1.3);by('less').onclick=()=>model.mag(1/1.3);
by('restore').onclick=()=>liveAim('全身');
by('model').ondblclick=()=>liveAim('全身');
function redraw(){
 if(view==='still')updateStill();if(view==='multi')multi();if(view==='live')live()
}
function setMode(m){
 view=m;by('view').className=m;by('msg').hidden=true;by('motion').hidden=true;
 if(m!=='live'){loadId++;follow=null;model.play(false)}
 for(let b of by('mode').children){b.classList.toggle('chosen',b.dataset.m===m);b.setAttribute('aria-pressed',String(b.dataset.m===m))}
 redraw()
}
for(let b of by("mode").children)b.onclick=()=>setMode(b.dataset.m);
by('toggle').onclick=()=>{
 const wide=document.body.classList.toggle("wide");
 const title=wide?'恢复布局':'放大查看';by('toggle').title=title;by('toggle').setAttribute('aria-label',title);
 asText('toggle',wide?'×':'⛶')
};
document.addEventListener('keydown',e=>{
 if(document.querySelector('dialog[open]')||e.target.tagName==='INPUT')return;
 if(e.key==='ArrowLeft')turn(-1);if(e.key==='ArrowRight')turn(1);
 if(e.key==='Escape'&&document.body.classList.contains('wide'))by('toggle').click()
});
document.addEventListener('visibilitychange',()=>{if(document.hidden)model.play(false)});
start();
