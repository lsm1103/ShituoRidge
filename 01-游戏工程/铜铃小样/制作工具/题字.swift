// 只绘制本场使用的字句。运行时读取透明字图，无须安装字体。
import Foundation
import AppKit
let path = URL(fileURLWithPath: CommandLine.arguments[1])
try FileManager.default.createDirectory(at:path, withIntermediateDirectories:true)
func write(_ file:String, _ text:String, _ name:String, _ size:CGFloat, _ gap:CGFloat) throws {
    guard let font=NSFont(name:name,size:size) else {fatalError("本机缺少题字所需的字体")}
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
let book="STSongti-SC-Bold", title="STSongti-SC-Black", sans="PingFangSC-Regular"
try write("Chapter","狮驼岭   ·   照夜簿",book,55,9)
try write("Title","第九声",title,288,4)
try write("LineA","八个人已经上了船。",book,68,3)
try write("LineB","下一个，是阿衡。",book,68,3)
try write("AfterA","船过了桥，雾里只剩半句话。",book,68,3)
try write("AfterB","「回头……」",book,68,3)
try write("Ring","摇响铜铃",book,72,12)
try write("Replay","再听一次",book,72,12)
try write("Hint","拖动看铜铃　·　点击或按空格摇铃",sans,44,3)
try write("Touch","滑动看铜铃　·　轻触摇铃",sans,44,3)
try write("Seal","禾\n川",title,88,0)
