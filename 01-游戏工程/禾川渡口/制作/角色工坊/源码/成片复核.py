"""重新打开交付的模型文件并按变形后的网格复核各装束。帧号与时间线一致，从 1 开始。"""
import bpy, sys, ctypes as ct, subprocess, tempfile, json, time
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from 作坊 import LAB,names,suits,variants
from 转台 import arr
directory=LAB/'校验'
pantsIds=(0,1,3,4,5,6,7,8,9,10,11,15,16,17)
def selects(tag):
    base=tag[0]
    if base in ('左','右') and any(k in tag for k in ('收口袖','袖山','广袖','通袖','露臂','蓝补丁')):
        return base+'袖'
    if base in ('左','右') and any(k in tag for k in ('斜裁裤','麻履','布履','胫节','足爪','赤足','足弓','腿与足')):
        return base+'腿'
    return '身'
def check(idx,inspect,folds,step=1,show=False):
    started=time.perf_counter()
    title=names[idx]
    p=LAB/'模型'/(title+'.blend')
    report=json.loads((directory/(title+'.json')).read_text())
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    assert len(arm.data.bones)==report['骨']
    assert scene.frame_end==report['帧'] and scene.frame_start==1
    for col in scene.collection.children:
        if col.name[0] in variants:
            assert col.hide_viewport==col.hide_render==(col.name[0]!='甲')
            col.hide_viewport=col.hide_render=False
    scene.frame_set(1)
    objects=sorted([o for o in scene.objects if o.type=='MESH' and o.name!='影棚弧幕'],key=lambda o:(o.get('装束',0),o.name))
    assert len(objects)==report['部件']
    tags=[];regions=[];tri=[];slots=[];count=0
    data=[];cloth=[];original=[];pleats=[]
    hasPants=idx in pantsIds
    if hasPants:
        from 作坊 import Actor,ss
        from 下装 import legs
        cut=Actor(idx,True);legs(cut)
        limits={}
        for p in cut.parts:
            if not hasattr(p,'pants_faces'):continue
            if idx==10:p.change(lambda x,y,z:(x*(1+.169*ss(.924,.339,y)),y,z))
            verts=np.asarray(p.verts,'f')
            active=p.pants_faces
            if idx==8:active=active[verts[active,1].max(1)>.372]
            limits[p.name]=verts[active.ravel()][:,[0,2,1]]
    for o in objects:
        slot=o.get('装束',0)
        tag=o.name.split('.00')[0]
        mesh=o.data
        mesh.calc_loop_triangles()
        raw=arr(mesh.loop_triangles,'vertices','i',3)
        assert len(raw)>0 and raw.min()>=0 and raw.max()<len(mesh.vertices)
        if hasPants and '斜裁裤' in tag:
            # 贴图缝焊接会重排顶点，裤边缝线也会和主布共点。按裁片的静置坐标匹配，面取自保存后的文件。
            ref=arr(mesh.vertices,'co','f',3)
            expected=set(map(tuple,np.round(limits[tag],6)))
            keep=np.asarray([tuple(pos) in expected for pos in np.round(ref,6)])
            assert keep.sum()>=len(expected)-3,(tag,int(keep.sum()),len(expected))
            sel=raw[keep[raw].all(1)]
            assert len(sel)>len(expected)*1.82
            cloth.append(sel+sum(len(p) for p in original))
            original.append(ref)
            pleats.append(np.arange(len(ref))+count)
        def insert(lbl,kind,faces):
            if not len(faces):return
            tags.append(lbl);regions.append(kind);tri.append(faces+count);slots.append(slot)
        if '前臂与手' in tag:
            s=tag[0]
            j=o.vertex_groups['LeftForeArm' if s=='左' else 'RightForeArm'].index
            fore=np.array([max(v.groups,key=lambda t:t.weight).group==j for v in mesh.vertices])
            ids=fore[raw].sum(1)>=2
            insert(s+'小臂',s+'臂',raw[ids]);insert(s+'手',s+'手',raw[~ids])
        elif selects(tag).endswith('腿'):
            z=arr(mesh.vertices,'co','f',3)[:,2]
            ids=z[raw].max(1)<.609
            insert(tag,selects(tag),raw[ids])
            insert(tag+'上段','身',raw[~ids])
        else:insert(tag,selects(tag),raw)
        n=len(mesh.vertices)
        data.append((o,count,count+n,o.parent!=arm or not any(k.type=='ARMATURE' for k in o.modifiers)))
        count+=n
    points=np.empty((count,3),'f')
    pairs=[];label=[];outfits=[];testsets=defaultdict(int)
    def pair(i,j):
        if i==j or slots[i] and slots[j] and slots[i]!=slots[j]:return
        if (i,j) in pairs or (j,i) in pairs:return
        pairs.append((i,j));label.append(tags[i]+' × '+tags[j]);outfits.append(max(slots[i],slots[j]))
        testsets[outfits[-1]]+=1
    for i,q in enumerate(regions):
        if q in ('左手','右手','左臂','右臂'):
            for j,r in enumerate(regions):
                if r in ('左手','右手','左臂','右臂') and q[0]==r[0]:continue
                if q[1]=='臂' and r==q[0]+'袖':continue
                pair(i,j)
        if q=='左腿':
            for j,r in enumerate(regions):
                if r=='右腿':pair(i,j)
    def compare(left,right):
        for i,u in enumerate(tags):
            if u.startswith(left):
                for j,v in enumerate(tags):
                    if v.startswith(right):pair(i,j)
    if idx==0:
        compare('Bell','Clapper')
        compare('提绳',('交领','下摆','驴首','背篓','盐包','肩背','束腰','腰绳','左 · 收口袖','右 · 收口袖','左 · 斜裁','右 · 斜裁'))
        compare(('Bell','Clapper'),('交领','下摆','驴首','背篓','盐包','肩背','束腰','左 · 收口袖','右 · 收口袖','左 · 斜裁','右 · 斜裁'))
    if idx==4:
        # 验帖和夜访各自随动作再查宽袖、内外摆、腰带与悬铃。
        extra=(('通袖','下袍'),('交绳','下袍'),('交绳','差袍'),('斜裁裤','下袍'),('长褶衬裙','下袍'),
               ('户帖','通袖'),('户帖','交绳'),('户帖','斜襟'),('验籍铃','下袍'),('户帖','差袍'),
               ('户帖','左手'),('户帖','右手'),('斜裁裤','长褶衬裙'),('交绳','通袖'),('验籍铃','通袖'))
        for l,r in extra:
            for i,u in enumerate(tags):
                if l in u:
                    for j,v in enumerate(tags):
                        if r in v:pair(i,j)
    if idx==13:
        compare(('象鼻','象首'),('清水碗','左 · 通袖','右 · 通袖','象牙珠','披帛'))
        compare('象鼻',('左耳','右耳','鎏金腰扣','左象牙','右象牙'))
        compare(('左象牙','右象牙'),('清水碗','左 · 通袖','右 · 通袖','披帛'))
        compare('清水碗',('象牙珠','披帛','左 · 通袖','右 · 通袖'))
    if idx in (12,14):compare('酒盏',('狮面','鬃 ·','鹰首','钩喙','冠羽','左 · 通袖','右 · 通袖','礼服','鎏金腰扣'))
    if idx in (9,17):compare(('托盘','破碗'),('兽面','左 · 收口袖','右 · 收口袖','围裙'))
    assert all(q in regions for q in ('左手','右手','左臂','右臂','左腿','右腿')),(title,tags)
    indices=np.ascontiguousarray(np.concatenate(tri),'i')
    off=np.cumsum([0]+[len(f) for f in tri],dtype='i')
    ip=np.ascontiguousarray(pairs,'i')
    samples=sorted(set(range(1,scene.frame_end+1,step))|{scene.frame_end})
    hits=np.zeros((len(samples),len(pairs)),'i')
    clothHits=[]
    if cloth:
        assert len(cloth)==2
        flat=np.concatenate(cloth).ravel()
        xyz,first,local=np.unique(np.round(np.concatenate(original)[flat],6),axis=0,return_index=True,return_inverse=True)
        clothIds=np.concatenate(pleats)[flat[first]];ctri=local.reshape(-1,3)
        ids=ctri.T;ctri=np.ascontiguousarray(ctri[(ids[0]!=ids[1])&(ids[0]!=ids[2])&(ids[1]!=ids[2])],'i')
        marked=np.empty((4096,2),'i')
    if show:print(title,list(zip(tags,regions,slots)),flush=True)
    for k,frame in enumerate(samples):
        scene.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        inv=arm.matrix_world.inverted()
        for o,a,b,prop in data:
            ob=o.evaluated_get(graph);dest=points[a:b]
            ob.data.vertices.foreach_get('co',dest.ravel())
            if prop:
                m=np.array(inv@ob.matrix_world,'f')
                dest[:]=dest@m[:3,:3].T+m[:3,3]
        assert np.isfinite(points).all()
        if cloth:
            band=np.ascontiguousarray(points[clothIds],'f')
            n=folds(band.ctypes.data,ctri.ctypes.data,len(ctri),marked.ctypes.data,len(marked))
            if n:
                if '定位' in sys.argv and len(clothHits)<3:
                    rows=ctri[marked[:min(n,8)]]
                    print(frame,n,'静置包围',xyz[rows].min((0,1,2)),xyz[rows].max((0,1,2)),flush=True)
                    print('首组',xyz[rows[0]],'变形',band[rows[0]],flush=True)
                clothHits.append((frame,n))
        inspect(points.ctypes.data,indices.ctypes.data,len(tags),off.ctypes.data,len(pairs),ip.ctypes.data,hits[k].ctypes.data)
    if hasPants:
        assert cloth,'主裤面未找到'
        message=f'{title}　{len(samples)} 帧　检出裤面自身交叉 {len(clothHits)} 帧'
        print(message,clothHits[:4],flush=True)
        if step==1:(directory/(title+'裤面.txt')).write_text(message+'\n'+''.join(f'第 {f} 帧　{n} 对\n' for f,n in clothHits))
    lines=[];total=len(clothHits)
    for s,name in enumerate(suits[idx],1):
        which=np.flatnonzero(np.isin(outfits,[0,s]))
        active=hits[:,which]
        found=int((active.sum(1)>0).sum());total+=found
        issues=[]
        for j in which:
            f=np.flatnonzero(hits[:,j])
            if len(f):issues.append(f'{label[j]} {len(f)}帧，首末 {samples[f[0]]} 至 {samples[f[-1]]}，峰值 {hits[:,j].max()} 在第 {samples[hits[:,j].argmax()]} 帧')
        row='　'.join([title,variants[s-1]+' '+name,str(len(samples)),str(len(which)),str(found)]+issues)
        print(row,flush=True);lines.append(row)
    if step==1:
        d=directory/'逐帧';d.mkdir(exist_ok=True)
        (d/(title+'.txt')).write_text('\n'.join(lines)+'\n')
    print(title,'耗时',round(time.perf_counter()-started,1),'秒',flush=True)
    return total
