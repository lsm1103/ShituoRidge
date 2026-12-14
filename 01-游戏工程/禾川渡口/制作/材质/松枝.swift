// 针叶贴片按小枝的生长方向展开。色层和剪影分离，远处的树也能保留叶缘。
import AppKit
import Foundation

let path=URL(fileURLWithPath:CommandLine.arguments[1])
var state:UInt64=7013
func rand(_ lo:Double,_ hi:Double)->Double{
    state=state &* 6364136223846793005 &+ 1442695040888963407
    return lo+(hi-lo)*Double(state>>32)/4294967296
}
let N=1024
func v(_ p:CGPoint,_ a:Double,_ l:Double) -> CGPoint{
    CGPoint(x:p.x+cos(a)*l,y:p.y+sin(a)*l)
}
for mask in [true,false]{
    state=7013
    let bmp=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:N,pixelsHigh:N,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
    let ctx=NSGraphicsContext(bitmapImageRep:bmp)!.cgContext
    ctx.setFillColor(mask ? NSColor.black.cgColor : NSColor(deviceRed:0.43,green:0.47,blue:0.32,alpha:1).cgColor)
    ctx.fill(CGRect(x:0,y:0,width:N,height:N))
    ctx.setLineCap(.round)
    func line(_ p:CGPoint,_ q:CGPoint,_ w:Double,_ brightness:Double,_ foliage:Bool){
        let f=foliage ? rand(0.86,1.09) : 1.0
        let c=NSColor(deviceRed:brightness*f,green:brightness*(foliage ? 1.02:0.81),blue:brightness*(foliage ? 0.69:0.61),alpha:1)
        ctx.setStrokeColor(mask ? NSColor.white.cgColor:c.cgColor)
        ctx.setLineWidth(w)
        ctx.move(to:p);ctx.addLine(to:q);ctx.strokePath()
    }
    func tuft(_ p:CGPoint,_ a:Double,_ s:Double){
        let b=rand(0.32,0.78)
        for _ in 0..<19 {
            let d=rand(-1.35,1.35)
            let t=a+d
            let q=v(p,t,s*rand(0.31,1.13))
            let w=rand(1.18,3.4)
            line(p,q,w,b*rand(0.58,1.11),true)
            line(q,v(q,t-d*0.27,s*0.24),w*0.48,b*rand(1.01,1.25),true)
        }
    }
    func branch(_ p:CGPoint,_ a:Double,_ s:Double,_ level:Int){
        let n=level>0 ? 8:4
        var pt=p
        var t=a
        for i in 0..<n{
            t+=rand(-0.256,0.25)
            let q=v(pt,t,s/Double(n))
            line(pt,q,(Double(level)*6.2+3.3)*(1-0.68*Double(i)/Double(n)),rand(0.26,0.42),false)
            if level>0 && (i>0 || level<2){
                let dir=(i%2==0 ? 1.0 : -1.0)
                let side=t+dir*rand(0.68,1.26)
                branch(q,side,s*rand(0.37,0.6)*(1-0.47*Double(i)/Double(n)),level-1)
            }else if level==0 && i>0{
                tuft(q,t+rand(-0.63,0.63),rand(27,54))
            }
            pt=q
        }
        if level==0{tuft(pt,t,rand(32,70))}
    }
    ctx.translateBy(x:95,y:20);ctx.scaleBy(x:0.815,y:0.88)
    let root=CGPoint(x:512,y:28)
    for i in -2...2{
        let a=Double.pi/2+0.377*Double(i)
        let h=i==0 ? 760.0: (abs(i)==1 ? 611:431)
        branch(root,a,h,2)
    }
    try bmp.representation(using:.png,properties:[:])!.write(to:path.appendingPathComponent(mask ? "SprayCut.png":"Spray.png"))
}
