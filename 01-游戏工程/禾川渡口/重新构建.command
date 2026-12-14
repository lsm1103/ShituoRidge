#!/bin/zsh
set -eu
cd -- "${0:A:h}"
cli="$HOME/.unity/bin/unity"
if [[ ! -x "$cli" ]]; then cli="/Applications/Unity Hub.app/Contents/Resources/unity"; fi
if [[ ! -x "$cli" ]]; then print '请先安装 Unity Hub 4 与 Unity 6.7 的网页支持。'; exit 1; fi
mkdir -p 运行版本 实机记录
export DOTNET_PROCESSOR_COUNT=3 EMCC_CORES=2 BINARYEN_CORES=2 BEE_MAX_JOBS=3
if [[ -e Hechuan/Temp/UnityLockfile ]]; then print "请先保存并关闭已打开的渡口工程，再重新运行。"; exit 1; fi
build_hechuan_slice() {
  nice -n 8 "$cli" build "$PWD/Hechuan" --no-provenance --target "$1" --execute-method BuildFerry.Go --output "$PWD/运行版本/$2" --args="-job-worker-count 3" --log-file "$PWD/实机记录/$1.log" --non-interactive
  if [[ "$1" == "StandaloneOSX" ]]; then
    for lib in "$PWD/运行版本/$2/Contents/Frameworks/"*.dylib; do
      /usr/bin/codesign -f -s - --timestamp=none "$lib"
    done
    /usr/bin/codesign -f -s - --timestamp=none "$PWD/运行版本/$2"
    /usr/bin/codesign --verify --strict --deep --verbose "$PWD/运行版本/$2"
  fi
}
case "${1:-两端}" in
  Mac) build_hechuan_slice StandaloneOSX Hechuan.app ;;
  Web) build_hechuan_slice WebGL Web ;;
  两端) build_hechuan_slice StandaloneOSX Hechuan.app; build_hechuan_slice WebGL Web ;;
  *) print '只接受 Mac、Web 或两端'; exit 2 ;;
esac
print '构建结束，请打开运行版本目录。'