def combine():
    header='人物　造型　采样帧数　配对组数　检出相交的帧数　说明（时间线从 1 开始）'
    rows=[];errors=0;frames=0
    clothRows=[];clothFrames=0;clothErrors=0
    for i,name in enumerate(names):
        file=directory/'逐帧'/(name+'.txt')
        assert file.stat().st_mtime >= (LAB/'模型'/(name+'.blend')).stat().st_mtime, name+' 需要重测'
        lines=file.read_text().splitlines()
        assert len(lines)==len(suits[i])
        if i in pantsIds:
            cloth=directory/(name+'裤面.txt')
            assert cloth.stat().st_mtime >= (LAB/'模型'/(name+'.blend')).stat().st_mtime, name+' 裤面需要重测'
            n=int(lines[0].split('　')[2])
            report=cloth.read_text().splitlines()
            count=int(report[0].split(' ')[-2])
            assert report[0]==f'{name}　{n} 帧　检出裤面自身交叉 {count} 帧'
            assert count==len(report)-1
            clothRows.extend(report)
            clothFrames+=n
            clothErrors+=count
        rows.extend(lines)
        for line in lines:
            _,_,n,_,err,*extra=line.split('　')
            frames+=int(n);errors+=int(err)
    note=f'共 {len(names)} 份文件，{len(rows)} 套装束，逐套合计 {frames} 帧，检出 {errors} 帧。'
    pantsNote=f'共 {len(pantsIds)} 份有斜裁裤的文件，各查主裤面一次，合计 {clothFrames} 帧，检出自身相交 {clothErrors} 帧。'
    (directory/'裤面复核.txt').write_text('\n'.join([pantsNote,'多套装束共用的主裤面按文件计一次。袍摆、腰带和其他布层不在此项之内。']+clothRows)+'\n')
    print(note,pantsNote)
    (directory/'手臂与衣装.txt').write_text('\n'.join([note,'复核 Blender 实际变形网格。比较手与对侧手臂、衣装、身躯、头面、配件和手持物，另查小臂与非相邻衣物、裆下左右腿。','肩肘腕接缝、同侧袖内小臂、手掌内部和所有布层之间不在这项统计内。',header]+rows)+'\n')
    if errors or clothErrors:raise SystemExit(1)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if '汇总' in args:combine()
    else:
        with tempfile.TemporaryDirectory() as d:
            lib=Path(d)/'contact.dylib'
            subprocess.run(['c++','-std=c++17','-O3','-dynamiclib',str(HERE/'相交.cpp'),'-o',str(lib)],check=True)
            shared=ct.CDLL(str(lib))
            folds=shared.folds
            folds.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int];folds.restype=ct.c_int
            inspect=shared.inspect
            inspect.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p];inspect.restype=None
            total=0
            for idx in args[0].split(','):total+=check(int(idx),inspect,folds,int(args[1]) if len(args)>1 else 1,'分组' in args)
            print('有交叉的造型帧数',total)
            if total:raise SystemExit(1)
