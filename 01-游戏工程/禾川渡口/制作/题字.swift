// 只绘制本场使用的字句。运行时读取透明字图，无须安装字体。
import Foundation
import AppKit
import CoreText
// 同一台电脑可能同时装着两版苹方。优先选择系统中文界面附带的同名版本，缺少时按字体名回退。
func textFont(_ name:String,_ size:CGFloat) -> NSFont? {
    if name=="PingFangSC-Regular" {
        let source=CTFontCreateForString(NSFont.systemFont(ofSize:size),"行" as CFString,CFRange(location:0,length:1))
        if let url=CTFontCopyAttribute(source,kCTFontURLAttribute) as? URL {
            let desc=NSFontDescriptor(fontAttributes:[.name:name, NSFontDescriptor.AttributeName(kCTFontURLAttribute as String):url])
            if let f=NSFont(descriptor:desc,size:size),f.fontName==name { return f }
        }
    }
    return NSFont(name:name,size:size)
}
let path = URL(fileURLWithPath: CommandLine.arguments[1])
try FileManager.default.createDirectory(at:path, withIntermediateDirectories:true)
func write(_ file:String, _ text:String, _ name:String, _ size:CGFloat, _ gap:CGFloat) throws {
    guard let font=textFont(name,size) else {fatalError("本机缺少题字所需的字体")}
    let txt=NSAttributedString(string:text,attributes:[.font:font,.kern:gap,.foregroundColor:NSColor.white])
    let w=Int(ceil(txt.size().width+size*0.18))
    let h=Int(ceil(txt.size().height+size*0.22))
    let b=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:w,pixelsHigh:h,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
    NSGraphicsContext.saveGraphicsState()
    let context=NSGraphicsContext(bitmapImageRep:b)!
    NSGraphicsContext.current=context
    context.shouldAntialias=true
    NSColor.clear.setFill()
    NSBezierPath(rect:NSRect(x:0,y:0,width:w,height:h)).fill()
    txt.draw(at:NSPoint(x:size*0.08,y:size*0.105))
    NSGraphicsContext.restoreGraphicsState()
    try b.representation(using:.png,properties:[:])!.write(to:path.appendingPathComponent(file+".png"))
    print(file,w,h)
}
// 人名和叙事单独用楷，匾额用碑，旗帜用行楷，常读字用苹方。游戏内只加载成品。
let book="PingFangSC-Regular", title="STXingkaiSC-Bold", sans="PingFangSC-Regular"
let stone="WeibeiSC-Bold", kai="STKaitiSC-Bold"
try write("Title","禾川渡口",title,164,13)
try write("Chapter","狮驼岭    ·    第九声",kai,67,6)
try write("Place","禾川渡口",book,66,6)
try write("Seal","渡",stone,128,1)
try write("Walk","沿河街直走，去船边找阿衡",book,53,2)
try write("Near","右转，上木栈桥",book,53,2)
try write("Ahead","船尾那人，袖子上有块蓝布",book,53,2)
try write("Hold","走到阿衡身边",book,53,2)
try write("Desk","问问工钱",book,58,4)
try write("Talk","叫住阿衡",book,58,5)
try write("Ring","摇第九声铃",book,59,4)
try write("After","再走一回",book,58,5)
try write("Go","沿街走",book,54,5)
try write("Stop","停步",book,54,5)
try write("Hide","收起提示",sans,44,2)
try write("Mute","静音",book,47,3)
try write("Unmute","开声",book,47,3)
try write("Key","E",sans,68,1)
try write("Enter","继续",book,54,5)
try write("Hint","W A S D  行走     Shift  跑     空格  跳跃     E  互动",sans,45,1)
try write("Short","方向键行走   ·   空格跳跃   ·   E 互动",sans,44,1)
try write("Touch","左手移动    ·    右手环顾",sans,42,1)
try write("Back","点按继续走",sans,41,2)
try write("Auto","方向键接手   ·   滚轮调远近",sans,45,1)
try write("Runner","缺耳",kai,84,8)
try write("Clerk","盐号账房",kai,84,8)
try write("Heng","阿衡",kai,84,8)
try write("A","八个人已经上了船。",book,68,2)
try write("B","说好修一天堤，给多少工钱？",book,68,2)
try write("C","一人四十文，领工替一船人领。",book,68,2)
try write("D","谁是领工？",book,68,2)
try write("E","最后上船的那个。你摇了铃，我才好落笔。",book,60,2)
try write("F","阿衡！",book,68,3)
try write("G","瞧，你给我补的。",book,68,2)
try write("H","针脚还是这么丑。",book,68,2)
try write("I","嫌丑，回来我给你拆了。",book,68,2)
try write("J","缺耳！回头……",book,68,3)
try write("K","……找你。",book,68,3)
try write("L","四十文。替我阿娘收着。",book,68,2)
try write("M","第九个人，是阿衡。",book,68,2)
try write("N","旧时涨水，隔着雾，他总这样喊。",book,66,2)
try write("Final","第九声",title,115,13)
try write("Closed","渡船入雾    ·    回头找你",book,55,4)
try write("Ferry","禾\n川\n渡",title,176,1)
try write("Jump","跃",kai,85,1)
try write("Zoom","拖动环顾    滚轮远近    Q 回正    M 配乐    G 画质",sans,42,1)
try write("FineView","画质 · 精细     G 切回流畅",sans,46,2)
try write("QuickView","画质 · 流畅     G 切回精细",sans,46,2)
try write("MusicOff","配乐已关",sans,46,3)
try write("MusicOn","配乐已开",sans,46,3)
try write("JumpTip","空格   跳过缆绳",sans,54,2)
try write("WalkKey","沿街走",kai,68,8)
for (code,text) in [("Salt","鹽"),("Wine","酒"),("Tea","茶"),("Shop1","和豐鹽號"),("Shop2","風滿樓"),("Shop3","歇腳茶肆"),("Bridge","回首橋"),("Nine","川九")] {
    let hanging=["Salt","Wine","Tea"].contains(code)
    try write(code,text,hanging ? title:stone,176,code=="Bridge" ? 56:15)
}

