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
import numpy as np,pandas as pd
d=D/'03_基金持仓';labels=json.loads(read(d/'行业.json'));r=pd.read_csv(d/'申报.csv').set_index('reportDate')
ss=[];summ=[]
for j,(date,nav,pct) in enumerate(zip(['2024-12-31','2025-06-30','2025-12-31','2026-06-30'],[318803298249,353145895385,407693673463,485758163019],[100,99.98,99.95,99.93])):
 a=pd.read_csv(d/f'半年度{j}.tsv',sep='\t',names=['证券','行业','股数','美元']);a.行业=a.行业.map(dict(enumerate(labels)))
 a['权重']=100*a.美元/nav;assert round(a.权重.sum(),2)==pct
 a['日']=date;a['公开']=r.at[date,'filingDate'];a['来源']='https://www.sec.gov/Archives/edgar/data/1067839/'+r.at[date,'accessionNumber'].replace('-','')+'/edgar.htm'
 ss.append(a);summ.append([date,a.公开.iloc[0],len(a),a.权重.nlargest(10).sum(),a.权重[a.行业.str.startswith('Semicon')].sum(),10000/(a.权重**2).sum()])
pd.concat(ss).to_csv(d/'完整权益.csv',index=False,encoding='utf-8-sig')
v=pd.DataFrame(summ,columns='持仓 公开 数 前十 半导 等效'.split());print(v.round(2));v.to_csv(work(5)/'披露.csv',index=False,encoding='utf-8-sig')
x=df(18,'经济').dropna();x=x.iloc[::3].copy();x['类别']=np.where(x.产量>0,'扩张','收缩')+pd.Series(np.where(x.通胀>=3,'高','低'),index=x.index)
g=x.groupby('类别').agg(起点=('半导','size'),芯片=('半导','median'),纳指=('纳指','median')).reset_index()
print(g);g.to_csv(work(10)/'增长.csv',index=False,encoding='utf-8-sig')
