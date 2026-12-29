from pathlib import Path as P
import sys,subprocess,json,datetime as dt
names=["重大回撤与恢复时间","回撤买入与后续亏损","市场顶部与底部的先后关系","相对强弱与风险调整","半导体股价与产业周期","纳指长期回报与经营增长","估值与未来回报","技术信号与交易结果","投入节奏与退出规则","组合配置与风险比较"]
def title(i):return 'SOXX（iShares半导体ETF）与QQQ（纳斯达克100ETF）'+names[i-3]
def typ(i):return '行业与公司基本面研究' if i in (7,8) else '估值与市场预期研究' if i==9 else '历史比较与统计检验'
def folder(i):return P('研究底稿/01_SOXX与QQQ/专题输入')/typ(i)/('2026-12-13_'+title(i))
def b(i):return folder(i)/'底稿'
def put(f,v):P(f).write_text(v,encoding='utf8')
def read(f):return P(f).read_text(encoding='utf-8-sig')
def mark(s):
 f='项目交接.md';put(f,'# 项目交接\n\n北京时间 '+dt.datetime.now().strftime('%Y-%m-%d %H:%M')+'，ChatGPT 桌面版（Codex）写入。\n\n## 当前状态\n\n01至12已交付。用户授权T1至T8，Word验收后停止。'+s+'\n\n## 已确认的工作方式'+read(f).split('## 已确认的工作方式')[1])
tn=['基金调仓与日历效应','AI产业链投资与利润分配','利率与宏观环境','持仓宽度与资金申赎','波动率与成交成本','消息与价格背离','回撤预警与相似时期','前瞻判断与复盘']
def title(i):return 'SOXX（iShares半导体ETF）与QQQ（纳斯达克100ETF）'+tn[i-1]
def typ(i):return ['历史比较与统计检验','行业与公司基本面研究','宏观与政策研究','资金与市场结构研究','资金与市场结构研究','事件分析与跟踪研究','历史比较与统计检验','事件分析与跟踪研究'][i-1]
bk=next(P('研究底稿/01_SOXX与QQQ/专题输入/历史比较与统计检验').glob('*重大回撤与恢复时间/底稿'))
def pathj(t):
 if t in T:return old/(t+'.json')
 return next(f for f in [b(1)/(t+'.json'),b(5)/(t+'.json'),bk/(t+'.json'),b(4)/(t+'.json')] if f.exists())
import pandas as pd,numpy as np,math,hashlib
old=next(P('研究底稿/01_SOXX与QQQ/专题输入/资金与市场结构研究').glob('*持仓和长期风险/底稿'))
prev=P('研究底稿/01_SOXX与QQQ/专题输入/历史比较与统计检验/2026-12-13_SOXX（iShares半导体ETF）与QQQ（纳斯达克100ETF）长期收益与风险比较/底稿')
T=['SOXX','QQQ']
def save(i,n,v,cols=None):
 if not isinstance(v,pd.DataFrame):v=pd.DataFrame(v,columns=cols.split() if cols else None)
 v.to_csv(b(i)/(n+'.csv'),encoding='utf-8-sig',index=False,float_format='%.9g')
def get(i,n):return pd.read_csv(b(i)/(n+'.csv'))
def prices(t):
 j=json.loads(read(pathj(t)))['chart']['result'][0]
 d=pd.DataFrame(j['indicators']['quote'][0],index=pd.to_datetime(j['timestamp'],unit='s').normalize())
 d['adj']=j['indicators'].get('adjclose',[{}])[0].get('adjclose',d.close)
 return d
def fred(k):
 v=pd.read_csv((b(3) if (b(3)/(k+'.csv')).exists() else bk)/(k+'.csv'),index_col=0,parse_dates=True,na_values='.');return v.iloc[:,0].dropna()
raw=[prices(t) for t in T];dates=raw[0].index;N=len(dates);ds=dates.strftime('%Y-%m-%d')
D=[x.loc[dates] for x in raw]
S,Q=[x.adj for x in D];R=[x.pct_change().fillna(0) for x in (S,Q)]
daily=pd.read_csv(prev/'日行情.csv')
for k,t in enumerate(T):assert np.allclose(daily[daily.iloc[:,0]==t].iloc[-N:,-1],D[k].adj)
spy=prices('SPY').adj.reindex(dates).ffill();mr=spy.pct_change()
rate=fred('DGS3MO').reindex(dates,method='ffill').shift(1).fillna(0)/100
bond=fred('DGS10').reindex(dates,method='ffill')
cash=(1+rate*dates.to_series().diff().dt.days.fillna(0)/365).to_numpy()
def mdd(v):return min(v/np.maximum.accumulate(v)-1)*100
def annual(v):return 100*((v[-1]/v[0])**(365.25/(dates[len(v)-1]-dates[0]).days)-1)
def ix(a):return np.flatnonzero(a)
def neutral(mask,gap):
 last=-gap;z=[]
 for j in ix(mask):
  if j-last>=gap:z.append(j);last=j
 return z
def day(j):return ds[j] if j<N else '未恢复'
def pct(v):return np.mean(v)*100
def stamp(i,s):mark(s+' 复算入口在'+b(3).as_posix()+'。')

exec(read(bk/'账户.py'))
def fw(x,h):return 100*(x.shift(-h)/x-1)
def yf(t):return prices(t).adj.dropna().reindex(dates)
def align(k):return fred(k).reindex(dates,method='ffill')
def kg(t):return get(t,'结果')
