#!/bin/zsh
set -eu
cd -- "${0:A:h:h}"
if [[ -e RidgeBell/Temp/UnityLockfile ]]; then print '请先保存并关掉试制工程，以免同时导入。'; exit 1; fi
mkdir -p 铜铃/交付 铜铃/验证
'/Applications/Blender.app/Contents/MacOS/Blender' --background --factory-startup --disable-autoexec --python-exit-code 1 --python 铜铃/源文件/铸铃.py
cp 铜铃/交付/{NightBell.fbx,Bell_BaseColor.png,Bell_Normal.png,Bell_MetallicSmoothness.png} RidgeBell/Assets/Resources/Foundry/
/usr/bin/python3 制作工具/敲铃.py
print '模型、三张材质图和声音已经更新。运行「重新构建」即可在两端看到更新。'
