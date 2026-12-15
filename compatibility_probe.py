"""Read-only schema report for community testing. Never includes row contents."""
import argparse, json, sqlite3, platform
from pathlib import Path
from contextlib import closing
from editor import Database, VERSION, connect, check_sidecars

def inspect(path,manufacturer='',model='',firmware=''):
    path=Path(path); check_sidecars(path)
    with closing(connect(path)) as c:
        c.execute('PRAGMA query_only=ON'); c.execute('PRAGMA trusted_schema=OFF')
        tables={}
        for (name,) in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"):
            safe='"'+name.replace('"','""')+'"'
            cols=[{'name':r[1],'type':r[2],'not_null':bool(r[3]),'primary_key':r[5]} for r in c.execute(f'PRAGMA table_info({safe})')]
            tables[name]={'columns':cols} # no names, keys, UUIDs, or other row values
        report={'report_version':1,'editor_version':VERSION,'device':{'manufacturer':manufacturer,'model':model,'firmware':firmware},'os':platform.system(),'sqlite':{'user_version':c.execute('PRAGMA user_version').fetchone()[0],'schema_version':c.execute('PRAGMA schema_version').fetchone()[0],'integrity_ok':c.execute('PRAGMA integrity_check').fetchall()==[('ok',)],'tables':tables},'editor_read_supported':False,'tv_import_test':'not_tested'}
    try:
        db=Database(path); report['editor_read_supported']=bool(db.groups); report['group_counts']=[{'media_type':m,'entries':n} for _,_,m,n in db.groups]
    except (ValueError,sqlite3.Error): pass
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('database'); p.add_argument('--manufacturer',default=''); p.add_argument('--model',default=''); p.add_argument('--firmware',default=''); p.add_argument('--output',default='compatibility-report.json'); a=p.parse_args()
    report=inspect(a.database,a.manufacturer,a.model,a.firmware)
    with open(a.output,'x',encoding='utf-8') as f: json.dump(report,f,indent=2,ensure_ascii=False); f.write('\n')
    print('Report saved. Review before sharing; TV import has not been tested.')
if __name__=='__main__': main()
