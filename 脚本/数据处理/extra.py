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
import pandas as pd,numpy as np,math
def out(i,n,v,cols=None):
 work(i).mkdir(exist_ok=True,parents=True);pd.DataFrame(v,columns=cols.split() if cols else None).to_csv(work(i)/(n+'.csv'),index=False,encoding='utf-8-sig')
env={'P':P,'read':read,'old':root(1),'prev':root(2),'b':root,'np':np,'pd':pd,'json':json}
exec("T=['SOXX','QQQ']\n"+read(root(3)/'公共.py').split("T=['SOXX','QQQ']")[-1],env)
tech=read(root(3)/'技术.py').split(' core=')[0]
exec(tech,env)
op=env['O']
for name in 'dates mi A cash N report run wt T signals changes'.split():globals()[name]=env[name]
vals=[];gr=[]
for k,t in enumerate(T):
 for year in [2011,2014,2017,2020,2023,2026]:
  lo=dates.searchsorted(str(year));hi=dates.searchsorted(str(year+3))
  scores=[]
  def test(n,l,h):
   sig=signals[t][n];w=changes(k,sig.to_numpy().astype(int));w[l]=wt(k,int(sig.iat[l-1]))
   return report(run(w,lo=l,hi=h)[0],l)
  for n in ('20日','50日','100日','150日','200日','250日','40/180','50/200','60/220'):
   z=test(n,dates.searchsorted(str(year-8)),lo);scores.append((z[1]/z[2] if z[2] else -100,n))
  best=max(scores)[1];a=test(best,lo,hi);ref=report(run({lo:wt(k,1)},lo=lo,hi=hi)[0],lo)
  vals.append([t,year,best,a[1],ref[1],a[3],ref[3]])
out(11,'滚动',vals,'基金 起年 选用 年化 持有 回撤 持有回撤')
v=df(9,'代理').set_index('日期').reindex(dates.strftime('%Y-%m-%d'))
for n in [0,1,2,3]:
 w={}
 for i in mi:
  if dates[i]<pd.Timestamp('2015-09-01'):continue
  p=i-1;strong=A[0,p]/A[0,p-63]>A[1,p]/A[1,p-63];cheap=v.iloc[p,0]<v.iloc[p,1]
  u=.3 if n==0 else (.5 if [False,strong,cheap,strong and cheap][n] else .1)
  if n in [2,3] and v.iloc[p].isna().any():u=.3
  w[i]=(u,1-u)
 for c in [1,10]:
  y,tr,*_=run(w,fee=c,lo=min(w));gr.append([['固定','相对强势','估值','两者满足'][n],c,*report(y,min(w))[1:],tr])
out(13,'联合',gr,'条件 成本 年化 波动 回撤 换手')
print(pd.DataFrame(vals).round(2));print(pd.DataFrame(gr).round(2))
