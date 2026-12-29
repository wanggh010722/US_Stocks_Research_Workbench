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
import pandas as pd
def get(s,n):return pd.read_csv(src(s)/(n+'.csv'))
a=src('持仓和长期风险')
w=get('持仓和长期风险','公司暴露').set_index('公司')
import numpy as np
def save(i,n,d):d.to_csv(b(i)/(n+'.csv'),index=False,encoding='utf-8-sig',float_format='%.10g')
ps=get('持仓宽度与资金申赎','价格').set_index('index').loc['2026-12-11']
nm=dict(zip('AVGO AMD MU INTC NVDA TXN ADI QCOM AMAT AAPL MSFT GOOG AMZN META TSLA WMT'.split(),'博通 超威 美光 英特尔 英伟达 德州仪器 亚德诺 高通 应用材料 苹果 微软 谷歌 亚马逊 Meta 特斯拉 沃尔玛'.split()))
rows=[];trail=[];oper=[]
for t,name in nm.items():
 f=next(P('研究底稿/01_SOXX与QQQ/专题输入/行业与公司基本面研究').glob('*/底稿/'+t+'.json'),b(13)/(t+'.json'))
 j=json.loads(read(f));g=j['facts']['us-gaap']
 def series(key,u='USD'):
  z=pd.DataFrame(g[key]['units'][u]);z=z[z.form.isin(['10-Q','10-K'])&(z.filed<='2026-12-11')&(z.end>='2023-01-01')].copy()
  z['days']=(pd.to_datetime(z.end)-pd.to_datetime(z.start)).dt.days+1
  return z.sort_values(['end','days','filed'])
 if t=='AVGO':
  new=[106.531,45.466,47.239,1.958];old=[63.887,23.126,27.537,.623];sh=4.883;date='2026-11-01';filed='2026-12-09';acc='0001730168-26-000089'
 else:
  ni=series('NetIncomeLoss');r=ni.iloc[-1];date=r.end;filed=r.filed;acc=r.accn
  sh=series('WeightedAverageNumberOfDilutedSharesOutstanding','shares').iloc[-1].val/1e9
  def roll(key,lag):
   z=series(key);diff=(pd.Timestamp(date)-pd.to_datetime(z.end)).dt.days
   y=z[(diff-365*lag).abs()<12].iloc[-1]
   parts=[y];v=y.val
   if y.days<350:
    ann=z[(z.days>350)&(z.end<y.end)].iloc[-1]
    prev=z[((diff-365*(lag+1)).abs()<12)&((z.days-y.days).abs()<12)].iloc[-1]
    assert abs((pd.Timestamp(y.start)-pd.Timestamp(ann.end)).days-1)<2
    v+=ann.val-prev.val;parts.extend([ann,prev])
   for k,e in enumerate(parts):trail.append([t,key,lag,e.start,e.end,e.filed,e.accn,e.val,(-1 if k==2 else 1)])
   return v/1e9
  keys=['Revenues' if t in ['NVDA','GOOG','QCOM','WMT'] else 'RevenueFromContractWithCustomerExcludingAssessedTax','NetIncomeLoss','NetCashProvidedByUsedInOperatingActivities','PaymentsToAcquireProductiveAssets' if t in ['NVDA','AMZN','QCOM'] else 'PaymentsToAcquirePropertyPlantAndEquipment']
  try:new,old=[[roll(key,l) for key in keys] for l in [0,1]]
  except Exception:print(t,date,keys);raise
 if t in ['GOOG','AMZN','MSFT','META','AAPL','NVDA','MU','QCOM']:oper.append([t,roll('OperatingIncomeLoss',0),roll('OperatingIncomeLoss',1)])
 rows.append([t,name,j['cik'],date,filed,acc,ps[t],sh,*new,*old,w.loc[t,'100'],w.loc[t,'0']])
z=pd.DataFrame(rows,columns='代码 公司 CIK 期末 公布 索引 价格 股数 收入 净利 经营 投资 前收 前利 前流 前投 半导 纳指'.split())
z['自由']=z.经营-z.投资;z['前自由']=z.前流-z.前投;z['收益率']=100*z.净利/(z.价格*z.股数)
for c in ['半导','纳指']:
 z[c+'贡献']=z[c]*z.收益率;z[c+'增量']=100*z[c]*(z.净利-z.前利)/(z.价格*z.股数)
save(13,'滚动口径',pd.DataFrame(trail,columns='代码 科目 滞后 起 止 披露 索引 美元 符号'.split()))
save(13,'穿透',z)
op=pd.DataFrame(oper,columns=['代码','营业','上年营业']);save(14,'经营核对',op)
q=z[z.代码.isin(['MSFT','AMZN','GOOG','META'])]

