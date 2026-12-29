"""仅本机的研究阅读服务。"""
import argparse
import re
import json
import mimetypes
import os
import sqlite3
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen
from urllib.parse import urlsplit,quote
from catalog import build, HERE, DB
from personal import Vault, post
from research import Research
from desk import Desk

DIST=HERE/'frontend/dist'
SIGNATURE=b'US_Equity_Lens/1'
class LocalServer(ThreadingHTTPServer):
    allow_reuse_address=False
    def __init__(self,port,root=None):
        super().__init__(('127.0.0.1',port), Handler)
        self.host='127.0.0.1:'+str(self.server_port)
        self.url='http://'+self.host
        self.vault=Vault(root or HERE.parent/'个人资料库')
        self.lab=Research(self.vault, self.vault.root/'_research' if root else None)
        result,self.paths=build()
        self.desk=Desk(self.lab,result,self.vault.root/'_desk' if root else None)
        if root:
            self.desk.project=self.vault.root.parent
            self.desk.maintenance=self.desk.project/'工作台/本机维护'
        self.catalog=json.dumps(result,ensure_ascii=False).encode()
        self.paths['/']=DIST/'index.html'
        for p in (DIST/'assets').glob('*'):
            if p.is_file() and p.suffix in ('.js','.css','.woff2'):
                self.paths['/assets/'+p.name]=p

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def send(self,content,kind='text/plain;charset=utf-8',attachment=None,status=200):
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(content)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-store' if not self.path.startswith('/assets/') else 'private, max-age=86400')
        self.send_header('Content-Security-Policy',"default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:")
        if attachment:
            self.send_header('Content-Disposition',"attachment; filename*=UTF-8''"+quote(attachment))
        self.end_headers()
        try:
            self.wfile.write(content)
        except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError):
            # 浏览器刷新时可能已取消旧页面的预览请求。
            pass

    def do_GET(self):
        if self.headers.get('Host')!=self.server.host:
            return self.send_error(403)
        path=urlsplit(self.path).path
        edition=re.fullmatch(r'/edition/([a-f0-9]{32})/(word|[1-9][0-9]{0,4})',path)
        if edition:
            from edition import download
            try:return self.send(*download(self.server.desk,*edition.groups()))
            except (KeyError,ValueError,OSError):return self.send_error(404)
        bundle=re.fullmatch(r'/bundle/([a-f0-9]{32})/([a-f0-9]{64})',path)
        if bundle:
            z=self.server.lab.root/'书籍候选'/bundle[1]/bundle[2]/'candidate.zip'
            if z.is_file():
                return self.send(z.read_bytes(),'application/zip','book-'+bundle[1][:12]+'-candidate.zip')
            return self.send_error(404)
        if path=='/personal':
            return self.send(json.dumps(self.server.vault.listing(),ensure_ascii=False).encode(),'application/json')
        if path.startswith('/personal/'):
            try:
                _,_,uid,part=path.split('/')
                return self.send(*self.server.vault.read(uid,part))
            except (KeyError,ValueError,OSError):
                return self.send_error(404)
        if path=='/health':
            return self.send(SIGNATURE)
        if path=='/api/library':
            return self.send(self.server.catalog,'application/json;charset=utf-8')
        if path.startswith('/api/doc/'):
            with sqlite3.connect(DB) as db:
                row=db.execute('select body from docs where id=?',(path[9:],)).fetchone()
            db.close()
            if row:
                return self.send(row[0].encode(),'text/html;charset=utf-8')
        f=self.server.paths.get(path)
        if not f or not f.is_file():
            return self.send_error(404)
        kind={'.js':'text/javascript','.css':'text/css','.html':'text/html;charset=utf-8'}.get(f.suffix)
        self.send(f.read_bytes(),kind or mimetypes.guess_type(f.name)[0] or 'application/octet-stream',
                  f.name if path.startswith('/word/') else None)

    def do_POST(self):
        if self.headers.get('Host')!=self.server.host or self.headers.get('Origin')!=self.server.url or self.headers.get('X-Lens')!='local':
            return self.send_error(403)
        if self.path.startswith('/research/'):
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=4000000:
                    raise ValueError('请分批提交，单次不超过 4 MB')
                obj=json.loads(self.rfile.read(size))
                job=self.path.split('/')[-1]
                result=self.server.desk.dispatch(job[5:],obj) if job.startswith('desk-') else self.server.lab.dispatch(job,obj)
            except (ValueError,KeyError,TypeError,IndexError,OSError,AttributeError) as e:
                msg=str(e) if isinstance(e,ValueError) else '资料或版本不存在，请核对输入与本地权限'
                return self.send(json.dumps({'error':msg}).encode(),'application/json',status=400)
            return self.send(json.dumps(result,ensure_ascii=False).encode(),'application/json')
        if self.path.startswith('/personal/'):
            try:
                result=post(self,self.path)
            except (ValueError,KeyError,TypeError,OSError) as e:
                msg=str(e) if isinstance(e,ValueError) else '保存失败，请核对资料、磁盘空间及写入权限'
                return self.send(json.dumps({'error':msg}).encode(),'application/json',status=400)
            return self.send(json.dumps(result,ensure_ascii=False).encode(),'application/json')
        if not self.path.startswith('/open/'):
            return self.send_error(404)
        f=self.server.paths.get('/word/'+self.path[6:])
        if not f or not f.is_file():
            return self.send_error(404)
        try:
            os.startfile(f)
        except OSError:
            return self.send_error(503)
        self.send(b'ok')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=18761)
    parser.add_argument('--no-browser',action='store_true')
    args=parser.parse_args()
    if not (DIST/'index.html').is_file():
        raise SystemExit('缺少前端，请按工作台说明构建。')
    url=f'http://127.0.0.1:{args.port}'
    try:
        server=LocalServer(args.port)
    except OSError:
        with urlopen(url+'/health',timeout=2) as r:
            if r.read()!=SIGNATURE:
                raise SystemExit('本地端口被占用。')
        if not args.no_browser:
            webbrowser.open(url)
        raise SystemExit()
    print('US_Equity_Lens  '+server.url+'   保留本窗口，按 Ctrl+C 停止服务。',flush=True)
    if not args.no_browser:
        webbrowser.open(server.url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

