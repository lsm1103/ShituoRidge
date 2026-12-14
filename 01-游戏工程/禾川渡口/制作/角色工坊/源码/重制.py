"""按名重新生成角色或复核现有角色。此脚本不会改动游戏和运行版本。"""
from pathlib import Path
import sys,subprocess,shlex
from 作坊 import names
HERE=Path(__file__).resolve().parent
APP='/Applications/Blender.app/Contents/MacOS/Blender'
GEN=[APP,'--background','--factory-startup','--disable-autoexec','--threads','5','--python-exit-code','1','--python']
common='''手/17/936/810/17 全身/31/800/1200/18 乙全身/-29/800/1200/17 脸/24/1000/940/21 全身/0/756/1134/15 全身/90/756/1134/14 全身/180/756/1134/14 半身/21/910/950/16 乙全身/0/756/1134/15 乙全身/90/756/1134/14 乙全身/180/756/1134/14 乙半身/-22/910/950/16 乙手/25/856/807/15 脚/38/875/773/15 乙脚/38/875/773/15'''.split()
action='''动半身/25/1000/998/19 动手/17/1000/902/22 换全身/23/824/1200/17 乙动手/17/1000/902/20'''.split()
def preset(n):
    shots=common+(action if n<2 else [])
    if n==0:shots=shots+['换脚/38/876/774/16']
    return shots
def main(args):
    options=['--仅模型','--只复核','--预览命令','--显卡','--只出图','--分批']
    flags=set(a for a in args if a.startswith('--'))
    keys=[a for a in args if not a.startswith('--')]
    if flags-set(options):raise SystemExit('选项有误。可用 '+'、'.join(options))
    if not keys:
        print('用法  重制.py 角色名 [角色名…] [--仅模型 或 --只复核 或 --只出图] [--显卡] [--分批] [--预览命令]')
        print('可传「全部」或指定角色。默认覆盖同名模型、转台和定妆图，然后复核动作。')
        print('、'.join(names));return
    if len(flags&{'--只复核','--仅模型','--只出图'})>1:raise SystemExit('建模、复核和出图选一项')
    if keys==['全部']:keys=names
    bad=set(keys)-set(names)
    if bad:raise SystemExit('未收录 '+'、'.join(sorted(bad)))
    ids=[i for i,x in enumerate(names) if x in keys]
    def run(cmd):
        print(shlex.join(cmd),flush=True)
        if '--预览命令' not in flags:subprocess.run(cmd,cwd=HERE,check=True)
    def blender(script,*pars):run([*GEN,str(HERE/script),'--',*pars])
    if '--只复核' not in flags:
        for i in ids:
            shots=[] if '--仅模型' in flags else ['群像',*preset(i)]
            gpu=['金属'] if '--显卡' in flags else []
            blender('影棚.py',str(i),'复拍' if '--只出图' in flags else '转台','交付',*gpu,*shots)
    if '--只出图' not in flags:blender('成片复核.py',','.join(map(str,ids)))
    if '--分批' in flags:return
    blender('成片复核.py','汇总')
    run([sys.executable,'-B','编目.py','连接'])
    run(['node','转台核验.cjs'])
if __name__=='__main__':main(sys.argv[1:])
