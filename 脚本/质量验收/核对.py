from pathlib import Path as P
import json,sys,subprocess,re,os,datetime as dt
def read(f):return P(f).read_text(encoding='utf-8-sig')
def put(f,s):f=P(f);f.parent.mkdir(exist_ok=True,parents=True);f.write_text(s,encoding='utf8')
tag='01_SOXX与QQQ'
R=P('研究报告')/tag;B=P('研究底稿')/tag;D=P('共享数据');W=P('研究计划')/tag
O=B/'专题输入' if (B/'专题输入').exists() else P('研究')
def b(s):return next(O.glob('*/*'+s+'*/底稿'))
def mark(s):
 p='项目交接.md';put(p,'# 项目交接\n\n北京时间 '+dt.datetime.now().strftime('%Y-%m-%d %H:%M')+' ChatGPT桌面版。授权P01至P37，18份Word验收后停。'+s+'\n\n## 已确认的工作方式'+read(p).split('## 已确认的工作方式')[-1])
exec(read('脚本/专题路径.py'))
titles='从这里开始_研究导读与核心结论 投资逻辑与持仓结构 长期收益与风险比较 半导体产业与历史周期 成分公司盈利与AI产业链 纳指长期增长与龙头更替 科技巨头盈利质量与AI投资回报 历史估值与周期正常化盈利 当前估值与未来长期回报 重大回撤与底部识别 宏观经济与市场风险 技术指标与交易策略检验 回撤买入与退出策略 组合配置与资金管理 SOXX当前阶段判断 QQQ当前阶段判断 两只基金相对投资价值 风险预警与预测复盘'.split()
groups='入口 认识两只基金 SOXX深度研究 QQQ深度研究 估值与未来回报 牛熊周期与重大回撤 宏观环境与市场风险 技术分析与买卖策略 组合配置与资金管理 当前投资判断 预测跟踪与复盘'.split()
idx=[0,1,1,2,2,3,3,4,4,5,6,7,7,8,9,9,9,10]
def path(i):
 j=idx[i];return (R/f'{j:02}_{groups[j]}' if j else R)/(f'{i:02}_'+titles[i]+'.docx')
keys='持仓和长期 长期收益 重大回撤 回撤买入 市场顶部 相对强弱 半导体股价 纳指长期 估值与未来 技术信号 投入节奏 组合配置 体ETF）阶段判断 100ETF）阶段判断 相对价值 基金调仓 AI产业 利率与宏观 持仓宽度 波动率与成交 消息与价格 回撤预警 前瞻判断'.split()
mapping=[[],[1,16],[2],[7],[17],[8],[],[9],[],[3,4,5],[18,19,20,21],[10],[11],[6,12],[13],[14],[15],[22,23]]
def root(k):return b(keys[k-1])
def df(k,n):return pd.read_csv(root(k)/(n+'.csv'))
def work(i):return B/f'{i:02}_{titles[i]}'
import pandas as pd,numpy as np,hashlib,zipfile,docx,collections
from urllib.parse import unquote
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def data(i,n):return pd.read_csv(work(i)/(n+'.csv'))
assert sha(root(23)/'20261213首次登记.csv') in read(root(23)/'交付核对.md')
assert len(df(23,'20261213首次登记'))==72
a=data(12,'起月复算')
for t,n in [('SOXX',175),('QQQ',208)]:
 v=a[a.基金==t];assert len(v)==246 and sum(v.即投>v.分批)==n
a=data(8,'情景');assert np.allclose((1+a.年化/100)**a.年*a.买价,a.终值)
assert len(data(11,'全账户'))==424
assert len(data(5,'披露'))==4
z=pd.concat([df(13,'穿透'),data(4,'增补')])
for key,y,wgt in [('半导',3.33,75.48),('纳指',4.03,70.49)]:
 assert round(z[key].sum(),2)==wgt and round((z[key]@z.收益率)/z[key].sum(),2)==y
stats=[];stage='--stage' in sys.argv
for i in range(18):
 f=work(i)/path(i).name if stage else path(i)
 d=docx.Document(f);blocks=json.loads(read(work(i)/'正文结构.json'))['blocks']
 with zipfile.ZipFile(f) as arch:
  assert not arch.testzip()
  for n in ['word/document.xml','word/header1.xml','word/footer1.xml']:
   fonts=set(re.findall('w:(?:ascii|eastAsia|hAnsi)="([^"]+)"',arch.read(n).decode()))
   assert fonts=={'SimSun'},(i,n,fonts)
 a=json.loads(read(work(i)/'分页.json'))
 assert len(a)==sum(x['type']=='heading' for x in blocks) and min(a)>160,(i,a)
 tables=[x for x in blocks if x['type']=='table'];assert len(d.tables)==len(tables)
 for tb,t in zip(d.tables,tables):
  assert [[c.text for c in row.cells] for row in tb.rows]==[t['headers'],*t['rows']],(i,t['title'])
 links=[unquote(r.target_ref) for r in d.part.rels.values() if r.is_external]
 if i==0:assert set(x for x in links if not x.startswith("http"))=={path(k).relative_to(R).as_posix() for k in range(1,18)},links
 else:assert all(x.startswith('http') for x in links)
 stats.append([i,len(a),len(tables),len(links),sha(f)])
print('页 表 链接',np.array(stats,dtype=object)[:,1:4].sum(0))
if not stage:
 assert sorted(R.rglob('*.docx'))==sorted(path(i) for i in range(18))
 assert len(re.findall(r'^\| [A-L]\d\d \|',read(W/'选题进度.md'),re.M))==179
 assert read(W/'验收.json').strip()==json.dumps(stats,ensure_ascii=False)
else:put(W/'验收.json',json.dumps(stats,ensure_ascii=False))
