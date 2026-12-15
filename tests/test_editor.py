import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from editor import Database, digest, candidates, export_profile, load_profile, export_sql

SCHEMA = '''PRAGMA user_version=43;
CREATE TABLE Version(Version TEXT); INSERT INTO Version VALUES('27');
CREATE TABLE ServiceList(Pid INTEGER PRIMARY KEY,Name TEXT); INSERT INTO ServiceList VALUES(6,'Astra');
CREATE TABLE Service(Pid INTEGER PRIMARY KEY,Name TEXT,Uuid TEXT,Encrypted INTEGER,Hdtv INTEGER,MediaType INTEGER);
CREATE TABLE DigitalService(ServiceId INTEGER PRIMARY KEY,TunerId INTEGER,Sid INTEGER);
CREATE TABLE Tuner(TunerId INTEGER PRIMARY KEY,Oid INTEGER,Tid INTEGER);
CREATE TABLE Lcn(ServiceId INTEGER,ServiceListId INTEGER,Lcn INTEGER);
CREATE TABLE ServiceItem(Id INTEGER PRIMARY KEY,ServiceId INTEGER REFERENCES Service(Pid),ServiceListId INTEGER,ChannelNumber INTEGER);
INSERT INTO Tuner VALUES(1,1,2);
INSERT INTO Service VALUES(1,'Test HD','a',0,1,1),(2,'Test HD','b',0,1,1),(3,'Test SD','c',0,0,1),(4,'Radio','d',0,0,2);
INSERT INTO DigitalService VALUES(1,1,11),(2,1,12),(3,1,13),(4,1,14);
INSERT INTO ServiceItem VALUES(10,1,6,1),(20,2,6,100),(30,3,6,500),(40,4,6,100);
INSERT INTO Lcn VALUES(1,6,100),(2,6,100),(3,6,500),(4,6,100);
'''
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.src=self.root/'source.db'
        with closing(sqlite3.connect(self.src)) as c, c: c.executescript(SCHEMA)
        self.db=Database(self.src)
    def test_reorder_preserves_everything_else(self):
        sha=digest(self.src); out=self.root/'out.db'
        self.assertEqual(self.db.save(out,6,1,[30,10,20]),3)
        self.assertEqual(digest(self.src),sha)
        self.assertEqual([(x.id,x.number) for x in Database(out).channels(6)],[(30,1),(10,100),(20,500)])
        with closing(sqlite3.connect(self.src)) as a, closing(sqlite3.connect(out)) as b:
            for table in ('Service','Lcn','Tuner','DigitalService','Version','ServiceList'):
                self.assertEqual(a.execute('SELECT * FROM '+table).fetchall(),b.execute('SELECT * FROM '+table).fetchall())
            self.assertEqual(b.execute('SELECT ChannelNumber FROM ServiceItem WHERE Id=40').fetchone(),(100,))
    def test_compact(self):
        out=self.root/'out.db'; self.db.save(out,6,1,[20,30,10],True)
        self.assertEqual([c.number for c in Database(out).channels(6)],[1,2,3])
    def test_refuse_overwrite_and_bad_order(self):
        with self.assertRaises(ValueError): self.db.save(self.src,6,1,[10,20,30])
        with self.assertRaises(ValueError): self.db.save(self.root/'out.db',6,1,[10,20,20])
    def test_ambiguous_and_profile(self):
        ch=self.db.channels(6); self.assertEqual(len(candidates({'name':'Test HD'},ch)),2)
        self.assertEqual(candidates({'name':'Test HD','uuid':'b'},ch),[ch[1]])
        p=self.root/'profile.csv'; export_profile(p,ch); rows=load_profile(p)
        self.assertEqual(candidates(rows[1],ch),[ch[1]])
    def test_dump(self):
        p=self.root/'export.sql'; export_sql(self.src,p)
        out=self.root/'rebuilt.db'
        with closing(sqlite3.connect(out)) as c, c: c.executescript(p.read_text())
        self.assertEqual(Database(out).channels(6),self.db.channels(6))
    def test_wrong_version(self):
        with closing(sqlite3.connect(self.src)) as c, c: c.execute('PRAGMA user_version=44')
        with self.assertRaises(ValueError): Database(self.src)
    def test_changed_source(self):
        with closing(sqlite3.connect(self.src)) as c, c: c.execute('UPDATE Service SET Name="Changed" WHERE Pid=1')
        with self.assertRaises(ValueError): self.db.save(self.root/'out.db',6,1,[10,20,30])
if __name__=='__main__': unittest.main()
