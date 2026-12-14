"""以白名单整理本机可运行版本和可编辑工程，保留可执行位及签名文件，排除缓存、账号和构建日志。"""
from pathlib import Path
import zipfile,hashlib,os,argparse
base=Path(__file__).resolve().parents[1]
# 只有主动指定导出目录时才写出压缩文件。
folder='第九声-山岭与渡口-0.4.1'
items=['先读我.md','重新构建.command','Hechuan/.gitignore','Hechuan/Assets','Hechuan/ProjectSettings','Hechuan/Packages','制作','运行版本/Hechuan.app','运行版本/Web','运行版本/启动Mac版.command','运行版本/启动网页版.command','运行版本/渡口.py','实机记录/山岭与渡口','实机记录/双端验收.md','实机记录/山岭与渡口素材.sha256']
def files():
    for n in items:
        root=base/n
        assert root.exists(),n
        for p in sorted(root.rglob('*')) if root.is_dir() else [root]:
            if p.name in ['.DS_Store','Thumbs.db'] or p.suffix in ('.blend1','.log','.pyc') or '__pycache__' in p.parts or '目录' in p.parts:continue
            if p.is_symlink():raise RuntimeError('发现链接，需要单独检查 '+str(p))
            if p.is_file():yield p
def digest(p):
    h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1024*512),b''):h.update(b)
    return h.hexdigest()
def pack(destination):
    destination.mkdir(parents=True,exist_ok=True)
    out=destination/'狮驼岭-第九声-山岭与渡口-0.4.1.zip'
    parts=list(files());assert len(parts)>350
    for row in (base/'实机记录/山岭与渡口素材.sha256').read_text().splitlines():
        ref,src=row.split('  ',1);p=base/src
        if p not in parts or digest(p)!=ref:raise RuntimeError('素材摘要不匹配，请复核 '+src)
    for p in parts:
        if p.suffix in ('.cs','.md','.py','.json','.asset','.txt','.command','.swift','.shader') and p.stat().st_size<2000000:
            s=p.read_bytes()
            assert os.fsencode(str(Path.home())+os.sep) not in s and (b'/private/'+b'var/folders/') not in s and (b'access_'+b'token') not in s,str(p)
    # 保留带元数据的空资源目录，避免解压后 Unity 首次导入时把目录当成已删除。
    empty_assets=[p.with_suffix('') for p in parts if p.suffix=='.meta' and p.with_suffix('').is_dir()
                  and not any(c.name!='.DS_Store' for c in p.with_suffix('').iterdir())]
    draft=out.with_suffix('.zip.pending')
    with zipfile.ZipFile(draft,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for p in empty_assets+parts:z.write(p,Path(folder)/p.relative_to(base))
    with zipfile.ZipFile(draft)as z:
        assert z.testzip() is None
        for p in empty_assets:assert z.getinfo(str(Path(folder)/p.relative_to(base))+'/').is_dir(),p
        for p in parts:
            part=z.getinfo(str(Path(folder)/p.relative_to(base)))
            assert part.file_size==p.stat().st_size,p
            if p.suffix=='.command' or p.name=='Hechuan':assert (part.external_attr>>16)&0o111,p
        assert not any('UserSettings' in n or '.log'==n[-4:] or '/Library/' in n or '/.git/' in n for n in z.namelist())
    draft.replace(out)
    print('压缩包核验通过',len(parts),'个文件，',out.stat().st_size,'字节',flush=True)
    out.with_suffix('.sha256').write_text(digest(out)+'  '+out.name+'\n')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description='将山岭与渡口的本机版、网页版与源工程收进同一个压缩包')
    cli.add_argument('--output-dir',type=Path,required=True,help='仅在明确需要打包时指定导出目录')
    pack(cli.parse_args().output_dir)
