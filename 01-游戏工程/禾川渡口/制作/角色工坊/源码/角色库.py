from 作坊 import *
import 缺耳, 渡客, 行客, 面相
from 短衣 import blouse
from 下装 import legs, skirts, sash
from 手臂 import hand
def create(idx,high=True):
    a=Actor(idx,high)
    if idx==0:return 缺耳.make(a)
    if idx==1:
        面相.human(a)
        legs(a,'5e5144','887865')
        for k in (1,2) if high else (1,):
            blouse(a,*[('ab9478','85715b','c7ad88'),('63594c','53473e','958266')][k-1],slot=k,patch='蓝补丁',wet=k==2)
            skirts(a,'8c765f' if k==1 else '5e5346','bbaa87',slot=k,depth=.281)
        if high:
            loose=a.part('湿发 · 水牢',5,2)
            for s in (-1,1):
                for k in range(80):
                    t=a.r(0,.018)
                    x=(.038 if s<0 else .012)+t
                    tip=(.048 if s<0 else .061)+.53*t
                    loose.strand('Hair',[(s*.021,1.695,.086),(s*(x-.007),1.672,.138),(s*x,1.644,.152+t*.3),(s*(x+.008),1.605-t,.154),(s*tip,1.566-.84*t,.14+.61*t),(s*(tip+.003),1.548-t+a.r(-.049,.013),.123+t*.6)],a.r(.00013,.00082),mix('181516','463628',a.r(.021,.8)),4,4)
        sash(a,'5b4737','8d7452',anchor=1)
        for s in [-1,1]:hand(a,s,'b37b59')
        return a
    if idx==2:
        import 过秤婆
        return 过秤婆.make(a)
    if idx==3:
        import 船头
        return 船头.make(a)
    if 4<=idx<=8:
        import 县衙
        return 县衙.make(a)
    if idx in (9,10,11):
        import 山客
        return 山客.make(a)
    if idx in (12,13,14):
        import 王袍
        return 王袍.king(a)
    if idx in (15,16,17):
        import 街坊
        return 街坊.make(a)
    raise ValueError(idx)
def game_cast():
    actors=[create(i,False).combine() for i in range(2)]
    for i,title in enumerate(['撑篙客','脚夫','盐号账房','老纤夫','青巾客','竹笠客'],2):
        actors.append(guest(i,title))
    import 坊
    with (坊.ART/'Scape/Grip.bytes').open('wb') as f:
        u32(f,len(actors[0].verts));u32(f,len(actors[0].pose))
        for ix,p in actors[0].pose.items():f.write(struct.pack('<I3f',ix,*p))
        # 前缀保留缺耳的手势，后面按人物名存放挑担或撑伞需要的手型。
        extras=[(g,title,points) for g in actors for title,points in g.trades.items()]
        u32(f,len(extras))
        for g,title,points in extras:
            word(f,g.name);word(f,title)
            u32(f,len(g.verts));u32(f,len(points))
            for ix,p in points.items():f.write(struct.pack('<I3f',ix,*p))
    return actors

def guest(i,title,parts=False):
    """每个身份保留独立头饰，同一组材料和蒙皮用于全街与船客。"""
    import 街客
    a=Actor(15,False)
    a.name=title;a.iscrowd=True
    a.dice.seed(7217+i*19)
    街客.face(a,i)
    街客.clothes(a,i)
    for s in (-1,1):
        palm=hand(a,s,'996647' if i!=4 else 'b37e59',grip=i==2,slender=.969)
        for key,bar in [('扶担',(.033,.077,.054)),('握伞',(.02154,.077,.043))]:
            if key=='握伞' and (i not in (6,7) or s>0):continue
            if key=='扶担' and i not in (3,7):continue
            pose=Actor(15,False);pose.iscrowd=True;pose.bar=bar
            variant=hand(pose,s,'996647',slender=.969)
            assert len(palm.verts)==len(variant.verts)
            palm.keys[key]=np.asarray(variant.verts,dtype='f')
    return a if parts else a.combine()