print(z.groupby(z.半导>0)[['纳指','纳指增量','纳指贡献']].sum())
d=get('长期收益与风险比较','日行情');x=d.pivot(index='日期',columns='基金',values='复权收').dropna().loc['2001-07-13':];r=x.pct_change()
for t in ['SOXX','QQQ']:
 j=json.loads(read(b(13)/(t+'.json')))['chart']['result'][0]
 assert np.allclose(j['indicators']['adjclose'][0]['adjclose'][-252:],x[t].tail(252),rtol=.0001)
print(x.tail(2),len(x))
state=pd.DataFrame({**{str(h)+'日':100*(x.iloc[-1]/x.iloc[-h-1]-1) for h in [1,21,63,126,252]},'低于前高':100*(x.iloc[-1]/x.max()-1),'峰日':x.idxmax(),'波动':r.tail(63).std()*np.sqrt(252)*100,**{'偏离'+str(h):100*(x.iloc[-1]/x.tail(h).mean()-1) for h in [20,50,200]}}).reset_index()
save(15,'收盘',state)
v=r[['QQQ','SOXX']].tail(63).cov()*252
print(v,r.tail(63).corr())
rows=[]
for a1 in [0,.1,.25,.3,.5,1]:
 u=np.array([1-a1,a1]);sigma=np.sqrt(u@v@u)
 rows.append([a1*100,100*sigma,100*a1*(v@u).iloc[1]/sigma**2,(w.loc[w['100']>0,['0','100']].sum()@u)])
mix=pd.DataFrame(rows,columns=['半导','波动','风险占比','芯片']);save(15,'风险',mix);print(mix.round(2))
ratio=x.SOXX/x.QQQ;weak=ratio.pct_change(63)<=-.10
arr=[]
for horizon in [21,63,126,252,756]:
 fwd=(x.shift(-horizon)/x-1)*100
 for start,stop in [('2001','2019'),('2020','2026'),('2001','2026')]:
  seg=fwd[weak&(pd.Series(x.index,index=x.index).shift(-horizon)<stop+'-12-31')].loc[start:].dropna()
  diff=seg.SOXX-seg.QQQ
  last=-horizon;ix=[]
  for day in seg.index:
   k=x.index.get_loc(day)
   if k-last>=horizon:ix.append(day);last=k
  arr.append([horizon,start,stop,len(diff),diff.mean(),diff.median(),100*(diff>0).mean(),diff.min(),diff.max(),len(ix),diff.loc[ix].mean(),diff.idxmin(),diff.idxmax()])
hist=pd.DataFrame(arr,columns='期限 起 止 数 均值 中位 胜率 最低 最高 独立 分段 最差 最好'.split());save(15,'弱势',hist);

nav=get('组合配置与风险比较','净值').set_index('日')
yr=nav[['月100/0','月70/30','月0/100','轮动']].groupby(nav.index.str[:4]).last().pct_change().dropna()*100
yr['差']=yr.轮动-yr['月70/30'];print(yr.loc[[yr.差.idxmin(),yr.差.idxmax(),'2025','2026']].round(2));save(15,'轮动',yr.reset_index())
print(z[['代码','股数','价格','公布','索引']].round(3).to_string(index=False))
for c in ['半导','纳指']:
 print(c,z[c].sum(),z[c+'贡献'].sum()/z[c].sum(),z.nlargest(10,c)[c].sum(),(z[c]*100*z.自由/(z.价格*z.股数)).sum()/z[c].sum())
 print('top',w['100' if c=='半导' else '0'].nlargest(10).sum())
print('tax',5.7*z.loc[7,'半导贡献']/z.loc[7,'净利'])
print('stress',(z.loc[[2,4],'半导贡献']*[.5,.2]).sum(),(z.loc[[2,4],'纳指贡献']*[.5,.2]).sum())
print('cash',q.自由.sum()-.1*q.投资.sum(),q.前投.sum())
print(get('回撤买入与后续亏损','汇总').head(1))
print(read(src('回撤买入与后续亏损')/'正文.md').split('表2')[1][:340])
s=[]
for t,cases in [('SOXX',[(-20,-20),(15,-15),(30,5)]),('QQQ',[(-5,-20),(12,-10),(18,5)])]:
 for i,(eg,pe) in enumerate(cases):
  est=(1+eg/100)*(1+pe/100)
  s.append([t,['承压','抵消','扩张'][i],eg,pe,(est-1)*100,x[t].iat[-1]*est])
sc=pd.DataFrame(s,columns='基金 情形 盈利 倍数 回报 价格'.split());save(15,'一年假设',sc)
print(sc.round(2))
