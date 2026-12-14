"""只在本机回环地址提供 Unity 网页版。按下 Control+C 结束。"""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import os,webbrowser,sys,argparse,threading
class Handler(SimpleHTTPRequestHandler):
    extensions_map={**SimpleHTTPRequestHandler.extensions_map,'.wasm':'application/wasm','.data':'application/octet-stream','.js':'text/javascript; charset=utf-8','.html':'text/html; charset=utf-8'}
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        self.send_header('Cross-Origin-Opener-Policy','same-origin')
        self.send_header('Cross-Origin-Embedder-Policy','require-corp')
        self.send_header('X-Content-Type-Options','nosniff')
        super().end_headers()
    def list_directory(self,path):return self.send_error(403)
    def log_message(self,fmt,*args):
        if str(args[1]).startswith(('4','5')):print('请求异常',args[0],args[1],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description='在本机运行《第九声 · 入岭听泉》')
    p.add_argument('--no-open',action='store_true',help='只启动本机服务')
    p.add_argument('--port',type=int,default=0,help='指定端口，不填时自动分配')
    a=p.parse_args()
    d=Path(__file__).resolve().parent/'Web'
    if not (d/'index.html').is_file():sys.exit('缺少网页构建。请先按说明构建网页版本。')
    with ThreadingHTTPServer(('127.0.0.1',a.port),partial(Handler,directory=str(d))) as server:
        url='http://127.0.0.1:%s/'%server.server_port
        print('《入岭听泉》本机服务已启动，按 Control+C 停止。\n'+url,flush=True)
        if not a.no_open:threading.Timer(.35,webbrowser.open,args=[url]).start()
        try:server.serve_forever()
        except KeyboardInterrupt:pass
