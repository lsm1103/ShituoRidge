#!/bin/zsh
set -eu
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
print '重新生成两处场景、角色、声音和文字，现有手工修改请先另存。'
mkdir -p Hechuan/Assets/Resources/{Ink,Scape,Sound,People}
swift 制作/题字.swift Hechuan/Assets/Resources/Ink
"$py" 制作/角色/渡客.py
"$py" 制作/声景.py
"$py" 制作/敲铃.py
./制作/只重建场景.command
print '素材重新生成完毕，运行版本需要单独重新构建。'
