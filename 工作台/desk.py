"""跨库检索、证据关系和双端任务。只经本机服务串行写入。"""
from pathlib import Path
import uuid,json,re,unicodedata,time
from catalog import ROOT
from research import put,read
from analysis_source import source,require
from personal import now
from sources import digest

TOPICS={'标的':{'SOXX（iShares半导体ETF）':'SOXX 半导体基金','QQQ（纳斯达克100ETF）':'QQQ 纳指基金 纳斯达克100','英伟达':'NVDA 英伟达','微软':'微软 MSFT','苹果':'苹果 AAPL','谷歌母公司':'谷歌 Alphabet GOOGL','博通':'博通 AVGO','台积电':'台积电 TSM'},
        '行业':{'半导体':'半导体 芯片 存储','人工智能':'AI 人工智能 智算','电力':'电力 电网 数据中心','银行':'银行 净息差','医药':'医药 制药 减肥药','航空':'航空 发动机','消费':'零售 消费'}}
ALIAS=['资本开支 资本支出 capex 购置固定资产','经营现金流 经营活动现金流 经营现金净额','自由现金流 fcf','回购 库存股 buyback','盈利 利润 净利','回撤 跌幅 下跌','波动率 波动程度','样本外 过拟合 选参','美债收益率 国债收益率 长端利率']+list(TOPICS['标的'].values())
CLIENTS=['Codex','Antigravity']
def norm(x):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',x).lower())
def groups(q,expand):
    for t in q.split():
        word=norm(t)
        if not word:continue
        words=[word]
        if expand:
            for group in ALIAS:
                terms=group.lower().split()
                if word in terms:words+=terms
        yield list(dict.fromkeys(words))
def match(term,s):
    if term.isascii() and term.isalpha():
        return re.search('(?<![a-z])'+re.escape(term)+'(?![a-z])',s) is not None
    return term in s

