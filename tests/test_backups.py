import json
import tempfile
import unittest
import sqlite3
from pathlib import Path
from contextlib import closing
from backups import BackupStore, sha256
from app import Session
from editor import Database
from test_editor import SCHEMA

class BackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.src=self.root/'source.db'
        with closing(sqlite3.connect(self.src)) as c,c: c.executescript(SCHEMA)
        self.raw=self.src.read_bytes()
        self.store=self.root/'persistent'
    def test_identical_file_deduplicates(self):
        store=BackupStore(self.store)
        key,known=store.store(self.raw,'first.db','original',27)
        self.assertFalse(known)
        again,known=store.store(self.raw,'other.db','original',27)
        self.assertTrue(known); self.assertEqual(key,again)
        self.assertEqual(len(list(store.objects.glob('*.db'))),1)
        self.assertEqual(store.list()[0]['events'],2)
    def test_restart_and_lineage(self):
        s=Session(self.root,self.store); data=s.open(self.raw,'original.db')
        edits=[{'id':6,'media':1,'order':[30,10,20],'compact':True}]
        out=self.root/'export.db'; changes=s.preview(edits); self.assertEqual(s.generate(edits,out),len(changes))
        actual={c.id:c.number for c in Database(out).channels(6)}
        for c in changes: self.assertEqual(c['after'],actual[c['id']])
        child,_=s.backups.store(out.read_bytes(),'servicelist.db','export',27,data['sha256'])
        other=Session(self.root,self.store); self.assertEqual(other.backups.read(data['sha256']),self.raw)
        self.assertEqual(other.backups.read(child),out.read_bytes())
        record=next(x for x in other.backups.list() if x['sha256']==child)
        self.assertEqual(record['parents'],[data['sha256']]); self.assertEqual(len(other.backups.list()),2)
    def test_bad_hash_and_damage(self):
        store=BackupStore(self.store); key,_=store.store(self.raw,'test.db','original',27)
        with self.assertRaises(ValueError): store.read('../source.db')
        store.path(key).write_bytes(b'damaged')
        with self.assertRaises(ValueError): store.read(key)
        with self.assertRaises(ValueError): store.store(self.raw,'test.db','original',27)
    def test_stale_revision(self):
        s=Session(self.root,self.store); first=s.open(self.raw,'first.db'); second=s.open(self.raw,'again.db')
        self.assertEqual(first['sha256'],second['sha256']); self.assertNotEqual(first['revision'],second['revision'])
        with self.assertRaisesRegex(ValueError,'SOURCE_CHANGED'): s.require_source(first)
        s.require_source(second)
    def test_no_self_parent(self):
        s=BackupStore(self.store); key,_=s.store(self.raw,'test.db','original',27)
        s.store(self.raw,'export.db','export',27,key)
        self.assertEqual(s.list()[0]['parents'],[])
