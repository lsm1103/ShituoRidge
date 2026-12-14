'use strict'
const by = id => document.getElementById(id)
const shots = book.shots, route = book.play
const film = by("movie")
const mirror = by("mirror")
let compareType=null, compareFrame=1, hashFrame=null
const tags = {终渲:"离线渲染",实机:"游戏实机",别景实机:"别景实机",灰模:"三维灰模",定景:"原创定景",静潭:"实机 · 无水环"}
const tips = [
  "从松枝下看过去，红幡立在谷口，茶楼的灯藏在右上方。沿石阶上山，能从岩缝里看见河。",
  "由崖边向上推近。左边的木桥通往听瀑台，右边的石阶登楼，楼后的路通往洞门。",
  "镜头沿着湿木板前行，松亭留在桥的尽头。看右侧的瀑布碰到岩肩，分两层落进山谷。",
  "从栈桥外侧绕过松亭。低处的支梁插入崖面，远处的灯指向来路。回到游戏可进亭歇脚。",
  "从石阶往上看，旧布幡掠过左侧，檐口露出茶壶、编篓和半开的格窗。",
  "火盆夹着门槛，过门后光线变冷。主路向右弯，循长廊深处的灯就能进入暗河。",
  "先沿着岩缝走，水声在右边，灯桥和铜钟逐渐露出来。这个镜头会一直走进下一景。",
  "灯桥伸到钟架下。天光从岩顶落到右侧水面，木楼贴着左岸，倒影随视线移动。",
  "由左向右绕近，钟肩掠过一线冷光。第 855 帧触发钟声。水环落在画幅下方，进游戏后可以驻足移机，俯看桥面与深潭。",
  "转身回看暗河边的悬楼。目光从栏杆移到窗灯，下一镜接山下河街的暖光。",
  "穿过禾川渡口的湿石巷。实机里挑担的脚夫和撑伞的过客都在走，离线取景保留空街。",
  "沿水面侧移，水轮转过一格，木板带出的水珠落到石墩旁。水轮转一周要 33.6 秒。",
  "从河心看向乌篷船。船灯垂在舷边，跳板从左岸伸出，右侧的回首桥是送船的终点。",
  "从船尾升到屋脊上方。镜头越过水碓，石桥和两岸的灯慢慢回到画面中央。"
]
const sideTips=[
  "从石道左边贴近老松。看枝下的盘根、湿石、绳栏和远处茶楼在画面里依次退远。",
  "从崖外俯看栈道弯过山壁。听瀑台在桥的尽头，茶楼在画面外的高处。",
  "降到桥板下方，沿桥脚向上看。斜撑抵住横梁，立柱和绳索顺着山壁展开。",
  "回到亭子里向外望。檐口压在上沿，栏杆外的枝桠把山谷分成远近两层。",
  "穿过檐下的雨帘，靠近茶案。提梁、壶口、茶盏和半掩的格窗各在一层。",
  "从门侧看兽首铜环。右侧的旧铜迎着门外的光，越过门板是廊下的灯。",
  "把视线降到水面上方。木桥横跨近处，柱脚向下没入潭中，悬楼的灯在对岸。",
  "从悬楼旁侧望钟架。钟沿、横梁和瀑布不再重叠，能看清钟台与潭面的落差。",
  "钟响后约一秒半，从桥侧往下看。钟台石脚在左边，波纹从台下散开，穿过水光。",
  "从钟台下方回望。仰看钟口和卷纹，左侧的木架与右侧的窗格标出方向。",
  "走到鱼摊前看竹篓和陶罐。沿石巷往里是通往岸边的路，实机还能遇到来往的行人。",
  "从水碓侧面望向渡船。近处是轮轴、斗板和落水，船后能望到桥上的灯。驻足后按上下键看水轮缓缓转过。",
  "在回首桥下回望。桥拱框住水街，渡船还停在跳板边，船灯映在水上。",
  "升到两岸屋脊上方。循河看过去，渡船靠在左岸，石桥横跨水道。"
]
const steps=[
  ["从老松下动身","按 E 沿主路走，或用方向键自己探路。拖动鼠标可环顾，按 Q 把视线移回前方。"],
  ["在岔路做选择","左边去听瀑台。想继续故事就沿右边的石阶上山，经过茶楼。"],
  ["从两盆火之间进洞","走进石门后，路边的引灯会随着你的脚步亮起。已经走过的路会留下灯火。"],
  ["跟着八盏引灯走","过暗河木桥，穿过泉雾。抬头看钟架，走到台前会自动停下。"],
  ["在钟下停步","八灯齐亮后可以按 E 叩钟。也可以先在这里按 V，从远处回看一路经过的地方。"],
  ["停下来环顾","游山时按空格驻足，拖动转身，用滚轮拉近。按 W A S D 移动镜头，Q 降 E 升，R 回正，再按空格继续。"],
  ["从洞中望到渡口","驻足时用左右方向键换景。按 V 返回，人物仍站在进入游山前的位置。"],
  ["让钟声传下山","按 E 叩钟，等一声回音。再按 E 下山去禾川，沿途的灯会留在原处。"],
  ["走进禾川渡口","进镇后路在水碓对面。可先去找账房说话，再沿着石街往桥的方向走。"],
  ["沿河街找人","绕过鱼摊和来往行人。按 E 循路，遇到人时停步，靠近阿衡时开始对话。"],
  ["听阿衡说话","河岸的阿衡正等着交接。按提示继续对话，听到最后一句再看向船头。"],
  ["等船靠稳","渡船停在栈桥旁。把视线移向河心，听水车和风声，准备摇响手铃。"],
  ["摇响第九声","按 E 摇铃。等缺耳举起手，铃声响过，船才离岸。"],
  ["跟着尾流望向石桥","乌篷船先离开跳板，再顺着水道转正。镜头会跟着它穿过回首桥。"],
  ["听完余音","到达结局。可按 E 再走一遍渡口，也能按 Tab 回到山岭，看看走过的那条灯桥。"]
]
const movies=["终渲","实机","别景实机","灰模"].filter(k=>Object.hasOwn(book.files,k))
const sideTypes=book.sideTypes||["终渲","实机","灰模"]
const ready=page=>page==="别景"?sideTypes.length>1:page!=="成片"||movies.length>0
for(const btn of document.querySelectorAll("[data-mode]"))btn.hidden=!ready(btn.dataset.mode)
let mode="逐镜", index=0, videoType=movies[0], left="终渲", right="实机", single=false
let lastPair=null
const savedIndex={逐镜:0,行路:0,沿路:0,实测:0}
const sideFilm=()=>mode==="成片"&&videoType==="别景实机"
const paired=()=>mode==="逐镜"||mode==="别景"
const pageKey=page=>page==="成片"||page==="别景"?"逐镜":page
const beforeNotes={
  "01":"从老松下看山谷。看树根如何落在石肩上，沿路的红幡、旧栏与前后两道山雾如何错开。",
  "03":"石阶向右上茶楼，左侧栈桥伸进山谷。现在可以在桥的尽头进松亭听水。",
  "04":"沿石路看风满楼。比较台阶、檐下栈道、绳栏和楼前碎石。",
  "05":"原来向着瀑布走，眼前只有一段平直木板。现在能穿过桥柱和松亭，沿栏杆折回。",
  "06":"站到听瀑台边看近水。注意岩缝分流、落水激起的水雾和对岸树冠。",
  "07":"从山谷折回时，观察近栏、盘根和上方屋檐怎样让出归路。",
  "08":"比较沿坡石道的转折、崖壁起伏和隔着山雾的楼灯。",
  "09":"坡道朝着茶楼抬升，回看近处的湿石和崖下深度。",
  "10":"茶楼前多了木檐托架、灯绳、茶案和竹篮。观察廊下不同进深的灯火。",
  "11":"穿过两座火盆。上版在山门附近折返，本版还能沿岩廊走入暗河，点灯叩钟。",
  "12":"俯看谷底，比较远山与河面之间的层次。坡边的松树遮掉一部分视野。",
  "13":"从同一条河街出发。看盐铺台阶、摊位、行人和雨后石板。",
  "15":"向河岸转身，比较近处商铺、水车、石阶和水面的明暗。",
  "16":"走到船边，观察乌篷的弧形肋条、绳圈和跳板。桥拱下方是渡船通过的水道。",
  "17":"隔河看水碓。比较水槽、转轮和石墩前分开的水花。"
}
let loading=false, active=-1, sourceNumber=0
let presented=1, frameWatch=null, pendingTime=0, resumePlayback=false
const counter=by("currentFrame")
counter.max=book.total
const format=i=>String(i).padStart(2,'0')
const clock=seconds=>format(Math.floor(seconds/60))+"∶"+format(Math.floor(seconds%60))
const groups=()=>mode==="行路"?route:mode==="沿路"?book.pairs:mode==="别景"?book.side:shots
const stillSources=s=>mode==="别景"?[...sideTypes,...(index===8&&book.wave?["静潭"]:[])]:["终渲","实机","灰模",...(s.ref?["定景"]:[])]
function path(key,s){
  if(key==="定景")return "../../../../02-设计资料/入岭听泉/定景/"+s.ref
  if(key==="静潭")return "测量/静潭原图.png"
  const dir=mode==="别景"?"别景"+(key==="终渲"?"":key):key
  return dir+"/"+s.label+(key==="灰模"?".jpg":".png")
}
const moviePath=()=>videoType+"/"+book.files[videoType]
function showError(message){by("error").textContent=message;by("error").hidden=!message}
function template(tag,attrs={},str=""){
  const node=document.createElement(tag)
  for(const [name,val] of Object.entries(attrs))node.setAttribute(name,val)
  node.textContent=str
  return node
}
function addBtn(label,fn,current){
  const btn=template("button",{type:"button","aria-pressed":String(current)},label)
  btn.onclick=fn;by("sources").append(btn)
}
function addSelect(values,val,name,fn){
  const select=template('select',{"aria-label":name})
  for(const k of values)select.append(template('option',{value:k},tags[k]))
  select.value=val;select.onchange=()=>fn(select.value)
  by("sources").append(select)
}
function markURL(){
  const at=loading?Math.floor(pendingTime*book.rate)+1:presented
  const detail=mode==="成片"&&film.paused&&at>=shots[index].first&&at<=shots[index].last?
    "/"+at+(compareType?"/"+compareType:""):""
  const suffix=paired()?"/"+left+"/"+right+"/"+(single?1:0):mode==="成片"?"/"+videoType+detail:""
  const name=mode+"/"+(index+1)+suffix
  try{history.replaceState(null,"","#"+encodeURI(name))}catch{}
}
function readURL(){
  let parts=[]
  try{parts=decodeURIComponent(location.hash.slice(1)).split("/")}catch{}
  if(["逐镜","别景","实测","成片","行路","沿路"].includes(parts[0]))mode=parts[0]
  if(!ready(mode))mode="逐镜"
  if(mode==="成片"&&Object.hasOwn(book.files,parts[2]))videoType=parts[2]
  if(paired()&&Object.hasOwn(tags,parts[2])&&Object.hasOwn(tags,parts[3])){
    left=parts[2];right=parts[3];single=parts[4]==="1"
  }
  index=Math.max(0,Math.min(groups().length-1,Number.parseInt(parts[1]||'1',10)-1||0))
  hashFrame=null
  closeCompare()
  if(mode==="成片"){
    const f=Number(parts[3]),shot=shots[index]
    if(Number.isInteger(f)&&f>=shot.first&&f<=shot.last)hashFrame=f
    if(Object.hasOwn(book.files,parts[4])&&parts[4]!==videoType)compareType=parts[4]
  }
  changeMode(mode,true)
}
function facts(values){
  by("facts").replaceChildren()
  values.forEach(([label,value])=>by("facts").append(template('dt',{},label),template('dd',{},value)))
}
function selectLink(which,url,caption){
  const a=by(which)
  a.hidden=!url
  if(url){a.href=url;a.textContent=caption+" ↗"}
}
function loadPicture(id,url,alt){
  const img=by(id)
  if(!url){img.removeAttribute('src');return}
  img.alt=alt
  img.onerror=()=>{if(img.getAttribute('src')===url)showError('没有找到这张图。请检查镜册所在的目录。')}
  img.src=url
}
function chooseSide(side,val){
  if(side==='left'){if(val===right)right=left;left=val}
  else{if(val===left)left=right;right=val}
  showImages()
}
function showImages(){
  by('inspect').hidden=single
  const s=groups()[index],values=stillSources(s)
  if(!values.includes(right))right=left!=='实机'&&values.includes('实机')?'实机':values.find(v=>v!==left)
  if(!values.includes(left)||left===right)left=values.find(v=>v!==right)
  by("sources").replaceChildren()
  showError("")
  by("still").classList.toggle("solo",single)
  const src1=path(left,s),src2=path(right,s)
  loadPicture("right",src2,s.name+" · "+tags[right])
  loadPicture("left",single?null:src1,s.name+" · "+tags[left])
  by("leftLabel").textContent=tags[left]
  by("rightLabel").textContent=tags[right]
  if(!single){
    addSelect(values,left,'左侧画面',v=>chooseSide("left",v))
    addBtn("⇄",()=>{[left,right]=[right,left];showImages()},false)
    const flip=by("sources").lastElementChild
    flip.setAttribute('aria-label','交换两侧');flip.title="交换两侧"
  }
  addSelect(values,right,single?'单张画面':'右侧画面',v=>chooseSide("right",v))
  addBtn(single?"左右对照":"看单张",()=>{single=!single;showImages()},single)
  if(mode==="别景"&&movies.includes("别景实机")){
    addBtn("看这段实机",()=>{
      videoType="别景实机"
      changeMode("成片")
      resumePlayback=true
      if(!loading)film.play().catch(()=>{})
    },false)
  }
  selectLink("openLeft",single?null:src1,'左图')
  selectLink("openRight",src2,single?'原图':'右图')
  by("tip").textContent=mode==="别景"?"游戏中按 V 游山，空格驻足，F 切换角度，左右键换景，P 留影。":
    (single?"切换画面类型，或打开原图看细节。":"拖动分隔线比较同一镜头。")+(s.ref?"可选原创定景，对比构图、明暗和实景比例。":"此景由相邻地标延伸取景。")
  if(mode==="别景"&&index===8&&book.wave){
    by("tip").textContent="选「游戏实机」与「实机 · 无水环」，拖动分隔线比较画面中下部的水纹。两次都停在同一帧。按「看这段实机」可看整圈水纹散开。"
  }
  by("credit").textContent="实机、离线图　2560 × 1440"
  markURL()
}
function shotInfo(){
  const s=shots[index]
  by("chapter").textContent=index<5?"壹　松下石道":index<10?"贰　听泉洞":"叁　禾川渡口"
  if(mode==="别景"||sideFilm()){
    const pose=book.side[index]
    by("name").textContent=pose.name
    by("notes").textContent=sideTips[index]
    const info=[["同一时刻","第 "+s.mid+" 帧"],["离原机位",pose.offset+" 米"],["镜头焦距",pose.lens+" 毫米"],["水平视角",pose.fov+"°"]]
    if(sideFilm()){
      info[0]=["帧段",s.first+" – "+s.last]
      info.push(["移动距离","固定机位"],["片幅",book.widths[videoType]+" × "+Math.round(book.widths[videoType]*9/16)])
      facts(info)
      by("study").target="_self"
      selectLink("study","#别景/"+(index+1)+"/终渲/实机/0","查看别景定格 · "+pose.name)
      highlight()
      return
    }
    if(pose.focus)info.push(["离线对焦",pose.focus+" 米　ƒ/"+pose.stop])
    info.push(["移机上限",pose.range+" 米"])
    facts(info)
    by("study").target="_self"
    selectLink("study","#逐镜/"+(index+1)+"/"+left+"/"+right+"/"+(single?1:0),"回看原镜 · "+s.name)
    highlight()
    return
  }
  by("study").target="_blank"
  by("name").textContent=s.name;by("notes").textContent=tips[index]
  const start=(s.first-1)/book.rate,end=s.last/book.rate
  const info=[["片中时间",clock(start)+" – "+clock(end)],["镜头焦距",s.lens+" 毫米"],["水平视角",s.fov+"°"],["移动距离",s.length+" 米"]]
  if(mode==="逐镜"){
    info.push(["取景帧","第 "+s.mid+" 帧"],["最高移速",s.speed[1]+" 米／秒"])
  }else{
    info.push(["帧段",s.first+" – "+s.last],["片幅",book.widths[videoType]+" × "+Math.round(book.widths[videoType]*9/16)])
  }
  facts(info)
  const ref=s.study
  const stamp=ref?clock(ref.frame/60):""
  selectLink("study",ref?"../../../../02-设计资料/镜头研究/index.html#"+ref.frame:null,ref?"读片　"+ref.scene+"　"+stamp:"")
  highlight()
}
function openJourney(){
  const info=book.journey,dialog=by("walkView"),player=by("walkMovie")
  if(!info||dialog.open)return
  const clock=seconds=>format(Math.floor(seconds/60))+"∶"+format(Math.floor(seconds%60))
  if(!player.getAttribute("src")){
    const timeline=by("walkTimeline"),lights=by("walkTicks")
    const title=["起步","叩钟","去渡口","找阿衡","摇手铃"]
    by("walkSource").href=info.src
    by("walkInfo").textContent="连续游玩　／　"+info.size.join(" × ")+"　／　含结局"
    info.chapters.forEach(([f,label],i)=>{
      const button=template("button",{type:"button"})
      button.append(template("small",{},clock((f-1)/info.fps)),label)
      button.onclick=()=>{
        player.currentTime=(f-1+.08)/info.fps
        player.play().catch(()=>{})
      }
      timeline.append(button)
    })
    info.lamps.forEach(()=>lights.append(template("i",{})))
    let last="",watch=null
    function update(seconds=player.currentTime){
      const frame=Math.min(info.count,1+Math.floor((seconds+.00005)*info.fps))
      const n=info.lamps.filter(f=>f<=frame).length
      const taps=info.keys.filter(f=>f<=frame).length
      const active=info.chapters.filter(([f])=>f<=frame).length-1
      const state=n+"|"+taps+"|"+active
      if(state===last)return
      last=state
      const text=taps?("第 "+taps+" 次互动　"+title[taps-1]):"等待起步"
      by("walkState").textContent="引灯　"+n+" / 8"
      by("walkAction").textContent=text
      Array.from(lights.children).forEach((el,i)=>el.classList.toggle("lit",i<n))
      Array.from(timeline.children).forEach((el,i)=>el.setAttribute("aria-current",active===i?"step":"false"))
    }
    // 灯序跟随已显示的帧，避免慢速播放或拖动时提前点亮。
    function follow(){
      if(watch!==null||!dialog.open||player.paused||!player.requestVideoFrameCallback)return
      watch=player.requestVideoFrameCallback((_,meta)=>{
        watch=null
        if(!player.seeking)update(meta.mediaTime)
        follow()
      })
    }
    function stopFollow(){
      if(watch!==null)player.cancelVideoFrameCallback?.(watch)
      watch=null
    }
    player.addEventListener("playing",follow)
    player.addEventListener("seeking",stopFollow)
    player.addEventListener("pause",stopFollow)
    player.addEventListener("timeupdate",()=>{if(!player.requestVideoFrameCallback)update()})
    for(const type of ["seeked","loadedmetadata","ended"])player.addEventListener(type,()=>{update();follow()})
    player.addEventListener("error",()=>{
      by("walkInfo").textContent="无法播放。可用右下角的原片链接打开本地文件。"
    })
    dialog.addEventListener("close",()=>{stopFollow();player.pause()})
    by("walkClose").onclick=()=>dialog.close()
    window.addEventListener("hashchange",()=>{if(dialog.open)dialog.close()})
    player.src=info.src
    update()
  }
  if(player.ended)player.currentTime=0
  dialog.showModal()
  player.play().catch(()=>{})
}
function showTrip(){
  by('inspect').hidden=true
  selectLink("study",null)
  const file="行路/"+route[index]+".jpg"
  showError("")
  sourceNumber++
  by("still").classList.add("solo")
  loadPicture("left",null)
  loadPicture("right",file,steps[index][0])
  selectLink("openLeft",null)
  selectLink("openRight",file,"原图")
  by("sources").replaceChildren(template("span",{},"桌面实机　·　1536 × 864"))
  if(book.journey){
    const open=template('button',{id:'walkOpen',type:'button','aria-haspopup':'dialog'},'▶　看通关影片')
    open.onclick=openJourney
    by("sources").append(open)
  }
  by("chapter").textContent=index<4?"入岭":index<8?"听泉":"送船"
  by("name").textContent=steps[index][0];by("notes").textContent=steps[index][1]
  by("tip").textContent="本组保留操作提示和剧情字幕，含结局画面。"
  by("credit").textContent="连续操作　／　桌面运行版"
  facts([["角色","缺耳"],["场景",index<6||index===7?"狮驼岭":"禾川渡口"],["进度",route[index].slice(3)]])
  highlight()
}
function showChange(){
  by('inspect').hidden=false
  const row=book.pairs[index],key=row.label,label=key.slice(3)
  const oldFile="../山岭与渡口/实景/"+key+".png"
  const nowFile="沿路/"+key+".jpg"
  selectLink("study",null)
  showError("")
  by("still").classList.remove("solo")
  loadPicture("left",oldFile,label+" · 上版")
  loadPicture("right",nowFile,label+" · 本版")
  by("leftLabel").textContent="上版　山岭与渡口"
  by("rightLabel").textContent="本版　入岭听泉"
  selectLink("openLeft",oldFile,"上版原图")
  selectLink("openRight",nowFile,"本版原图")
  by("sources").replaceChildren(template("span",{},"行走视角　·　1920 × 1080"))
  by("chapter").textContent=Number(key.slice(0,2))<13?"山岭与听瀑台":"禾川渡口"
  by("name").textContent=label
  by("notes").textContent=beforeNotes[key.slice(0,2)]
  const dist=v=>v>0?v.toFixed(2)+" 米":"记录相同"
  facts([["玩家位置差",dist(row.step)],["相机位置差",dist(row.lens)],["两版画面","桌面运行版"]])
  by("tip").textContent="拖动分隔线看左右变化。两次均按同名地点取景，坐标保留到厘米。角度、人物动作和光照可能不同。"
  by("credit").textContent="左为上版　／　右为本版"
  highlight()
}
function drawStrip(){
  const row=by('strip');row.replaceChildren();active=-1
  by("route").textContent=mode==="行路"?"从山门到回首桥　／　含结局":mode==="沿路"?"山岭与渡口　／　入岭听泉":"松下石道　／　听泉洞　／　禾川渡口"
  groups().forEach((item,n)=>{
    const label=sideFilm()?book.side[n].label:mode==="行路"?item:item.label
    const button=template('button',{type:'button','aria-label':'第 '+(n+1)+' 景 '+label.slice(3)})
    const prefix=sideFilm()?"别景":mode==="行路"||mode==="沿路"||mode==="别景"?mode:""
    const img=template('img',{alt:'',src:"小图/"+prefix+label+".jpg",decoding:'async',loading:'lazy'})
    const cap=template('span',{class:'cap'});cap.append(template('span',{class:'idx'},format(n+1)),label.slice(3))
    button.append(img,cap)
    button.onclick=()=>{
      moveTo(n)
      const area=by("frame").getBoundingClientRect()
      if(area.top<0||area.bottom>innerHeight){
        if(area.bottom+scrollY+56<=innerHeight)scrollTo(0,0)
        else by("frame").scrollIntoView({block:"start",behavior:"instant"})
      }
    }
    row.append(button)
  })
}
function highlight(){
  const row=by("strip").children
  if(row[active])row[active].removeAttribute("aria-current")
  if(row[index])row[index].setAttribute("aria-current","true")
  active=index
  by("number").textContent=format(index+1)+"　/　"+format(row.length)
  markURL()
}
function closeCompare(){
  if(compareType)lastPair=[compareType,videoType]
  compareType=null
  film.controls=true
  mirror.hidden=true
  by("seeking").hidden=true
  by("still").classList.remove("compare")
  by("still").hidden=mode==="成片"
  if(mirror.hasAttribute('src')){
    mirror.onloadedmetadata=mirror.onloadeddata=mirror.onerror=mirror.onseeked=null
    mirror.removeAttribute('src');mirror.load()
  }
}
function alignFrames(){
  if(!compareType||mode!=="成片"||loading)return
  compareFrame=presented
  const match=video=>video.readyState>=2&&!video.seeking&&Math.floor(video.currentTime*book.rate+.0001)+1===compareFrame
  const matched=match(mirror)
  by("seeking").hidden=matched&&match(film)
  if(mirror.readyState>=1&&!matched&&!mirror.seeking&&Math.abs(mirror.currentTime-(compareFrame-1+.25)/book.rate)>.0001){
    mirror.currentTime=(compareFrame-1+.25)/book.rate
  }
}
function loadCompare(){
  if(!compareType)return
  film.pause();film.controls=false;resumePlayback=false
  by("still").classList.remove("solo")
  by("still").classList.add("compare")
  by("still").hidden=false
  mirror.hidden=false
  by("leftLabel").textContent=tags[compareType]
  by("rightLabel").textContent=tags[videoType]
  const path=compareType+"/"+book.files[compareType]
  if(mirror.getAttribute('src')!==path){
    by("seeking").hidden=false
    mirror.onloadedmetadata=mirror.onloadeddata=mirror.onseeked=alignFrames
    mirror.onerror=()=>{
      if(compareType){closeCompare();filmControls();markURL();showError("左侧影片暂时无法读取。")}
    }
    mirror.src=path;mirror.load()
  }
  alignFrames()
}
function filmControls(){
  by('inspect').hidden=!compareType
  by("sources").replaceChildren()
  const sources=movies
  const swap=(a,b)=>{
    compareType=a
    if(b!==videoType){
      videoType=b;loadFilm(loading?pendingTime:(presented-1+.25)/book.rate,false)
    }else{filmControls();markURL()}
  }
  if(compareType){
    loadCompare()
    addSelect(sources,compareType,'左侧影片',v=>swap(v,v===videoType?compareType:videoType))
    addBtn("⇄",()=>swap(videoType,compareType),false)
    by("sources").lastElementChild.setAttribute('aria-label','交换两部影片')
    addSelect(sources,videoType,'右侧影片',v=>swap(v===compareType?videoType:compareType,v))
    addBtn("返回单片",()=>{closeCompare();filmControls();markURL()},true)
  }else{
    for(const selection of sources)addBtn(tags[selection],()=>{
      if(videoType===selection)return
      videoType=selection
      loadFilm(loading?pendingTime:(presented-1+.25)/book.rate,loading?resumePlayback:!film.paused)
    },videoType===selection)
    if(sources.length>1)addBtn("同帧对照",()=>{
      const f=presented
      if(!loading)goFrame(f)
      compareType=(lastPair?.includes(videoType)&&lastPair.find(v=>v!==videoType))||(sideFilm()&&sources.includes("实机")?"实机":sources.find(v=>v!==videoType))
      filmControls();markURL()
    },false)
    addBtn("从头看",()=>{moveTo(0);if(loading)resumePlayback=true;else film.play().catch(()=>{})},false)
  }
  selectLink('openLeft',null);selectLink('openRight',moviePath(),'打开影片')
  by("tip").textContent="空格暂停或播放，逗号和句号键逐帧看，输入帧号直接跳转。切换片源保留位置。"+(videoType==="灰模"?"灰模无声。":sideFilm()?"每一景固定相机，水面、行人与灯火跟随同一时钟。":"彩色影片共用一版混音。")
  if(compareType)by("tip").textContent="两条影片在同一帧停住，拖动竖线比较画面。逗号和句号逐帧看。机位数据对应右侧影片。"
  by("credit").textContent="一分整　／　每秒 24 帧"
}
function loadFilm(start,play){
  const token=++sourceNumber
  stopWatch()
  pendingTime=start;resumePlayback=play
  showError("");film.pause();loading=true
  if(by("navhint").dataset.source!==videoType){
    by("navhint").dataset.source=videoType
    drawStrip()
  }
  filmControls();shotInfo()
  const src=moviePath()
  film.onloadedmetadata=()=>{
    if(token!==sourceNumber)return
    film.currentTime=Math.max(0,Math.min(pendingTime,film.duration-.001))
    loading=false
    setCount(film.currentTime)
    if(resumePlayback)film.play().catch(()=>{})
  }
  film.onerror=()=>{if(token===sourceNumber){showError("影片暂时无法读取。可以试试「打开影片」。");loading=false}}
  film.src=src;film.load()
}
function setCount(t){
  if(mode!=="成片"||loading||!Number.isFinite(t))return
  const f=Math.max(1,Math.min(book.total,Math.floor(t*book.rate+.0001)+1))
  presented=f
  if(document.activeElement!==counter)counter.value=f
  by("earlier").disabled=f===1
  by("later").disabled=f===book.total
  by("timeCode").textContent=clock((f-1)/book.rate)+"∶"+format((f-1)%book.rate)
  const k=shots.findIndex(s=>f>=s.first&&f<=s.last)
  if(k>=0&&index!==k){index=k;shotInfo()}
  if(by("motion").open)showMotion(f)
  if(compareType)alignFrames()
}
let trajectory=null,whichSpeed=5,graphKey=""
const frameSeek=by("frameSeek")
const pace=v=>v.toFixed(2)+(whichSpeed===5?" 米／秒":" °／秒")
function showMotion(f){
  const shot=shots[index],alt=sideFilm()?book.side[index]:null,pose=alt?alt.pose:book.frames[f-1]
  if(!pose||f<shot.first||f>shot.last)return
  if(!trajectory&&window.createShotMap&&window.shotMapData)trajectory=window.createShotMap(by("mapHost"),goFrame)
  trajectory?.show(f,alt)
  const key=index+"-"+whichSpeed+(alt?"-别景":"")
  if(key!==graphKey){
    graphKey=key
    const data=book.frames.slice(shot.first-1,shot.last).map(p=>alt?0:p[whichSpeed])
    const top=Math.max(...data)
    const coords=data.map((v,i)=>(500*i/(data.length-1)).toFixed(2)+","+(105-v*100/Math.max(.001,top)).toFixed(2)).join(" ")
    by("curve").setAttribute("points",coords)
    by("area").setAttribute("points","0,105 "+coords+" 500,105")
    by("linear").setAttribute("aria-pressed",String(whichSpeed===5))
    by("angular").setAttribute("aria-pressed",String(whichSpeed===6))
    by("boundStart").textContent=shot.first+" 帧"
    by("boundEnd").textContent=shot.last+" 帧"
    by("peak").textContent="峰值 "+pace(top)
    frameSeek.min=shot.first;frameSeek.max=shot.last
  }
  const u=(f-shot.first)*500/(shot.last-shot.first)
  by("pointer").setAttribute("x1",u);by("pointer").setAttribute("x2",u)
  by("traceCaption").textContent=(alt||shot).name+"　／　第 "+f+" 帧"
  by("velocity").textContent=pace(pose[whichSpeed])
  frameSeek.value=f
  frameSeek.setAttribute("aria-valuetext","第 "+f+" 帧，"+pace(pose[whichSpeed]))
  by("position").textContent=pose.slice(0,3).map(v=>v.toFixed(2)).join("　")+" 米"
  by("rotation").textContent=pose.slice(3,5).map(v=>v.toFixed(2)+"°").join("　")
}
by("motion").ontoggle=()=>{if(mode==="成片"&&by("motion").open)showMotion(presented)}
by("linear").onclick=()=>{whichSpeed=5;showMotion(presented)}
by("angular").onclick=()=>{whichSpeed=6;showMotion(presented)}
frameSeek.oninput=()=>goFrame(Number(frameSeek.value))
function goFrame(n){
  if(mode!=="成片"||loading||!Number.isFinite(n)||film.readyState<1)return
  const f=Math.max(1,Math.min(book.total,Math.round(n)))
  // 在一帧的显示区间内定位，避免按浮点边界定位时有的播放器解出上一帧。
  film.pause()
  const t=(f-1+.25)/book.rate
  film.currentTime=t
  setCount(t)
  counter.value=f
}
function stopWatch(){
  if(frameWatch!==null)film.cancelVideoFrameCallback?.(frameWatch)
  frameWatch=null
}
function watchFrame(){
  if(!film.requestVideoFrameCallback||frameWatch!==null||film.paused||mode!=="成片")return
  const token=sourceNumber
  frameWatch=film.requestVideoFrameCallback((time,metadata)=>{
    if(token!==sourceNumber)return
    frameWatch=null
    if(!film.paused&&!film.seeking)setCount(metadata.mediaTime)
    watchFrame()
  })
}
by("earlier").onclick=()=>goFrame(presented-1)
by("later").onclick=()=>goFrame(presented+1)
by("atMid").onclick=()=>goFrame(shots[index].mid)
counter.onfocus=()=>{film.pause();counter.select()}
counter.onchange=()=>goFrame(counter.value===""?presented:Number(counter.value))
counter.onkeydown=e=>{if(e.key==="Enter")counter.blur()}
film.addEventListener("play",watchFrame)
film.addEventListener("pause",()=>{stopWatch();if(mode==="成片"&&!loading)markURL()})
film.addEventListener("seeked",()=>{setCount(film.currentTime);watchFrame();if(mode==="成片"&&film.paused&&!loading)markURL()})
function moveTo(n){
  index=(n+groups().length)%groups().length
  if(paired()){shotInfo();showImages()}
  if(mode==="行路")showTrip()
  if(mode==="沿路")showChange()
  if(mode==="成片"){
    pendingTime=(shots[index].first-1+.25)/book.rate
    if(!loading){film.currentTime=pendingTime;setCount(pendingTime)}
    shotInfo()
  }
}
function changeMode(next,fromURL=false){
  film.pause()
  if(!fromURL){
    closeCompare()
    savedIndex[pageKey(mode)]=index
    index=savedIndex[pageKey(next)]
  }
  if(!fromURL&&next==="成片"){
    if(mode==="别景"&&movies.includes("别景实机"))videoType="别景实机"
    if(mode==="逐镜"&&videoType==="别景实机")videoType=movies[0]
  }
  mode=next
  if(index>=groups().length)index=0
  for(const btn of document.querySelectorAll('[data-mode]'))btn.setAttribute('aria-pressed',String(btn.dataset.mode===mode))
  by("gallery").hidden=mode==="实测";by("record").hidden=mode!=="实测"
  by("still").hidden=mode==="成片";film.hidden=mode!=="成片"
  by("frames").hidden=mode!=="成片"
  by("motion").hidden=mode!=="成片"
  if(mode!=="成片"&&film.hasAttribute("src")){
    stopWatch();sourceNumber++;film.onerror=null;film.onloadedmetadata=null;film.removeAttribute('src');film.load()
  }
  if(mode==="实测"){markURL();return}
  drawStrip()
  if(mode==="成片"){
    loadFilm(((hashFrame||shots[index].first)-1+.25)/book.rate,false)
    hashFrame=null
  }
  else moveTo(index)
}
function wide(){
  const v=document.body.classList.toggle("wide")
  by("wide").textContent=v?"还原":"放大"
  scrollTo(0,0)
}
document.querySelectorAll('[data-mode]').forEach(btn=>btn.onclick=()=>{
  if(btn.dataset.mode!==mode)changeMode(btn.dataset.mode)
})
by("back").onclick=()=>moveTo(index-1);by("next").onclick=()=>moveTo(index+1)
by("wide").onclick=wide
by("slider").oninput=e=>{
  by("frame").style.setProperty("--pos",e.target.value+"%")
  e.target.setAttribute("aria-valuetext","左侧 "+Math.round(e.target.value)+"%")
}
film.addEventListener("timeupdate",()=>{
  if(mode!=="成片"||loading||film.seeking)return
  if(film.paused||!film.requestVideoFrameCallback)setCount(film.currentTime)
})
document.addEventListener("keydown",e=>{
  if(by("detailsView").open||by("walkView").open)return
  if(e.key==='Escape'&&document.body.classList.contains("wide")){wide();return}
  if(e.target.matches("input:not([type=range]),select")||mode==="实测"||e.ctrlKey||e.altKey||e.metaKey)return
  if(mode==="成片"&&!compareType&&e.code==="Space"&&!e.target.matches("input,video,button,summary,a,[contenteditable]")){
    e.preventDefault()
    if(e.repeat)return
    if(loading)resumePlayback=!resumePlayback
    else if(film.paused)film.play().catch(()=>{})
    else film.pause()
    return
  }
  if(mode==="成片"&&(e.key===","||e.key==="."||e.key==="，"||e.key==="。")){
    e.preventDefault();goFrame(presented+(e.key===","||e.key==="，"?-1:1));return
  }
  if(e.target.matches("input,video,canvas"))return
  if(e.key==="ArrowRight"||e.key==="ArrowLeft"){e.preventDefault();moveTo(index+(e.key==="ArrowRight"?1:-1))}
})
window.addEventListener("hashchange",readURL)
readURL()
