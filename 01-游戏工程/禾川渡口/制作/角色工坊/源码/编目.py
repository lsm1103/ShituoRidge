"""从角色名册读取故事，生成可离线使用的查看页索引。"""
import json,sys,re
from 作坊 import LAB,SRC,names
from pathlib import Path
ROOT=LAB.parents[3]
card=ROOT/'02-设计资料/美术与故事/角色卡'
web=LAB/'查看'
def measurements():
    folder=SRC.parent/'实机记录'/'角色复核'/'新版'
    result={}
    for title,file in [('动作','穿插.txt'),('慢看','加密采样.txt'),('接触','挑担与撑伞.txt')]:
        path=folder/file
        data={}
        if path.exists():
            for line in path.read_text().splitlines():
                part=line.split('　')
                if len(part)<4 or not part[2].isdigit() or not part[3].isdigit():continue
                key=re.sub('(?:[甲乙丙]|[0-9]+)$','',part[0])
                n,m=data.get(key,(0,0))
                data[key]=(n+int(part[2]),m+int(part[3]))
        order='举铃 步行与起跳 蓝补丁 挥手 撑篙 核账 船客 挑担 撑伞 交谈 系缆 摆摊 街客 过桥'.split()
        result[title]=[[k,*data[k]]for k in order+sorted(set(data)-set(order)) if k in data]
    for title,file in [('场景','场景与站位.txt'),('屈膝','落座与屈膝.txt')]:
        path=LAB/'校验'/file
        if path.exists():
            rows=[line.split('　') for line in path.read_text().splitlines()]
            pairs=[(int(t[2]),int(t[3]))for t in rows if len(t)>=4 and t[2].isdigit() and t[3].isdigit()]
            if pairs:result[title]=[len(pairs),sum(x for x,y in pairs),sum(y for x,y in pairs)]
    check=LAB/'校验'/'手臂与衣装.txt'
    if check.exists():result['衣装']=check.read_text().splitlines()[0]
    pants=LAB/'校验'/'裤面复核.txt'
    if pants.exists():result['裤面']=pants.read_text().splitlines()[0]
    from 同帧数据 import views,compare
    result['同帧']=[compare(row) for row in views]
    return result

