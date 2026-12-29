"""个人资料按稳定编号保存。原件、批注、阅读进度和草稿独立于可重建索引。"""
from pathlib import Path
import json,os,re,threading,uuid
from datetime import datetime
from urllib.parse import unquote
from sources import convert,preview,digest,fetch,public

LIMIT=96*1024*1024
TYPES=('文章','书籍','随记','附件','草稿')
EXT=set('html htm md txt pdf epub png jpg jpeg gif webp bmp docx csv xls xlsx py json'.split())

def now():
    return datetime.now().astimezone().isoformat(timespec='seconds')

def write(p,s):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(s,encoding='utf8',newline='\n')
    os.replace(tmp,p)

def tags(v):
    return list(dict.fromkeys(t[:36] for t in re.split(r'[,，、\s]+',v.strip()) if t))[:32]

def record():
    return dict(id=uuid.uuid4().hex,created=now(),updated=now(),inbox=True,tags=[],annotations=[],
                page=1,count=1,ratio=0,author='',reason='',source='',warning='',published='',revision=0)

class Vault:
    def __init__(self,root):
        self.root=Path(root)
        self.lock=threading.RLock()
        self.docs={}
        for p in self.root.glob('*/资料.json'):
            d=json.loads(p.read_text('utf8'))
            if p.parent.name!=d['id']:
                raise ValueError('资料编号不匹配')
            self.docs[d['id']]=d

    def put(self,d):
        folder=self.root/d['id']
        folder.mkdir(exist_ok=True,parents=True)
        d['updated']=now()
        write(folder/'资料.json',json.dumps(d,ensure_ascii=False,indent=2))
        self.docs[d['id']]=d
        return d

    def listing(self):
        with self.lock:
            return [{k:v for k,v in d.items() if k!='toc'} for d in sorted(self.docs.values(),key=lambda r:r['created'],reverse=True)]

    def ingest(self,opts,raw=None):
        name=Path(opts.get('name','')).name[:210]
        source=opts.get('url','').strip()
        kind='文章'
        reason=opts.get('reason','').strip()[:4000]
        warning=''
        base=''
        if source:
            public(source)
            ext='html'
            name='网页原件.html'
            key='url:'+source.split('#')[0]
        elif raw is None:
            text=opts.get('text','').strip()
            if not text:
                raise ValueError('请粘贴网址或写下内容')
            name='随记.txt'
            raw=text.encode()
            ext='txt'
            kind='随记'
            key=digest(raw)
        else:
            ext=Path(name).suffix.lower().strip('.')
            if not raw or ext not in EXT:
                raise ValueError('空文件或暂不支持的格式')
            key=digest(raw)
            if ext in ('pdf','epub'):
                kind='书籍'
            if ext in ('png','jpg','jpeg','gif','webp','bmp','csv','xls','xlsx','py','json'):
                kind='附件'
        if source and not opts.get('linkOnly'):
            with self.lock:
                old=next((d for d in self.docs.values() if d.get('key')==key),None)
                if old and old['status']!='仅链接':
                    return dict(item=old,duplicate=True)
            try:
                original,mime,base=fetch(source,24_000_000)
                if original.startswith(b'%PDF'):
                    ext,kind,name='pdf','书籍','原件.pdf'
                elif mime not in ('text/html','application/xhtml+xml','text/plain'):
                    raise ValueError('仅支持网页或 PDF 链接')
                raw=original
            except Exception as e:
                warning='未取得网页，已保留链接。'+(str(e) if isinstance(e,ValueError) else '请检查网络、访问权限或使用本地文件')
        with self.lock:
            h=digest(raw) if raw else ''
            old=next((x for x in self.docs.values() if x.get('key')==key or (h and x.get('hash')==h)),None)
            if old and (not raw or old['status']!='仅链接'):
                return dict(item=old,duplicate=True)
            d=dict(old) if old else record()
            folder=self.root/d['id']
            folder.mkdir(parents=True,exist_ok=True)
            info={}
            if raw:
                try:
                    info=convert(raw,ext,folder,base)
                except Exception as e:
                    if not source:
                        raise ValueError('未导入。请检查格式、文件完整性或加密状态。'+(str(e)[:120] if isinstance(e,ValueError) else '')) from e
                    info=dict(status='仅原件',warning='已保留下载内容，无法解析网页正文')
                (folder/('原件.'+ext)).write_bytes(raw)
            d.update(status='仅链接',warning=warning,source=source,kind=kind,name=name,ext=ext,key=key,hash=h)
            d.update(info)
            d['title']=(opts.get('title','').strip() or info.get('title') or d.get('title') or source or opts.get('text','').strip()[:42] or Path(name).stem)[:220]
            if not old:
                d.update(reason=reason,tags=tags(opts.get('tags','')))
            return dict(item=self.put(d),duplicate=False)

    def update(self,job,v):
        with self.lock:
            if job=='batch':
                ids=list(dict.fromkeys(v['ids']))
                if not ids or any(x not in self.docs for x in ids):
                    raise ValueError('请选择资料')
                for k in ids:
                    d=dict(self.docs[k])
                    if 'inbox' in v:
                        d['inbox']=bool(v['inbox'])
                    if v.get('kind') in TYPES[:-1] and d['kind']!='草稿':
                        d['kind']=v['kind']
                    if 'tags' in v:
                        d['tags']=list(dict.fromkeys(d['tags']+tags(v['tags'])))
                    self.put(d)
                return dict(count=len(ids))
            if job=='draft' and not v.get('id'):
                d=record()
                d.update(kind='草稿',inbox=False,status='本地草稿',ext='md',name='草稿.md',title='未命名草稿')
            else:
                d=dict(self.docs[v['id']])
            folder=self.root/d['id']
            if job=='edit':
                for k in ('reason','title','author','published'):
                    if k in v and (k!='title' or v[k].strip()):
                        d[k]=v[k].strip()[:4000]
                d['tags']=tags(v['tags'])
                if d['kind']!='草稿' and v.get('kind') in TYPES[:-1]:
                    d['kind']=v['kind']
                d['inbox']=bool(v['inbox'])
            elif job=='spot':
                d['page']=max(1,min(d['count'],int(v['page'])))
                d['ratio']=max(0,min(1,float(v.get('ratio',0))))
                d['mode']=v.get('mode','text')
            elif job=='note':
                if not (v.get('quote','').strip() or v.get('note','').strip()):
                    raise ValueError('请选择文字或填写批注')
                note=dict(id=uuid.uuid4().hex,page=int(v['page']),quote=v.get('quote','')[:8000],
                          note=v.get('note','')[:8000],start=int(v.get('start',-1)),created=now())
                d['annotations']=[*d['annotations'],note]
            elif job=='remove-note':
                d['annotations']=[i for i in d['annotations'] if i['id']!=v['noteId']]
            elif job=='draft' and d['kind']=='草稿':
                if int(v.get('revision',0))!=d['revision']:
                    raise ValueError('其他窗口已保存新版本，请先复制本页内容再刷新')
                d['title']=v.get('title','').strip()[:200] or '未命名草稿'
                d['revision']+=1
                d['excerpt']=v['text'][:140]
                d['tags']=tags(v.get('tags',''))
                folder.mkdir(parents=True,exist_ok=True)
                write(folder/f"版本{d['revision']}.md",v['text'].replace('\r\n','\n').replace('\r','\n'))
            else:
                raise ValueError('操作无效')
            return self.put(d)

    def read(self,uid,part):
        d=self.docs[uid]
        folder=self.root/uid
        if part=='original':
            if d['kind']=='草稿':
                return (folder/f"版本{d['revision']}.md").read_bytes(),'application/octet-stream',d['title']+'.md'
            return (folder/('原件.'+d['ext'])).read_bytes(),'application/octet-stream',d['name']
        if re.fullmatch(r'[a-f0-9]{64}\.(png|jpeg|gif|webp|bmp)',part):
            return (folder/part).read_bytes(),'image/'+part.split('.')[1],None
        if part.startswith('version') and d['kind']=='草稿':
            ver=int(part[7:]) or d['revision']
            return (folder/f'版本{ver}.md').read_text('utf8').encode(),'text/plain;charset=utf-8',None
        p=int(part.split('.')[0])
        if not 1<=p<=d['count']:
            raise ValueError()
        if d['ext']=='pdf' and d.get('hash') and d['status']!='仅原件':
            from books import pdf_page
            if part.endswith('.png'):
                return pdf_page(folder,p,True),'image/png',None
            body=pdf_page(folder,p,False)
        else:
            link=folder/f'{p}.html'
            body=link.read_text('utf8') if link.is_file() else ''
        return json.dumps(dict(item=d,body=body),ensure_ascii=False).encode(),'application/json',None

def post(handler,path):
    size=int(handler.headers.get('Content-Length','0'))
    if size>LIMIT or size<=0:
        raise ValueError('文件大小须在 1 字节至 96 MB 之间')
    data=handler.rfile.read(size)
    if len(data)!=size:
        raise ValueError('上传中断')
    vault=handler.server.vault
    job=path.split('/')[-1]
    if job=='upload':
        return vault.ingest(json.loads(unquote(handler.headers['X-Info'])),data)
    obj=json.loads(data)
    if job=='collect':
        return vault.ingest(obj)
    if job=='preview':
        return dict(body=preview(obj['text']))
    return vault.update(job,obj)

