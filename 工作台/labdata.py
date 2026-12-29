"""只读数据台账与复算。每次试验独立落盘。"""
import csv,io,uuid,math,statistics
from datetime import date,datetime
from decimal import Decimal
from desk import ROOT,require,digest,now,put

def entries():
    for index in sorted((ROOT/'共享数据').glob('*/资料索引.tsv')):
        for row in csv.DictReader(index.read_text('utf-8-sig').splitlines(),delimiter='\t'):
            p=(index.parent/row['相对路径']).resolve()
            require(p.is_relative_to(ROOT/'研究底稿') or p.is_relative_to(ROOT/'共享数据'),'越界数据路径')
            yield index.parent.name,p,row['SHA256'],row['任务']

def inventory():
    seen={}
    out=[]
    for group,p,sha,num in entries():
        if p not in seen:seen[p]=digest(p.read_bytes()) if p.is_file() else ''
        out.append(dict(group=group,path=p.relative_to(ROOT).as_posix(),sha=sha,num=num,
                   status='一致' if sha==seen[p] and sha else '变化' if seen[p] else '缺失'))
    return out

def verified(name):
    p,sha=next(((p,h) for g,p,h,n in entries() if p.name==name),(None,None))
    require(p,'缺少资料索引 '+name)
    raw=p.read_bytes()
    require(digest(raw)==sha,name+' 与登记指纹不符，请核实数据版本')
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))),sha

def prices():
    rows,h=verified('日行情.csv')
    db={}
    for r in rows:
        d=db.setdefault(r['基金'],{})
        t=r['日期'];x=float(r['复权收'])
        require(math.isfinite(x) and x>0 and (not d or next(reversed(d))<t),'行情重复、倒序或复权价无效')
        d[t]=x
    return db,h

def arithmetic(lab):
    out=[]
    for k in ['04-08','04-06']:
        src=lab.retrieve(k,1)[0]
        lines=src['parts'][5]['text'].splitlines()
        for row in lines[1:]:
            name,*cells=row.replace(',','').replace('−','-').split(' | ')
            if k=='04-08':
                _,issued,bought,net=map(Decimal,cells)
                triples=[('净减少',bought,issued,net)]
            else:
                (c,a),(d,b),(cur,old)=([Decimal(x) for x in cell.split(' / ')] for cell in cells)
                triples=[('本期',c,d,cur),('前期',a,b,old)]
            for label,a,b,want in triples:
                out.append(dict(doc=k,name=name,period=label,header=lines[0],expr=f'{a} − {b}',actual=str(a-b),
                            expected=str(want),diff=str(a-b-want),ok=a-b==want,stamp=src['fingerprint']))
    return out

def drawdown(seq):
    peak=seq[0];loss=0
    for x in seq:
        peak=max(peak,x);loss=max(loss,1-x/peak)
    return loss

def evaluate(r,db):
    d=db[r['基金']];base=r['基期'];n=int(r['窗'])
    require(base in d and abs(d[base]-float(r['基价']))<.001,'登记基价与行情不一致')
    dates=[t for t in d if t>base][:n]
    if len(dates)<n:return dict(status='等待行情',left=n-len(dates))
    x=[d[base]]+[d[t] for t in dates]
    loss=drawdown(x)
    event=int(loss*100+1e-9>=float(r['阈']))
    return dict(status='可复盘',end=dates[-1],ret=100*(x[-1]/x[0]-1),low=100*(min(x)/x[0]-1),dd=100*loss,event=event,
                brier=(float(r['概率'])/100-event)**2,hit=event==int(r['警']))

def review(db):
    rows,sha=verified('20261213首次登记.csv')
    due,_=verified('首期待复盘.csv')
    key=lambda r:tuple(r[k] for k in ['基金','窗','模型','阈','基期'])
    dates={key(r):r['预计到期'] for r in due}
    return [r|evaluate(r,db)|{'due':dates[key(r)]} for r in rows],sha

def simulate(x,lo,hi,w,fee):
    # i 为收益结束日，i-2 日收盘发信号，i-1 日收盘成交
    require(lo>=w+1 and hi>lo,'预热期或检验期不足')
    nav=[1.];prev=trades=days=0
    returns=[]
    prefix=[0.]
    for v in x:prefix.append(prefix[-1]+v)
    for i in range(lo,hi):
        hold=int(not w or x[i-2]>(prefix[i-1]-prefix[i-1-w])/w)
        changes=abs(hold-prev)+int(i==hi-1 and hold)
        r=(x[i]/x[i-1] if hold else 1)*(1-fee/10000)**changes-1
        returns.append(r);nav.append(nav[-1]*(1+r))
        prev=hold;trades+=changes;days+=hold
    n=len(returns)
    return dict(window=w,fee=fee,n=n,trades=trades,exposure=days/n*100,ret=100*(nav[-1]-1),ann=100*(nav[-1]**(252/n)-1),
       vol=100*statistics.stdev(returns)*math.sqrt(252),dd=100*drawdown(nav),curve=[round(nav[round(j*n/200)],5) for j in range(201)])

def backtest(db,v):
    require(v['symbol'] in db,'请选择基金')
    d=db[v['symbol']]
    dates=list(d);x=list(d.values())
    start,split,end=[date.fromisoformat(v[k]).isoformat() for k in ('start','split','end')]
    require(dates[0]<=start<split<end<=dates[-1],'请核对起止日及分界日，不得超出可用行情')
    w=int(v['window']);fee=float(v['fee'])
    require(5<=w<=500 and 0<=fee<=200 and w==float(v['window']),'均线为 5 至 500 整数，单边成本为 0 至 200 基点')
    a,b,c=[sum(t<z for t in dates) for z in (start,split)]+[sum(t<=end for t in dates)]
    require(min(b-a,c-b)>=63,'每段至少需要 63 个交易日')
    out=[]
    for label,l,h in [('样本内',a,b),('样本外',b,c)]:
        for m,f in dict.fromkeys([(w,fee),(0,fee),(w,0),(w,fee*2),(max(2,w//2),fee),(w*2,fee)]):
            out.append(simulate(x,l,h,m,f)|dict(label=label,base=dates[l-1],end=dates[h-1]))
    return out

def action(d,job,v):
    if job=='stocks':return inventory()
    if job=='check':return arithmetic(d.lab)
    if job=='history':return sorted(d.records('实验'),key=lambda x:x['created'],reverse=True)
    if job=='run':
        t=dict(id=uuid.uuid4().hex,created=datetime.now().astimezone().isoformat(),params={k:v.get(k,'') for k in ['symbol','start','split','end','window','fee']},model='SMA-1',code=digest(open(__file__,'rb').read()))
        try:
            db,t['sha']=prices()
            t['result']=backtest(db,t['params'])
        except (ValueError,TypeError,OverflowError,OSError) as e:t['error']=str(e) if isinstance(e,ValueError) else '输入不完整或超出范围'
        put(d.root/'实验'/(t['id']+'.json'),t)
        return t
    db,sha=prices()
    if job=='review':
        rows,h=review(db)
        return dict(rows=rows,sha=h,last=min(max(d) for d in db.values()))
    require(job=='dates','未知操作')
    return dict(today=date.today().isoformat(),sha=sha,series=[dict(symbol=k,start=min(d),end=max(d),n=len(d),
        age=(date.today()-date.fromisoformat(max(d))).days) for k,d in db.items()],
        docs=[dict(id=r['id'],title=r['title'],date=r['date']) for r in d.data['docs']])

