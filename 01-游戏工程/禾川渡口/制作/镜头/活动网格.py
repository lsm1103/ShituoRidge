"""从保存过的 Blender 总景读取钟、木轮和渡船。只求值变换曲线，不执行文件脚本。"""
from pathlib import Path

import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

MODEL=Path(__file__).resolve().parents[1]
BODIES=(('初见狮驼岭.blend',['听泉·九响铜钟']),
        ('禾川渡口.blend',['水碓·木轮','渡船']))
# 游戏坐标是横、高、深。Blender 的竖直轴在第三列。
SWAP=Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))

class Item:
    def __init__(self,body,graph):
        self.name=body.name
        self.obj=body
        self.tree=BVHTree.FromObject(body,graph)

    def view(self,eye,at,other):
        forward=SWAP@at
        future=SWAP@other
        back=forward.inverted()
        origin=back@eye
        rotate=back.to_3x3()
        def intersect(direction):
            xyz,_,_,_=self.tree.ray_cast(origin,(rotate@direction).normalized())
            if xyz is None:return None
            world=forward@xyz
            return (world-eye).length,self.name,world,future@xyz
        return intersect

def append(area):
    scene=bpy.context.scene
    filename,names=BODIES[area]
    with bpy.data.libraries.load(str(MODEL/filename),link=False) as (src,dst):
        assert set(names).issubset(src.objects)
        dst.objects=names
    for obj in dst.objects:
        # 木轮和铜钟绕各自的父级空物体转动。父级也要参与逐帧求值。
        while obj:
            if obj.name not in scene.objects:scene.collection.objects.link(obj)
            obj=obj.parent
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    items=[Item(body,deps) for body in dst.objects]
    def matrices(frame):
        scene.frame_set(frame)
        return [m.obj.evaluated_get(deps).matrix_world.copy() for m in items]
    def setup(f,g,start,end):
        a=matrices(f)
        b=matrices(g)
        if f>=855 and any(x==y for x,y in zip(a,b)):
            raise ValueError('活动物件在两帧间没有变换，请核对动画曲线')
        def scene_rays(eye,first,last):
            rays=[m.view(eye,x,y) for m,x,y in zip(items,first,last)]
            def at(v):
                return min((hit for ray in rays if (hit:=ray(v))),key=lambda h:h[0],default=None)
            return at
        return scene_rays(start,a,b),scene_rays(end,b,a)
    return setup

def dynamic_point(x,y,v,q,ray,project,start,end,axis,label,depth,first,last,valid):
    # 首帧命中活动物件时保留该点。另记在末帧有没有被遮挡，不能按实测误差大小决定保留与否。
    hit=first(v)
    if hit is None:return None
    d,name,a,b=hit
    if label and name not in label and depth+.002<d:return None
    if d<.15:return None
    p=b-end
    u,w=project(p)
    # 末帧移出画面的点仍属于首帧遮挡统计。只有下方第二组选点要求两帧都在画内。
    anchor=project(a-end)
    dz=(a-start).dot(axis)
    visible=valid(u,w)
    if visible:
        toward=p.normalized()
        other=last(toward)
        target,dist=ray(end,toward,p.length+.05)
        visible=bool(other and name==other[1] and abs(other[0]-p.length)<.02 and
                     (not target or name in target or dist+.02>=p.length))
    idx=q.setdefault(name,len(q))
    return (x,y,u,w,dz,a.x,a.y,a.z,idx,*anchor,int(visible))
