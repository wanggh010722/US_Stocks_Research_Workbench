from pathlib import Path as P
import json,sys,subprocess,re,os,datetime as dt
def read(f):return P(f).read_text(encoding='utf-8-sig')
def put(f,s):f=P(f);f.parent.mkdir(exist_ok=True,parents=True);f.write_text(s,encoding='utf8')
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
import pandas as pd,numpy as np
def out(i,n,v,cols=None):
 work(i).mkdir(exist_ok=True,parents=True);pd.DataFrame(v,columns=cols.split() if cols else None).to_csv(work(i)/(n+'.csv'),index=False,encoding='utf-8-sig')
w=df(1,'公司暴露').set_index('公司')
hist=[]
for t,v in zip(['AAPL','MSFT','NVDA','AMZN','AVGO'],[31199086557,25829294498,27106510091,19013739521,14760829692]):
 hist.append([t,100*v/318803298249,w.at[t,'0']])
out(5,'龙头',hist,'代码 年末 近期')
fy=pd.concat([df(i,'财年') for i in [7,8]],ignore_index=True)
for t,k in [('NVDA',7),('AMZN',8)]:
 g=json.loads(read(root(k)/(t+'.json')))['facts']['us-gaap']
 for r in g['PaymentsToAcquireProductiveAssets']['units']['USD']:
  if r['form']=='10-K' and 349<=(pd.Timestamp(r['end'])-pd.Timestamp(r['start'])).days<=380 and r['filed']<='2026-12-11':
   m=(fy.代码==t)&(fy.期末==r['end'])&fy.投资.isna()&(fy.披露==r['filed'])
   fy.loc[m,'投资']=r['val']/1e9
fy['自由']=fy.现金-fy.投资;out(6,'年度修正',fy)
base=df(13,'穿透');stats=[]
for t,a in fy.groupby('代码'):
 r=base[base.代码==t].iloc[0]
 for h in [3,5,7]:
  seq=a.tail(h);margin=seq.净率.median();eps=r.收入*margin/100/r.股数
  stats.append([r.公司,h,margin,100*r.净利/r.收入,r.价格/eps if eps>0 else None,100*eps/r.价格,r.收益率])
out(7,'周期',stats,'公司 年 中枢 最新 倍数 正常率 现率')
proj=[]
for t,price,pe in [('SOXX',133.75,32.82),('QQQ',640.57,29.48)]:
 for l,g,m in [('压力',0,18),('中间',.08,25),('强劲',.14,32)]:
  for h in [1,3,5,10]:
   v=price/pe*((1+g)**h)*m
   for x in [0,10,20,30,40]:
    proj.append([t,l,h,x,price*(1-x/100),v,100*((v/price/(1-x/100))**(1/h)-1),*[v/(1+y/100)**h for y in (6,8,10,12,15)]])
out(8,'情景',proj,'基金 假设 年 折价 买价 终值 年化 六 八 十 十二 十五')
z=df(22,'检验').query('窗<=126').pivot(index=['基金','窗','阈'],columns='模型',values='误差');out(17,'误差',z.reset_index())
r=df(22,'留出').query('窗<=126 and 模型=="联合"')
sens=[]
for (t,h),q in r[r.阈==20].groupby(['基金','窗']):
 for cut in [.1,.2,.3]:
  truth=q.回撤>=20;alert=q.概率>=cut;sens.append([t,h,cut,len(q),sum(alert&truth),sum(alert&~truth),sum(~alert&truth)])
out(17,'阈值',sens,'基金 期限 门槛 数 命中 误报 漏报')
print(hist);print([x for x in stats if x[1]==5]);print(fy[fy.代码.isin(['AMZN','NVDA'])].groupby('代码').tail(2)[['代码','期末','投资','自由']]);print(pd.read_csv(work(13)/'短债.csv').round(2))