try write("Book","工\n錢\n簿",kai,108,2)

try write("FirstSight","初见狮驼岭",title,164,11)
try write("Prologue","第九声    ·    远山",kai,67,6)
try write("CliffSeal","岭",stone,128,1)
try write("ToFerry","Tab    禾川渡口",sans,51,2)
try write("ToRidge","Tab    初见狮驼岭",sans,51,2)
try write("FerryLink","禾川渡口",sans,51,2)
try write("MountLink","初见狮驼岭",sans,51,2)
try write("Choice","左去听瀑    右上茶楼",book,55,3)
try write("Wander","沿着盐道上山",book,55,4)
try write("Span","沿栈桥去看瀑布",book,55,4)
try write("Listen","听瀑台    ·    原路折返",book,55,4)
try write("Lodge","过风满楼    到山门",book,55,4)
try write("Gate","过山门，循水声入洞",book,55,3)
for (code,text) in [("EchoSeek","循水声，点亮沿途八盏灯"),("EchoReach","八灯已明，过桥到钟下"),("EchoStrike","以钟声唤醒渡口"),("EchoAnswer","下山去找阿衡"),("EchoRest","沿栈桥回到松下岔口"),("EchoHear","在亭里听听水声")] {
    try write(code,text,book,55,3)
}
for (code,text) in [("EchoLeave","去渡口"),("EchoRing","叩山钟"),("EchoWait","听余音"),("EchoListen","听瀑声")] {
    try write(code,text,kai,68,8)
}
try write("EchoHint","水声里，夹着从山门那边传来的铃声。",book,60,2)
try write("EchoReply","山里一声钟，江上八盏灯。阿衡还在等我。",book,60,2)
try write("EchoTour","V    游山",sans,48,2)
try write("EchoQuit","轻触画面可以停驻",sans,47,2)
try write("EchoMove","单指环顾    双指变焦",sans,47,2)
for (code,text) in [("EchoPrev","上一景"),("EchoNext","下一景"),("EchoStay","停驻"),("EchoGo","继续"),("EchoBack","返回")] {
    try write(code,text,sans,52,4)
}
try write("EchoWatch","空格停驻     ←   →   换景     点击或按 V 返回",sans,47,2)
try write("EchoFrame","拖动环顾    滚轮变焦    H 隐藏    ←   → 换景    空格继续    V 返回",sans,47,2)
try write("VistaMove","W A S D  移机      Q 降   E 升      ↑  ↓  沿镜进退      R 回正",sans,47,2)
try write("VistaTouch","左手移机     右手环顾     双指变焦",sans,47,2)
try write("VistaUp","升",kai,74,2)
try write("VistaDown","降",kai,74,2)
try write("VistaReset","回正",book,57,2)
try write("VistaPhotoKey","P   留影",sans,48,2)
try write("VistaPhoto","留影",book,57,2)
try write("VistaOtherKey","F   换角度",sans,48,2)
try write("VistaHomeKey","F   回原镜",sans,48,2)
try write("VistaOther","换角度",book,52,2)
try write("VistaHome","回原镜",book,52,2)
try write("VistaTime","W A S D  移机      Q 降   E 升      ↑  ↓  时间进退      R 回正",sans,47,2)
struct ShotTitle: Decodable { let title:String }
let moreViews=URL(fileURLWithPath:#filePath).deletingLastPathComponent().appendingPathComponent("镜头/别景.json")
for (i,view) in try JSONDecoder().decode([ShotTitle].self, from:Data(contentsOf:moreViews)).enumerated() {
    try write("VistaSide"+String(i),String(format:"%02d  ·  ",i+1)+view.title,book,64,4)
}
try write("VistaSaved","已存入「运行版本 / 留影」",sans,48,1)
try write("VistaFailed","留影失败，请查看存储空间或权限",sans,48,1)
for (i,place) in ["松下初见","崖栈远眺","栈桥听瀑","松亭侧影","雨过茶楼","铜门听水","穿过暗河","听泉洞","九响铜钟","灯照归途","禾川雨巷","水碓飞珠","渡火浮金","回首桥上"].enumerated() {
    try write("VistaName"+String(i),String(format:"%02d  ·  ",i+1)+place,book,64,4)
}
try write("EchoTouch","游山",sans,48,3)
try write("Climb","循路走",kai,68,8)
try write("Down","往回走",kai,68,8)
try write("TakeBridge","上栈桥",kai,68,8)
try write("TakeSteps","登石阶",kai,68,8)
