e=get(3,'回撤');e=e[e.深度<=-20];a=e[e.基金=='SOXX'];bq=e[e.基金=='QQQ'];pairs=[]
for fld in ['峰','谷']:
 used=set();other=set()
 for dist,x,y,lag in sorted((abs(n),x,y,n) for x in a.index for y in bq.index for n in [ds.get_loc(bq.at[y,fld])-ds.get_loc(a.at[x,fld])]):
  if x not in used and y not in other and dist<=63:
   pairs.append([fld,a.at[x,fld],bq.at[y,fld],lag]);used.add(x);other.add(y)
 for x in set(a.index)-used:pairs.append([fld,a.at[x,fld],'未配',None])
 for y in set(bq.index)-other:pairs.append([fld,'未配',bq.at[y,fld],None])
save(5,'配对',pairs,'类型 半导体 纳指 时差')
pred=[];log=[]
for k,t in enumerate(T):
 x,y=[D[i].close for i in (k,1-k)];u=D[1-k]
 ma=x.rolling(200).mean();mb=y.rolling(200).mean()
 above=x>ma;high=x>=x.rolling(252).max();under=y<mb
 f=u.adj.shift(-20)/(u.open*u.adj/u.close).shift(-1)-1
 for name,mask,down in [('单独新高',high&(y<y.rolling(252).max()),False),('跌破',~above&above.shift(1,fill_value=False),True),('修复',above&~above.shift(1,fill_value=True),False)]:
  for stage,l,r in [('早期',252,dates.searchsorted('2020')-20),('留出',dates.searchsorted('2020'),N-20)]:
   z=np.arange(N);eligible=(z>=l)&(z<r)
   group=under*4+(spy<spy.rolling(200).mean())*2+(bond>bond.shift(60))
   ids=neutral(eligible&mask,20)
   baseline=f[eligible&~mask].groupby(group[eligible&~mask]).mean()
   v=f.iloc[ids].to_numpy();cmp=group.iloc[ids].map(baseline).to_numpy()
   pred.append([t,name,stage,len(ids),pct(v),100*np.nanmean(cmp),pct(v<0 if down else v>0),100*(max(v) if down else min(v)),np.isfinite(cmp).sum()])
   for i,w,c in zip(ids,v,cmp):log.append([t,name,day(i),day(i+20),100*w,100*c,stage])
save(5,'方向',pred,'信号源 事件 样本 数 平均 对照 命中 反例 有效')
save(5,'记录',log,'信号源 事件 日期 结束 回报 对照 样本')
s,q=R
beta=s.rolling(60).cov(q)/q.rolling(60).var()
corr=s.rolling(60).corr(q);dc=s.where(q<0).rolling(60,min_periods=10).corr(q.where(q<0))
rel=S/Q*Q.iloc[0]/S.iloc[0];mom=rel.pct_change(63)
result=[];z=np.arange(N)
v=q.rolling(60).std()/s.rolling(60).std();bm=(s-q).rolling(60).cov(mr)/mr.rolling(60).var()
save(6,'相对',pd.DataFrame(dict(日=ds,比值=rel,动量=mom,相关=corr,跌时=dc,贝塔=beta,缩放=v,市场差=bm)))
for h in [5,20,60,120,250]:
 sr=S.shift(-h)/S-1;qr=Q.shift(-h)/Q-1;ex=sr-qr;adj=ex-bm*(spy.shift(-h)/spy-1)
 for name,mask in [('同涨',(s>0)&(q>0)),('同跌',(s<0)&(q<0)),('仅半导体涨',(s>0)&(q<0)),('仅纳指涨',(s<0)&(q>0)),('强',mom>=.1),('弱',mom<=-.1)]:
  for stage,start,stop in [('全期',60,N),('早期',60,dates.searchsorted('2010')),('中期',dates.searchsorted('2010'),dates.searchsorted('2020')),('近期',dates.searchsorted('2020'),N)]:
   ok=mask&(z>=start)&(z+h<stop);ids=neutral(ok,h);r=ex[ok];kept=ok.copy()
   for year in [2003,2009,2023,2026]:kept&=~((dates.year<=year)&(pd.Series(dates,index=dates).shift(-h).dt.year>=year))
   result.append([stage,h,name,len(r),pct(r),100*r.median(),pct(r>0),pct((sr*v-qr)[ok]),pct(adj[ok]),len(ids),pct(ex.iloc[ids]),pct(ex[kept]),100*r.quantile(.1),100*r.quantile(.9)])
save(6,'状态',result,'区间 期限 情况 数 平均 中位 胜率 等波 市调 分段数 分段 去极 P10 P90')
