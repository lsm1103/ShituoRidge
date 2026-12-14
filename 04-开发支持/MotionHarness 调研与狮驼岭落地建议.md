# MotionHarness 调研与《狮驼岭》落地建议

核查日期：2026 年 12 月 6 日（北京时间）｜实测版本：`@motionharness/cli@0.2.2`

## 结论

**值得用于视频和动效，但不要用它做《狮驼岭》的游戏运行时。** MotionHarness 最有价值的是把「Agent 写场景代码 → 人看时间轴、在指定时间和位置标注 → Agent 改代码 → 复查并导出」连成一套本地工作流。它支持 Three.js 做可逐帧渲染的 3D 镜头，不因此拥有玩家输入、可实时演进的世界、碰撞、敌人 AI、存档和游戏发布工具链。用游戏引擎做可玩的部分；用 MotionHarness 做预告片、章节片头、过场、教程和可复用的图形资产。

这次拿《狮驼岭》城门做了 4 秒 SVG 动效样片，并在另一条路径里用 Three.js 制作了可走通两条结局的 3D 试玩。**视频和游戏使用的是不同运行时。** 这是本报告最重要的边界。

## 1. 它到底是什么

| 能力 | 如何用 | 适用边界 |
|---|---|---|
| Standard | Agent 写 HTML/CSS/JS、SVG、Canvas 或 Three.js；在 `prepareFrame(time)` 中把绝对秒数映射到画面 | 适合确定性动画。拖到过去、跳帧或重复同一时间应得到同样的状态；不能把依赖实时输入的游戏循环直接拿去逐帧导出 |
| Pro | 用 React 和 MotionHarness SDK 声明可编辑图层、参数与关键帧；Standard 可经 Agent 拆层转换 | 适合需要人工频繁调参数的模板。Pro 是项目类型，不是我已验证的付费订阅。需要 pnpm 和依赖准备 |
| Studio | 浏览器中预览、拖时间轴、给画面某个时间和位置加标记，交回 Agent 改 | 不是传统剪辑软件的等价替代。Codex、Claude Code、Kimi Code 的自动标记 Hook 可选；手动复制标记即可起步 |
| 导出和交接 | MP4、ProRes MOV、GIF/WebP/APNG、PNG/序列、WAV；`.vmg` 保存可编辑工程 | 具体编码器看机器。透明 MOV 适合剪辑，不建议当网页游戏实时渲染素材。网页里的透明效果优先走实时材质或 PNG 精灵；视频容器与浏览器编解码能力需另测 |
| 云审阅 / 模板 / Resolve | 上云审阅可分享评论，拉回本地变标记；在线模板可导入；有 DaVinci 桥接 | 云服务不是本地工作必需品。桥接文档要求 macOS、DaVinci Resolve Studio、本地外部脚本及匹配的 Node/FFmpeg。本次没登录、没上传项目、没测试桥接 |

