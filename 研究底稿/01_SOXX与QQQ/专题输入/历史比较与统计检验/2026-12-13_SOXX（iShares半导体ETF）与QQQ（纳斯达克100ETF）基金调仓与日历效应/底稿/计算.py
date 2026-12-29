peers=[];cal=[];ann=[];test=[]
for k,t,alt,start0 in [(0,'SOXX','SMH','2011-12-20'),(0,'SOXX','SOXQ','2021-06-11'),(1,'QQQ','QQQM','2020-10-13')]:
 x=D[k].adj;y=yf(alt);g=pd.concat([x,y],axis=1).loc[start0:].dropna();r=g.pct_change().dropna();fac=g.iloc[-1]/g.iloc[0];cagr=100*(fac**(365.25/(g.index[-1]-g.index[0]).days)-1)
 peers.append([t,alt,str(g.index[0].date()),len(g),*cagr.tolist(),100*(r.iloc[:,0]-r.iloc[:,1]).std()*np.sqrt(252),r.corr().iloc[0,1],mdd(g.iloc[:,0].values),mdd(g.iloc[:,1].values)])
for k,t in enumerate(T):
 x=D[k].adj
 rr=x.resample('ME').last().pct_change().loc['2002':'2025']*100
 for group,ids in [('月',rr.index.month),('季度',rr.index.quarter),('财报首月',rr.index.month.isin([1,4,7,10]))]:
  r=rr if group!='季度' else x.resample('QE').last().pct_change().loc['2002':'2025']*100
  for id,q in r.groupby(r.index.quarter if group=='季度' else ids):
   cal.append([t,group,id,len(q),q.mean(),q.median(),pct(q>0),q.loc[:'2013'].mean(),q.loc['2014':].mean()])
 end=~months.duplicated(keep='last');m=~months.duplicated();v=R[k]*100
 mask=(end|m)&(years>=2002)&(years<=2025);other=~(end|m)&(years>=2002)&(years<=2025)
 dif=(v[mask].groupby(years[mask]).mean()-v[other].groupby(years[other]).mean())
 rng=np.random.default_rng(142);null=[]
 mat=rr.to_numpy().reshape(24,12);obs=np.max(abs(mat.mean(0)-mat.mean()))
 for j in range(4000):
  a=np.take_along_axis(mat,rng.random(mat.shape).argsort(axis=1),axis=1)
  null.append(max(abs(a.mean(0)-a.mean())))
 test.append([t,v[mask].mean(),v[other].mean(),int((dif>0).sum()),(sum(np.array(null)>=obs)+1)/4001,v[mask].mean()-.01])
for t in ['PLTR','MSTR','AXON','ILMN','SMCI','MRNA']:
 y=yf(t);r=y.pct_change();z=Q.pct_change()
 end=ds.get_loc('2024-12-13');a=r.iloc[end-130:end-10];c=z.loc[a.index];beta=a.cov(c)/c.var();ar=r-beta*z-(a.mean()-beta*c.mean())
 for label,dt0 in [('公告后','2024-12-16'),('生效','2024-12-23')]:
  i=ds.get_loc(dt0);ann.append([t,label,dt0,beta,100*ar.iloc[i-5:i].sum(),100*ar.iloc[i],100*ar.iloc[i:i+5].sum(),100*ar.iloc[i+5:i+10].sum()])
save(1,'同类',peers,'基金 同类 起 日数 年化 同类年化 差波 相关 回撤 同类回撤')
save(1,'日历',cal,'基金 类别 组 次 均值 中位 胜率 前 后')
save(1,'校正',test,'基金 边界 普通 胜年 校正 成本后')
save(1,'调整',ann,'代码 事件 日 贝塔 前五 当日 五日 后五')
