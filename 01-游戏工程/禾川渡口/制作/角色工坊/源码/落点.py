"""直接从场景网格量到鞋底与凳面，供调节静态人物的脚、膝与坐姿。"""
from 场景接触 import *
def run(lib):
    setup(lib)
    results=[]
    for fn in sorted((TEST/'新版').glob('*.bin')):
        if not Path(str(fn)+'.space').is_file() or fn.stem.startswith(('过桥','挥手')):continue
        job=fn.stem
        s=np.fromfile(str(fn)+'.space','f').reshape(3,4)
        role,mats,w=frames(fn);a=geometry('Travelers')[role]
        feet=classify(a)[1][7:9]
        mats=mats[::12]
        env=surface(fn,True)
        center=np.linalg.inv(s[:,:3])
        v=np.concatenate([p[t] for p,t in env.values()])
        def dist(pts,faces,t):
            if not len(t):return float('inf')
            p=np.ascontiguousarray(np.concatenate([pts,t.reshape(-1,3)])@center.T,'f')
            one=np.ascontiguousarray(faces,'i')
            other=np.arange(len(pts),len(p),dtype='i')
            return lib.gap(p.ctypes.data,one.ctypes.data,len(one),other.ctypes.data,len(other)//3)*1000
        seat=job.startswith('船客')
        small=[t[a.p[t,1].min(1)<.029] for t in feet]
        lower=np.concatenate(feet);lower=lower[a.p[lower,1].min(1)>.58]
        stat=[[],[]]+([[]] if seat else [])
        for m in mats:
            posed=skin(a,a.p,m)
            for j,f in enumerate(small+([lower] if seat else [])):
                lo=posed[f].min((0,1))-.12;hi=posed[f].max((0,1))+.12
                sub=v[((v.min(1)<hi)&(v.max(1)>lo)).all(1)]
                stat[j].append(dist(posed,f,sub))
        line=job+'　'+'　'.join(tag+' %.2f 至 %.2f'%(min(d),max(d))for tag,d in zip(('左脚','右脚','凳面'),stat))
        results.append(line);print(line,flush=True)
    (Path(__file__).resolve().parents[1]/'校验/静态落点.txt').write_text('约每 0.4 秒取一帧，量鞋底与近邻场景、乘客大腿与座椅的最小间隙（毫米），不作相交判定。\n'+'\n'.join(results)+'\n')
if __name__=='__main__':build(run)
