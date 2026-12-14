"""按 Poly Haven 公开清单下载原始材质，验证域名、完整性，保留署名。"""
import json,subprocess,hashlib,sys
from pathlib import Path
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
top=Path(__file__).resolve().parents[2]
out=top/'Hechuan/Assets/Resources/Ward'
out.mkdir(exist_ok=True,parents=True)
cache=Path(sys.argv[1]) if len(sys.argv)>1 else top/'制作/材质/目录'
cache.mkdir(exist_ok=True,parents=True)
def fetch(url,p):
    if urlsplit(url).hostname not in ['api.polyhaven.com','dl.polyhaven.org','dl.polyhaven.com'] or not url.startswith('https://'):raise ValueError('未知地址')
    subprocess.run(['curl','-fsSL','--retry','2','--connect-timeout','14','--max-time','100','-A','HechuanGameArt/1.0',url,'-o',str(p)],check=True)
def obj(k,q=False):
    f=cache/(k+'.json')
    if not f.exists():fetch('https://api.polyhaven.com/'+(('assets?t='+k) if q else 'files/'+k),f)
    return json.loads(f.read_text())
lib={}
for k in ['textures','skies','meshes']:
 if k=='textures':data=obj('textures',True)
 else:
  p=cache/(k+'.json')
  if not p.exists():fetch('https://api.polyhaven.com/assets?t='+('hdris' if k=='skies' else 'models'),p)
  data=json.loads(p.read_text())
 lib.update(data)
mats={'Court':'cobblestone_pavement','Block':'stone_floor','Brick':'mossy_stone_wall','Roof':'grey_roof_tiles','Beam':'rough_wood','Deck':'weathered_planks','Wall':'grey_plaster_03','Cliff':'dark_rock_02','Bark':'metasequoia_bark'}
tasks=[]
def asset(name,k,ch,res='1k',ext='jpg'):
    meta=obj(k)[ch][res][ext]
    tasks.append((k,meta,name+'.'+ext))
for name,k in mats.items():
 for channel,suffix in [('Diffuse',''),('nor_gl','N')]:
  asset(name+suffix,k,channel,'2k' if name=='Court' else '1k')
 if name in {'Court','Block','Wall','Deck'}:asset(name+'A',k,'arm')
for name,k,tag in [('Cedar','pine_sapling_medium','twig_'),('Leaf','island_tree_02','leaves_'),('Fern','fern_02',''),('Grass','grass_medium_01','')]:
 asset(name,k,tag+'diff' if tag else 'Diffuse')
 asset(name+'Cut',k,tag+'alpha' if tag else 'Alpha')
asset('Evening','qwantani_dusk_2_puresky','hdri','2k','hdr')
def load(t):
    k,meta,n=t
    p=out/n
    if not p.exists() or hashlib.md5(p.read_bytes()).hexdigest()!=meta['md5']:fetch(meta['url'],p)
    assert hashlib.md5(p.read_bytes()).hexdigest()==meta['md5'],n
    return p.stat().st_size
print(len(tasks),'个文件',sum(t[1]['size'] for t in tasks),'字节',flush=True)
with ThreadPoolExecutor(3) as pool: print('核对通过',sum(pool.map(load,tasks)))
s='# 禾川渡口 · 环境材质\n\n来自 [Poly Haven](https://polyhaven.com/license) 的公开素材，授权为 CC0。下载原文件按其公开校验值核对。建筑结构、船、地形、光影和摆放由本项目另行制作。\n\n| 素材 | 作者 | 本地文件 |\n|---|---|---|\n'
for k in sorted(set(t[0] for t in tasks)):
 s+='| ['+lib[k]['name']+'](https://polyhaven.com/a/'+k+') | '+'、'.join(lib[k]['authors'])+' | '+'、'.join(t[2] for t in tasks if t[0]==k)+' |\n'
(top/'制作/材质/来源.md').write_text(s)
