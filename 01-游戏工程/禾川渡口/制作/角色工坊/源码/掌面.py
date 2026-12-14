"""前臂、掌面、虎口和五指共边。指蹼是两根手指共用的一段边，不用交叠的球填缝。"""
from 作坊 import *
from 手骨 import digit_tone

class Palm:
    def __init__(self,g,s,high,c):
        self.g=g;self.left=s<0;self.c=c
        # 四个并排的指根，每个截面有掌侧、背侧、桡侧、尺侧四段。
        self.a,self.d=(6,6) if high else (3,2)
        self.n=self.a*8+2*self.d
        self.tot=(self.a+self.d)*2
        self.lo,self.hi=(-3,9) if high else (-1,5)
        self.low,self.up=5,13
        self.high=high
        self.skin=[];self.relax={}
        self.bases=[];self.rings=[]
        self.row_count=50 if high else 20
        self.parts=[]
        g.seamless=True
        g.structure=[]
        g.skin_faces=[]
    def face(self,a,b,c):
        tri=(a,c,b) if self.left else (a,b,c)
        self.g.tri['Skin'].extend(tri)
        self.g.skin_faces.append(tri)
    def join(self,lo,hi,omit=()):
        assert len(lo)==len(hi)
        for i in range(len(lo)):
            if i in omit:continue
            j=(i+1)%len(lo)
            self.face(lo[i],lo[j],hi[i]);self.face(lo[j],hi[j],hi[i])
    def pt(self,pos,u,v,fac=1,soft=0):
        idx=self.g.point(pos,(u,v),tint(self.c,fac))
        if soft:self.relax[idx]=soft
        return idx
    def forearm(self,rows,fn,shade,weight):
        n=self.n
        for j in range(rows+1):
            ring=[]
            for i in range(n):
                u,v=i/n,j/rows
                ring.append(self.g.point(fn(u,v),(u,v),shade(u,v),bone=weight(v)))
            if j:self.join(self.last,ring)
            else:
                pos=tuple(np.mean([self.g.verts[idx] for idx in ring],axis=0))
                end=self.g.point(pos,(.5,0),shade(.5,0),bone=weight(0))
                for i in range(n):self.face(ring[(i+1)%n],ring[i],end)
            self.last=ring
        self.g.structure.append((self.last,'腕'))
    def attach(self,q,surface):
        self.q=q
        a=self.a;d=self.d;n=self.n
        left=d//2+4*a
        top=d//2
        x=[-.0402,-.02062,-.00016,.02088,.04096]
        y=[.0624,.0691,.0738,.072,.0688]
        z=[.00621,.00946,.01001,.00986,.00648]
        def at(k):
            if k<=top or k>=n-top:
                u=(k if k<=top else k-n)/top
                return q(y[-1]+.0008*(1-u*u),x[-1]+.00176*(1-u*u),z[-1]*u-.00142)
            if left<=k<=left+d:
                u=1-(k-left)*2/d
                return q(y[0]+.00071*(1-u*u),x[0]-.00152*(1-u*u),z[0]*u-.00142)
            front=k<left
            w=(left-k)/a if front else (k-left-d)/a
            j=min(3,int(w));t=w-j
            spread=sin(pi*t)
            u=(1-t)*x[j]+t*x[j+1];l=(1-t)*y[j]+t*y[j+1]
            v=(1-t)*z[j]+t*z[j+1]
            # 骨节形成很小的山峰。掌侧柔软，手背留下屈指肌腱间的浅沟。
            return q(l+.00091*spread,u,(1 if front else -1)*(v+spread*(.00332 if front else .00431))-.00142)
        rows=[self.last]
        for j in range(1,21):
            ring=[]
            for i in range(n):
                u=i/n;v=j/36
                p=surface(u,v)
                if j>10:
                    # 以手腕到指根的真实长度等距放样，避免直接插值造成掌缘折返。
                    t=(j-10)/10
                    anchor=surface(u,10/36);mid=surface(u,13/36)
                    tip=at(i)
                    guide=add(tip,sub(q(-.0132,-.00113*cos(tau*u),.00312*sin(tau*u)),q(0,0,0)))
                    p=add(add(m(anchor,(1-t)**3),m(mid,3*(1-t)**2*t)),add(m(guide,3*t*t*(1-t)),m(tip,t**3)))
                omit=j>self.low and j<self.up and i in {k%n for k in range(self.lo+1,self.hi)}
                if omit:ring.append(None);continue
                gentle=.565 if j>=16 else 0
                if self.low-1<=j<=self.up+1 and i in {k%n for k in range(self.lo-1,self.hi+2)}:gentle=.76
                shade=.928+.025*sin(tau*u)+.019*cos(4*tau*u)
                if left+d<=i<=n-top:
                    # 掌骨从手腕向四个指根散开。背侧在关节上方抬起，掌侧仍服贴于提绳或器皿。
                    bone=(i-left-d)/a
                    spread=sin(pi*bone)**2
                    run=ss(5,13,j)*ss(21,18,j)
                    pad=bump(j,17.4,2.36)*ss(21,19,j)
                    deep=sin(pi*bone/4)**.53
                    lift=(.00139*run+.00269*pad)*(spread-.29)*deep
                    if self.high:
                        ridge=bump(abs((bone%1)-.5),0,.176)
                        lift+=self.detail*deep*(.00158*run*(ridge-.29)+.00181*pad*(spread-.29))
                        shade+=self.detail*deep*(.093*(ridge-.48)*run-.048*pad)
                    p=add(p,sub(q(0,0,-lift),q(0,0,0)))
                    shade+=deep*((spread-.45)*.076*run-.076*pad)
                ring.append(self.pt(p,u,v,shade,gentle))
            omit={k%n for k in range(self.lo,self.hi)} if self.low<j<=self.up else set()
            self.join(rows[-1],ring,omit)
            rows.append(ring)
        self.rings=rows
        self.last=rows[-1]
        # 三条指缝，各自给相邻两个指根反向使用。
        div=[]
        for k in range(5):
            i=left-k*a
            j=left+d+k*a
            if k==0:row=[self.last[(i+r)%n] for r in range(d+1)]
            elif k==4:row=[self.last[(i-r)%n] for r in range(d+1)]
            else:
                row=[self.last[i]]
                for l in range(1,d):
                    u=1-2*l/d
                    p=q(y[k]+(.005 if k!=1 else .0038)*(1-u*u),x[k],z[k]*u-.00124)
                    row.append(self.pt(p,k/4,l/d,.87,.57))
                row.append(self.last[j%n])
            div.append(row)
        for k in range(4):
            base=list(reversed(div[k+1]))[top:]
            base.extend(self.last[left-a*k-i] for i in range(a-1,0,-1))
            base.extend(div[k])
            base.extend(self.last[(left+d+k*a+i)%n] for i in range(1,a))
            base.extend(list(reversed(div[k+1]))[:top])
            assert len(base)==self.tot
            self.bases.append(base)
        # 掌边开口转为大拇指的第一圈，虎口与手掌连续。
        lo,hi=self.lo,self.hi
        th=[rows[self.low][k%n] for k in range(lo,hi)]
        th+=[rows[j][hi%n] for j in range(self.low,self.up)]
        th+=[rows[self.up][k%n] for k in range(hi,lo,-1)]
        th+=[rows[j][lo%n] for j in range(self.up,self.low,-1)]
        ix=(hi-lo)//2
        self.bases.append(th[ix:]+th[:ix])
        self.g.structure.extend((ring,'指根')for ring in self.bases)
    def finger(self,k,loc,shade):
        g=self.g
        prev=base=self.bases[k]
        thumb=k==4
        n=len(base);m0=self.row_count
        # 拇指由掌侧的鱼际向外展，在第一指节前平顺地过渡到圆截面。
        start=round(m0*.4) if thumb else round(m0*.2)
        ext=9 if thumb and self.high else 6 if thumb else start
        ring_count=0
        for j in range(1,ext+(m0-start)):
            end=j>=ext
            f=min(1,j/ext)
            v=(start+max(0,j-ext))/m0
            ring=[]
            for b in range(n):
                u=b/n
                theta=u*tau+(.0 if thumb else pi/2)
                p=loc(v,theta)
                if not end:
                    here=g.verts[base[b]]
                    q=loc(v+1/m0,theta)
                    if thumb:
                        # 大鱼际先从掌面向外生长，再沿拇指节方向接入；内侧转弯半径小于外侧。
                        shift=sub(self.q(.002,.017+.0072*cos(theta),.006+.008*sin(theta)),self.q(0,0,0))
                        h1=add(here,shift)
                        h2=add(p,m(sub(p,q),ext*.34))
                        p=add(add(m(here,(1-f)**3),m(h1,3*f*(1-f)**2)),add(m(h2,3*f*f*(1-f)),m(p,f**3)))
                    else:
                        p=lerp(here,p,f)
                strength=shade(u,v)
                strength*=1-(.102*bump(v,.397,.048)+.084*bump(v,.678,.036))*(.79+.211*cos(theta))
                if self.high:
                    strength=digit_tone(strength,v,theta,thumb,self.detail)
                if not end:strength=.908+(strength-.908)*f
                ring.append(self.pt(p,u,v,strength,.64*(1-j/(ext+2)) if j<ext+2 else 0))
            self.join(prev,ring)
            prev=ring;ring_count+=1
        # 单顶点封指尖，保留圆润指腹，不用悬空的截面。
        cap=self.pt(loc(1,0),.5,1,1.05)
        for i in range(n):self.face(prev[i],prev[(i+1)%n],cap)
        self.parts.append((n*ring_count+1,n,ext))
    def finish(self):
        g=self.g
        # 只松弛分支和接缝的邻环，不移动接物的指腹、指甲和腕口。
        tris=np.array(g.skin_faces,dtype='i')
        assert np.all(tris>=0)
        ids=np.asarray(list(self.relax),dtype='i')
        fac=np.asarray(list(self.relax.values()))[:,None]
        p=np.array(g.verts)
        t=tris[np.isin(tris,ids).any(1)]
        e=np.concatenate((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]))
        e=np.unique(np.concatenate((e,e[:,::-1])),axis=0)
        e=e[np.isin(e[:,0],ids)]
        div=np.bincount(e[:,0],minlength=len(p))[ids,None]
        for k in range(5):
            acc=np.zeros_like(p)
            np.add.at(acc,e[:,0],p[e[:,1]])
            p[ids]+=(acc[ids]/div-p[ids])*fac*(.82 if k<3 else .36)
        for k in ids:g.verts[k]=tuple(p[k])
        g.roots=self.parts
