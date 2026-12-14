"""核对离线源码和构建文件，不需要运行 Unity。"""
import csv, json, re,struct,hashlib
from pathlib import Path
path=Path(__file__).resolve().parents[1]
project=path/'RidgeBell'
web=path/'运行版本/Web'
ass=project/'Assets'
assert '6000.7.0f1' in (project/'ProjectSettings/ProjectVersion.txt').read_text()
deps=json.loads((project/'Packages/manifest.json').read_text())['dependencies']
lock=json.loads((project/'Packages/packages-lock.json').read_text())['dependencies']
assert all(name in lock and lock[name]['version']==version for name,version in deps.items())
assert 'Assets/Scenes/Ferry.unity' in (project/'ProjectSettings/EditorBuildSettings.asset').read_text()
assert (ass/'Scenes/Ferry.unity').exists()
assert len(list((ass/'Resources/Ink').glob('*.png')))==11
bad=[str(f) for f in ass.rglob('*') if f.suffix!='.meta' and not f.name.startswith('.') and not (f.parent/(f.name+'.meta')).exists()]
assert not bad,bad
for file in ['NightBell.fbx','Bell_BaseColor.png','Bell_Normal.png','Bell_MetallicSmoothness.png']:
 assert (ass/'Resources/Foundry'/file).read_bytes()==(path/'铜铃/交付'/file).read_bytes(),file
glb=(path/'铜铃/交付/NightBell.glb').read_bytes()
assert struct.unpack_from('<4sII',glb,0)==(b'glTF',2,len(glb))
obj=json.loads(glb[20:20+struct.unpack_from('<I',glb,12)[0]])
assert set(m['name'] for m in obj['meshes'])=={'Bell','Clapper'}
assert sum(obj['accessors'][g['indices']]['count']//3 for m in obj['meshes'] for g in m['primitives'])==10784
html=(web/'index.html').read_text()
assert '{{{' not in html and 'createUnityInstance' in html
for suffix in ['data','loader.js','framework.js','wasm']:
 name='Web.'+suffix;f=web/'Build'/name
 assert name in html and f.stat().st_size>1000,name
 if suffix=='wasm':
  with f.open('rb') as b:assert b.read(8)==b'\0asm\1\0\0\0'
plan=path/'五分钟美术资源表.csv'
if not plan.is_file():plan=path.parent.parent/'02-设计资料/五分钟计划/五分钟美术资源表.csv'
with plan.open(encoding='utf-8-sig') as f:assert len(list(csv.reader(f)))==21
print('已核对工程版本、依赖、场景、网格、贴图、中文、网页依赖与美术资源表。')
