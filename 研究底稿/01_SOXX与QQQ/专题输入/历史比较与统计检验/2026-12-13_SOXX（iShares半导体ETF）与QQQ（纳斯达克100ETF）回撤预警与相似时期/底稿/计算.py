obs=mi[1:]-1;obs=obs[dates[obs].year>=2003];cut=ds.searchsorted('2020');history=[];results=[];forecast=[];calib=[];near=[]
vix=yf('VIX');vxn=yf('VXN');baa=align('BAA10Y').shift(2)
for k,t in enumerate(T):
 x=D[k].adj.to_numpy();s=pd.Series(x,index=dates)
 F=pd.DataFrame({'回撤':s/s.cummax()-1,'动量':s.pct_change(63),'波动':R[k].rolling(21).std()*np.sqrt(252),'恐慌':vix,'纳波':vxn,'信用':baa,'利率':bond.shift(2).diff(63)},index=dates)
 save(7,t+'指标',F.reset_index())
 for h in [21,63,126,252,756]:
  tr=obs[obs+h<cut];test=obs[(obs>=cut)&(obs+h<N)]
  y=np.array([-mdd(x[j:j+h+1]) for j in tr])
  actual=np.array([-mdd(x[j:j+h+1]) for j in test])
  for nm,n in [('常数',0),('价格',3),('波动',5),('联合',7)]:
   f=F.iloc[:,:n].to_numpy()
   a=f[tr];std=a.std(axis=0);dists=((f[np.r_[test,N-1],None,:]-a[None,:,:])/std)**2
   assert np.isfinite(dists).all()
   ids=np.argsort(dists.sum(axis=2),axis=1)[:,:24]
   if nm=='联合':
    for j in ids[-1]:near.append([t,h,ds[tr[j]],y[j],100*(x[tr[j]+h]/x[tr[j]]-1)])
   for threshold in [10,20,30]:
    p=(y[ids]>=threshold).mean(axis=1) if n else np.repeat((y>=threshold).mean(),len(test)+1)
    pred=p[:-1];truth=actual>=threshold;alert=pred>=.30;loss=(pred-truth)**2
    lead=[];miss=[]
    for i,j in enumerate(test):
     v=x[j:j+h+1];r=100*(v[-1]/v[0]-1);l=ix(1-v/np.maximum.accumulate(v)>=threshold/100)
     if alert[i] and truth[i]:lead.append(l[0])
     if alert[i] and not truth[i]:miss.append(r)
     history.append([t,nm,h,threshold,ds[j],ds[j+h],pred[i],actual[i],r,l[0] if len(l) else None])
    step=h//21;sub=neutral(np.isin(np.arange(N),test),h);pos=np.searchsorted(test,sub)
    results.append([t,nm,h,threshold,len(tr),len(test),sum(truth),100*pred.mean(),100*truth.mean(),loss.mean(),len(pos),loss[pos].mean(),sum(alert&truth),sum(alert&~truth),sum(~alert&truth),np.median(lead) if lead else None,np.mean(miss) if miss else None])
    if h<=126:
     forecast.append([t,nm,h,threshold,100*p[-1],int(p[-1]>=.30),int(round(p[-1]*24)) if n else None])
     for l,r in [(0,.1),(.1,.3),(.3,.5),(.5,1.001)]:
      z=(pred>=l)&(pred<r)
      if z.any():calib.append([t,nm,h,threshold,l,z.sum(),pct(pred[z]),pct(truth[z])])
save(7,'检验',results,'基金 模型 窗 阈 训练 数 实际 预测率 实际率 误差 分段 分误 命中 误报 漏报 提前 误报后')
save(7,'留出',history,'基金 模型 窗 阈 起 止 概率 回撤 收益 触发')
save(7,'校准',calib,'基金 模型 窗 阈 下限 数 估 实')
save(7,'邻居',near,'基金 窗 日期 回撤 收益')
lock=b(8)/'20261213首次登记.csv'
tmp=pd.DataFrame(forecast,columns='基金 模型 窗 阈 概率 警 邻居数'.split())
tmp['判断日期']='2026-12-13';tmp['基期']='2026-12-11';tmp['状态']='未到期';tmp['基价']=tmp.基金.map({t:D[k].adj.iat[-1] for k,t in enumerate(T)})
if not lock.exists():tmp.to_csv(lock,index=False,encoding='utf-8-sig')
else:assert np.allclose(pd.read_csv(lock).概率,tmp.概率)