def compile_index():
    order=[t.split('|')for t in (card/'名册.txt').read_text().splitlines() if '|' in t]
    stories={name:[i,typ,bio,look,dress]for i,(name,typ,bio,look,dress) in enumerate(order)}
    titles=['背盐脚夫','修堤领工','粮秣管事','夜渡船工','户帖经手人','盐商','县丞','书吏','年轻船工','巡山小妖','驮队管事','验席侍从','大王','二王','三王','河工与船工','渡口乡亲','搬运与巡山']
    notes=['一只手收指提铃，另一只手停在背带外。转到背面可看篓口的棉绳和负盐时的扎口。','扯袖时用左手找到右上臂的蓝补丁。水牢的衣料更暗，湿发贴下额头。','喉囊和四层铜牌各有独立骨骼，右手提着二十七颗檀珠。磨坊里把宽袖翻起。','常装双臂垂在裙侧，手指松开。夜航换长蓑，右肘前抬，手指环住灯梁。']
    notes.extend([
        '两手各捏户帖一侧，指腹沾有朱砂。左襟压住里领，铜铃从腰带垂下。夜访在差袍外加蓑衣。',
        '宴席上戴玉带，盐号铜符挂在腰边。到仓里换褐衣，身侧带扎口盐袋。',
        '右手执笔，白鹭胸补和腰间玉佩各自成件。私访时卷袖收起胸补。',
        '指尖沾墨。销账时捏着线订底册，披上罩衫后手中只留一张折帖。',
        '右手提四扣信绳，末扣逆着前三扣绕。两套衣装都露出小腿和赤脚。',
        '侧身能看到长尾。扮巡山时背菜篓，双手捧破碗。换围裙后两掌托着三碟菜。',
        '秤盘和秤砣分悬两侧。值栈时搭硬皮肩，卸担后露出短褂和臂缠。',
        '用大耳和窄脸辨认。右手提酒壶，腰间挂验席牌。开宴时换紫色礼袍。',
        '鬃毛从脸侧一直生到颈背，右手握厚足酒盏。披肩从双肩绕到身后。',
        '鼻梁到鼻翼分段绑定，象牙从两边绕开清水碗。正席时肩头加披帛。',
        '金色眼圈和钩喙在侧面最清楚。两翼收在身后，右手握金盏，披羽时露出肩上金翎。',
        '七名河工共用身形，用发式、包袱、绑腿和膝上伤布认人。另有握篙的船工和执笔的核工官。',
        '同一副形体换三种发式。赶集提菜篮，雨天加蓑衣和篮盖，领粥时换浅篮盛碗。',
        '灰鼠共用耳、尾和托掌。背盐时带盐样，巡山戴斗笠验牌，送席换围裙和三碟菜。'])
    assert len(notes)==len(titles)==len(names)
    rows=[]
    for i,name in enumerate(names):
        fn=LAB/'校验'/(name+'.json')
        if not fn.is_file() or not (web/'转台'/(name+'.js')).exists():continue
        meta=json.loads(fn.read_text())
        index,typ,bio,look,dress=stories[name]
        ref=re.search(r'<svg viewBox="0 (\d+) 1254 (\d+)".*?<image href="(图\d+\.png)"',(card/(name+'.html')).read_text())
        rows.append(dict(idx=i,cid=index,art=[ref[3],int(ref[1]),int(ref[2])],name=name,type=typ,bio=bio,look=look,dress=dress,title=titles[i],note=notes[i],
            suits=meta['装束'],frames=meta['帧'],bones=meta['骨'],verts=meta['网格'],pieces=meta['部件'],extras=[t for t in ('乙手25','脚38','乙动手17','换脚38','乙脚38') if (LAB/'实渲'/(name+'·'+t+'.png')).is_file()]))
    dest=web/'名录.js'
    dest.write_text('const 名录='+json.dumps(rows,ensure_ascii=False,indent=1)+';\nconst 复核='+json.dumps(measurements(),ensure_ascii=False,indent=1)+';\n')
    print('角色总数',len(rows),'造型',sum(len(r['suits']) for r in rows))
    return rows
def connect(rows):
    known={row['name'] for row in rows}
    prefix='../../../01-游戏工程/禾川渡口/制作/角色工坊/查看/角色工坊.html'
    page=card/'角色册.html'
    for path in [page]+[card/(name+'.html')for name in names]:
        original=path.read_text()
        s=re.sub(r'<a data-model="1"[^>]*>查看模型</a>　','',original)
        s=re.sub(r'<a data-overview="1"[^>]*>人物一览</a>　','',s)
        s=re.sub(r'<p data-studio="1">.*?</p>','',s)
        s=re.sub(r'<a data-proof="1"[^>]*>对照原画</a>　','',s)
        def link(m):
            name=m.group(1)
            if name not in known:return m[0]
            return '<a data-overview="1" href="人物一览.html">人物一览</a>　<a data-model="1" href="'+prefix+'#'+name+'">查看模型</a>　<a data-proof="1" href="'+prefix.replace('角色工坊.html','原画对照.html')+'#'+name+'">对照原画</a>　'+m[0]
        s=re.sub(r'<a href="([^"/]+)\.html">单卡</a>',link,s)
        if path==page:
            s=s.replace('<nav>','<p data-studio="1"><a href="人物一览.html"><b>人物一览　↗</b></a>　<a href="'+prefix+'"><b>打开角色工坊　↗</b></a>　'+str(len(rows))+' 份模型，'+str(sum(len(row['suits']) for row in rows))+' 套造型。可查看换装、手部近景、三视图与三维转台。</p><nav>',1)
        if s!=original:path.write_text(s)
if __name__=='__main__':
    people=compile_index()
    if '连接' in sys.argv:connect(people)
