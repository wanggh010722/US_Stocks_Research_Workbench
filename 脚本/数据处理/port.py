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
import pandas as pd,urllib.request as ur,xml.etree.ElementTree as ET,concurrent.futures as cf,time
d=D/'03_基金持仓';z=pd.DataFrame(json.loads(read(d/'QQQ.json'))['filings']['recent']);z=z[z.form=='NPORT-P'];z.to_csv(d/'申报.csv',encoding='utf-8-sig',index=False)
def getdate(r):
 url='https://www.sec.gov/Archives/edgar/data/1067839/'+r.accessionNumber.replace('-','')+'/primary_doc.xml'
 f=d/(r.reportDate+'.xml')
 try:
  if not f.exists():
   time.sleep(.62);s=ur.urlopen(ur.Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'}),timeout=10).read();ET.fromstring(s);f.write_bytes(s)
  j=ET.parse(f)
  return [[r.reportDate,r.filingDate,x.findtext('{*}name'),x.findtext('{*}cusip'),x.findtext('{*}pctVal'),url] for x in j.findall('.//{*}invstOrSec')]
 except Exception as e:print(r.reportDate,e);return []
with cf.ThreadPoolExecutor(4) as pool:
 a=[v for rows in pool.map(getdate,z.head(9).itertuples()) for v in rows]
t=pd.DataFrame(a,columns='日 披露 名称 证券 权重 原件'.split());t.to_csv(d/'季度.csv',index=False,encoding='utf-8-sig');print(t.groupby('日').size())