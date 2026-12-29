exec(read(b(3)/'账户.py'))
sig=[];bs=[];logs=[];overlap=[];records=[];signals={};perf=[]
for k,t in enumerate(T):
 d=D[k];pr=d.close;mv=pr.rolling(20).mean();ma=pr.rolling(200).mean();vol=d.volume/d.volume.rolling(20).mean()
 idx=prices(['SOX','NDX'][k]).close.reindex(dates).ffill()
 rules={str(n)+'日':pr>pr.rolling(n).mean() for n in [5,10,20,30,50,60,100,120,150,200,250]}
 rules.update({'复权20':d.adj>d.adj.rolling(20).mean(),'指数20':idx>idx.rolling(20).mean(),'斜率':ma>ma.shift(20),'周线':tf(pr,weeks,lambda x:x-x.rolling(40).mean())>0,'月线':tf(pr,months,lambda x:x-x.rolling(10).mean())>0})
 for n,m in [(40,180),(50,200),(60,220)]:rules[f'{n}/{m}']=pr.rolling(n).mean()>pr.rolling(m).mean()
 for label,g in [('周',weeks),('月',months),('日',dates)]:
  f=tf(pr,g,lambda x:ema(x,12)-ema(x,26));hist=tf(pr,g,lambda x:(ema(x,12)-ema(x,26))-ema(ema(x,12)-ema(x,26),9))
  rules[label+'DIF']=f>0;rules[label+'金叉']=hist>0;rules[label+'柱升']=tf(pr,g,lambda x:((ema(x,12)-ema(x,26))-ema(ema(x,12)-ema(x,26),9)).diff())>0
 for n in [63,126,252]:rules['动量'+str(n)]=pr.pct_change(n)>0
 delta=pr.diff();rsi=100*ema(delta.clip(lower=0),27)/ema(abs(delta),27)
 low=d.low.rolling(9).min();K=ema(100*(pr-low)/(d.high.rolling(9).max()-low),5);dk=ema(K,5)
 width=pr.rolling(20).std()*2;gap=d.open/pr.shift()-1;high=pr.rolling(20).max().shift();fall=pr.rolling(10).min().shift()
 rules.update({'低位反转':(rsi.shift()<30)&(rsi>=30),'低位交叉':(K>dk)&(K.shift()<=dk.shift())&(dk<25),'背离':(pr<pr.shift(10))&(K>K.shift(10))&(K<30),'上轨':pr>mv+width,'收缩':width/mv<(width/mv).rolling(120).quantile(.2),'扩张':width>width.shift()*1.2,'偏离':pr<ma*.85,'连跌':(delta<0).rolling(3).sum()==3,'三阴':(pr<d.open).rolling(3).sum()==3,'放量跌':(vol>1.5)&(delta<0),'放量涨':(vol>1.5)&(delta>0),'缩量跌':(vol<.7)&(delta<0),'跳空':gap>.02,'回补':(gap>.02)&(d.low<=pr.shift()),'突破':pr>high,'破低':pr<fall,'高波':R[k].rolling(20).std()>R[k].rolling(120).std()*1.5})
 l=pr.rolling(10).min();a=l.shift(20);z=l.shift(10)
 rules['双底']=(abs(l/a-1)<.03)&(pr>high)&(pr>l*1.05)
 rules['头肩底']=(z<a*.95)&(z<l*.95)&(abs(l/a-1)<.04)&(pr>high)
 rules['回踩']=((pr.shift(5)>high.shift(5))&(abs(pr/high.shift(5)-1)<.01))
 def state(ent,exit):
  return pd.Series(np.select([exit,ent],[0,1],default=np.nan),index=dates).ffill().fillna(0)>0
 rules['海龟']=state(pr>high,pr<fall);rules['跨期']=state(pr>high,~rules['周DIF'])
 signals[t]=rules
 core=['20日','复权20','指数20','50/200','斜率','周DIF','海龟','跨期']
 for name,vv in rules.items():
  m=vv.to_numpy();mask=ix(m&(np.arange(N)>=252))
  for horizon in ([5,20,60] if name in core else [20]):
   f=d.adj.shift(-horizon)/(d.open*d.adj/d.close).shift(-1)-1
   cut=dates.searchsorted('2020')
   for label,st,en in [('早',252,cut),('留',cut,N)]:
    ok=(np.arange(N)>=st)&(np.arange(N)+horizon<en)
    ids=neutral(ok&m,horizon);q=f.iloc[ids]
    sig.append([t,name,horizon,label,len(ids),pct(q),pct(f[ok]),pct(q>0),q.min()*100])
    for ix0 in ids:records.append([t,name,label,ds[ix0],horizon,f.iloc[ix0]*100,'升' if pr.iloc[ix0]>ma.iloc[ix0] and ma.iloc[ix0]>ma.iloc[ix0-20] else '跌' if pr.iloc[ix0]<ma.iloc[ix0] and ma.iloc[ix0]<ma.iloc[ix0-20] else '横'])
  if name not in core:continue
  for n2 in core:overlap.append([t,name,n2,(vv&rules[n2]).sum()/(vv|rules[n2]).sum()])
  w=changes(k,m.astype(int))
  for cost,delay,zero in [(1,0,False),(0,0,False),(5,0,False),(10,0,False),(1,1,False),(1,0,True)]:
   nav,tr,his,c,_=run(w,cost,delay,zero);bs.append([t,name,cost,delay,int(zero),*report(nav),len(his),tr,100*(1-c)])
   if (cost,delay,zero)==(1,0,False):
    logs.extend([[t,name,*x] for x in his])
    for yr in [2008,2020,2022,2023,2026]:
     ids=ix(years==yr);perf.append([t,name,yr,100*(nav[ids[-1]]/nav[ids[0]-1]-1),100*(A[k,ids[-1]]/A[k,ids[0]-1]-1)])
 for name,w in [('持有',{0:wt(k,1)})]:
  nav,tr,his,c,_=run(w);bs.append([t,name,1,0,0,*report(nav),len(his),tr,100])
save(10,'信号',sig,'标的 规则 日数 区间 数 收益 基准 上涨 最差');save(10,'逐次',records,'基金 规则 段 日 期限 收益 状态')
save(10,'账户',bs,'基金 规则 成本 延迟 零息 倍 年化 波动 回撤 交易 换手 持有')
save(10,'重合',overlap,'基金 甲 乙 交并');save(10,'交易',logs,'基金 规则 日期 半导体 纳指 换手 成交前 成交后');save(10,'年份',perf,'基金 规则 年 策略 持有')
