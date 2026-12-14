// 在独立画布上比较现有尺寸与两组候选排印，仅读取系统字体，不写入游戏。
import Foundation
import AppKit
import CoreText
let dir=URL(fileURLWithPath:#filePath).deletingLastPathComponent().deletingLastPathComponent()
typealias F=CGFloat
let W:F=1440, H:F=940
let song="STSongti-SC-Regular", sungB="STSongti-SC-Bold", sungH="STSongti-SC-Black", pf="PingFangSC-Regular", pfM="PingFangSC-Medium", kai="STKaitiSC-Bold", wei="WeibeiSC-Bold", xing="STXingkaiSC-Bold"
func col(_ code:Int,_ a:F=1)->NSColor{ NSColor(srgbRed:F((code>>16)&255)/255,green:F((code>>8)&255)/255,blue:F(code&255)/255,alpha:a) }
let white=col(0xf2eada), gold=col(0xe3c18a), sub=col(0xa9b7b7), fine=col(0xb5b69a,0.28), ink=col(0x121b20)
func rect(_ x:F,_ y:F,_ w:F,_ h:F)->NSRect{NSRect(x:x,y:H-y-h,width:w,height:h)}
func bar(_ x:F,_ y:F,_ w:F,_ h:F,_ color:NSColor){
    color.setFill();NSBezierPath(rect:rect(x,y,w,h)).fill()
}
func grad(_ x:F,_ y:F,_ w:F,_ h:F,_ a:NSColor,_ b:NSColor,_ angle:F = -90){
    NSGradient(starting:a,ending:b)!.draw(in:rect(x,y,w,h),angle:angle)
}
func points(_ pts:[(F,F)],close:Bool=true)->NSBezierPath{
    let p=NSBezierPath()
    for (i,a) in pts.enumerated(){
        if i==0{ p.move(to:NSPoint(x:a.0,y:H-a.1)) }else{p.line(to:NSPoint(x:a.0,y:H-a.1))}
    }
    if close{p.close()};return p
}
func line(_ pts:[(F,F)],_ color:NSColor,_ width:F=1,_ close:Bool=false){
    let p=points(pts,close:close);color.setStroke();p.lineWidth=width;p.stroke()
}
func fill(_ pts:[(F,F)],_ color:NSColor){
    color.setFill(); points(pts).fill()
}
func row(_ string:String,_ face:String,_ size:F,_ color:NSColor,_ space:F=0)->NSAttributedString{
    guard let font=NSFont(name:face,size:size) else {fatalError("缺少字体 "+face)}
    return NSAttributedString(string:string,attributes:[.font:font,.foregroundColor:color,.kern:space])
}
func txt(_ t:String,_ x:F,_ y:F,_ name:String,_ font:F,_ fg:NSColor,_ gap:F=0,_ anchor:F=0.5){
    let r=row(t,name,font,fg,gap)
    let ln=CTLineCreateWithAttributedString(r)
    let b=CTLineGetBoundsWithOptions(ln,[.useGlyphPathBounds,.excludeTypographicLeading])
    let g=NSGraphicsContext.current!.cgContext
    g.saveGState();g.textMatrix = .identity
    g.textPosition=CGPoint(x:x-b.minX-b.width*anchor,y:H-y-b.midY)
    CTLineDraw(ln,g);g.restoreGState()
}
func sourceLayout(_ string:String,_ face:String,_ pt:F,_ tracking:F,_ x:F,_ y:F,_ w:F,_ h:F,_ fg:NSColor) {
    let r=row(string,face,pt,fg,tracking)
    let wide=ceil(r.size().width+pt*0.18),high=ceil(r.size().height+pt*0.22)
    let g=NSGraphicsContext.current!.cgContext
    g.saveGState()
    g.translateBy(x:x-w/2,y:H-y-h/2);g.scaleBy(x:w/wide,y:h/high)
    r.draw(at:NSPoint(x:pt*0.08,y:pt*0.105));g.restoreGState()
}
func plaque(_ x:F,_ y:F,_ variant:Int){
    let w:F=344,h:F=w*0.558/1.938
    let l=x-w/2,t=y-h/2
    bar(l-1,t+5,w+2,h+1,col(0x060c0e,0.58))
    grad(l,t,w,h,col(0x806046),col(0x35251d))
    grad(l+3,t+3,w-6,h-6,col(0x312924),col(0x191916))
    for i in 0...26{
        let a=F(i),j=t+5+a*3.42
        line([(l+4,j),(l+98,j+sin(a*0.371)*0.9),(l+171,j+0.3),(l+299,j+cos(a*0.23)),(l+w-4,j)],col(0xdec197,0.043),F(0.65+0.3*sin(a*0.91)))
    }
    let r=l+w-10,b=t+h-10
    let a=l+10,d=t+10
    line([(a+6,d),(r-6,d),(r-6,d+6),(r,d+6),(r,b-6),(r-6,b-6),(r-6,b),(a+6,b),(a+6,b-6),(a,b-6),(a,d+6),(a+6,d+6)],col(0xb4925e,0.88),1.45,true)
    if variant==0{
        sourceLayout("回首橋",sungH,136,8,x,y,w*0.842,h*0.78,gold)
    }else if variant==1{
        sourceLayout("回首橋",sungH,136,8,x,y,h*0.78*457/220,h*0.78,gold)
    }else{
        for (i,c) in "回首橋".enumerated(){txt(String(c),x+F(i-1)*77,y+0.5,wei,56,gold)}
    }
}
func flag(_ x:F,_ y:F,_ variant:Int){
    let w:F=78,h:F=w*2.651/1.03
    let l=x-w/2,r=l+w
    let cloth=points([(l,y),(r,y),(r,y+h-3),(r-4,y+h-6),(r-7,y+h-3),(r-8,y+h-10),(r-10,y+h-3),(x+8,y+h),(x+6,y+h-6),(x+4,y+h-1),(l+12,y+h-4),(l+8,y+h-11),(l+7,y+h-3),(l,y+h)])
    NSGraphicsContext.saveGraphicsState();cloth.addClip()
    grad(l,y,w,h,col(0x8e352b),col(0x632924))
    for i in 0..<Int(w){
        let k=F(i)
        bar(l+k,y,1,h,col(0x150b0c,0.055+0.051*sin(k*0.22)+0.043*cos(k*0.072)))
    }
    for p in [l+4,r-5]{bar(p,y,1,h,col(0xd8a665,0.54))}
    if variant==0 {
        sourceLayout("禾\n川\n渡",sungH,126,2,x,y+h*0.395,w*0.76,h*0.51,gold)
    }else{
        for (i,c) in "禾川渡".enumerated(){
            txt(String(c),x,y+h*0.476+F(i-1)*51,variant==1 ? sungH:xing,variant==1 ? 39:45,gold)
        }
    }
    NSGraphicsContext.restoreGraphicsState()
    bar(x-55,y-5,110,5,col(0x796149))
    bar(x-54,y-5,108,1,col(0xcbab70,0.86))
    for p in [x-32,x+28]{bar(p,y-6,5,10,col(0xb09260))}
}
func board(){
    grad(0,0,W,H,col(0x182429),col(0x11191e))
    txt("禾川渡口",62,62,wei,48,white,5,0)
    bar(300,42,1,41,fine)
    txt("用字对照",328,64,pfM,23,gold,3,0)
    txt("狮驼岭    /    第九声",1371,64,song,22,gold,2,1)
    bar(58,115,1324,1,fine)
    for x:F in [500,940]{bar(x,144,1,690,fine)}
    let titles=["当前用字","保留宋体","按用途选字"]
    let signnotes=["沿用现有牌面与字图的比例","恢复字形的原有宽高比","桥牌用魏碑，渡旗用行楷"]
    let capnotes=["特粗宋体人名  ·  粗宋体对白","粗宋体人名  ·  常规宋体对白","楷体人名  ·  苹方对白"]
    for i in 0..<3{
        let x=F(i)*440+280
        txt(titles[i],x,162,pfM,26,i==2 ? gold:white,1.7)
        txt(signnotes[i],x,204,pf,19,sub,0.5)
        plaque(x,299,i)
        flag(x,388,i)
        bar(x-188,618,376,1,fine)
        if i==0{
            for sign in [-1,1]{
                let at=x+F(sign)*49
                bar(at-15.5,664,31,1.1,gold)
            }
            sourceLayout("阿衡",sungH,62,7,x+1,666,47,31.65,col(0x010102,0.73))
            sourceLayout("阿衡",sungH,62,7,x,664.5,47,31.65,col(0xeec580))
            sourceLayout("针脚还是这么丑。",sungB,68,2,x+1,704,573*0.433,110*0.433,col(0x010102,0.73))
            sourceLayout("针脚还是这么丑。",sungB,68,2,x,702.5,573*0.433,110*0.433,col(0xfff2d3))
        }else{
            txt("阿衡",x,665,i==1 ? sungB:kai,21,gold,2.5)
            txt("针脚还是这么丑。",x+7,705,i==1 ? song:pf,29,white,0.7)
        }
        txt(capnotes[i],x,770,pf,18,sub,0.7)
        if i==2{
          let p=NSBezierPath(roundedRect:rect(x-44,797,88,30),xRadius:2,yRadius:2)
          col(0x9e4935).setFill();p.fill()
          txt("建议试用",x,812,pfM,16,white,1.3)
        }
    }
    bar(58,856,1324,1,fine)
    txt("一张牌匾可以留白，字不必撑满。",62,895,sungB,21,gold,1,0)
    txt("静态排印试样    ·    未改变游戏画面",1370,895,pf,17,sub,0.7,1)
}
let root=dir.deletingLastPathComponent().deletingLastPathComponent()
let to=root.appendingPathComponent("02-设计资料/渡口评审/用字对照.png")
let scale:F=CommandLine.arguments.contains("--preview") ? 1:2
let art=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:Int(W*scale),pixelsHigh:Int(H*scale),bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
NSGraphicsContext.saveGraphicsState()
let ctx=NSGraphicsContext(bitmapImageRep:art)!
NSGraphicsContext.current=ctx
ctx.cgContext.scaleBy(x:scale,y:scale)
board()
NSGraphicsContext.restoreGraphicsState()
let output=CommandLine.arguments.contains("--preview") ? URL(fileURLWithPath:CommandLine.arguments.last!):to
try art.representation(using:.png,properties:[:])!.write(to:output)
print("用字对照已输出",output.lastPathComponent)
