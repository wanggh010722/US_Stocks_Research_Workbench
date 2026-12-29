from pathlib import Path as P
import sys,subprocess,json,datetime as dt
def read(p):return P(p).read_text(encoding='utf-8-sig')
def put(p,s):P(p).write_text(s,encoding='utf8')
def src(s):return next(P('研究底稿/01_SOXX与QQQ/专题输入').glob('*/*'+s+'/底稿'))
tn=['SOXX（iShares半导体ETF）阶段判断','QQQ（纳斯达克100ETF）阶段判断','SOXX（iShares半导体ETF）与QQQ（纳斯达克100ETF）相对价值与组合风险']
def title(i):return tn[i-13]
def typ(i):return '综合阶段判断'
def folder(i):return P('研究底稿/01_SOXX与QQQ/专题输入')/typ(i)/('2026-12-13_'+title(i))
def b(i):return folder(i)/'底稿'
def mark(s):
 f='项目交接.md';put(f,'# 项目交接\n\n北京时间 '+dt.datetime.now().strftime('%Y-%m-%d %H:%M')+'，ChatGPT 桌面版（Codex）写入。\n\n## 当前状态\n\n01至12、T1至T8已交付。用户授权任务13至15，核实数据、复算、逐页验收三份Word后停止。'+s+'\n\n## 已确认的工作方式'+read(f).split('## 已确认的工作方式')[1])
import hashlib,docx,re,zipfile,numpy as np,pandas as pd
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def get(s,n):return pd.read_csv(src(s)/(n+'.csv'))
def data(i,n):return pd.read_csv(b(i)/(n+'.csv'))
for line in read(b(13)/'核查.tsv').splitlines():
 f,url,time,h=line.split('\t');assert sha(P(f))==h
z=data(13,'穿透');g=data(13,'滚动口径')
assert len(z)==16 and g.披露.max()<='2026-12-11'
for t,q in g.groupby('代码'):
 for lag,field in [(0,'净利'),(1,'前利')]:
  a=q[(q.科目=='NetIncomeLoss')&(q.滞后==lag)]
  assert np.isclose(a.美元@a.符号/1e9,z.set_index('代码').loc[t,field])
for k,y,f in [('半导',3.70,3.32),('纳指',4.23,2.14)]:
 u=z[k]/z[k].sum()/z.价格/z.股数
 assert round(100*(u@z.净利),2)==y and round(100*(u@z.自由),2)==f
assert round(z[z.代码.isin(['AMZN','MSFT','META','GOOG'])].自由.sum(),3)==61.461
d=get('长期收益与风险比较','日行情').pivot(index='日期',columns='基金',values='复权收').dropna()
assert len(d)==6392 and d.index[-1]=='2026-12-11'
r=d.pct_change().tail(63)
for t in data(15,'风险').itertuples():
 a=t.半导/100;v=a*r.SOXX+(1-a)*r.QQQ
 assert np.isclose(100*v.std()*np.sqrt(252),t.波动) and np.isclose(100*a*r.SOXX.cov(v)/v.var(),t.风险占比)
for t in data(15,'一年假设').itertuples():
 assert np.isclose(d[t.基金].iat[-1]*(1+t.盈利/100)*(1+t.倍数/100),t.价格)
for t in data(15,'弱势').query('起==2001 and 止==2026').itertuples():
 h=t.期限;v=d.values;sig=(v[63:-h,1]*v[:-63-h,0])/(v[63:-h,0]*v[:-63-h,1])<=.9
 a=np.diff((v[63+h:]/v[63:-h])[sig],axis=1)*100
 assert len(a)==t.数 and np.isclose(a.mean(),t.均值) and np.isclose(np.median(a),t.中位)
nav=get('组合配置与风险比较','净值')
for t in get('组合配置与风险比较','组合').query("成本==1 and 延迟==0 and 零息==0 and 方案 in ['月100/0','月70/30','月0/100','轮动','控波70','控波100']").itertuples():
 v=np.r_[1,nav[t.方案]];assert np.isclose(100*(v/np.maximum.accumulate(v)-1).min(),t.回撤)
reports={};tot=0
for i in range(13,16):
 f,=(folder(i)/'报告').glob('*.docx');reports[i]=f
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None
  for part in ['word/document.xml','word/header1.xml','word/footer1.xml']:
   assert set(re.findall('w:(?:ascii|eastAsia|hAnsi)="([^"]+)"',z.read(part).decode()))=={'SimSun'}
 doc=docx.Document(f);c=json.loads(read(b(i)/'正文结构.json'))
 tables=[x for x in c['blocks'] if x['type']=='table']
 assert len(doc.tables)==len(tables)
 for tbl,x in zip(doc.tables,tables):
  assert [[c.text for c in r.cells] for r in tbl.rows]==[x['headers'],*x['rows']]
 assert sum(x.style.name=='Heading 1' for x in doc.paragraphs)==4
 links=set(re.findall(r'\]\((https?://[^)]+)\)',read(b(i)/'正文.md')))
 assert links=={r.target_ref for r in doc.part.rels.values() if r.is_external}
 assert len(tables)==4
 print(i,len(links),sha(f)[:12])
 tot+=len(tables)
print('reports',len(reports),'tables',tot)
