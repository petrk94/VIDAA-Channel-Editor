"""Offline editor for the VIDAA ServiceItem/Service SQLite layout."""
from dataclasses import dataclass
from pathlib import Path
import csv
import hashlib
import sqlite3
import shutil
import tempfile
import os
from contextlib import closing

VERSION = '0.4.1'
FIELDS = ('name', 'uuid', 'encrypted', 'hd', 'oid', 'tid', 'sid')

@dataclass(frozen=True)
class Channel:
    id: int
    number: int
    name: str
    uuid: str
    encrypted: int
    hd: int
    oid: int | None
    tid: int | None
    sid: int | None

    def identity(self):
        return (self.oid, self.tid, self.sid)


def connect(path):
    return sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)


def digest(path):
    with open(path, 'rb') as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
        return h.hexdigest()


def check_sidecars(path):
    if any(Path(str(path) + s).exists() for s in ('-wal', '-shm', '-journal')):
        raise ValueError('Active SQLite sidecar detected. Use a closed TV export, not a live database.')


def check_integrity(c):
    if c.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
        raise ValueError('SQLite integrity check failed.')


class Database:
    def __init__(self, path):
        self.path = Path(path).resolve(strict=True)
        check_sidecars(self.path)
        self.sha = digest(self.path)
        with closing(connect(self.path)) as c:
            check_integrity(c)
            self.user_version = c.execute('PRAGMA user_version').fetchone()[0]
            if self.user_version != 43:
                raise ValueError(f'Unsupported user_version: {self.user_version}; expected 43.')
            required = {'ServiceItem': {'Id','ServiceId','ServiceListId','ChannelNumber'},
                        'Service': {'Pid','Name','Uuid','Encrypted','Hdtv','MediaType'},
                        'ServiceList': {'Pid','Name'}, 'DigitalService': {'ServiceId','TunerId','Sid'},
                        'Tuner': {'TunerId','Oid','Tid'}, 'Lcn': {'ServiceId','ServiceListId','Lcn'},
                        'Version': {'Version'}}
            for table, cols in required.items():
                actual = {r[1] for r in c.execute(f'PRAGMA table_info("{table}")')}
                if not cols <= actual:
                    raise ValueError(f'Unsupported table layout: {table}')
            if c.execute("SELECT 1 FROM sqlite_master WHERE type='trigger' AND lower(tbl_name)='serviceitem'").fetchone():
                raise ValueError('Unexpected ServiceItem trigger; writing not supported.')
            self.version = c.execute('SELECT Version FROM Version').fetchone()[0]
            self.groups = c.execute('''SELECT si.ServiceListId, sl.Name, s.MediaType, COUNT(*)
              FROM ServiceItem si JOIN Service s ON s.Pid=si.ServiceId
              JOIN ServiceList sl ON sl.Pid=si.ServiceListId
              WHERE s.MediaType IN (1,2) GROUP BY 1,2,3 ORDER BY 1,3''').fetchall()
        if digest(self.path) != self.sha:
            raise ValueError('Source changed during read.')

    def channels(self, list_id, media=1):
        with closing(connect(self.path)) as c:
            rows = c.execute('''SELECT si.Id, si.ChannelNumber, s.Name, COALESCE(s.Uuid,''),
              s.Encrypted, s.Hdtv, t.Oid, t.Tid, d.Sid
              FROM ServiceItem si JOIN Service s ON s.Pid=si.ServiceId
              LEFT JOIN DigitalService d ON d.ServiceId=s.Pid
              LEFT JOIN Tuner t ON t.TunerId=d.TunerId
              WHERE si.ServiceListId=? AND s.MediaType=? ORDER BY si.ChannelNumber, si.Id''', (list_id, media))
            result = [Channel(*r) for r in rows]
        if len({r.id for r in result}) != len(result):
            raise ValueError('Duplicate item IDs in join.')
        return result

    def plan(self, list_id, media, order, compact=False):
        original = self.channels(list_id, media)
        ids = [c.id for c in original]
        if not ids or len(order) != len(ids) or set(order) != set(ids):
            raise ValueError('Order must contain each channel in this group exactly once.')
        slots = sorted(c.number for c in original)
        if compact:
            slots = list(range(1, len(ids)+1))
        if any(not isinstance(n, int) or n < 1 for n in slots) or len(set(slots)) != len(slots):
            raise ValueError('Invalid or duplicate program slots. Select compact numbering explicitly.')
        old = {c.id:c.number for c in original}
        return {i:n for i,n in zip(order, slots) if old[i] != n}

    def save(self, target, list_id, media, order, compact=False):
        target = Path(target).resolve()
        if target.exists():
            raise ValueError('Choose a new output file; existing files are never overwritten.')
        check_sidecars(self.path)
        check_sidecars(target)
        if digest(self.path) != self.sha:
            raise ValueError('Source changed; reopen it first.')
        changes = self.plan(list_id, media, order, compact)
        fd, tmp = tempfile.mkstemp(prefix='.vidaa-', suffix='.db', dir=target.parent)
        os.close(fd)
        tmp = Path(tmp)
        try:
            shutil.copyfile(self.path, tmp)
            if digest(tmp) != self.sha or digest(self.path) != self.sha:
                raise ValueError('Source changed during copy.')
            with closing(sqlite3.connect(tmp)) as c, c:
                c.execute('PRAGMA foreign_keys=ON')
                before = c.execute('PRAGMA foreign_key_check').fetchall()
                c.execute('BEGIN IMMEDIATE')
                # Temporary positions outside every existing and final slot avoid swap collisions.
                high = max(c.execute('SELECT COALESCE(MAX(ChannelNumber),0) FROM ServiceItem').fetchone()[0], max(changes.values(), default=0), 0)
                for offset, item in enumerate(changes, 1):
                    c.execute('UPDATE ServiceItem SET ChannelNumber=? WHERE Id=?', (high+offset,item))
                for item, num in changes.items():
                    c.execute('UPDATE ServiceItem SET ChannelNumber=? WHERE Id=?', (num,item))
                if c.execute('PRAGMA foreign_key_check').fetchall() != before:
                    raise ValueError('Foreign key check changed.')
                check_integrity(c)
            # Exclusive publication: do not replace an existing output even on a race.
            with target.open('xb') as dst:
                try:
                    with tmp.open('rb') as src: shutil.copyfileobj(src,dst)
                except BaseException:
                    dst.close(); target.unlink(); raise
            return len(changes)
        finally:
            tmp.unlink(missing_ok=True)


