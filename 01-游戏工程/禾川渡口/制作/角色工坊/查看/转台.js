"use strict";
// 顶点、指节和衣装直接来自同名角色文件。矩阵每一行对应一根骨骼。
class 转台{
 constructor(cv,onframe){
  this.cv=cv;this.onframe=onframe;this.yaw=26;this.pitch=3;this.zoom=1;this.pose=1;this.wear=1;
  this.dpr=1.6;this.drag=null;this.playing=false;this.tick=0;this.h=2;this.goal=[0,.94,0];this.offset=[0,0];
  this.connect();
  this.resize=new ResizeObserver(()=>this.draw());this.resize.observe(cv)
 }
 connect(){
  let c=this.cv;
  c.oncontextmenu=e=>e.preventDefault();
  c.onpointerdown=e=>{
   c.setPointerCapture(e.pointerId);this.drag={id:e.pointerId,x:e.clientX,y:e.clientY,pan:e.shiftKey||e.button>0};c.classList.add("drag")
  };
  c.onpointermove=e=>{
   let p=this.drag;if(!p||p.id!==e.pointerId)return;
   let dx=e.clientX-p.x,dy=e.clientY-p.y;
   if(p.pan){this.offset[0]+=dx*2/c.clientWidth;this.offset[1]-=dy*2/c.clientHeight}
   else {this.yaw+=dx*.47;this.pitch=Math.min(83,Math.max(-72,this.pitch+dy*.38))}
   p.x=e.clientX;p.y=e.clientY;this.draw()
  };
  c.onpointercancel=c.onlostpointercapture=c.onpointerup=()=>{this.drag=null;c.classList.remove("drag")};
  c.addEventListener('wheel',e=>{e.preventDefault();this.mag(Math.exp(-.00138*e.deltaY))},{passive:false});
  c.ondblclick=()=>this.focus('全身');
  c.onkeydown=e=>{
   if(!['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Home',' '].includes(e.key))return;
   e.preventDefault();e.stopPropagation();
   if(e.key==='Home')this.focus('全身');
   if(e.key===' ')this.play(!this.playing);
   if(e.key==='ArrowLeft'||e.key==='ArrowRight')this.yaw+=e.key==='ArrowLeft'?-12:12;
   if(e.key==='ArrowUp'||e.key==='ArrowDown')this.mag(e.key==='ArrowUp'?1.17:1/1.17);
   this.draw()
  }
 }
 mag(v){this.zoom=Math.min(8,Math.max(.55,this.zoom*v));this.draw()}
 init(){
  let gl=this.cv.getContext('webgl2',{antialias:true,alpha:true,preserveDrawingBuffer:true,premultipliedAlpha:false});
  if(!gl)throw Error('浏览器没有开启三维加速');
  this.gl=gl;
  const compile=(type,src)=>{
   const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
   return s
  };
  let v=compile(gl.VERTEX_SHADER,`#version 300 es
  precision highp float;
  layout(location=0) in vec3 P;
  layout(location=1) in vec3 N;
  layout(location=2) in vec4 C;
  layout(location=3) in vec4 J;
  layout(location=4) in vec4 W;
  layout(location=5) in vec3 D0;
  layout(location=6) in vec3 D1;
  layout(location=7) in vec3 D2;
  layout(location=8) in vec3 D3;
  layout(location=9) in vec3 fist;
  uniform vec4 blend;
  uniform float isBell;
  uniform highp sampler2D joints;
  uniform vec2 yaw,pitch,shift,scale;
  uniform vec3 pivot;
  out vec3 normal,albedo,pt;
  flat out highp int matId;
  vec3 view(vec3 p){
    float d=dot(yaw,p.xz);
    return vec3(-yaw.y*p.x+yaw.x*p.z,p.y*pitch.y-d*pitch.x,p.y*pitch.x+d*pitch.y);
  }
  void main(){
    vec3 rest=P/9900.+(D0*blend.x+D1*blend.y+D2*blend.z+D3*blend.w)/75000.;
    vec3 b=mix(N,fist,blend.y*isBell);
    vec4 o=vec4(rest,1.);
    vec4 a=vec4(0.),r=vec4(0.),h=vec4(0.);
    for(int i=0;i<4;i++){
      float w=W[i];if(w<.0001)continue;
      int j=int(J[i]+.1);
      a+=texelFetch(joints,ivec2(0,j),0)*w;
      r+=texelFetch(joints,ivec2(1,j),0)*w;
      h+=texelFetch(joints,ivec2(2,j),0)*w;
    }
    float factor=max(.0001,dot(vec4(1.),W));
    vec3 pos=vec3(dot(o,a),dot(o,r),dot(o,h))/factor;
    vec3 n=vec3(dot(b,a.xyz),dot(b,r.xyz),dot(b,h.xyz));
    pt=pos.xzy;
    vec3 viewPos=view(pt-pivot);
    normal=view(n.xzy);
    albedo=C.rgb/255.;
    matId=int(C.a+.1);
    gl_Position=vec4(viewPos.xy*scale+shift,-.28*viewPos.z,1.);
  }`);
  let f=compile(gl.FRAGMENT_SHADER,`#version 300 es
  precision highp float;
  in vec3 normal,albedo,pt;
  flat in highp int matId;
  out vec4 color;
  float spec(vec3 n,vec3 h,float a){return pow(max(.0,dot(n,normalize(h))),a);}
  float hash(vec3 p){
    p=fract(p*vec3(.137,.23,.198));p+=dot(p,p.zxy+18.96);
    return fract((p.x+p.z)*p.y);
  }
  void main(){
    vec3 n=normalize(normal+vec3(.00001));
    if(n.z<0.)n=-n;
    vec3 warm=normalize(vec3(-.71,.85,.61)),cool=normalize(vec3(.69,.15,.55));
    vec3 E=vec3(0,0,1);
    float edge=pow(1.-max(n.z,.0),2.83);
    float sun=clamp(dot(warm,n)*.86+.17,.0,1.);
    float side=clamp(dot(cool,n),.0,1.);
    float rim=max(.0,dot(n,normalize(vec3(.41,.56,-.38))));
    vec3 sky=vec3(.194,.204,.235)+n.y*vec3(.073,.087,.109);
    vec3 base=pow(max(albedo,vec3(.002)),vec3(2.2));
    float grain=hash(floor(pt*740.))-.5;
    if(matId==1)base*=.98+.19*grain+.045*sin(pt.y*1873.);
    if(matId==2)base*=.943+.156*grain;
    vec3 l=sky+vec3(1.056,.879,.735)*sun+vec3(.185,.232,.307)*side;
    vec3 c=base*l;
    vec3 glint=vec3(.95,.83,.72);
    if(matId==3){
      c+=base*vec3(.168,.076,.037)*max(.0,-dot(n,warm));
      c+=.048*glint*spec(n,warm+E,37.);
    }else if(matId==5){
      c=c*.74+base*vec3(1.55,1.32,1.01)*(spec(n,E+warm,23.)+.33*spec(n,E+cool,52.))+.151*glint*edge;
    }else if(matId==4)c+=.47*glint*spec(n,E+warm,80.)+.079*edge;
    else if(matId==6)c=base*2.75;
    else if(matId==2)c+=.019*glint*spec(n,E+warm,17.);
    else c+=vec3(.016,.013,.011)*edge;
    c+=vec3(1.,.735,.51)*rim*rim*(.19+.46*edge);
    c*=.78+.22*smoothstep(0.,.33,pt.y);
    c=c/(.887+.32*c);
    color=vec4(pow(max(c,vec3(0)),vec3(.4545)),1.);
  }`);
  let program=this.program=gl.createProgram();
  gl.attachShader(program,v);gl.attachShader(program,f);gl.linkProgram(program);gl.useProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.deleteShader(v);gl.deleteShader(f);
  this.U={};
  for(let name of ['joints','blend','isBell','pivot','yaw','pitch','shift','scale'])this.U[name]=gl.getUniformLocation(program,name);
  gl.uniform1i(this.U.joints,0);gl.enable(gl.DEPTH_TEST);gl.clearColor(0,0,0,0)
 }
 drop(){
  this.play(false);this.meta=null;
  if(this.gl){
   for(const b of (this.buffers||[]))this.gl.deleteBuffer(b);
   if(this.tex)this.gl.deleteTexture(this.tex);
   this.gl.clear(this.gl.COLOR_BUFFER_BIT|this.gl.DEPTH_BUFFER_BIT)
  }
  this.buffers=[];this.tex=null;this.mats=null
 }
 async load(meta,str,cancel){
  if(!this.gl)this.init();
  this.drop();
  let bin=Uint8Array.from(atob(str),s=>s.charCodeAt(0));
  let stream=new Blob([bin]).stream().pipeThrough(new DecompressionStream('deflate'));
  let raw=await new Response(stream).arrayBuffer();
  if(cancel())return;
  let pos=0,gl=this.gl,n=meta.v;
  function read(T,count){
   let start=pos;pos+=T.BYTES_PER_ELEMENT*count;
   return start%T.BYTES_PER_ELEMENT?new T(raw.slice(start,pos)):new T(raw,start,count)
  }
  function column(T,count){
   let data=read(T,count*n),out=new T(n*count);
   for(let j=0;j<count;j++)for(let i=0;i<n;i++)out[count*i+j]=data[n*j+i];
   return out
  }
  const buffer=(arr,target=gl.ARRAY_BUFFER)=>{
   let b=gl.createBuffer();this.buffers.push(b);gl.bindBuffer(target,b);gl.bufferData(target,arr,gl.STATIC_DRAW)
  };
  const attr=(id,data,count,type,normalized=false,stride=0,off=0)=>{
   if(data)buffer(data);
   gl.enableVertexAttribArray(id);
   gl.vertexAttribPointer(id,count,type,normalized,stride,off)
  };
  attr(0,column(Int16Array,3),3,gl.SHORT);
  attr(1,column(Int8Array,3),3,gl.BYTE,true);
  attr(2,column(Uint8Array,4),4,gl.UNSIGNED_BYTE);
  attr(3,column(Uint8Array,4),4,gl.UNSIGNED_BYTE);
  attr(4,column(Uint8Array,4),4,gl.UNSIGNED_BYTE,true);
  for(let i=5;i<=9;i++){gl.disableVertexAttribArray(i);gl.vertexAttrib3f(i,0,0,0)}
  if(meta.shapes){
   let d=column(Int16Array,3*meta.shapes);
   for(let i=0;i<meta.shapes;i++)attr(i+5,i?null:d,3,gl.SHORT,false,meta.shapes*6,6*i)
  }
  if(meta.idx===0)attr(9,column(Int8Array,3),3,gl.BYTE,true);
  const len=meta.n.reduce((s,n)=>s+n,0),faces=read(Int32Array,len);
  this.starts=[];
  for(let j=0,i=0;j<meta.n.length;j++){
   this.starts[j]=i*4;
   let k=0;for(let end=i+meta.n[j];i<end;i++){k+=faces[i];faces[i]=k}
  }
  buffer(faces,gl.ELEMENT_ARRAY_BUFFER);
  const sz=meta.bones*12;
  this.mats=read(Float32Array,sz*meta.ms);this.curves=read(Float32Array,meta.shapes*meta.ms);
  if(pos!==raw.byteLength)throw Error('数据没有完整读入');
  this.temp=new Float32Array(sz);this.weights=new Float32Array(4);
  this.tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,this.tex);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,3,meta.bones,0,gl.RGBA,gl.FLOAT,null);
  gl.uniform1f(this.U.isBell,meta.idx===0?1:0);
  if(meta.palms&&meta.palms.length!==meta.ms)throw Error('掌心轨迹与动作长度不一致');
  this.wear=1;this.meta=meta;this.range=[1,meta.clips[1]?meta.clips[1][1]-1:meta.frames];
  this.pose=1;this.focus('全身');this.onframe(1,false);
  if(gl.getError()!==gl.NO_ERROR)throw Error('设备未能绘制转台')
 }
 focus(where){
  this.currentAim=where;
  let k=this.meta?.idx||0;
  this.zoom=1;this.offset=[0,0];this.yaw=where==='背面'?180:where==='侧面'?90:where==='正面'?0:where==='手部'?16:25;this.pitch=4;
  let high=[2.04,1.84,1.79,1.815,1.86,1.84,1.895,1.85,1.821,1.874,1.872,2.122,2.03,1.964,2.083,2.14,1.876,1.98][k]||1.96;
  this.goal=[0,high*.494,.019];this.h=high*1.118;
  if(where==='面部'){
   const face={0:[1.706,.114,.794],2:[1.395,.296,.861],9:[1.666,.117,.694],10:[1.61,.113,.705],11:[1.802,.101,.842],12:[1.592,.149,.898],13:[1.564,.243,.982],14:[1.613,.062,.935],15:[1.625,.117,.721],17:[1.683,.135,.821]}[k]||[1.612,.09,.618];
   this.goal=[0,face[0],face[1]];this.h=face[2]
  }
  if(where==='脚部'){
   this.goal=[0,.325,.054];this.h=.827;this.pitch=11;this.yaw=34
  }
  if(where==='左手'||where==='右手'){
   this.h=.394;this.pitch=8;this.yaw=where==='左手'?-38:38
  }
  if(where==='手部'){
   const prop={2:[.04,.94,.309],3:[.319,.83,.303],4:[0,1.113,.313],5:[0,1.015,.311],6:[.222,1.204,.384],7:[0,1.094,.342],8:[.263,.816,.329],9:[0,1.174,.411],10:[.066,.905,.231],11:[.312,.853,.36],12:[.168,1.148,.459],13:[0,1.146,.471],14:[.185,1.168,.448],15:[.284,1.091,.357],16:[.312,.785,.365],17:[.136,1.152,.371]};
   this.goal=prop[k]||[.214,1.03,.238];this.h=k<2?.568:.793;this.pitch=9
  }
  this.draw()
 }
 seek(frame){
  this.pose=Math.max(this.range[0],Math.min(this.range[1],frame));this.draw();this.onframe(Math.round(this.pose),this.playing)
 }
 play(on){
  this.playing=on;cancelAnimationFrame(this.tick);if(!this.meta)return;
  this.onframe(Math.round(this.pose),on);if(!on)return;
  let prev=performance.now();
  const loop=t=>{
   if(!this.playing)return;
   let f=this.pose+Math.min(100,t-prev)*.03;prev=t;
   if(f>this.range[1])f=this.range[0];
   this.seek(f);this.tick=requestAnimationFrame(loop)
  };
  this.tick=requestAnimationFrame(loop)
 }
 draw(){
  let m=this.meta,cv=this.cv,g=this.gl;
  if(!m||!cv.clientWidth||!cv.clientHeight||!g)return;
  const dpr=Math.min(this.dpr,window.devicePixelRatio||1.25);
  let w=Math.round(cv.clientWidth*dpr),h=Math.round(cv.clientHeight*dpr);
  if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
  g.viewport(0,0,w,h);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
  let f=(this.pose-1)/m.step;
  let i=Math.min(m.ms-1,Math.floor(f)),j=Math.min(m.ms-1,i+1),a=f-i,step=m.bones*12;
  if(m.step===1&&i+1===this.range[1])a=0;
  for(let x=0;x<step;x++)this.temp[x]=(1-a)*this.mats[i*step+x]+a*this.mats[j*step+x];
  for(let x=0;x<m.shapes;x++)this.weights[x]=(1-a)*this.curves[i*m.shapes+x]+a*this.curves[j*m.shapes+x];
  g.texSubImage2D(g.TEXTURE_2D,0,0,0,3,m.bones,g.RGBA,g.FLOAT,this.temp);
  const U=this.U;
  g.uniform4fv(U.blend,this.weights);
  let rad=this.yaw*Math.PI/180,el=this.pitch*Math.PI/180;
  let zoom=2*this.zoom/this.h*Math.min(1,w/(h*.636));
  g.uniform2f(U.scale,zoom*h/w,zoom);g.uniform2f(U.yaw,Math.sin(rad),Math.cos(rad));g.uniform2f(U.pitch,Math.sin(el),Math.cos(el));
  let pivot=this.goal;
  if(m.palms&&['手部','左手','右手'].includes(this.currentAim)){
   let palm=side=>{
    if(side===1&&m.idx===3&&this.wear===2&&m.palms[i][2])side=2;
    return m.palms[i][side].map((q,k)=>q*(1-a)+m.palms[j][side][k]*a);
   };
   if(this.currentAim==='左手'||this.currentAim==='右手')pivot=palm(this.currentAim==='左手'?0:1);
   else if(m.idx<2){
    pivot=palm(m.idx===1&&this.range[0]===1?0:1);
    if(m.idx===0&&this.range[0]===1&&this.pose>16&&this.pose<73)pivot[1]-=.074*Math.min(1,(this.pose-16)/14,(73-this.pose)/14);
   }else{
    const left=palm(0),right=palm(1);
    pivot=m.idx===3?[right[0],right[1]-(this.wear===2?.128:.026),right[2]]:right.map((x,k)=>.66*x+.34*left[k]);
   }
  }
  g.uniform2fv(U.shift,this.offset);g.uniform3fv(U.pivot,pivot);
  g.drawElements(g.TRIANGLES,m.n[0],g.UNSIGNED_INT,0);
  g.drawElements(g.TRIANGLES,m.n[this.wear],g.UNSIGNED_INT,this.starts[this.wear])
 }
}