class Desk:
    def __init__(self,lab,catalog,root=None):
        self.lab=lab
        self.data=catalog
        self.root=root or ROOT/'研究计划/工作台'
        self.index={}
        self.token=None
        self.skipped=[]
        self.extras={}
        self.factories={}
    def records(self,label):
        return [read(p) for p in sorted((self.root/label).glob('*.json'),reverse=True)]
    def rebuild(self,force=False):
        db=self.lab.dispatch('list',{})
        docs=self.lab.vault.listing()
        token=digest(json.dumps([[(d['id'],d['title'],d.get('revision'),d['tags'],d['annotations'],d.get('hash'),d['kind']) for d in docs],[(m['id'],m['version']) for m in db['methods']],[(a['key'],a['page'],a['version']) for a in db['analyses']]]).encode())
        if self.token==token and not force:return
        idx={}
        skipped=[]
        def add(key,group,title,text,url,meta='',stamp='',number=0):
            idx[key]=dict(id=key,group=group,title=title,content=text,url=url,meta=meta,
                          stamp=stamp or digest(text.encode()),number=number,hay=norm(title+' '+text+' '+meta))
        for d in self.data['docs']+docs:
            key=d['id']
            report='board' in d
            kind='报告' if report else d['kind']
            tags=d['date']+' '+d['kind'] if report else ' '.join([d['author'],*d['tags'],d.get('reason','')])
            if not report:
                add('info:'+key,kind,d['title'],d.get('excerpt','') or d.get('source','') or d['name'],'#'+('write/' if kind=='草稿' else 'item/')+key,tags)
                for a in d['annotations']:
                    add('note:'+a['id'],'批注',d['title'],a['quote']+' '+a['note'],'#item/'+key+'/'+a['id'],tags)
            for page in range(1,d.get('count',1)+1):
                try:s=source(self.lab.vault,key,page)
                except (ValueError,KeyError,OSError):
                    skipped.append(d['title']+' '+str(page));continue
                for b in s['parts']:
                    no=b['no']
                    pos=('第 '+str(page)+(' 页' if s['ext']=='pdf' else ' 节')+' ' if s['count']>1 else '')+'§'+str(no)
                    add(f'{key}:{page}:{no}',kind,d['title'],b['text'],f'#study/{key}/{page}/{no}',pos+' · '+tags,s['fingerprint'],no)
        for q in self.data['questions']:
            add('Q:'+q['code'],'研究问题',q['code']+' '+q['title'],q['note'] or q['title'],'#topic/'+q['code'],q['status']+' · '+q['doc'])
        for m in db['methods']:
            add('M:'+m['id'],'方法',m['title'],'\n'.join([m['question'],m['inputs'],m['steps'],m['limit']]),'#method/'+m['id'],m['category']+' · v'+str(m['version']),str(m['version']))
        for a in db['analyses']:
            for i,r in enumerate(a['rows']):
                add(f"A:{a['key']}:{a['page']}:{i}",'拆解',a['title'],r['text'],f"#study/{a['key']}/{a['page']}/{r['no']}",r['role']+' · '+r['code'],str(a['version']))
        self.index=idx;self.skipped=skipped;self.token=token

    def ref(self,row,pos=0):
        lo=max(0,pos-75)
        return {k:row[k] for k in ('id','group','title','meta','url','stamp')}|{'quote':row['content'][lo:lo+285]}
    def search(self,v):
        q=v.get('q','').strip()[:180]
        expand=v.get('expand',True)
        terms=list(groups(q,expand))
        anyterm=v.get('any',False)
        hits=[]
        for row in self.index.values():
            if v.get('kind') and v['kind']!=row['group']:continue
            s=row['hay']
            words=[next((w for w in grp if match(w,s)),None) for grp in terms]
            if terms and (not any(words) or (not anyterm and not all(words))):continue
            found=[w for w in words if w]
            score=sum(4*(w==g[0])+3*(w in norm(row['title']))+min(3,s.count(w)) for w,g in zip(words,terms) if w)
            if row['group'] in ('方法','研究问题'):score+=1
            if row['id'].startswith('Q:') and any(g[0]==row['id'][2:].lower() for g in terms):score+=100
            if row['number'] and found and any(w in norm(row['content']) for w in found):score+=2
            hits.append((score,row,found))
        hits.sort(key=lambda x:-x[0])
        offset=max(0,int(v.get('offset',0)))
        out=[]
        for score,row,found in hits[offset:offset+35]:
            pos=max([row['content'].lower().find(w) for w in found]+[0])
            out.append(self.ref(row,pos)|dict(words=found))
        return dict(results=out,total=len(hits),skipped=self.skipped[:10],groups=sorted(set(x['group'] for x in self.index.values())))
    def refs(self,v):
        out=[]
        for r in v['refs'][:8]:
            row=self.index.get(r['id'])
            require(row and row['stamp']==r['stamp'] and r['quote'] in row['content'],'引用已变动，请重新搜索后选取')
            out.append(self.ref(row)|{'quote':r['quote']})
        return out
    def status(self,obj):
        return obj|dict(stale=any(self.index.get(r['id'],{}).get('stamp')!=r['stamp'] for r in obj['refs']))
    def dispatch(self,job,v):
        with self.lab.vault.lock:
            if job.startswith('data-'):
                from labdata import action
                return action(self,job[5:],v)
            if job.startswith('admin-'):
                from manage import action
                return action(self,job[6:],v)
            self.rebuild(v.get('refresh',False))
            if job=='lookup':return self.search(v)
            if job=='overview':
                return dict(topics=TOPICS,total=len(self.index),questions=self.data['questions'],
                  links=[self.status(x) for x in self.records('关联')],tasks=[self.status(x) for x in self.records('任务')])
            if job in ('connect','newtask'):
                refs=self.refs(v)
                text=v['text'].strip()[:3000]
                require(text and refs,'请填写内容并勾选证据')
                item=dict(id=uuid.uuid4().hex,created=now(),text=text,refs=refs)
                if job=='connect':
                    require(len(refs)>=2,'至少勾选两条证据')
                    relation=v['relation']
                    require(relation in ('支持','补充','反例','观点冲突','口径不同'),'请选择关系')
                    item.update(relation=relation,reason=v.get('reason','')[:3000])
                    put(self.root/'关联'/(item['id']+'.json'),item)
                else:
                    budget=int(v.get('budget',2000))
                    require(200<=budget<=20000 and len(text)+sum(len(x['quote']) for x in refs)<=budget,'所选正文与问题超出字符预算，请减少引用或增加上限')
                    item.update(budget=budget,status='待接手',version=1,owner='',history=[],answer='')
                    put(self.root/'任务'/(item['id']+'.json'),item)
                return item
            require(re.fullmatch('[a-f0-9]{32}',v['id']),'任务编号无效')
            path=self.root/'任务'/(v['id']+'.json')
            t=read(path)
            if job=='task':return self.status(t)
            actor=v['actor']
            require(actor in CLIENTS and v['version']==t['version'],'版本冲突，请重读当前任务')
            if job=='claim':
                require(t['status'] in ('待接手','已交接'),'任务不可重复接手')
                t.update(owner=actor,status='处理中')
            else:
                require(t['owner']==actor and t['status']=='处理中','当前客户端没有此任务写入权')
                require(job in ('savepoint','handoff','finish') and v['answer'].strip(),'请写入进展或结论')
                if job=='finish':require(not self.status(t)['stale'],'来源已更新，保留进展并按新来源重新建任务')
                t.update(answer=v['answer'][:30000],status={'savepoint':'处理中','handoff':'已交接','finish':'已完成'}[job])
                if job=='handoff':t['owner']=''
            t['version']+=1
            t['history'].append(dict(time=now(),client=actor,action=job,version=t['version'],answer=t['answer']))
            put(path,t)
            return t

if __name__=='__main__':
    import argparse,urllib.request
    ap=argparse.ArgumentParser()
    ap.add_argument('job',choices=['task','claim','handoff','savepoint','finish'])
    ap.add_argument('id')
    ap.add_argument('--actor',choices=CLIENTS)
    ap.add_argument('--version',type=int)
    ap.add_argument('--file',type=Path)
    ap.add_argument('--port',type=int,default=18761)
    args=ap.parse_args()
    url='http://127.0.0.1:'+str(args.port)
    body=dict(id=args.id,actor=args.actor,version=args.version,answer=args.file.read_text('utf-8-sig') if args.file else '')
    try:
        resp=urllib.request.urlopen(urllib.request.Request(url+'/research/desk-'+args.job,data=json.dumps(body).encode(),headers={'Origin':url,'X-Lens':'local'}))
        print(json.dumps(json.load(resp),ensure_ascii=False,indent=2))
    except urllib.error.HTTPError as e:
        raise SystemExit(json.loads(e.read())['error'])

