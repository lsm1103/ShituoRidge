"""在本机打开《入岭听泉》影册，按 Control+C 关闭。仅提供影册与对应读片资料。"""
import argparse
import mimetypes
import os
import re
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME.parents[1]
ALBUM = GAME/'实机记录/入岭听泉'
STUDY = ROOT/'02-设计资料/镜头研究'
NOTES = ROOT/'02-设计资料/入岭听泉'
ENTRY = '/'+(ALBUM/'index.html').relative_to(ROOT).as_posix()
TEXT = {'.md':'text/plain', '.txt':'text/plain', '.csv':'text/csv', '.js':'text/javascript',
        '.html':'text/html', '.css':'text/css', '.json':'application/json'}
MEDIA = {'.png','.jpg','.mp4'}

def allowed(path):
    # 逐个识别目录。工程、源代码、终端命令、临时文件和链接均不在可读范围。
    if not path.name or path.name.startswith('.') or path.resolve()!=path:
        return False
    if path in (GAME/'先读我.md',GAME/'运行版本/Web/Seal.png'):
        return True
    if path.parent==ALBUM:
        return path.name in {'index.html','并看.html','镜册.js','镜头表.js','取景图.js','取景图数据.js','细看.js','镜册.css','验收.md'}
    if path.parent==ALBUM.parent/'山岭与渡口/实景':
        return bool(re.fullmatch(r'(?:0[1-9]|1[0-7])-[^/]+\.png',path.name))
    if path.parent in {ALBUM/n for n in ('终渲','灰模','实机','小图','行路','沿路','别景','别景实机','别景灰模')}:
        return path.suffix in MEDIA
    if path.parent==ALBUM/'测量':
        return path.suffix in {'.txt','.jpg','.csv','.json'} or path.name=='静潭原图.png'
    if path.parent==NOTES/'定景':
        return path.suffix=='.png'
    if path.parent==NOTES:
        return path.name in {'取景手记.md','取景复测.csv','取景初测.csv'}
    return path.parent==STUDY and path.name in {
        'index.html','复核.js','分镜索引.js','gamesci_2024PV08_ZH.mp4','逐帧测量.csv',
        '分段测量.csv','局部视差.csv','原画与改前实机.csv','读片说明.md'}

def interval(header,size):
    if not header:return 0,size
    m=re.fullmatch(r'bytes=([0-9]{0,18})-([0-9]{0,18})',header.strip())
    if m is None or not any(m.groups()):raise ValueError
    a,b=m.groups()
    start=int(a) if a else max(0,size-int(b))
    stop=min(size,int(b)+1) if a and b else size
    if start>=stop:raise ValueError
    return start,stop

class Album(BaseHTTPRequestHandler):
    def log_message(self,*args):pass

    def do_HEAD(self):self.serve(False)
    def do_GET(self):
        try:self.serve(True)
        except (BrokenPipeError,ConnectionResetError):pass  # 拖动进度条时播放器会取消前一次请求。

    def serve(self,body):
        if self.headers.get('Host') not in {'127.0.0.1:'+str(self.server.server_port),'localhost:'+str(self.server.server_port)}:
            self.send_error(403);return
        try:
            u=urlsplit(self.path)
            rel=unquote(u.path,errors='strict')
            if u.netloc or u.scheme or not rel.startswith('/') or '\x00' in rel or '..' in rel.split('/'):
                raise ValueError
            if rel=='/':
                self.send_response(302);self.send_header('Location',quote(ENTRY));self.end_headers();return
            if rel=='/favicon.ico':rel='/'+(GAME/'运行版本/Web/Seal.png').relative_to(ROOT).as_posix()
            path=ROOT/rel[1:]
            if not allowed(path) or not path.is_file():raise ValueError
            fp=path.open('rb')
        except (ValueError,RuntimeError,OSError):
            self.send_error(404);return
        with fp:
            length=os.fstat(fp.fileno()).st_size
            span=self.headers.get('Range')
            try:a,b=interval(span,length)
            except ValueError:
                self.send_response(416);self.send_header('Content-Range',f'bytes */{length}');self.end_headers();return
            self.send_response(206 if span else 200)
            if span:self.send_header('Content-Range',f'bytes {a}-{b-1}/{length}')
            typ=TEXT[path.suffix]+'; charset=utf-8' if path.suffix in TEXT else mimetypes.guess_type(str(path))[0]
            self.send_header('Content-Type',typ or 'application/octet-stream')
            self.send_header('Content-Length',str(b-a))
            self.send_header('Accept-Ranges','bytes')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Cross-Origin-Resource-Policy','same-origin')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Cache-Control','no-cache')
            self.end_headers()
            if not body:return
            fp.seek(a)
            while a<b:
                data=fp.read(min(256*1024,b-a))
                if not data:break
                self.wfile.write(data);a+=len(data)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--no-open',action='store_true',help='仅启动服务，不打开浏览器')
    args=p.parse_args()
    if not (ALBUM/'index.html').exists():raise SystemExit('没有找到本机影册。')
    with ThreadingHTTPServer(('127.0.0.1',0),Album) as srv:
        url=f'http://127.0.0.1:{srv.server_port}/'
        print('《入岭听泉》影册已就绪，按 Control+C 结束。\n'+url,flush=True)
        if not args.no_open:threading.Timer(.25,webbrowser.open,args=[url]).start()
        try:srv.serve_forever()
        except KeyboardInterrupt:pass

if __name__=='__main__':main()
