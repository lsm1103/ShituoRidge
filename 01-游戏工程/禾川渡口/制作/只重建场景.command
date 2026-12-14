#!/bin/zsh
set -eu
setopt PIPE_FAIL
export PYTHONDONTWRITEBYTECODE=1
cd -- "${0:A:h:h}"
app="/Applications/Blender.app/Contents"
py="$app/Resources/5.2/python/bin/python3.13"
bin="$app/MacOS/Blender"
if [[ ! -x "$py" || ! -x "$bin" ]]; then
  print '请安装 Blender 5.2 或调整脚本开头的两个路径。'
  exit 1
fi
if [[ -e Hechuan/Temp/UnityLockfile ]]; then
  print '请先保存并关闭这个工程，避免写入时编辑器同时导入。'
  exit 1
fi
if [[ $# -gt 1 || ( $# = 1 && "$1" != "--仅装配" ) ]]; then
  print '无参数重建两处场景。传入 --仅装配 时直接用现有网格重写两份总景。'
  exit 2
fi
print '重建两处环境，沿用现有角色和动作。先把上次的两份总景保留在实机记录里。'
mkdir -p 实机记录/装配前一版 Hechuan/Assets/Resources/{Ward,Scape,Sound}
for place in 初见狮驼岭 禾川渡口; do
  if [[ -f 制作/$place.blend ]]; then
    cp -p 制作/$place.blend 实机记录/装配前一版/
  fi
done
if [[ $# = 0 ]]; then
  swift 制作/材质/松枝.swift Hechuan/Assets/Resources/Ward
  for art in 云气 水纹 狮驼岭 禾川 谷声; do
    "$py" -u 制作/场景/$art.py
  done
  "$py" -u 制作/镜头/回音.py --仅钟声
fi
"$py" -B 制作/镜头/验燕.py --更新
run_blender() {
  "$bin" --background --factory-startup --disable-autoexec --threads 3 --python-exit-code 1 "$@"
}
mkdir -p 实机记录/入岭听泉/测量
run_blender --python 制作/场景/山径复验.py -- --含洞段 --输出路缘 --报告 实机记录/入岭听泉/测量/山径复验.json
run_blender --python 制作/场景/听泉洞复验.py | tee 实机记录/入岭听泉/测量/洞内净空.txt
run_blender --python 制作/镜头/游山净空.py | tee 实机记录/入岭听泉/测量/游山净空.txt
run_blender --python 制作/装配.py -- 山口
run_blender 制作/初见狮驼岭.blend --python 制作/查装配.py -- --导出轨迹 | tee 实机记录/入岭听泉/测量/初见狮驼岭-装配.txt
run_blender --python 制作/装配.py
run_blender 制作/禾川渡口.blend --python 制作/查装配.py -- --导出轨迹 | tee 实机记录/入岭听泉/测量/禾川渡口-装配.txt
run_blender --python 制作/场景/查行路.py
print '山岭和渡口的总景已分别重开并复查。游戏需再用「重新构建.command」更新。'
