"""周期记录、备份与隔离恢复。"""
import uuid,zipfile,json,re,os
from pathlib import Path
from desk import now,digest,read,put,require,ROOT

def destination(d):
    return getattr(d,'maintenance',ROOT/'工作台/本机维护')

def collect(base):
    for root,dirs,files in os.walk(base):
        folder=Path(root)
        dirs[:]=[x for x in dirs if x not in ('__pycache__','node_modules','.git','.venv','本机维护') and
            folder/x!=base/'工作台/database' and not (folder/x).is_symlink() and not (folder/x).is_junction()]
        for f in files:
            p=folder/f
            if f.startswith(('~$','.env')) or f.endswith(('.tmp','.pyc')) or p.is_symlink():continue
            yield p

def backup(d,state):
    base=getattr(d,'project',ROOT)
    root=destination(d)/'备份'
    root.mkdir(parents=True,exist_ok=True)
    key=uuid.uuid4().hex
    file=root/(key+'.zip')
    require(isinstance(state,dict) and all(k.startswith('uel.') and isinstance(v,str) for k,v in state.items()),'书签格式无效')
    hashes={}
    with zipfile.ZipFile(file,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        def add(name,raw):
            hashes[name]=digest(raw)
            z.writestr(name,raw)
        for p in collect(base):add(p.relative_to(base).as_posix(),p.read_bytes())
        add('工作台/本机维护/浏览器.json',json.dumps(state,ensure_ascii=False).encode())
        z.writestr('manifest.json',json.dumps(hashes,ensure_ascii=False))
    info=dict(id=key,created=now(),files=len(hashes),size=file.stat().st_size,sha=filehash(file))
    put(file.with_suffix('.json'),info)
    return info

def filehash(p):
    import hashlib
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def restore(d,key):
    require(re.fullmatch('[a-f0-9]{32}',key),'编号无效')
    root=destination(d)
    file=root/'备份'/(key+'.zip')
    info=read(file.with_suffix('.json'))
    require(info['sha']==filehash(file),'备份指纹不符')
    target=root/'恢复'/uuid.uuid4().hex[:10]
    target.mkdir(parents=True,exist_ok=False)
    with zipfile.ZipFile(file) as z:
        manifest=json.loads(z.read('manifest.json'))
        require(len(manifest)==info['files'] and len(z.namelist())==len(manifest)+1,'清单数量不符')
        for name,h in manifest.items():
            p=target/name
            require(p.resolve().is_relative_to(target.resolve()) and not re.search(r'[:\\]|(^|/)\.\.(/|$)',name),'非法文件名')
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f:f.write(z.read(name))
            require(filehash(p)==h,'校验未通过 '+name)
    from personal import Vault
    docs=Vault(target/'个人资料库').listing()
    return dict(path=str(target),files=len(manifest),items=len(docs),notes=sum(len(r['annotations']) for r in docs),
                browser=read(target/'工作台/本机维护/浏览器.json'))

def period(d,v):
    key=v['period']
    require(re.fullmatch(r'20\d\d(?:Q[1-4])?',key),'请填写年份或季度')
    def inside(t):return t[:4]==key[:4] and (len(key)==4 or (int(t[5:7])-1)//3+1==int(key[-1]))
    def records(s):return [x for x in d.records(s) if inside(x['created'])]
    docs=[r for r in d.data['docs'] if inside(r['date'])]
    tasks=records('任务')
    runs=records('实验')
    saved=[x for x in d.lab.vault.listing() if inside(x['created'])]
    return dict(period=key,stats={'报告':len(docs),'收件及草稿':len(saved),'对照':len(records('关联')),'任务':len(tasks),
        '实验':len(runs),'失败实验':sum('error' in x for x in runs)},docs=[dict(id=x['id'],title=x['title'],date=x['date']) for x in docs],
        open=[x['text'] for x in tasks if x['status']!='已完成'])

def action(d,job,v):
    if job=='editions':
        return dict(drafts=[dict(id=r['id'],title=r['title'],revision=r['revision']) for r in d.lab.vault.listing() if r['kind']=='草稿'],
                    docs=d.records('定稿'),pending=[read(p) for p in (d.root/'排版').glob('*/排版.json')])
    if job in ('create','approve'):
        from edition import create,approve
        return (create if job=='create' else approve)(d,v)
    if job=='period':return period(d,v)|dict(history=sorted(d.records('周期'),key=lambda x:x['created'],reverse=True))
    if job=='record':
        x=period(d,v)
        require(v['note'].strip(),'请填写复盘记录')
        x.update(note=v['note'].strip(),created=now())
        put(d.root/'周期'/(uuid.uuid4().hex+'.json'),x)
        return x
    if job=='archives':
        return dict(path=str(destination(d)),items=sorted([read(p) for p in (destination(d)/'备份').glob('*.json')],key=lambda x:x['created'],reverse=True))
    if job=='backup':return backup(d,v.get('browser',{}))
    if job=='restore':return restore(d,v['id'])
    raise ValueError('未识别的操作')

