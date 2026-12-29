"""研究工作台第三期。单机网页和按需使用的命令行共用同一资料格式。"""
import argparse
import json
import re
from pathlib import Path
from analysis_source import source, suggest, require, NAMES, AUDIT, ROLES, check_rows
from catalog import ROOT,DB,build
from personal import Vault,write,now

def read(p):
    return json.loads(p.read_text('utf-8-sig'))

def put(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    write(p,json.dumps(d,ensure_ascii=False,indent=2))

def latest(folder):
    files=sorted(folder.glob('v????????.json'))
    return read(files[-1]) if files else None

class Research:
    def __init__(self,vault,root=None):
        self.vault=vault
        self.root=root or ROOT/'分析方法库'
        self.notes=self.root/'拆解'
        self.methods=self.root/'方法'

    def retrieve(self,k,n):
        s=source(self.vault,k,n)
        folder=self.notes/k/str(n)
        a=latest(folder)
        if not a:
            a=dict(key=k,page=n,version=0,rows=[],audit={},fingerprint=s['fingerprint'])
        return s,a

    def inspect(self,v,commit):
        s,a=self.retrieve(v['key'],int(v['page']))
        require(v['fingerprint']==s['fingerprint'],'原文已更新，请重新选择证据')
        require(int(v['version'])==a['version'],'拆解版本已更新，请刷新后合并')
        rows=check_rows(s,v['rows'])
        audit={k:str(v.get('audit',{}).get(k,'')).strip()[:2500] for k in AUDIT}
        entry=dict(key=s['key'],page=s['page'],title=s['title'],fingerprint=s['fingerprint'],edition=s.get('edition',''),
                   date=s['date'],source=s.get('source',''),version=a['version']+1,rows=rows,audit=audit,updated=now())
        if commit:
            put(self.notes/s['key']/str(s['page'])/f"v{entry['version']:08}.json",entry)
        return entry

    def dispatch(self,job,v):
        with self.vault.lock:
            if job=='read':
                s,a=self.retrieve(v['key'],int(v.get('page',1)))
                return dict(source=s,analysis=a,hints=suggest(s),names=NAMES,audit=AUDIT,roles=ROLES)
            if job=='save':
                return self.inspect(v,True)
            if job=='list':
                from method_store import RULES,enabled
                rows=[latest(p) for p in self.notes.glob('*/*') if p.is_dir()]
                methods=[latest(p) for p in self.methods.glob('*') if p.is_dir()]
                return dict(rules=RULES,active=enabled(self),analyses=sorted(filter(None,rows),key=lambda a:a['updated'],reverse=True),
                            methods=sorted(filter(None,methods),key=lambda m:m['updated'],reverse=True),audit=AUDIT)
            from method_store import action
            return action(self,job,v)

def cli():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['read','template','check','save'])
    parser.add_argument('target')
    parser.add_argument('--page',type=int,default=1)
    parser.add_argument('--start',type=int,default=1)
    parser.add_argument('--end',type=int)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if not DB.exists():build()
    lab=Research(Vault(ROOT/'个人资料库'))
    if args.action in ('save','check'):
        data=read(Path(args.target))
        result=lab.inspect(data,args.action=='save')
        print(args.action,result['key'],len(result['rows']))
        return
    src,a=lab.retrieve(args.target,args.page)
    src['parts']=src['parts'][args.start-1:args.end]
    if args.action=='template':
        a['audit']={k:a['audit'].get(k,'') for k in AUDIT}
        output=a
    else:
        output=dict(source=src,fields=NAMES,audit=AUDIT)
    if args.out:
        require(not args.out.exists(),'目标文件已存在，请换用新文件名')
        put(args.out,output)
    else:print(json.dumps(output,ensure_ascii=False))

if __name__=='__main__':cli()

