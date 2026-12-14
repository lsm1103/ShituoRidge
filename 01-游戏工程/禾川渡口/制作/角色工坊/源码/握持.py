"""量取两只手皮肤、所持物之间的距离。按每个造型独立计算，实机不参与。"""
from 腕口 import prepare,posed,build,ct,np,create,LAB
things={2:['檀珠'],3:[None,'灯笼'],4:['户帖'],6:['提笔'],7:['线订底册','户帖'],8:['信绳'],9:['破碗','托盘'],11:['酒壶'],12:['酒盏'],13:['清水碗'],14:['酒盏'],15:['手中工筹','竹篙']+['手中工筹']*6+['提笔'],16:['菜篮','食篮','食篮'],17:['破碗','托盘','托盘']}
def run(lib):
    import sys
    subset=set(int(i) for i in sys.argv[1:])
    path=LAB/'校验/接物距离.txt'
    existing=path.read_text().splitlines()[2:] if subset else []
    from 作坊 import names
    lib.gap.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int];lib.gap.restype=ct.c_float
    rows=[]
    for i,options in things.items():
        if subset and i not in subset:
            rows.extend(s for s in existing if s.startswith(names[i]+'　'))
            continue
        a=create(i)
        pose=np.repeat(np.eye(4)[None],26+len(a.extra),axis=0)
        for b,mat in a.pose.items():pose[b]=mat
        for n,(_,b,_,_) in enumerate(a.extra):pose[26+n]=pose[b]
        memo={}
        def triangles(g):
            if id(g) not in memo:
                prepare(g)
                memo[id(g)]=(posed(g,pose[:,:3],[]),g.active)
            return memo[id(g)]
        for slot in range(1,len(a.suits)+1):
            label=options[0 if len(options)==1 else slot-1]
            if not label:continue
            parts=[g for g in a.parts if g.slot in (0,slot)]
            props=[g for g in parts if label in g.name]
            if not props:
                print(a.name,slot,label,[g.name for g in parts],flush=True)
                continue
            values=[]
            for g in parts:
                if not hasattr(g,'skin_faces'):continue
                hand,tri=triangles(g);gaps=[]
                for obj in props:
                    p,t=triangles(obj)
                    v=np.ascontiguousarray(np.concatenate([hand,p]),'f')
                    indices=np.ascontiguousarray(t+len(hand),'i')
                    gaps.append(1000*lib.gap(v.ctypes.data,tri.ctypes.data,len(tri),indices.ctypes.data,len(indices)))
                values.append(g.name[0]+'手 '+format(min(gaps),'.2f'))
            assert len(values)==2
            line='　'.join([a.name,str(slot),label,*values])
            print(line,flush=True);rows.append(line)
    expected=sum(len(opt) if len(opt)>1 else 2 for opt in things.values())-1
    if len(rows)!=expected:raise ValueError('有手持物未匹配')
    path.write_text('原地站姿，按角色局部坐标双向取手部皮肤与物件的顶点到对面三角面的最近距离，单位毫米。双手分别列出，未持物的手可离得很远。\n人物　装束序号　手持物　左手　右手\n'+'\n'.join(rows)+'\n')
if __name__=='__main__':build(run)
