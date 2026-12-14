"""按公开地址和校验值取原始数据。常规制作无需联网。"""
import sys,json,subprocess,hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse
base=Path(__file__).resolve().parent
root=base.parents[1]/'Hechuan/Assets/Resources/Ward'
cache=Path(sys.argv[1]) if len(sys.argv)>1 else base/'目录'
cache.mkdir(exist_ok=True,parents=True)
index='崖岸清单.json' if '--崖岸' in sys.argv else '雨后清单.json'
plan=json.loads((base/index).read_text())
def same(p,row):return p.is_file() and p.stat().st_size==row['size'] and hashlib.md5(p.read_bytes()).hexdigest()==row['md5']
def pull(pair):
    name,info=pair;url=info['url']
    assert Path(name).name==name and url.startswith('https://') and urlparse(url).hostname in ['dl.polyhaven.org','dl.polyhaven.com']
    out=(root if name.endswith(('.jpg','.hdr')) else cache)/name
    if not same(out,info):
        if out.exists():raise ValueError('已有同名文件且校验值不同，请先另存 '+name)
        temp=out.with_suffix(out.suffix+'.part')
        subprocess.run(['curl','-fLsS','--retry','2','--max-time','160','--connect-timeout','14','-A','HechuanEnvironment/1.0',url,'-o',str(temp)],check=True)
        if not same(temp,info):raise ValueError('文件有误 '+name)
        temp.replace(out)
    return info['size']
if __name__=='__main__':
    work=[pair for part in plan.values() for pair in part['文件'].items()]
    with ThreadPoolExecutor(3) as pool:print('材质与模型原件核对通过',len(work),'份',sum(pool.map(pull,work)),'字节')
