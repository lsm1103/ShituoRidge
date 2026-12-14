"""山门狮面铺首。以门板为基面，在原铜环所在的门扇内铸造。

尺寸用毫米，局部纵坐标从铺首中心向上量，厚度往门外量。
门扇打开时按材质和位置选点，铜器和深色嵌件分别沿用 Gold、Iron。
"""
from math import sin, cos, pi, tau, exp, hypot
from 坊 import clamp, crv, mix, tint


def _hill(x, y):
    return exp(-x*x-y*y)


class _Foundry:
    def __init__(self, g, q, x):
        self.g, self.q, self.x = g, q, x

    def pin(self, p):
        u, v, d, polish = p
        # 凹部留铜绿，光落在起棱处。门扇各有雨痕，铸模仍是一副。
        a = u + self.x*313
        patina = (.39 + .21*sin(.046*a+.021*v) + .24*cos(.023*a-.037*v+.012*d)
                  + .19*sin(.131*a+.017*v-.054*d))
        k = clamp((patina-.373)*.93) * (1-.72*clamp(polish))
        base = mix('574b38','a8895b',clamp(polish+.223))
        base = mix(base,'c39e63',clamp((polish-.777)*1.91))
        metal = mix(base, '39655d', k)
        col = tint(metal, (.947+.042*sin(.081*a+.205*v)+.035*cos(.317*a-.123*d))
                   *clamp(1.27+polish,.49,1))
        return self.g.point(self.q(self.x+.001*u, 1.986+.001*v, -.001*d),
                            ((u+.317*d)*.002, (v+.29*d)*.002), col)

    def solid(self, sections, key='Gold', loop=False, reverse=False):
        """剖圈首尾共点，使曲面法线越过接缝连续。非闭合路径锻实两端。"""
        mesh = self.g.tri[key]
        start = len(self.g.verts)
        n = len(sections[0])
        count = len(sections)
        for row in sections:
            for p in row:
                self.pin(p)
        for j in range(count if loop else count-1):
            a = start+j*n
            b = start+(j+1)%count*n
            for i in range(n):
                k = (i+1)%n
                mesh.extend((a+i,b+i,a+k, a+k,b+i,b+k) if reverse else
                            (a+i,a+k,b+i, a+k,b+k,b+i))
        if loop:
            return
        for j in (0,count-1):
            c = self.pin(tuple(sum(z)/n for z in zip(*sections[j])))
            for i in range(n):
                a = start+j*n+i
                b = start+j*n+(i+1)%n
                mesh.extend((c,b,a) if (j==0) != reverse else (c,a,b))

    def vein(self, side, path, burn=.7, cuts=3, n=9, key='Gold', ridge=0):
        """以正面线、半宽、半厚扫出弧脊。鬃毛的铸脊在弯处随卷云转向。"""
        pts = crv(path,cuts)
        depth = .249 if n>=12 else .317
        rows = []
        for j, (x,y,d,w,h) in enumerate(pts):
            u,v = pts[max(j-1,0)][:2]
            a,b = pts[min(j+1,len(pts)-1)][:2]
            dx,dy = side*(a-u),b-v
            length = hypot(dx,dy)
            row = []
            for i in range(n):
                t = tau*i/n
                # 有回纹的地方把剖面采样集中到正面，圆弧中留两道浅刻。
                if ridge:
                    t -= .349*sin(t)
                co = cos(t)
                r = w*sin(t)/length
                groove = ridge*max(0.,co)**3*(.5-.5*cos(8*t))
                row.append((side*x-r*dy,y+r*dx,d-h*(1-co+groove*depth),
                            burn-.57*(1-co)-.54*groove))
            rows.append(row)
        self.solid(rows,key)

    def pearl(self,x,y,d,r):
        # 半埋在铜胎内的连珠，根部发暗，常磨到的珠尖露出黄铜色。
        rows = []
        for radius,z,k in [(.82,-2,-.24),(1,-.42,.26),(.86,.18,.74),(.43,.51,1)]:
            rows.append([(x+r*radius*sin(i*tau/9),y+r*radius*cos(i*tau/9),d+z*r,k)
                         for i in range(9)])
        self.solid(rows)

    def skin(self, profiles, sculpt, n, cuts):
        """横截面环绕脸膛。背后藏在底板内，绝大部分分段留给正面和侧颊。"""
        rows = []
        for y,w,h in crv(profiles,cuts):
            row = []
            for i in range(n+8):
                a = pi*(i/n-.5) if i<=n else pi*(.5+(i-n)/8)
                x = w*sin(a)
                if i<=n:
                    d, polish = sculpt(x,y,h,cos(a))
                else:
                    d, polish = sculpt(x,y,h,0)
                    d += 33*cos(a)
                row.append((x,y,d,polish))
            rows.append(row)
        self.solid(rows,reverse=True)

    def plate(self):
        # 钟口的花边与双弦纹缩进门板。内浅槽在云鬃之间露出。
        rows = []
        for scale,d,luster in [
            (.964,98,-.36),(.993,109,-.12),(1,133,.34),(.991,145,.71),
            (.974,149,.65),(.958,149,.19),(.948,143,-.16),(.935,145,.08),
            (.922,154,.73),(.901,159,.41),(.849,166,-.13),(.677,184,-.21),
            (.38,205,-.08)]:
            row = []
            for i in range(84):
                a = tau*i/84
                r = scale*(.981-.017*cos(14*a)+.002*cos(7*a))
                row.append((312*r*sin(a),365*r*cos(a),d,luster))
            rows.append(row)
        self.solid(rows)

    def mane(self,s):
        # 云首由颊骨向外生出，露出两道棱脊，卷尾沉回云根。
        curl = [(-38,-102,234,17,34),(-5,-82,264,28,52),(42,-51,272,26,55),
                (56,-8,259,23,51),(39,37,242,24,47),(3,53,233,22,44),
                (-32,42,245,21,47),(-51,13,260,19,51),(-44,-17,271,17,51),
                (-20,-29,279,14,46),(2,-23,281,12,39),(13,-6,278,11,36),
                (8,10,270,10,29),(-4,15,260,8,22),(-15,9,243,6,19),
                (-16,-5,215,3,9)]
        for angle,shift,lift,scale,lean in [(15,1,7,.929,.087),(77,3,11,.992,-.114),
                                            (106,3,1,1,.131),(136,-3,-11,.947,-.123),
                                            (165,-5,-23,.886,-.024)]:
            a = angle*pi/180
            b,c = sin(a+lean),cos(a+lean)
            path = []
            for u,v,d,w,h in curl:
                u = u*scale
                v = v*scale
                path.append((sin(a)*(218+shift)+b*v+c*u,cos(a)*(261+shift)+c*v-b*u,
                             d+lift,w*scale,h*.92))
            self.vein(s,path,.661,2,11,ridge=.95)
        # 耳廓向后翻，耳底留凹槽。外缘贴着盘，内缘收在眉梢后。
        ear = []
        for r,h,k in [(.86,141,-.42),(1,174,-.04),(.99,207,.24),(.92,237,.49),
                      (.806,258,.704),(.71,265,.848),(.633,259,.561),(.54,241,.25),
                      (.463,229,-.21),(.374,224,-.36),(.27,227,-.2),(.11,234,.51)]:
            row=[]
            for i in range(24):
                t = tau*i/24
                u = 79*r*sin(t)*(1-.17*cos(t))
                v = 92*r*cos(t)
                row.append((s*(158+.739*u+.674*v),179+.739*v-.674*u,h-.309*v+.103*u,k))
            ear.append(row)
        self.solid(ear,reverse=s<0)
        self.vein(s,[(134,141,265,4,16),(171,154,267,14,27),(193,184,252,14,29),
                     (182,208,244,10,19),(161,215,224,4,15)],.686,3,8,ridge=.61)

    def crest(self):
        # 额心的倒莲瓣夹在两股回云中间。只抛亮中棱，保留棱边的阴线。
        self.vein(1,[(0,72,349,4,11),(0,91,365,14,21),(0,118,359,25,32),
                     (0,144,343,22,33),(0,174,311,9,27),(0,199,266,2,15)],
                  .837,3,12,ridge=1.23)
        for s in (-1,1):
            self.vein(s,[(11,94,347,3,13),(29,115,351,8,21),(49,140,342,13,27),
                         (78,159,314,15,29),(81,183,289,13,30),(63,197,282,10,29),
                         (43,190,291,8,22),(41,173,303,6,21),(55,168,297,3,12)],
                      .697,3,9,ridge=.76)
            self.vein(s,[(9,155,313,3,14),(20,185,299,7,19),(17,210,273,7,26),
                         (37,225,258,10,27),(53,231,258,3,22)],.62,3,7)
            self.vein(s,[(5,-165,317,5,21),(23,-192,301,12,24),(46,-201,279,12,29),
                         (67,-190,284,9,22),(70,-174,297,7,21),(60,-165,307,5,16),
                         (45,-171,298,2,9)],.69,3,8,ridge=.686)

    def head(self):
        # 同一张面起额骨、颧弓和吻垫，压眼窝、口裂以及鼻翼下的折线。
        def brow(x,y,h,c):
            a = abs(x)
            socket = _hill((a-103)/52,(y-59-.23*(a-103))/40)
            ridge = _hill(a/44,(y-22)/85)
            muzzle = _hill((a-63)/56,(y+72-.21*(a-61))/35)
            cheek = _hill((a-156)/43,(y+5)/48)
            split = _hill(a/149,(y+114-.0019*a*a)/13)
            fold = _hill((a-99-.35*y)/12,(y+22)/34)
            chin = _hill(a/117,(y+165)/37)
            top = _hill((a-79)/78,(y-119)/37)
            f = (-49*socket+53*ridge+37*cheek+32*muzzle-35*split
                 -11*fold+13*chin+18*top)
            d = 191+(h-191)*c**.78+f*c
            tone = .305+.14*c+.17*ridge+.29*muzzle+.27*cheek-.51*socket-.79*split-.41*fold
            return d, tone
        self.skin([(-222,26,208),(-203,91,259),(-171,138,300),(-149,154,317),
                   (-123,166,316),(-102,177,332),(-74,195,361),(-44,210,339),
                   (-14,213,319),(15,200,314),(44,197,327),(73,199,316),
                   (107,199,315),(137,184,304),(171,153,286),(200,113,256),
                   (223,69,231),(231,24,205)],brow,44,3)

    def eye(self,s):
        # 杏眼外低内深，瞳珠沉入金边两毫米。上睑与下睑的厚薄不同。
        rows = []
        for r,d,k in [(1.08,269,-.51),(1,308,-.18),(.86,335,.32),(.6,353,.73),
                      (.42,360,.81),(.33,362,.46),(.22,363,.25)]:
            row = []
            for i in range(24):
                t = i*tau/24
                u = 55*r*sin(t)
                row.append((s*(102+u),57+.246*u+32*r*cos(t),d-.21*u,k))
            rows.append(row)
        self.solid(rows,reverse=s<0)
        iris = []
        for r,d,k in [(19,351,-.28),(19,363,-.11),(16,367,.46),(14,366,-.42),
                      (11,369,-.51),(6,372,-.13)]:
            row = []
            for i in range(16):
                t = i*tau/16
                u = r*sin(t)
                row.append((s*(100+u),56+r*1.04*cos(t),d-.18*u,k))
            iris.append(row)
        self.solid(iris,'Iron',reverse=s<0)
        self.pearl(s*97,61,372,4.6)
        self.vein(s,[(44,40,347,4,11),(63,56,359,9,21),(89,77,359,10,22),
                     (123,87,344,9,21),(151,78,318,7,21),(170,82,283,2,16)],.85,3,8)
        self.vein(s,[(48,38,342,2,12),(73,24,343,7,23),(105,23,348,9,26),
                     (134,37,332,10,22),(155,61,309,6,21),(171,69,280,2,14)],.68,3,8)
        # 眉心压低，眉梢回卷入发际，横棱的高光随转角变窄。
        self.vein(s,[(15,53,352,6,21),(32,61,375,16,30),(52,79,377,24,41),
                     (88,104,367,26,46),(128,119,343,24,44),(161,113,321,22,46),
                     (183,128,302,17,42),(180,152,293,13,35),(160,159,292,10,28),
                     (150,146,284,5,22)],.809,3,12,ridge=.96)
        self.vein(s,[(17,83,351,3,10),(33,106,352,7,17),(67,134,343,9,23),
                     (108,144,323,10,26),(127,163,293,5,21),(116,181,268,2,14)],.723,3,8)

    def nose(self):
        def wing(x,y,h,c):
            a = abs(x)
            hollow = _hill((a-54)/19,(y+34-.25*(a-54))/13)
            lobe = _hill((a-64)/29,(y+23)/26)
            notch = _hill(x/8,(y+56)/26)
            d = 317+(h-317)*c**.64 + (26*lobe-33*hollow-8*notch)*c
            return d, .534+.26*c+.13*lobe-.88*hollow-.25*notch
        self.skin([(-70,11,376),(-59,34,424),(-47,73,445),(-32,90,448),
                   (-15,90,442),(-1,73,419),(14,45,402),(38,33,369),
                   (63,18,346)],wing,32,3)
        for s in (-1,1):
            self.vein(s,[(33,-47,432,3,14),(43,-38,432,9,18),(56,-33,427,10,18),
                         (67,-34,418,7,16),(74,-42,408,3,9)],-.42,3,7,'Iron')
            self.vein(s,[(29,-45,436,2,12),(35,-26,445,7,17),(49,-14,445,9,19),
                         (69,-15,439,10,21),(80,-28,427,8,22),(79,-44,401,3,17)],.87,3,8)

    def mouth(self,s):
        # 鼻下卷唇在环上方分开，露出阴刻口线和两枚短牙。侧颊的卷须遮住牙根。
        self.vein(s,[(11,-70,393,5,22),(38,-83,404,17,37),(71,-87,397,19,43),
                     (102,-74,372,16,47),(131,-51,342,13,43),(158,-44,319,9,35),
                     (174,-56,292,3,21)],.78,3,10,ridge=.51)
        self.vein(s,[(21,-109,358,3,15),(52,-113,350,8,25),(89,-104,342,10,26),
                     (121,-81,322,9,25),(143,-69,301,5,23)],-.19,3,8,'Iron')
        self.vein(s,[(93,-79,351,11,22),(100,-92,359,14,25),(104,-106,352,11,19),
                     (101,-123,341,7,14),(92,-136,333,2,7)],.975,3,9)
        self.vein(s,[(36,-133,330,5,17),(69,-143,325,13,25),(102,-139,307,16,28),
                     (136,-115,303,17,36),(157,-79,293,15,37),(175,-66,278,6,22)],
                  .52,3,9,ridge=.61)
        self.vein(s,[(81,-10,352,4,18),(111,-23,347,10,24),(147,-8,343,17,36),
                     (172,17,313,19,39),(196,20,289,14,40),(209,-3,282,11,32),
                     (198,-21,296,7,24),(182,-15,295,3,18)],.72,3,10,ridge=.71)
        self.vein(s,[(86,-4,346,3,19),(112,1,342,5,19),(137,12,339,7,28),
                     (160,33,316,5,28),(185,45,285,2,16)],.718,3,7)
        for x,y,d,r in [(94,-54,362,8),(113,-41,340,7),(135,-34,323,5)]:
            self.pearl(s*x,y,d,r)

    def latch(self):
        # 吊耳与铜环正交。孔心比环顶的轴心高六毫米，环下缘与孔壁留铸造间隙。
        eye = []
        profile = [(-22,28.2,-.08),(22,28.2,-.08),(28,30,.37),(30,33,.66),
                   (29,39,.82),(25,43,.58),(21,43,.23),(18,41,.13),
                   (15,44,.57),(9,46,.78),(0,47,.96),(-9,46,.78),
                   (-15,44,.57),(-18,41,.13),(-21,43,.23),(-25,43,.58),
                   (-29,39,.82),(-30,33,.66),(-28,30,.37)]
        for i in range(36):
            a = tau*i/36
            eye.append([(x,-122+r*cos(a),389+r*sin(a),k) for x,r,k in profile])
        self.solid(eye,loop=True,reverse=True)
        # 两道束箍与钟口的音带同形。上部收细穿耳，握处略扁，露出常被磨亮的铜。
        rim = []
        half = sorted(set(list(range(0,181,4))+[49,50,51,53,54,55,57,58,59,
                                                 116,117,118,119,121,122,124,125,126]))
        angles = half+[360-a for a in half[-2:0:-1]]
        for deg in angles:
            a = deg*pi/180
            t = min(deg,360-deg)
            foot = .5-.5*cos(a)
            r = 20.5+5.1*clamp((t-11)/39)+1.05*foot
            bead = max(exp(-((t-b)/1.54)**2) for b in (51,57,118,124))
            channel = max(exp(-((t-b)/1.15)**2) for b in (54,121))
            row = []
            for i in range(16):
                b = tau*i/16
                wear = sin(a*9+b*3)*.24+sin(17*a-b*5)*.11
                # 铸出的复线仅沿两胁，常年手握的下段已近乎磨平。
                line = max(0.,cos(b))**3 * clamp((t-24)/19)*clamp((141-t)/26)
                nick = line*(.5-.5*cos(8*b))
                thick = r+3.6*bead-1.2*channel+wear+.92*line-2.39*nick
                radius = 186+thick*sin(b)
                k = .474+.23*foot+.22*cos(b)+.32*bead-.32*channel+.13*line-.53*nick
                row.append((radius*sin(a),-314+radius*cos(a),389+thick*cos(b),k))
            rim.append(row)
        self.solid(rim,loop=True)


def build(g,q,x):
    lock = _Foundry(g,q,x)
    lock.plate()
    lock.head()
    lock.crest()
    for s in (-1,1):
        lock.mane(s)
        lock.eye(s)
        lock.mouth(s)
    lock.nose()
    lock.latch()
