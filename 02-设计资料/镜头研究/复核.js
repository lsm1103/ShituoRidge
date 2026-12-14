'use strict';
(() => {
  const el = id => document.getElementById(id);
  const {parts,n,fields,measure} = reviewData;
  const packed = new DataView(Uint8Array.from(atob(measure), c => c.charCodeAt(0)).buffer);
  const film = el('film'), fps = 60;
  const frameAt = i => Math.max(0,Math.min(n - 1, Math.round(i)));
  const fmt = i => String(Math.floor(i / 3600)).padStart(2, '0') + ':' + ((i % 3600) / fps).toFixed(3).padStart(6, '0');
  const val = (i, k) => packed.getUint8(i * 15 + k);
  const num = (i, k) => packed.getUint16(i * 15 + k, true);
  const flat = num => num == null ? '—' : num.toFixed(1);
  const speed = i => num(i,13) === 65535 ? null : num(i,13) / 100;
  const t = (id,v) => {el(id).textContent = v;};
  const buttons = [];
  const picks = [750,1620,2112,2520,3090,6264,7416,7770,7890,9300,12108,16170];
  let zoom = false, chosen='精选', following=0, cur = -1, part = -1, first = 0, last=n;
  let target = /^#\d+$/.test(location.hash) ? frameAt(Number(location.hash.slice(1))) : 3090;
  const assign = (node, title, action) => {
    const b = document.createElement('button');
    b.textContent = title;
    b.addEventListener('click',action);
    node.append(b);
    return b;
  };
  function message() {
    t('warn','浏览器暂时无法播放原片。请检查同目录里的影片，或在支持 4K 视频的浏览器里打开。测量和笔记仍可查看。');
  }
  function selectPart(j) {
    part = j;
    const m = parts[part], s = m.stats;
    t('number',m.kind + '　/　' + String(j+1).padStart(2,'0') + ' · ' + parts.length);
    t('span',fmt(m.start) + ' – ' + fmt(m.end));
    t('lens',m.lens === '—' ? '不估焦距' : '试拍 ' + m.lens + ' 毫米');
    t('title',m.name);
    ['space','camera','light','brief'].forEach((id,l) => t(id,m.notes[l]));
    el('prevPart').disabled = !j;
    el('nextPart').disabled = j === parts.length - 1;
    const extent = [s.low,s.mid,s.high].map(Math.round).join(' / ');
    const flow = s.speed50 == null ? '特征不足，未估速度。' : '速度中位数为每秒 ' + flat(s.speed50) + '% 画宽，可跟踪帧占 ' + flat(s.valid) + '%。';
    t('statistics','共 ' + (m.end-m.start) + ' 帧，约 ' + ((m.end-m.start)/fps).toFixed(2) + ' 秒。三档亮度中位数为 ' + extent + '，暗区约 ' + flat(s.dark) + '%，亮区约 ' + flat(s.light) + '%。' + flow);
    const tracked = new Map();
    for (const a of fields) {
      const k = Math.round(+a[0] * fps);
      if (k < m.start || k >= m.end || !a[12]) continue;
      if (!tracked.has(k)) tracked.set(k, []);
      tracked.get(k).push(a[3] + ' ' + Number(a[12]).toFixed(2) + '%');
    }
    const par = el('parallax'); par.replaceChildren();
    tracked.forEach((values,k) => {
      const h = assign(par,'局部速度　' + values.join('　') + '　↗',() => seek(k));
      h.title='单位为每秒画面宽度的百分比，点击跳到测量起点';
    });
    el('changeLabel').parentElement.hidden = !m.changes.length;
    t('changeLabel','强变化帧 · ' + m.changes.length + ' 处');
    el('jumps').replaceChildren();
    m.changes.forEach(i => assign(el('jumps'),fmt(i),() => seek(i)));
    buttons.forEach((b,l) => b.setAttribute('aria-current',String(l===j)));
    draw();
  }
  function update(i) {
    i = frameAt(i);
    if (!Number.isFinite(i) || i===cur) return;
    cur = i;
    if (part<0 || i<parts[part].start || i>=parts[part].end) selectPart(parts.findIndex(q => i<q.end));
    el('back').disabled = !i;
    el('next').disabled = i === n-1;
    el('seek').value = i;
    if (document.activeElement !== el('frame')) el('frame').value=i;
    t('time',fmt(i));
    t('levels',[1,2,3].map(k=>val(i,k)).join(' / '));
    t('areas',(num(i,9)/100).toFixed(1) + '% / ' + (num(i,11)/100).toFixed(1)+'%');
    const rgb = [4,5,6].map(k=>val(i,k));
    el('chip').style.backgroundColor='rgb(' + rgb.join(',') + ')';
    t('rgb',rgb.join(' / '));
    t('speed',speed(i)==null?'—':flat(speed(i))+'% 宽');
    t('inliers',val(i,7)+'%');
    el('marker').style.left=(i-first)/Math.max(1,last-first)*100+'%';
  }
  function seek(i) {
    if (!Number.isFinite(i)) return;
    film.pause();
    target=frameAt(i);
    update(target);
    if (film.readyState > 0 && !film.error) film.currentTime = (target + .3) / fps;
  }
  function play() {
    if (film.error) return message();
    if (!film.paused) {film.pause();return;}
    if (cur >= n-1) seek(0);
    film.play().catch(err => {if(err.name!=='AbortError') message();});
  }
  function live() {
    if (film.paused) return;
    if (typeof film.requestVideoFrameCallback === 'function') {
      following=film.requestVideoFrameCallback((_,info) => {if(film.paused) return; update(info.mediaTime*fps); live();});
    } else {
      following=requestAnimationFrame(() => {if(film.paused) return; update(Math.floor(film.currentTime*fps));live();});
    }
  }
  film.addEventListener('loadedmetadata',()=>seek(target),{once:true});
  film.addEventListener('error',message);
  film.addEventListener('play',()=>{t('toggle','暂停');live();});
  film.addEventListener('pause',()=>{
    if (typeof film.cancelVideoFrameCallback==='function') film.cancelVideoFrameCallback(following);
    else cancelAnimationFrame(following);
    t('toggle','播放');
  });
  film.addEventListener('seeked',()=>{if(film.paused && !film.seeking) update(Math.floor(film.currentTime*fps+.0001));});
  film.addEventListener('ended',()=>update(n-1));
  film.addEventListener('ratechange',()=>{if([.25,.5,1].includes(film.playbackRate)) el('rate').value=String(film.playbackRate).replace(/^0\./,'.');});
  el('back').onclick=()=>seek(cur-1);
  el('next').onclick=()=>seek(cur+1);
  el('toggle').onclick=play;
  el('rate').onchange=e=>{film.playbackRate=+e.target.value;};
  el('seek').oninput=e=>seek(+e.target.value);
  el('frame').onchange=e=>{seek(Number(e.target.value));e.target.value=cur;};
  el('frame').onkeydown=e=>{if(e.key==='Enter') e.target.blur();};
  el('prevPart').onclick=()=>seek(parts[Math.max(0,part-1)].key);
  el('nextPart').onclick=()=>seek(parts[Math.min(parts.length-1,part+1)].key);
  el('key').onclick=()=>seek(parts[part].key);
  el('head').onclick=()=>seek(parts[part].start);
  document.addEventListener('keydown',e=>{
    if (/INPUT|SELECT|VIDEO|TEXTAREA/.test(e.target.tagName)||e.ctrlKey||e.metaKey||e.altKey) return;
    if (e.code==='Space'&&e.target.tagName!=='BUTTON') {e.preventDefault();play();}
    if (e.key==='ArrowLeft'||e.key==='ArrowRight') {e.preventDefault();seek(cur + (e.shiftKey?fps:1) * (e.key==='ArrowLeft'?-1:1));}
  });
  function display(k) {
    chosen=k;
    [...el('filters').children].forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.kind===chosen)));
    buttons.forEach((b,l)=>{const m=parts[l];b.style.display = (chosen==='全部'||chosen===m.kind||(chosen==='精选'&&picks.includes(m.key)))?'grid':'none';});
  }
  for(const k of ['精选','全部','山岭','洞窟','木构','水岸','人物','运动','转场']) {
    const b=assign(el('filters'),k,()=>display(k)); b.dataset.kind=k;
  }
  parts.forEach(m=>{
    const b=assign(el('list'),'',()=>{seek(m.key);el('viewer').scrollIntoView({block:'start'});});
    const time=document.createElement('span'),label=document.createElement('b'),tag=document.createElement('i');
    time.textContent=fmt(m.key).slice(0,7);label.textContent=m.name;tag.textContent=m.kind;
    b.append(time,label,tag);
    buttons.push(b);
  });
  function draw() {
    if (part<0) return;
    const m=parts[part];
    first=zoom?m.start:0;last=zoom?m.end:n;
    t('start',fmt(first));t('end',fmt(last));
    el('marker').style.left=(cur-first)/(last-first)*100+'%';
    const c=el('trend'),w=c.clientWidth,h=c.clientHeight,r=window.devicePixelRatio||1;
    c.width=Math.max(1,Math.round(w*r));c.height=Math.max(1,Math.round(h*r));
    if(!w || !h) return;
    const g=c.getContext('2d');g.scale(r,r);
    g.fillStyle='#28342b';
    if(!zoom)g.fillRect(w*m.start/n,0,Math.max(1,w*(m.end-m.start)/n),h);
    g.fillStyle='#354239';
    for(let k=1;k<4;k++)g.fillRect(0,Math.round(h*k/4),w,.6);
    const line = (col,get,max) => {
      g.strokeStyle=col;g.lineWidth=1.3;g.beginPath();let on=false;
      for(let u=0;u<w;u++){
        let sum=0,count=0;
        const a=Math.floor(first+u*(last-first)/w),b=Math.min(last,Math.max(a+1,Math.floor(first+(u+1)*(last-first)/w)));
        for(let i=a;i<b;i++){const m=get(i);if(m!=null){sum+=m;count++;}}
        if(!count){on=false;continue;}
        const v=h-2-Math.min(1,sum/count/max)*(h-4);
        if(on)g.lineTo(u,v);else g.moveTo(u,v);
        on=true;
      }
      g.stroke();
    };
    line('#9acdbf',speed,40);line('#eac08a',i=>val(i,0),255);
  }
  function chart(mode){zoom=mode;el('all').setAttribute('aria-pressed',String(!mode));el('zoom').setAttribute('aria-pressed',String(mode));draw();}
  el('all').onclick=()=>chart(false);el('zoom').onclick=()=>chart(true);
  const point=e=>{const box=el('plot').getBoundingClientRect();return Math.min(last-1,Math.max(first,Math.floor(first+(e.clientX-box.left)/box.width*(last-first))));};
  el('plot').onclick=e=>seek(point(e));
  el('plot').onpointermove=e=>{const i=point(e);t('hover',fmt(i)+'　均亮 '+val(i,0)+'　速度 '+(speed(i)==null?'—':flat(speed(i))+'%'));};
  el('plot').onpointerleave=()=>t('hover','点击曲线定位');
  window.addEventListener('resize',draw);
  display(chosen);seek(target);
  if(film.error)message();
})();
