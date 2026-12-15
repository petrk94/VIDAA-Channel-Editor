"""Local browser editor. Python 3.10+, no third-party dependencies."""
import argparse, json, secrets, tempfile, webbrowser, threading
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from editor import Database, VERSION, export_profile, load_profile, export_sql
from compatibility_probe import inspect

WEB = Path(__file__).resolve().parent / 'web'
MAX = 32 * 1024 * 1024

class Session:
    def __init__(self, root):
        self.root = Path(root); self.db = None; self.name = ''; self.token = secrets.token_hex(32)
    def open(self, data, name):
        path = self.root / (secrets.token_hex(8) + '.db')
        path.write_bytes(data)
        try:
            db = Database(path)
            if not db.groups: raise ValueError('No TV or radio groups found.')
            groups = [{'id':i,'name':n,'media':m,'channels':[asdict(c) for c in db.channels(i,m)]} for i,n,m,_ in db.groups]
        except Exception:
            path.unlink(missing_ok=True); raise
        if self.db: self.db.path.unlink(missing_ok=True)
        self.db = db; self.name = name
        return {'name':name,'schema':db.user_version,'version':db.version,'groups':groups}
    def require(self):
        if self.db is None: raise ValueError('Open a database first.')
    def generate(self, edits, target):
        self.require(); current=self.db; paths=[]; count=0; seen=set()
        valid={(i,m) for i,_,m,_ in self.db.groups}
        try:
            for e in edits:
                key=(e['id'],e['media'])
                if key not in valid or key in seen: raise ValueError('Invalid or duplicate group.')
                seen.add(key)
                p=self.root/(secrets.token_hex(8)+'.db'); paths.append(p)
                count+=current.save(p,*key,e['order'],bool(e['compact']))
                current=Database(p)
            if not paths: target.write_bytes(self.db.path.read_bytes())
            else: paths[-1].replace(target)
            return count
        finally:
            for p in paths: p.unlink(missing_ok=True)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    @property
    def session(self): return self.server.session
    def send(self, data, content='application/json; charset=utf-8', status=200, filename=None):
        if not isinstance(data, bytes): data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status); self.send_header('Content-Type',content); self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'")
        if filename: self.send_header('Content-Disposition',f'attachment; filename="{filename}"')
        self.end_headers(); self.wfile.write(data)
    def allowed(self):
        return self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'
    def do_GET(self):
        if not self.allowed(): return self.send({'error':'Invalid host'},status=403)
        path=urlsplit(self.path).path
        if path=='/':
            return self.send((WEB/'index.html').read_text().replace('__TOKEN__',self.session.token).encode(),'text/html; charset=utf-8')
        static={'/app.js':('app.js','text/javascript'),'/style.css':('style.css','text/css'),'/locales/en.json':('locales/en.json','application/json'),'/locales/de.json':('locales/de.json','application/json'),'/locales/index.json':('locales/index.json','application/json')}
        # Additional language files are explicitly registered in locales/index.json.
        for lang in json.loads((WEB/'locales/index.json').read_text()):
            code=lang['code']
            if code.isascii() and code.replace('-','').isalnum(): static[f'/locales/{code}.json']=(f'locales/{code}.json','application/json')
        if path not in static: return self.send({'error':'Not found'},status=404)
        file,mime=static[path]; self.send((WEB/file).read_bytes(),mime+'; charset=utf-8')
    def do_POST(self):
        if not self.allowed() or self.headers.get('X-Editor-Token')!=self.session.token or self.headers.get('Origin') not in (None,f'http://127.0.0.1:{self.server.server_port}'):
            return self.send({'error':'Invalid local session'},status=403)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0 < length <= MAX: raise ValueError('File/request too large or empty (max 32 MiB).')
            raw=self.rfile.read(length); path=urlsplit(self.path).path; s=self.session
            if path=='/api/open':
                return self.send(s.open(raw,self.headers.get('X-File-Name','servicelist.db')))
            if path=='/api/profile/read':
                with tempfile.TemporaryDirectory(dir=s.root) as d:
                    p=Path(d)/'profile.csv'; p.write_bytes(raw); return self.send(load_profile(p))
            payload=json.loads(raw)
            if path=='/api/quit':
                self.send({'ok':True})
                threading.Thread(target=self.server.shutdown,daemon=True).start()
                return
            with tempfile.TemporaryDirectory(dir=s.root) as d:
                p=Path(d); s.require()
                if path=='/api/profile/write':
                    group={c.id:c for c in s.db.channels(payload['id'],payload['media'])}; order=payload['order']
                    if len(order)!=len(group) or set(order)!=set(group): raise ValueError('Invalid order')
                    export_profile(p/'profile.csv',[group[i] for i in order]); return self.send((p/'profile.csv').read_bytes(),'text/csv; charset=utf-8',filename='channel-order.csv')
                if path=='/api/report':
                    return self.send(inspect(s.db.path,payload.get('manufacturer',''),payload.get('model',''),payload.get('firmware','')))
                if path in ('/api/save','/api/sql'):
                    out=p/'servicelist.db'; s.generate(payload['edits'],out)
                    if path=='/api/sql':
                        export_sql(out,p/'servicelist.sql'); return self.send((p/'servicelist.sql').read_bytes(),'application/sql',filename='servicelist.sql')
                    return self.send(out.read_bytes(),'application/octet-stream',filename='servicelist.db')
            self.send({'error':'Not found'},status=404)
        except Exception as e: self.send({'error':str(e)},status=400)

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--port',type=int,default=0); parser.add_argument('--no-browser',action='store_true'); args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='vidaa-editor-') as root, HTTPServer(('127.0.0.1',args.port),Handler) as server:
        server.session=Session(root); url=f'http://127.0.0.1:{server.server_port}/'; print(f'VIDAA Channel Editor {VERSION}\n{url}\nCtrl+C to stop.',flush=True)
        if not args.no_browser: threading.Timer(.3,lambda:webbrowser.open(url)).start()
        try: server.serve_forever()
        except KeyboardInterrupt: pass
if __name__=='__main__': main()
