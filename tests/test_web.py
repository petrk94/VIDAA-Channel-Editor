import json, re, sqlite3, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from contextlib import closing
from http.server import HTTPServer
from app import Handler, Session, WEB
from editor import Database, digest
from compatibility_probe import inspect
from test_editor import SCHEMA

class WebTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.src=self.root/'input.db'
        with closing(sqlite3.connect(self.src)) as c, c: c.executescript(SCHEMA)
        self.server=HTTPServer(('127.0.0.1',0),Handler); self.server.session=Session(self.root)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
        self.addCleanup(self.stop); self.base=f'http://127.0.0.1:{self.server.server_port}'
    def stop(self): self.server.shutdown(); self.server.server_close(); self.thread.join()
    def post(self,path,data,token=True):
        h={'X-Editor-Token':self.server.session.token} if token else {}
        with urllib.request.urlopen(urllib.request.Request(self.base+'/api/'+path,data=data,headers=h)) as r: return r.read()
    def test_http_roundtrip(self):
        original=digest(self.src); data=json.loads(self.post('open',self.src.read_bytes())); self.assertEqual(len(data['groups']),2)
        edits=[{'id':6,'media':1,'order':[30,10,20],'compact':True},{'id':6,'media':2,'order':[40],'compact':True}]
        payload={'edits':edits,'revision':data['revision'],'sha256':data['sha256']}
        preview=json.loads(self.post('preview',json.dumps(payload).encode())); payload['preview']=preview['preview']
        out=self.root/'download.db'; out.write_bytes(self.post('save',json.dumps(payload).encode()))
        self.assertEqual([c.id for c in Database(out).channels(6)],[30,10,20]); self.assertEqual(Database(out).channels(6,2)[0].number,1); self.assertEqual(digest(self.src),original)
        dump=self.post('sql',json.dumps(payload).encode()); self.assertIn(b'CREATE TABLE',dump)
    def test_preview_required_and_backup_routes(self):
        data=json.loads(self.post('open',self.src.read_bytes()))
        edits=[{'id':6,'media':1,'order':[30,10,20],'compact':True}]
        payload={'edits':edits,'revision':data['revision'],'sha256':data['sha256']}
        with self.assertRaises(urllib.error.HTTPError): self.post('save',json.dumps(payload).encode())
        preview=json.loads(self.post('preview',json.dumps(payload).encode()))
        payload['preview']=preview['preview']
        wrong={**payload,'edits':[]}
        with self.assertRaises(urllib.error.HTTPError): self.post('save',json.dumps(wrong).encode())
        exported=self.post('save',json.dumps(payload).encode())
        records=json.loads(self.post('backups',b'{}'))['items']; self.assertEqual(len(records),2)
        self.assertEqual(self.post('backups/download',json.dumps({'key':data['sha256']}).encode()),self.src.read_bytes())
        reopened=json.loads(self.post('backups/open',json.dumps({'key':data['sha256']}).encode()))
        self.assertEqual(reopened['sha256'],data['sha256'])
        with self.assertRaises(urllib.error.HTTPError): self.post('save',json.dumps(payload).encode())
        self.assertNotEqual(exported,self.src.read_bytes())
    def test_profile_roundtrip(self):
        data=json.loads(self.post('open',self.src.read_bytes())); csv=self.post('profile/write',json.dumps({'id':6,'media':1,'order':[30,10,20],'revision':data['revision'],'sha256':data['sha256']}).encode()); rows=json.loads(self.post('profile/read',csv)); self.assertEqual(rows[0]['name'],'Test SD')
    def test_reject_no_token(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx: self.post('open',self.src.read_bytes(),False)
        self.assertEqual(ctx.exception.code,403)
    def test_probe_unknown(self):
        p=self.root/'unknown.db'
        with closing(sqlite3.connect(p)) as c,c: c.executescript("CREATE TABLE foo(secret TEXT); INSERT INTO foo VALUES('PRIVATE_CONTENT');")
        report=inspect(p,'Example','TV','unknown'); self.assertFalse(report['editor_read_supported']); self.assertNotIn('PRIVATE_CONTENT',json.dumps(report)); self.assertEqual(report['tv_import_test'],'not_tested')
    def test_http_initial_markup(self):
        with urllib.request.urlopen(urllib.request.Request(self.base+"/",headers={"Accept-Language":"de-DE"})) as r:
            self.assertIn("USB-Stick bereitlegen",r.read().decode("utf-8"))
        with urllib.request.urlopen(self.base+"/app.js?v=0.4.1") as r:
            self.assertIn("text/javascript",r.headers["Content-Type"])
            self.assertIn(b"locale-data",r.read())
    def test_locales(self):
        en=json.loads((WEB/'locales/en.json').read_text()); de=json.loads((WEB/'locales/de.json').read_text()); self.assertEqual(set(en),set(de))
        for key in en: self.assertEqual(sorted(re.findall(r'\{\w+\}',en[key])),sorted(re.findall(r'\{\w+\}',de[key])))
        html=(WEB/'index.html').read_text(); self.assertTrue(set(re.findall(r'data-(?:t|placeholder)="([^"]+)"',html))<=set(en))
