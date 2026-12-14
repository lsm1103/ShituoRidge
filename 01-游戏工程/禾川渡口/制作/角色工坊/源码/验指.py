"""按角色实际姿势检查十组指间配对。掌内的连接段不计入，甲片与指节一起算。"""
from 实测 import *
from itertools import combinations
from 角色库 import create,guest
from 作坊 import LAB
def measure(inspect,a,g):
    assert len(g.fingers)==5
    tri=np.concatenate(list(g.tri.values())).reshape(-1,3)
    faces=[]
    for (start,stop,_),(_,n,ext) in zip(g.fingers,g.roots):
        # 指根处与相邻手指共享的指蹼不作为独立手指检查。
        root=n
        fi=tri[(tri.min(1)>=start+root)&(tri.max(1)<stop)]
        assert len(fi)>0
        faces.append(fi)
    pairs=list(combinations(range(5),2))
    ind=np.ascontiguousarray(np.concatenate(faces),'i')
    off=np.cumsum([0]+[len(f) for f in faces],dtype='i')
    ip=np.asarray(pairs,'i')
    p=np.asarray(g.verts,'f')
    target=g.keys.get('拢指提铃')
    times=np.linspace(0,1,101) if target is not None else [0]
    hits=np.zeros((len(times),len(pairs)),dtype='i')
    for i,t in enumerate(times):
        pos=np.ascontiguousarray(p*(1-t)+target*t if target is not None else p,'f')
        inspect(pos.ctypes.data,ind.ctypes.data,len(faces),off.ctypes.data,len(ip),ip.ctypes.data,hits[i].ctypes.data)
    labels=['小指','无名指','中指','食指','拇指']
    notes=[]
    for j,(one,two) in enumerate(pairs):
        where=np.flatnonzero(hits[:,j])
        if len(where)>0:notes.append(labels[one]+'×'+labels[two]+f' 共 {len(where)} 次，范围 {where.min()} 至 {where.max()}，峰值 {hits[where,j].max()}')
    row='　'.join([a.name,g.name[0]+'手'+('（提灯）' if '提灯' in g.name else ''),'制作' if a.high else '实机',str(len(times)),'、'.join(notes) or '通过'])
    print(row,flush=True)
    return row
def run():
    rows=[]
    with tempfile.TemporaryDirectory() as d:
        lib=Path(d)/'intersect.dylib'
        subprocess.run(['c++','-std=c++17','-O3','-dynamiclib',str(HERE/'相交.cpp'),'-o',str(lib)],check=True)
        inspect=ct.CDLL(str(lib)).inspect
        inspect.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p];inspect.restype=None
        def hands(a):
            result=[measure(inspect,a,g) for g in a.parts if hasattr(g,'fingers')]
            assert len(result)==(3 if a.name=='阿蓠' and a.high else 2)
            rows.extend(result)
        for idx in range(18):hands(create(idx))
        for i in range(2):hands(create(i,False))
        for i,title in enumerate(['撑篙客','脚夫','盐号账房','老纤夫','青巾客','竹笠客'],2):hands(guest(i,title,True))
    (LAB/'校验/指间.txt').write_text('人物　手别　用途　姿势数　检出情况\n同手五指两两比较，不计指根共用的一圈指蹼。握铃右手从松到紧每隔百分之一检查一次。\n'+'\n'.join(rows)+'\n')
    if not all(row.endswith('通过') for row in rows):raise SystemExit(1)
if __name__=='__main__':run()
