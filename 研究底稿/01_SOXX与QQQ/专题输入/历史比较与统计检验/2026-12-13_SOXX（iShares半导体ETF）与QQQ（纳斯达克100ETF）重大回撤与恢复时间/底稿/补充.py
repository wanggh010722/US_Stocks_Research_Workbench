exec(read(b(3)/'账户.py'))
V=get(9,'估值');scores=[]
for stocks in [['MU','INTC','NVDA','TXN','AMAT'],['AAPL','MSFT','GOOG','AMZN']]:
 vs=[]
 for t in stocks:
  g=V[V.代码==t].set_index('定价');g.index=pd.to_datetime(g.index)
  vs.append(g.分位.reindex(dates).ffill(limit=280))
 f=pd.concat(vs,axis=1);scores.append(f.median(axis=1).where(f.count(axis=1)>=2))
scoretab=pd.DataFrame({'日期':ds,'半导体':scores[0],'平台':scores[1]})
save(9,'代理',scoretab)
fred_growth=fred('IPG3344S').pct_change(12).shift(3).reindex(dates,method='ffill')
start0=next(i for i in mi if i>0 and not np.isnan(scores[0].iat[i-1]+scores[1].iat[i-1]))
gr=mi[mi>=start0];compare=[]
for k,t in enumerate(T):
 ma=D[k].close.rolling(200).mean()
 for name in ['月投','低位增投','趋势月投','趋势叠加']:
  c=u=spent=0;arr=[];n=0
  for j in gr:
   c+=1/len(gr)
   amt=c
   if '趋势' in name and D[k].close.iat[j-1]<ma.iat[j-1]:amt=0
   if name in ['低位增投','趋势叠加']:amt=min(amt,(1.5 if scores[k].iat[j-1]<=50 else .75)/len(gr))
   c-=amt;u+=amt*.9999/O[k,j];spent+=amt;n+=int(amt>0)
  compare.append([t,name,ds[start0],spent,c,u*A[k,-1]+c,n])
save(11,'估值',compare,'基金 名 起 投入 未投 终值 次数')
compare=[]
for name in ['固定','估值代理','生产代理','相对动量']:
 w={}
 for i in gr:
  s=.3
  if name=='估值代理':
   diff=scores[0].iat[i-1]-scores[1].iat[i-1]
   if np.isfinite(diff):s=.5 if diff<0 else .1
  if name=='生产代理':s=.5 if fred_growth.iat[i-1]>0 else .1
  if name=='相对动量':s=.5 if S.iat[i-1]/Q.iat[i-1]>S.iat[i-64]/Q.iat[i-64] else .1
  w[i]=(s,1-s)
 nav,tr,his,_,_=run(w,lo=start0)
 compare.append([name,ds[start0],*report(nav,start0),tr])
save(12,'倾斜',compare,'方案 开始 倍 年化 波动 回撤 换手')
vv=get(12,'净值');cr=[]
for _,r in get(3,'回撤').query("基金=='QQQ' and 深度<=-20").iterrows():
 a=vv.set_index('日').loc[r.峰:r.谷]
 cr.append([r.峰,r.谷,*[100*(a[x].iloc[-1]/a[x].iloc[0]-1) for x in ['月100/0','月70/30','月0/100','月60/20']]])
save(12,'危机',cr,'起 终 纳指 混合 半导体 现金组')
f=get(8,'财年');f=f[f.代码.isin(['GOOG','MSFT','AMZN','AAPL'])]
records=[]
for y in range(2016,2026):
 u=f[f.期末.str.startswith(str(y))];a=u.投资.sum()
 records.append([y,a,u.投资.count(),100*((S/Q).loc[str(y)].iloc[-1]/(S/Q).loc[str(y-1)].iloc[-1]-1),float(fred('IPMAN').pct_change(12).loc[str(y)].iloc[-1]*100)])
save(6,'同期',records,'年 投资 家 相对 制造')
save(9,'分位结果',V.groupby(pd.cut(V.分位,[-1,33,67,101]))[['一','三','五','十']].agg(['count','median']).reset_index())
print(get(11,'估值').round(2).to_string(index=False));print(get(12,'倾斜').round(2));print(get(6,'同期').tail());print(get(12,'危机').round(1))
