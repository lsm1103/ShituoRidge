"""启动本机游戏。只提供本目录中的静态游戏文件。"""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import webbrowser
import sys

class Game(SimpleHTTPRequestHandler):
    extensions_map = dict(SimpleHTTPRequestHandler.extensions_map, **{
        ".js": "text/javascript", ".glb": "model/gltf-binary"
    })

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Path(__file__).resolve().parent / 'dist'), **kwargs)

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    for port in range(8724, 8744):
        try:
            server = ThreadingHTTPServer(('127.0.0.1', port), Game)
            break
        except OSError:
            continue
    else:
        raise SystemExit("没有空闲端口，请关闭先前打开的游戏服务。")
    address = f'http://127.0.0.1:{port}/'
    print("狮驼岭 · 照夜簿", address, flush=True)
    print("游玩时请保留这个窗口。按 Control + C 停止。", flush=True)
    if port != 8724:
        print("默认端口已被其他程序占用，本次的存档与默认端口分开。", flush=True)
    if '--preview' not in sys.argv:
        webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("已停止。")
    finally:
        server.server_close()
