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
v=[];rows=[];acc=[];stairs=[]
for k,t in enumerate(T):
 for i in mi:
  if i+1260>N:break
  end=i+1259;g=mi[(mi>=i)&(mi<=end)];amt=1/len(g)
  c=1;u=0;gs=set(g)
  for j in range(i,end+1):
   if j>i:c*=cash[j]
   if j in gs:c-=amt;u+=amt*.9999/op[k,j]
  f=np.cumprod(cash[i:end+1]);f/=f[0]
  assert abs(c-(f[-1]-np.mean(f[-1]/f[g-i])))<1e-9
  rows.append([t,dates[i].date(),dates[end].date(),100*(.9999*A[k,end]/op[k,i]-1),100*(c+u*A[k,end]-1)])
 for h in (5,10):
  lev=0;w={0:wt(k,.2)};z=1-A[k]/np.maximum.accumulate(A[k]);cycles=0
  for i in range(N-1):
   l=min(4,int(100*z[i]/h))
   if l>lev:lev=l;w[i+1]=wt(k,.2+.2*l)
   elif lev and z[i]==0:lev=0;cycles+=1;w[i+1]=wt(k,.2)
  val,tr,_,_,_=run(w);stairs.append([t,h,cycles,*report(val)[1:],tr])
 for name,s in signals[t].items():
  for yr in [2003,2020]:
   lo=dates.searchsorted(str(yr));hi=N if yr==2020 else dates.searchsorted('2020')
   w=changes(k,s.to_numpy().astype(int));w[lo]=wt(k,float(s.iat[lo-1]))
   for cost in [1,10]:
    val,tr,_,_,_=run(w,fee=cost,lo=lo,hi=hi);acc.append([t,name,yr,cost,*report(val,lo)[1:],tr])
 for h in [20,63]:
  x=env['D'][k];d=x.close;K=env['ema'](100*(d-x.low.rolling(9).min())/(x.high.rolling(9).max()-x.low.rolling(9).min()),5)
  for label,mask in [('低位背离',(d<d.shift(10))&(K>K.shift(10))&(K<30)),('高位背离',(d>d.shift(10))&(K<K.shift(10))&(K>70)),('上跳未补',(x.open>d.shift()*1.02)&(x.low>d.shift())),('下跳未补',(x.open<d.shift()*.98)&(x.high<d.shift()))]:
   ids=env['neutral'](mask&(np.arange(N)+h<N),h)
   y=np.array([100*(A[k,j+h]/op[k,j+1]-1) for j in ids]);v.append([t,label,h,len(y),np.median(y),100*np.mean(y>0),y.min()])
out(12,'起月复算',rows,'基金 起 止 即投 分批');out(12,'循环',stairs,'基金 档 次 年化 波动 回撤 换手');out(11,'全账户',acc,'基金 规则 年 成本 年化 波动 回撤 换手');out(11,'形态',v,'基金 条件 日 样本 中位 胜率 最差')
j=json.loads(read(root(16)/'BIL.json'))['chart']['result'][0]
bil=pd.Series(j['indicators']['adjclose'][0]['adjclose'],index=pd.to_datetime(j['timestamp'],unit='s').normalize()).reindex(dates);k0=bil.first_valid_index();data=[]
for label,z in [('零息',np.ones(N)),('短债利率',cash),('短债基金',1+bil.pct_change(fill_method=None).fillna(0).values)]:
 for eq in [.6,.8,1.]:
  bal=np.array([.3*eq,.7*eq,1-eq]);nav=[1.]
  for j in range(dates.get_loc(k0)+1,N):
   if dates[j].month!=dates[j-1].month:bal=np.array([.3*eq,.7*eq,1-eq])*sum(bal)
   bal*=np.r_[A[:,j]/A[:,j-1],z[j]];nav.append(sum(bal))
  data.append([label,eq,100*(nav[-1]**(365.25/(dates[-1]-k0).days)-1),np.std(np.diff(nav)/nav[:-1])*np.sqrt(252)*100,env['mdd'](np.array(nav))])
out(13,'短债',data,'现金 股票 年化 波动 回撤');print(k0,stairs)
