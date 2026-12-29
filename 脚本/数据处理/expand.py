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
w=df(1,'公司暴露').set_index('公司');ps=df(19,'价格').set_index('index').iloc[-1]
a=df(13,'穿透');names=dict(zip('MPWR KLAC LRCX MRVL ON MCHP COST NFLX CSCO PLTR PEP ADBE INTU ISRG TMUS AMGN'.split(),'芯源系统 科磊 泛林 迈威尔 安森美 微芯科技 好市多 奈飞 思科 帕兰提尔 百事 奥多比 财捷 直觉外科 美国移动 安进'.split()))
new=[];om=[]
for f in sorted((D/'04_企业财务').glob('*.json')):
 t=f.stem
 if t not in names or t not in w.index:continue
 j=json.loads(read(f));g=j['facts']['us-gaap']
 def facts(n,u='USD'):
  z=pd.DataFrame(g[n]['units'][u]);z=z[z.form.isin(['10-Q','10-K'])&(z.filed<='2026-12-11')&(z.end>'2023')].copy()
  z['days']=(pd.to_datetime(z.end)-pd.to_datetime(z.start)).dt.days+1
  return z.sort_values(['end','days','filed'])
 try:
  z=facts('NetIncomeLoss');r=z.iloc[-1];v=r.val
  if r.days<349:
   ann=z[(z.days>=349)&(z.end<r.end)].iloc[-1]
   prev=z[((pd.Timestamp(r.end)-pd.to_datetime(z.end)).dt.days-365).abs().lt(10)&(z.days-r.days).abs().lt(10)].iloc[-1]
   assert (pd.Timestamp(r.start)-pd.Timestamp(ann.end)).days==1
   v+=ann.val-prev.val
  sh=facts('WeightedAverageNumberOfDilutedSharesOutstanding','shares').iloc[-1]
  assert sh.end==r.end and r.end>'2026-05'
  rate=100*v/sh.val/ps[t]
  new.append([t,names[t],j['cik'],r.end,r.filed,r.accn,v/1e9,sh.val/1e9,ps[t],w.at[t,'100'],w.at[t,'0'],rate])
 except Exception as e:om.append([t,str(e)])
q=pd.DataFrame(new,columns='代码 公司 CIK 期末 披露 索引 净利 股数 价格 半导 纳指 收益率'.split())
q.to_csv(work(4)/'增补.csv',index=False,encoding='utf-8-sig')
print(q[['公司','期末','半导','纳指','收益率']].round(2),om)
for k in ['半导','纳指']:
 v=pd.concat([a,q]);print(k,v[k].sum(),(v[k]@v.收益率)/v[k].sum())
