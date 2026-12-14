// 俯视图用实际横向、纵深。总览与本镜各自等比，镜头之间不连线。
;(() => {
  "use strict"
  const ink = "#151918", gold = "#e3bf86", bright = "#ffe4ac", jade = "#78b6a3"
  const text = "#d1d6ca", muted = "#a7b3aa", hair = "#37443f"
  const number = n => String(n).padStart(2, "0")
  const mid = shot => Math.floor(shot.points.length / 2)

  function unpack(shot, i) {
    const points = [], d = shot.delta
    let x = 0, z = 0, yaw = 0
    for (let j = 0; j < d.length; j += 3) {
      x += d[j]; z += d[j + 1]; yaw += d[j + 2]
      points.push([x / 1000, z / 1000, yaw * Math.PI / 18000])
    }
    return { ...shot, points, id: i + 1, last: shot.first + points.length - 1 }
  }

  // 同一比例尺作用于两轴，正纵深朝上。点击计算使用未取整的画布坐标。
  function view(x, w, points, margin, verticalSpan) {
    const xs = points.map(p => p[0]), zs = points.map(p => p[1])
    const left = Math.min(...xs), right = Math.max(...xs)
    const near = Math.min(...zs), far = Math.max(...zs)
    const scale = Math.min((w - margin * 2) / Math.max(.1, right - left),
                           verticalSpan / Math.max(.1, far - near))
    const ox = x + w / 2 - (right + left) * scale / 2
    const oy = 137 + (far + near) * scale / 2
    const point = ([u, v]) => [ox + u * scale, oy - v * scale]
    return { x, w, scale, ox, oy, point }
  }

  function label(c, value, x, y, color = text, align = "left", size = 12, weight = 400) {
    c.font = weight + " " + size + 'px "PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif'
    c.fillStyle = color
    c.textAlign = align
    c.textBaseline = "middle"
    c.fillText(value, x, y)
  }

  function line(c, points, color, thickness = 1) {
    c.beginPath()
    for (const [x, y] of points) c.lineTo(x, y)
    c.lineWidth = thickness
    c.strokeStyle = color
    c.stroke()
  }

  function dot(c, x, y, radius, color) {
    c.fillStyle = color
    c.beginPath()
    c.arc(x, y, radius, 0, Math.PI * 2)
    c.fill()
  }

  function arrow(c, [x, y], yaw, r) {
    c.save()
    c.translate(x, y)
    c.rotate(yaw)
    c.beginPath()
    c.moveTo(0, -r)
    c.lineTo(.58*r, .6*r)
    c.lineTo(0, .35*r)
    c.lineTo(-.58*r, .6*r)
    c.closePath()
    c.strokeStyle = ink
    c.lineWidth = 2.3
    c.stroke()
    c.fillStyle = bright
    c.fill()
    c.restore()
  }

  function base(c, box, roads, local) {
    const { x, w, ox, oy, scale, point } = box
    const metres = [.1, .2, .5, 1, 2, 5, 10, 20, 50].find(k => k*scale >= 19) || 50
    const step = metres * scale
    c.save()
    c.beginPath()
    c.rect(x + 6, 32, w - 12, 205)
    c.clip()
    const tick = (origin, min) => origin + Math.ceil((min - origin) / step) * step
    for (let u = tick(ox, x); u < x + w; u += step)
      line(c, [[u, 32], [u, 237]], "#d7e5ce0b")
    for (let v = tick(oy, 32); v < 237; v += step)
      line(c, [[x, v], [x+w, v]], "#d7e5ce0b")
    for (const road of roads) {
      const path = road.map(point)
      line(c, path, "#518c772c", local ? 8 : 5)
      line(c, path, local ? "#72a897" : jade, local ? 2.5 : 2)
    }
    c.restore()
    const u = x + 12
    line(c, [[u, 244], [u, 248], [u+step, 248], [u+step, 244]], muted)
    label(c, metres + " 米", u+step+6, 247, muted, "left", 11)
  }

  // 引线文字按两侧的阅读顺序排开，落点仍为按比例投影的实测机位和地标。
  const labels = [
    [[9, 43], [8, 70], ["松亭", 109], [4, 135], [3, 161], [2, 187], [1, 218]],
    [["钟台", 40], [10, 61], [7, 85], [6, 109], ["茶楼", 133], [5, 157], ["山口", 210]],
    [["盐行", 122], [11, 202], ["街口", 227]],
    [["码头", 48], ["水碓", 84], [13, 113], [12, 146], [14, 173]]
  ]

  function overview(c, box, map, shots, current, buttons) {
    label(c, map.name + " · 俯视示意", 12, 17, text, "left", 13, 500)
    base(c, box, map.roads, false)
    const byId = new Map(shots.map(s => [s.id, s]))
    for (const side of [0, 1]) {
      for (const [key, y] of labels[2*current.place + side]) {
        const shot = byId.get(key)
        const mark = shot ? shot.points[mid(shot)] : map.marks[key]
        const [u, v] = box.point(mark)
        const active = shot === current
        const x = side ? box.w - 21 : 21
        const dx = side ? -1 : 1
        const end = x + dx*(shot ? 12 : 15)
        line(c, [[u, v], [end + dx*7, y], [end, y]], active ? "#d8b677" : "#606c61", .85)
        if (shot) {
          buttons.push({ x, y, shot })
          if (active) {
            c.fillStyle = gold
            c.fillRect(x-11, y-9, 22, 18)
          }
          label(c, number(key), x, y+.4, active ? ink : gold, "center", 12, 600)
        } else {
          dot(c, u, v, 3, ink)
          dot(c, u, v, 1.9, jade)
          label(c, key, x, y, "#9ecab9", "center", 11)
        }
      }
    }
    for (const shot of shots) {
      const path = shot.points.map(box.point)
      line(c, path, ink, 4.6)
      line(c, path, shot === current ? bright : gold, shot === current ? 3.7 : 2.4)
    }
    label(c, "Z ↑    X →", box.w - 11, 247, muted, "right", 11)
  }

  function detail(c, box, map, shot, other) {
    const { x, w, point } = box
    label(c, number(shot.id) + "  " + (other || shot).name, x + 12, 17, gold, "left", 13, 500)
    label(c, other ? "别景" : "局部", x + w - 11, 17, muted, "right", 11)
    base(c, box, map.roads, true)
    const path = shot.points.map(point)
    line(c, path, ink, 5)
    line(c, path, "#b59467", 2.6)
    dot(c, ...path[0], 4, gold)
    dot(c, ...path[0], 2.4, ink)
    dot(c, ...path[path.length - 1], 3.8, gold)
    label(c, other ? "原镜轨迹和别景朝向" : "○ 起  ● 止", x+w-10, 247, muted, "right", 11)
  }

  function key(c, width) {
    const y = 274
    line(c, [[10, 259.5], [width - 10, 259.5]], hair)
    line(c, [[12, y], [26, y]], jade, 2.5)
    label(c, "玩家路线", 32, y, muted)
    line(c, [[95, y], [109, y]], gold, 2.5)
    label(c, "摄影机", 115, y, muted)
    arrow(c, [173, y], Math.PI*.24, 7.7)
    label(c, "朝向", 185, y, muted)
    label(c, width < 380 ? "点轨迹跳帧" : "点镜号选镜 · 点轨迹跳帧", width-11, y, gold, "right", 11)
  }

  window.createShotMap = (container, jump) => {
    const { maps, shots: raw } = window.shotMapData
    const shots = raw.map(unpack)
    const frameCount = shots[shots.length - 1].last
    const host = document.createElement("div")
    host.style.cssText = "position:relative;width:100%;min-width:0;background:" + ink
    const layers = [0, 1].map(i => {
      const canvas = document.createElement("canvas")
      canvas.style.cssText = "display:block;width:100%;" + (i ? "position:absolute;inset:0;cursor:crosshair;touch-action:manipulation" : "pointer-events:none")
      host.appendChild(canvas)
      return canvas.getContext("2d")
    })
    container.replaceChildren(host)
    const [map, overlay] = layers
    const surface = overlay.canvas
    surface.tabIndex = 0
    surface.setAttribute("role", "slider")
    surface.setAttribute("aria-label", "摄影机帧号。方向键逐帧，首尾键跳到当前镜头两端")
    surface.setAttribute("aria-valuemin", 1)
    surface.setAttribute("aria-valuemax", frameCount)
    let other = null, focus = null
    let current, visible, full, zoom, width, ratio, frame = 1
    const height = 290
    const links = new Map()

    function draw() {
      const split = Math.round(width * .503)
      visible = shots.filter(s => s.place === current.place)
      const area = maps[current.place]
      const all = [...area.roads.flat(), ...Object.values(area.marks), ...visible.flatMap(s => s.points)]
      if (focus) all.push(focus)
      full = view(0, split, all, 42, 176)
      zoom = view(split, width-split, focus ? [...current.points, focus] : current.points, 34, 152)
      const buttons = []
      map.clearRect(0, 0, width, height)
      line(map, [[split+.5, 8], [split+.5, 250]], hair)
      overview(map, full, area, visible, current, buttons)
      detail(map, zoom, area, current, other)
      key(map, width)
      for (const [id, link] of links) {
        if (!buttons.some(b => b.shot.id === id)) {
          link.remove()
          links.delete(id)
        }
      }
      for (const { x, y, shot } of buttons) {
        let button = links.get(shot.id)
        if (!button) {
          button = document.createElement("button")
          button.type = "button"
          button.title = number(shot.id) + " " + shot.name
          button.setAttribute("aria-label", "跳到" + button.title)
          button.style.cssText = "position:absolute;background:transparent;border:0;padding:0;width:32px;height:24px;min-height:0;transform:translate(-50%,-50%);cursor:pointer"
          button.addEventListener("click", () => jump(shot.first + mid(shot)))
          host.appendChild(button)
          links.set(shot.id, button)
        }
        button.style.left = 100*x/width + "%"
        button.style.top = 100*y/height + "%"
        button.setAttribute("aria-current", String(shot === current))
      }
    }

    function show(value, side = null) {
      frame = Math.max(1, Math.min(frameCount, Math.round(Number(value)) || 1))
      const shot = shots.find(s => frame <= s.last)
      if (shot !== current || side !== other) {
        other = side
        focus = side ? [side.pose[0], side.pose[2], side.pose[3] * Math.PI / 180] : null
        current = shot
        if (width) draw()
      }
      if (!width) return
      const index = frame - shot.first
      const p = focus || shot.points[index], yaw = p[2]
      overlay.clearRect(0, 0, width, height)
      arrow(overlay, full.point(p), yaw, 8)
      const [u, v] = zoom.point(p)
      if (index && !other) line(overlay, shot.points.slice(0, index + 1).map(zoom.point), bright, 2.7)
      overlay.save()
      overlay.translate(u, v)
      overlay.rotate(yaw)
      overlay.beginPath()
      overlay.moveTo(0, 0)
      overlay.arc(0, 0, 26, -Math.PI/2-(other ? other.fov * Math.PI / 360 : .47), -Math.PI/2+(other ? other.fov * Math.PI / 360 : .47))
      overlay.fillStyle = "#f7cb7433"
      overlay.fill()
      overlay.restore()
      arrow(overlay, [u, v], yaw, 11)
      surface.setAttribute("aria-valuenow", frame)
      surface.setAttribute("aria-valuetext", (other || shot).name + "，第 " + frame + " 帧")
    }

    function resize() {
      const next = Math.round(host.getBoundingClientRect().width)
      const dpr = Math.min(2, window.devicePixelRatio || 1)
      if (!next || (width === next && ratio === dpr)) return
      width = Math.max(300, next)
      ratio = dpr
      for (const c of layers) {
        c.canvas.width = Math.round(width*ratio)
        c.canvas.height = Math.round(height*ratio)
        c.scale(c.canvas.width/width, c.canvas.height/height)
        c.lineCap = c.lineJoin = "round"
      }
      draw()
      show(frame, other)
    }

    surface.addEventListener("click", event => {
      if (!width) return
      const bounds = surface.getBoundingClientRect()
      const x = (event.clientX - bounds.left) * width / bounds.width
      const y = (event.clientY - bounds.top) * height / bounds.height
      if (y < 30 || y > 237) return
      const box = x < zoom.x ? full : zoom
      let target, distance = 18 ** 2
      for (const shot of box === full ? visible : [current]) {
        shot.points.forEach((p, index) => {
          const [u, v] = box.point(p)
          const d = (x-u)**2 + (y-v)**2
          if (d < distance) {
            distance = d
            target = shot.first + index
          }
        })
      }
      if (target) jump(target)
    })
    surface.addEventListener("keydown", event => {
      const next = { ArrowLeft:frame-1, ArrowDown:frame-1, ArrowRight:frame+1, ArrowUp:frame+1,
        Home:current.first, End:current.last }[event.key]
      if (typeof next !== "number") return
      event.preventDefault()
      event.stopPropagation()
      jump(Math.max(1, Math.min(frameCount, next)))
    })
    show(1)
    resize()
    const observer = new ResizeObserver(resize)
    observer.observe(host)
    return { show, destroy() { observer.disconnect(); host.remove() } }
  }
})()
