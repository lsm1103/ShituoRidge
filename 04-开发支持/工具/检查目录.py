"""核对工作区结构、文档和交付包。只读，不用联网或打开 Unity。"""
import csv
import hashlib
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
games = ROOT / '01-游戏工程'
design = ROOT / '02-设计资料'
bundles = ROOT / '03-交付包'
support = ROOT / '04-开发支持'
old = ROOT / '05-旧版照夜簿'
errors = []

def check(ok, msg):
    if not ok:
        errors.append(msg)
    return bool(ok)

def need(p):
    return check(p.exists(), '缺少 ' + str(p.relative_to(ROOT)))

def digest(p):
    value = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            value.update(chunk)
    return value.hexdigest()

def sources():
    # 不扫描引擎缓存、应用内部和旧站版本库。
    ignore = {'Library','Logs','Temp','UserSettings','__pycache__','node_modules','obj'}
    for here, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(n for n in dirs if n not in ignore and not n.startswith('.') and not n.endswith('.app'))
        for name in sorted(files):
            yield Path(here) / name

def links(f):
    count = 0
    s = re.sub(r'(?ms)^' + chr(96) * 3 + r'.*?^' + chr(96) * 3 + r'\s*$', '', f.read_text(encoding='utf-8-sig'))
    for match in re.finditer(r'\]\(([^)\n]+)\)', s):
        href = match.group(1).strip()
        if href.startswith('<') and '>' in href:
            href = href[1:href.index('>')]
        url = urlsplit(href)
        if url.scheme or url.netloc or not url.path:
            continue
        p = (f.parent / unquote(url.path)).resolve()
        check(ROOT in p.parents or ROOT == p, f'{f.relative_to(ROOT)} 中有工作区外的链接 {href}')
        check(p.exists(), f'{f.relative_to(ROOT)} 中的链接失效 {href}')
        count += 1
    return count

def archives():
    checked = 0
    for parent in (bundles, bundles/'历史包'):
        for f in sorted(parent.glob('*.zip')):
            sha = f.with_suffix('.sha256')
            if need(sha):
                parts = sha.read_text().strip().split(maxsplit=1)
                check(parts == [digest(f), f.name], f'{f.name} 的校验值或文件名不符')
            try:
                with zipfile.ZipFile(f) as z:
                    bad = z.testzip()
                    check(bad is None, f'{f.name} 包内文件损坏 {bad}')
            except (zipfile.BadZipFile, OSError, RuntimeError) as e:
                errors.append(f'{f.name} 无法读取 {e}')
            checked += 1
        for p in parent.glob('*.sha256'):
            need(p.with_suffix('.zip'))
    return checked

def tables():
    a = design/'美术与故事/原画'
    art = {p.stem for p in a.glob('*.png')}
    n = 0
    table = design/'五分钟计划/五分钟美术资源表.csv'
    if need(table):
        with table.open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                n += 1
                for item in row['对应原画'].split('、'):
                    check(item in art, f"美术表 {row['编号']} 引用了找不到的原画 {item}")
    files = 0
    table = old/'旧版模型盘点.csv'
    if need(table):
        with table.open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                need(ROOT / row['旧模型路径'])
                files += 1
    check(bool(n and files), '资源表或旧版模型表没有内容')
    return len(art), n, files

def main():
    for path in [ROOT, games, design, bundles, support, old]:
        need(path/'README.md')
    for name, editor in [('禾川渡口','Hechuan'),('铜铃小样','RidgeBell')]:
        folder = games/name
        for rel in ['Assets/Scenes/Ferry.unity', 'Packages/manifest.json', 'ProjectSettings/ProjectVersion.txt']:
            need(folder/editor/rel)
        for rel in ['运行版本/Web/index.html','运行版本/启动网页版.command','运行版本/启动Mac版.command','运行版本/渡口.py','重新构建.command','先读我.md']:
            need(folder/rel)
        exe = folder/'运行版本'/(editor+'.app')/'Contents/MacOS'/editor
        if need(exe):
            check(os.access(exe, os.X_OK), name+' 应用失去可执行权限')
    for p in [games/'禾川渡口/制作/禾川渡口.blend', games/'铜铃小样/铜铃/源文件/缺口铜铃.blend',
              old/'本地游戏/dist/index.html', old/'本地游戏/启动游戏.command',
              old/'站点副本/.sites-checkout/.git', old/'站点副本/.sites-checkout/.openai/hosting.json']:
        need(p)
    md = refs = scripts = 0
    for f in sources():
        if f.suffix.lower() == '.md':
            md += 1
            refs += links(f)
        if f.suffix == '.command':
            scripts += 1
            check(os.access(f, os.X_OK), f'{f.name} 失去可执行权限')
            if Path('/bin/zsh').exists():
                check(subprocess.run(['/bin/zsh', '-n', str(f)]).returncode == 0, f'{f.name} 语法检查失败')
    print(f'文档 {md} 份，工作区链接 {refs} 处，可执行脚本 {scripts} 个')
    print('原画 %d 张，美术计划 %d 组，旧版模型 %d 个' % tables())
    print(f'压缩包及其校验值 {archives()} 组')
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print('目录检查通过')
    return 0

if __name__ == '__main__':
    sys.exit(main())
