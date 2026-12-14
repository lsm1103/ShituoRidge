"""只收录运行、修改或重建需要的文件，忽略本机配置、账号记录和导入缓存。"""
from pathlib import Path
import zipfile,hashlib,argparse
root=Path(__file__).resolve().parents[1]
folder='第九声-铜铃小样'
cli=argparse.ArgumentParser(description='整理铜铃小样的网页和源码包')
cli.add_argument('--output-dir',type=Path,required=True,help='仅在明确需要打包时指定导出目录')
target=cli.parse_args().output_dir/'狮驼岭-第九声-铜铃双端源码包.zip'
plan=root/'五分钟美术资源表.csv'
if not plan.is_file():plan=root.parent.parent/'02-设计资料/五分钟计划/五分钟美术资源表.csv'
assert plan.is_file(),plan
target.parent.mkdir(parents=True,exist_ok=True)
src=['RidgeBell/Assets','RidgeBell/Packages','RidgeBell/ProjectSettings','RidgeBell/.gitignore','铜铃','制作工具','运行版本/Web','运行版本/渡口.py','运行版本/启动网页版.command','重新构建.command','先读我.md','检查记录/Mac-待机.png','检查记录/Mac-摇铃.png','检查记录/Mac-回声.png','检查记录/Mac-自检.txt','检查记录/双端验收.md']
keep=[]
for s in src:
    p=root/s
    assert p.exists(),s
    for x in (sorted(p.rglob('*')) if p.is_dir() else [p]):
        if not x.is_file() or x.is_symlink() or x.name=='.DS_Store' or x.suffix in ('.log','.blend1','.pyc') or '__pycache__' in x.parts:continue
        keep.append(x)
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in keep:z.write(p,Path(folder)/p.relative_to(root))
    z.write(plan,Path(folder)/plan.name)
with zipfile.ZipFile(target,'r') as z:
    assert z.testzip() is None
    got=set(z.namelist())
    assert folder+'/'+plan.name in got
    for s in ['RidgeBell/Assets/Scenes/Ferry.unity','RidgeBell/Packages/manifest.json','RidgeBell/ProjectSettings/ProjectVersion.txt','运行版本/Web/index.html','运行版本/Web/Build/Web.wasm','运行版本/Web/Build/Web.data','运行版本/启动网页版.command','铜铃/源文件/缺口铜铃.blend']:
        assert folder+'/'+s in got,s
    assert z.getinfo(folder+'/运行版本/启动网页版.command').external_attr>>16&0o111
    assert not any('/Library/' in n or n.endswith('.log') or '额度' in n or '/UserSettings/' in n or '/.git/' in n for n in got)
checksum=hashlib.sha256(target.read_bytes()).hexdigest()
target.with_suffix('.sha256').write_text(checksum+'  '+target.name+'\n')
print(len(got),'项，压缩包字节数',target.stat().st_size,'校验',checksum)