def export_profile(path, channels):
    with open(path, 'x', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=('position',)+FIELDS)
        w.writeheader()
        for pos, ch in enumerate(channels,1):
            w.writerow({'position':pos, **{k:getattr(ch,k) for k in FIELDS}})


def load_profile(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        r = csv.DictReader(f)
        if not {'position','name'} <= set(r.fieldnames or []):
            raise ValueError('CSV requires position and name columns.')
        rows = sorted(r, key=lambda x:int(x['position']))
        if not rows or [int(r['position']) for r in rows] != list(range(1,len(rows)+1)):
            raise ValueError('Profile positions must be consecutive from 1.')
        return rows


def candidates(row, available):
    # Never automatically select by database-local Pid, or arbitrarily choose a duplicate.
    name = row['name'].strip().casefold()
    def compatible(ch):
        return all(row.get(k) in ('',None) or str(getattr(ch,k)) == row[k] for k in ('encrypted','hd'))
    pool = [ch for ch in available if compatible(ch)]
    exact = [ch for ch in pool if ch.name.strip().casefold() == name]
    if row.get('uuid'):
        hits = [ch for ch in exact if ch.uuid == row['uuid']]
        if len(hits) == 1: return hits
    if all(row.get(k) not in ('',None) for k in ('oid','tid','sid')):
        hits = [ch for ch in exact if tuple(str(v) for v in ch.identity()) == tuple(row[k] for k in ('oid','tid','sid'))]
        if hits: return hits
    return exact


def export_sql(db, output):
    # SQL is an analysis/backup format, not the file to import into a TV.
    with closing(connect(db)) as c, open(output, 'x', encoding='utf-8') as f:
        f.write(f"PRAGMA application_id={c.execute('PRAGMA application_id').fetchone()[0]};\n")
        f.write(f"PRAGMA user_version={c.execute('PRAGMA user_version').fetchone()[0]};\n")
        for line in c.iterdump(): f.write(line+'\n')