[官方使用教程](https://motionharness.top/guide) · [npm 发布包说明](https://www.npmjs.com/package/@motionharness/cli-linux-arm64)

**适合做哪类视频？** 产品演示、配图说明、数据动画、片头字幕、UI 动效、海报循环、风格化过场。可用现成图片、视频和音轨做编排；不要把它当成输入一句话就能生成一致角色表演、对白和复杂镜头的文生视频模型。对《狮驼岭》，我会用它做“城门初见”的标题、红雾转场和片尾判词；需要完全复用游戏角色、场景和光照的镜头，优先从游戏引擎或 Blender 做，再用 MotionHarness 加标题和图形。

## 2. 我实测了什么

临时 Linux x64 环境，Node 24，独立 Chromium，FFmpeg 7.1。安装固定版本到临时目录，跳过 npm 安装脚本，测试以素材自制、无需账户的方式完成。

| 实测 | 结果 |
|---|---|
| Standard 创建、时间点预览、MP4 导出 | 城门 SVG 样片在 0、1.5、3 秒画面可检查；H.264 成片 640×360、24 fps、4 秒、96 帧。画面里有标题入场和雾层位移 |
| `.vmg` 换目录打包、解包、再次导出 | 场景源码一致，两份成片解码后逐帧像素序列的哈希一致。只对这支确定性样片成立；不代表所有复杂工程都可跨机复现 |
| 透明视频 | 实际导出 ProRes 4444 MOV，检测到 alpha 通道；不透明和透明采样点分别是 255 和 0 |
| Pro 最小项目 | 初次创建遇到沙箱的 pnpm 默认目录不可写。改到可写的独立 store 后装好 SDK 等依赖，成功在第 1 秒取得预览帧。没有验证可视化改关键帧或 Standard 自动转 Pro |

没验证 Mac/Windows 设备上的性能、1080p/4K 渲染速度、音画同步、云审阅、模板授权和 DaVinci 桥接。4 秒小片跑通不代表长片、高清或 3D 复杂镜头的性能。CLI 在这里最初找不到 Chrome；设置 `MH_BROWSER_PATH` 指向实际 Chromium 才能用。你本机先看 `mh doctor`，不要把这个临时环境的安装问题当成你的 Mac 会遇到的故障。

## 3. “完全免费”怎么理解

- **已证实的范围**：公开的 CLI 和 SDK 可从 npm 安装；上述本地创建、预览、导出不需要 MotionHarness 登录或付费。可先用本地模式，不开云审阅、不装自动 Hook。
- **不能从免费推出的事**：调用你自己的 Codex、Claude Code 或其他模型仍按各自额度/计费；付费字体、模型、音乐、素材和 DaVinci Resolve Studio 是独立成本。没有查到可据此承诺在线模板、审阅和存储永久免费、无上限的条款。
- **许可证分开看**：`@motionharness/cli@0.2.2` 的 npm 元数据标记为 GPL-3.0-only，SDK 标记为 MIT。发布元数据指向同一个源码仓库，但此次未从公开入口找到可核查的完整仓库。GPL 工具生成的普通视频通常不会仅因使用工具就变成 GPL；分发工具本身、含工具代码的构建物、第三方模板或资产要分开核对。商业发布应留好模型、字体、音乐与贴图来源，不要直接用别的《西游记》影视或游戏改编资产。
- **隐私小提示**：本次 CLI 首次运行提示遥测默认开启，可以用 `mh telemetry disable` 停用；本地不登录不等于默认无遥测。公司素材先留在本地；`mh open <工程目录> --local-only` 只在本机预览，别把云审阅当作本地保存。

[npm CLI 元数据](https://registry.npmjs.org/%40motionharness%2fcli/0.2.2) · [npm SDK 元数据](https://registry.npmjs.org/%40motionharness%2fsdk/0.2.2) · [GNU GPL 对工具输出的说明](https://www.gnu.org/licenses/gpl-faq.html#WhatCaseIsOutputGPL)

## 4. 《狮驼岭》怎么落地

### 改编取舍

建议读[《西游记》第七十四至七十七回](https://zh.wikisource.org/zh-hant/西遊記)，保留狮驼岭、狮驼城、三魔以及原著的压迫感。**暗账和守灯人是这版的原创设定，不是原著情节。** 设计上我更看好让玩家扮演一个有城门身份、但带着证据的小妖，而不是直接扮演悟空：危险不止来自战斗，还来自身份被揭穿、上头改口、你救一个人就可能失去通行权。食人恐怖可以从空村、失踪簿、宴前钟声、彼此推责的守卒和不该亮起的灯来建立。不要让视听刺激压过权谋和选择的后果。

### 小步验证

1. **现在这版：城门夜行。** 一段可走动的山道、一个守灯人、一本暗账、一座关门和两条结局。点“踏入山道”，按灯标走，试玩者能自主发现拿账和过关。它用 Three.js 的实时渲染和原创程序化模型/纹理，没用 MotionHarness 当游戏引擎。
2. **下一版只打磨一个关卡。** 加守卫视野、暴露状态、声音提示和一段能前后读出差异的对话；换高质量角色模型、角色动作与灯光。先让一次通关的节奏成立，再加三魔、多人 NPC 或大地图。
3. **真机验收后才决定是否扩内容。** Android Chrome、Mac Safari/Chrome、Windows Chrome/Edge 各走一遍；先看首屏时间、触控、遮挡、两条路线能不能走通，再实测帧时间和低画质。建议把 30 FPS 当首个中端设备测试目标，不是目前已经达到的表现。

### 技术选型

- **现在用 Three.js 试玩法。** HTML/JS 即可启动，素材没有绑定到编辑器。下一版如果确定继续浏览器优先并接受 JS/TS，留在 Three.js 继续小步，或在确实缺物理、导航、动画系统时评估 [Babylon.js](https://www.babylonjs.com/specifications/)；别为了名字先换栈。
- **如果原生桌面版是核心目标，尽早评估 Godot。** 用同一素材做一段绕路、对话和闪避，然后实测 Web 导出和 Mac/Windows 原生导出。当前 Godot 4 Web 走 WebAssembly / WebGL 2 Compatibility，不能依赖 Forward+ 的表现，Web 也不走 Godot 4 C#。建议先试 GDScript + Compatibility，而不是先做完网页才迁引擎。[Godot Web 导出](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html) · [Godot 桌面导出](https://docs.godotengine.org/en/stable/tutorials/export/exporting_projects.html)
- **怎么降低返工。** 将模型逐步存为 Blender 源文件 + glTF/GLB，贴图单独保留，剧情和任务条件放数据层；不要把核心玩法和浏览器 UI 绑死。桌面包装可以复用网页，但不会自动获得更高画质或原生体验，还要单测 WebView、输入、签名和性能。这版程序模型移到别的引擎仍需导出或重建。

## 5. 第一次在你的 Mac 上怎么试

```bash
# Chrome 已安装；Node 22.15+。不跑安装脚本，也不安装 Agent Hook。
npm install -g @motionharness/cli@0.2.2 --include=optional --ignore-scripts
mh doctor
mh telemetry disable  # 如果不希望收集遥测
mh new ./lion-ridge-title
mh open ./lion-ridge-title --local-only
```

给 Codex 或 Claude Code 这句即可起步：**「读 `mh skill`。用项目本地 SVG 做 5 秒的《狮驼岭》城门片头：先见红灯与山雾，最后出现标题。保持绝对时间可跳转，先抽 0、2、4 秒三帧给我看。不要装 Hook 或上云。」**

看过三帧后再让 Agent 跑 `mh render ./lion-ridge-title.mp4 --project ./lion-ridge-title`。以后想加实拍或旁白，就在时间线上先对齐素材；想继续多人剪辑，用 MP4/透明 MOV 给剪辑师，保留 `.vmg` 给自己改。我的建议是：**先把游戏关卡玩顺，同时用 MotionHarness 做一支 10 秒片头。两条线都能独立判断值不值得继续。**
