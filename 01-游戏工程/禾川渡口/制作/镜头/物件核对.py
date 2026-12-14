"""将保存的三件活动网格逐帧还原到游戏坐标，检查各自的变换与投影。"""
from pathlib import Path
import sys,json,csv,argparse
import bpy,numpy as np
from math import cos,sin,radians,exp,tau
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from 成片 import SCAPE,DEST,PLAN,RATE,ROOT
from 活动网格 import BODIES
from 验视差 import readcameras
SWAP=np.eye(4)[[0,2,1,3]]
PIVOT=json.loads((SCAPE/'Echo.json').read_text())['pivot']
POSE=readcameras()

def rotate(axis,r):
    i,j=(axis+1)%3,(axis+2)%3
    out=np.eye(4)
    out[i,i]=out[j,j]=cos(r)
    out[i,j]=-sin(r)
    out[j,i]=sin(r)
    return out

def move(x,y,z):
    out=np.eye(4)
    out[:3,3]=[x,y,z]
    return out

def movement(f,title):
    t=(f-1)/RATE
    if '铜钟' in title:
        age=max(0,(f-855)/RATE)
        return move(*PIVOT)@rotate(0,radians(6.11)*exp(-.31*age)*sin(2.37*age))@move(*[-d for d in PIVOT])
    if '木轮' in title:
        return move(14.63,3.108,20.72)@rotate(1,radians(51.3))@rotate(2,-t*tau/33.6)
    if '渡船' in title:
        p=move(6.315,.039*sin(t*1.827)+.019*sin(t*.622),26.41)
        tilt=rotate(0,radians(.431)*sin(t*1.087))
        roll=rotate(2,radians(.917)*sin(t*1.553))
        return p@tilt@roll
    raise ValueError(title)

def camera(p):
    z=np.array(p[3:6],float);z/=np.linalg.norm(z)
    x=np.asarray([z[2],0.,-z[0]]);x/=np.linalg.norm(x)
    y=np.cross(z,x)
    f=p[6]*2560/36
    return np.vstack([f*x,-f*y,z])@move(*[-v for v in p[:3]])[:3]

def load(area):
    file,names=BODIES[area]
    with bpy.data.libraries.load(str(HERE.parent/file),link=False) as (src,dst):
        dst.objects=names
    queue=[]
    for body in dst.objects:
        obj=body
        while obj:
            if obj.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(obj)
            obj=obj.parent
        coords=np.empty(len(body.data.vertices)*3,np.float32)
        body.data.vertices.foreach_get('co',coords)
        vert=np.vstack([coords.reshape(-1,3).T,np.ones(len(coords)//3)])
        queue.append((body,SWAP@vert))
    bpy.context.view_layer.update()
    return queue

def measure(frame,obj,vertices,graph,view):
    model=SWAP@np.array(obj.evaluated_get(graph).matrix_world)@SWAP
    run=movement(frame,obj.name)
    delta=(model-run)[:3]@vertices
    diff=1000*np.sqrt(np.max(np.einsum('ij,ij->j',delta,delta)))
    a=(view@model)@vertices
    b=(view@run)@vertices
    keep=(a[2]>.1)&(b[2]>.1)&(np.abs(b[0])<1280*b[2])&(np.abs(b[1])<720*b[2])
    peak=None
    if keep.any():
        im=a[:2,keep]/a[2,keep]-b[:2,keep]/b[2,keep]
        peak=np.sqrt(np.max(np.einsum('ij,ij->j',im,im)))
    return (frame,obj.name,diff,peak)

def check_curves():
    # 这里核对的是录制游山时的钟摆、木轮和系泊状态。不把剧情结束时的离岸位移混进来。
    rules={
      'FerryStage.cs':('newVector3(14.63f,3.108f,20.72f)','Quaternion.Euler(0,51.3f,0)*Quaternion.AngleAxis(-clockTime*(360f/33.6f),Vector3.forward)','Moored=newVector3(6.315f,0,26.41f)'),
      'FerryWalk.cs':('floatlife=clockTime', '.039f*Mathf.Sin(life*1.827f)+.019f*Mathf.Sin(life*.622f)','Quaternion.Euler(.431f*Mathf.Sin(life*1.087f),turn,.917f*Mathf.Sin(life*1.553f))'),
      'EchoTrail.cs':('visitTime-(855f-1)/24f','6.11f*Mathf.Exp(-.31f*at)*Mathf.Sin(2.37f*at),Vector3.right','hinge-q*hinge,q'),
      'Journey.cs':('clockTime=time;',)
    }
    for file,items in rules.items():
        code=''.join((ROOT/'Hechuan/Assets/Scripts'/file).read_text().split())
        if any(test not in code for test in items):raise ValueError(f'{file} 公式已更新，复核前请核对变换')
    assert RATE==24

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--记录',action='store_true')
    opts=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    check_curves()
    rows=[]
    lines=['入岭听泉 · 三件活动物件的空间位置','',
        '从重开的总景中单独载入铜钟、水轮、渡船和各自负责转动的父级。逐个整数帧求出实体顶点的位置，再和本作游山模式的游戏公式比较。游戏坐标按横向、高度、纵深排列。逐帧记录的偏差取全部顶点中的最大值。',
        '把两组坐标分别投到同一台 2560 × 1440 的主镜相机。投影偏差只检查视锥内的顶点，不剔除被前景盖住的部分。它是几何投影的误差，与视频光流实测值含义不同。这里按游戏公式用双精度重算，并非游戏引擎内的每顶点读回。渡船取游山系泊状态，实玩离岸另见《停泊间隙.txt》。','']
    for area in (0,1):
        queue=load(area)
        graph=bpy.context.evaluated_depsgraph_get()
        for seg in PLAN:
            if seg['place']!=area:continue
            for f in range(seg['first'],seg['last']+1):
                bpy.context.scene.frame_set(f)
                view=camera(POSE[f])
                for obj,vertices in queue:
                    rows.append(measure(f,obj,vertices,graph,view))
        for obj,vertices in queue:
            sub=[r for r in rows if r[1]==obj.name];located=[r for r in sub if r[3] is not None]
            m=max(sub,key=lambda r:r[2])
            p=max(located,key=lambda r:r[3])
            lines.append(f'{obj.name}　{len(sub)} 帧，每帧 {vertices.shape[1]:,} 个顶点。{len(located)} 帧有顶点进入视锥。最大空间差 {m[2]:.5f} 毫米，在第 {m[0]} 帧。最大投影差 {p[3]:.6f} 像素，在第 {p[0]} 帧。')
            if m[2]>=.05 or p[3]>=.01:raise ValueError(f'请复核{obj.name}的父级或转动顺序')
    if len(rows)!=1848:raise ValueError('三件物件求值不全')
    lines+=['','钟和水轮只有一根转轴。系泊渡船先侧倾、后俯仰。Blender 在交换纵深与高度后用 YXZ 欧拉顺序重现相同的转动。']
    print('\n'.join(lines[5:8]))
    if opts.记录:
        dest=DEST/'测量'
        (dest/'逐帧物件.txt').write_text('\n'.join(lines)+'\n')
        with (dest/'逐帧物件.csv').open('w',encoding='utf-8-sig',newline='') as fp:
            out=csv.writer(fp)
            out.writerow(['帧','网格','最大位置差毫米','视锥内最大投影差像素'])
            out.writerows([i,n,round(mm,6),round(px,6) if px is not None else ''] for i,n,mm,px in rows)

if __name__=='__main__':main()
