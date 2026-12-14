'use strict'
// 仅在读图窗口取样，不改原文件。两幅图在同一画幅比例下显示同一个矩形。
;(()=>{
  const dialog=by("detailsView"), overview=by("detailMap"), area=by("detailRect")
  const panes=[by("detailLeft"),by("detailRight")]
  const magnifiers=[...dialog.querySelectorAll("[data-mag]")]
  const targets={
    主镜:[
      [30,56,"幡角与麻绳"],[69,48,"檐灯与格窗"],[50,44,"亭柱与桥板"],[53,55,"檐下木作"],
      [64,59,"茶案与灯"],[76,50,"门扇与铜环"],[42,63,"桥灯与护栏"],[51,44,"灯桥尽头"],
      [50,43,"钟腹纹样"],[52,54,"悬楼窗纸"],[20,61,"檐下摊位"],[49,51,"水轮辐条"],
      [68,55,"船头与灯火"],[48,40,"桥上的瓦檐"]
    ],
    别景:[
      [24,77,"盘根与石缝"],[48,39,"亭脊与瀑布"],[52,57,"栈桥斜撑"],[58,35,"松枝与远山"],
      [49,26,"壶口热气"],[60,52,"狮口与铜环"],[56,60,"桥板下缘"],[42,42,"悬钟与横梁"],
      [53,69,"水波与倒影"],[49,50,"钟唇与卷纹"],[26,59,"鱼市与湿石"],[79,54,"叶板与水帘"],
      [49,52,"桥洞外的渡船"],[52,68,"渡船与跳板"]
    ]
  }
  let u=.5,v=.5,zoom=4,dx=.25,dy=.25,request=0,drag=null
  const limit=(t,a,b)=>Math.max(a,Math.min(t,b))
  const footage=()=>mode==="成片"
  const size=s=>s.tagName==="VIDEO"?[s.videoWidth,s.videoHeight]:[s.naturalWidth,s.naturalHeight]
  function target(){
    if(mode==="沿路"||(footage()&&(compareType==="别景实机"||sideFilm())))return [50,50,"画面中央"]
    return targets[mode==="别景"?"别景":"主镜"][index]
  }
  function home(){
    const [x,y]=target()
    u=x/100;v=y/100
    schedule()
  }
  function step(n){
    if(footage()&&!loading)goFrame(presented+n)
    schedule()
  }
  function ready(s){
    if(!footage())return s.complete&&s.naturalWidth
    const f=Math.min(book.total,1+Math.floor(s.currentTime*book.rate+.0001))
    return !loading&&!s.seeking&&s.readyState>=2&&f===presented
  }
  function hint(message){
    const status=by("detailState")
    status.hidden=!message
    status.textContent=message||""
    by("detailPair").style.visibility=message?"hidden":"visible"
    by("detailOverview").style.visibility=message?"hidden":"visible"
  }
  function draw(){
    request=0
    if(!dialog.open)return
    const images=footage()?[mirror,film]:[by("left"),by("right")]
    by("detailTitle").textContent=by("name").textContent+"　·　"+target()[2]
    if(footage()){
      by("detailCount").textContent="第 "+presented+" 帧"
      by("detailPrev").disabled=presented<=1||loading
      by("detailNext").disabled=presented>=book.total||loading
    }
    if(!by("error").hidden){hint("画面未加载，请返回全景检查片源。");return}
    if(!images.every(ready)){hint(footage()?"正在对齐两帧":"正在读取原图");return}
    const w=panes[0].clientWidth,h=panes[0].clientHeight
    if(!w||!h)return
    dx=1/zoom;dy=dx*16*h/(9*w)
    if(dy>1){dx/=dy;dy=1}
    u=limit(u,dx/2,1-dx/2);v=limit(v,dy/2,1-dy/2)
    const x=u-dx/2,y=v-dy/2
    // 来自两个引擎或两个阶段的源图像素数可能不同，始终以各自的原幅取样。
    const ratio=Math.min(window.devicePixelRatio||1,2)
    images.forEach((source,i)=>{
      const canvas=panes[i],view=canvas.getContext("2d",{alpha:false})
      const [W,H]=size(source)
      const sx=Math.round(x*W),sy=Math.round(y*H)
      const sw=Math.min(W-sx,Math.round(dx*W)),sh=Math.min(H-sy,Math.round(dy*H))
      if(canvas.width!==Math.round(w*ratio))canvas.width=Math.round(w*ratio)
      if(canvas.height!==Math.round(h*ratio))canvas.height=Math.round(h*ratio)
      view.drawImage(source,sx,sy,sw,sh,0,0,canvas.width,canvas.height)
      const name=by(i?"rightLabel":"leftLabel").textContent
      const caption=name+"　"+sw+" × "+sh
      if(canvas.nextElementSibling.textContent!==caption)canvas.nextElementSibling.textContent=caption
      canvas.setAttribute("aria-label",caption)
    })
    overview.getContext("2d").drawImage(images[1],0,0,overview.width,overview.height)
    const pct=t=>100*t+"%"
    Object.assign(area.style,{left:pct(x),top:pct(y),width:pct(dx),height:pct(dy)})
    area.setAttribute("title","右图中心 "+Math.round(u*100)+"%，"+Math.round(v*100)+"%")
    for(const b of magnifiers)b.setAttribute("aria-pressed",String(+b.dataset.mag===zoom))
    hint()
  }
  function schedule(){
    if(dialog.open&&!request)request=requestAnimationFrame(draw)
  }
  function open(){
    if(by("inspect").hidden||dialog.open)return
    by("detailStep").hidden=!footage()
    const different=mode==="沿路"||(footage()?sideFilm()||compareType==="别景实机":[left,right].includes("定景"))
    by("detailAdvice").textContent="点小图选位置，或拖动任一大图。方向键微调。标注为原图取样宽高。"+(different?"两侧构图有别，选区按相对位置对应。":"")
    zoom=4
    dialog.showModal()
    home()
  }
  function move(e){
    if(!drag||drag.id!==e.pointerId)return
    const {x,y,startX,startY,w,h,nav}=drag
    if(nav){
      u=(e.clientX-x)/w;v=(e.clientY-y)/h
    }else{
      u=startX-(e.clientX-x)*dx/w
      v=startY-(e.clientY-y)*dy/h
    }
    schedule()
  }
  for(const canvas of [...panes,overview]){
    canvas.addEventListener("pointerdown",e=>{
      if(drag||!e.isPrimary||e.button!==0)return
      const nav=canvas===overview,r=canvas.getBoundingClientRect()
      drag={id:e.pointerId,startX:u,startY:v,x:nav?r.left:e.clientX,y:nav?r.top:e.clientY,w:r.width,h:r.height,nav}
      canvas.setPointerCapture(e.pointerId)
      move(e)
    })
    canvas.addEventListener("pointermove",move)
    canvas.addEventListener("lostpointercapture",e=>{if(drag?.id===e.pointerId)drag=null})
  }
  for(const button of magnifiers)button.onclick=()=>{zoom=+button.dataset.mag;schedule()}
  dialog.addEventListener("keydown",e=>{
    if(e.ctrlKey||e.metaKey||e.altKey)return
    const amount=e.shiftKey ? .25 : .035
    if(e.key==="ArrowLeft")u-=dx*amount
    else if(e.key==="ArrowRight")u+=dx*amount
    else if(e.key==="ArrowUp")v-=dy*amount
    else if(e.key==="ArrowDown")v+=dy*amount
    else if(footage()&&[",","，",".","。"].includes(e.key))step([",","，"].includes(e.key)?-1:1)
    else return
    e.preventDefault();schedule()
  })
  by("detailReset").onclick=home
  by("inspect").onclick=open
  by("detailClose").onclick=()=>dialog.close()
  by("detailPrev").onclick=()=>step(-1)
  by("detailNext").onclick=()=>step(1)
  dialog.addEventListener("close",()=>{
    drag=null
    for(const c of panes){c.width=1;c.height=1}
  })
  window.addEventListener("hashchange",()=>{if(dialog.open)dialog.close()})
  for(const source of [film,mirror,by("left"),by("right")])
    for(const event of ["load","loadeddata","seeked","error"])source.addEventListener(event,schedule)
  new ResizeObserver(schedule).observe(panes[0])
})()
