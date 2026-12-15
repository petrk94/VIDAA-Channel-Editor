"""Persistent, local, content-addressed copies of channel databases."""
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


def sha256(data):
    return hashlib.sha256(data).hexdigest()


class BackupStore:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.objects = self.root / 'objects'
        self.events = self.root / 'history'
        for folder in (self.root, self.objects, self.events):
            folder.mkdir(mode=0o700, parents=True, exist_ok=True)

    def path(self, key):
        if not isinstance(key, str) or not re.fullmatch(r'[a-f0-9]{64}', key):
            raise ValueError('Invalid backup ID.')
        return self.objects / (key + '.db')

    def read(self, key):
        data = self.path(key).read_bytes()
        if sha256(data) != key:
            raise ValueError('Backup checksum mismatch. Do not use this copy.')
        return data

    def atomic_write(self, path, data):
        fd, name = tempfile.mkstemp(dir=path.parent, prefix='.pending-')
        try:
            with os.fdopen(fd, 'wb') as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.replace(name, path)
        finally:
            Path(name).unlink(missing_ok=True)

    def store(self, data, name, kind, version, parent=None):
        key = sha256(data)
        path = self.path(key)
        existed = path.exists()
        if existed:
            self.read(key)  # Never silently overwrite a damaged backup.
        else:
            self.atomic_write(path, data)
            self.read(key)
        if parent == key:
            parent = None
        if parent is not None:
            self.read(parent)
        record = {'sha256':key, 'name':str(name).replace('\\','/').split('/')[-1][:255],
                  'kind':kind, 'version':str(version), 'parent':parent,
                  'time':datetime.now(timezone.utc).isoformat(timespec='seconds')}
        self.atomic_write(self.events / (uuid4().hex + '.json'), json.dumps(record, ensure_ascii=False).encode('utf-8'))
        return key, existed

    def list(self):
        records = {}
        for f in sorted(self.events.glob('*.json')):
            r = json.loads(f.read_text(encoding='utf-8'))
            key = r['sha256']
            self.path(key)  # Validate even for metadata-only access.
            records.setdefault(key, []).append(r)
        result = []
        for key, events in records.items():
            events.sort(key=lambda r:r['time'], reverse=True)
            result.append({**events[0], 'origins':sorted({r['kind'] for r in events}),
                           'parents':sorted({r['parent'] for r in events if r['parent']}),
                           'first_seen':events[-1]['time'], 'events':len(events),
                           'available':self.path(key).is_file()})
        return sorted(result,key=lambda r:r['time'],reverse=True)
