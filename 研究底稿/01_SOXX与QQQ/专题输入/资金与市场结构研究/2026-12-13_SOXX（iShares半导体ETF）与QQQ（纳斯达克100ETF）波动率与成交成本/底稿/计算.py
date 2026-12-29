v=yf('VIX');n=yf('VXN');term=yf('VIX3M');sk=yf('SKEW');a=[];tr=[];acct=[];iv=[];test=[];liq=[]
for j,t in enumerate(T):
 x=D[j].adj
 rv=R[j].rolling(21).std().shift(-21)*np.sqrt(252)*100
 for name,z in [('恐慌',v),('纳波',n)]:
  flag=(z>=40)&(z.shift()<40)
  for i in neutral(flag,63):
   if i+1>=N:continue
   p=O[j,i+1];l=A[j,i+1:i+253];rec=ix(l>=p);lows=ix(l<p);low=l.argmin()
   a.append([t,name,ds[i],z.iloc[i],100*(l.min()/p-1),mdd(np.r_[p,l]),100*(l[62]/p-1) if len(l)>=63 else None,100*(l[-1]/p-1) if len(l)==252 else None,rec[0]+1 if len(rec) else None,ds[i+1+low],len(l)])
  state=pd.Series(np.select([z>=30,z<=14],[1,0],default=np.nan),index=dates).ffill().fillna(0)
  w=changes(j,state.to_numpy())
  for c,d,zero in [(1,0,False),(0,0,False),(5,0,False),(10,0,False),(1,1,False),(1,0,True)]:
   path,turn,h,cs,_=run(w,c,d,zero)
   acct.append([t,name,c,d,int(zero),*report(path),100*(1-cs),len(h)])
   if (c,d,zero)==(1,0,False):tr.extend([[t,name,*k] for k in h])
  q=pd.concat([z,rv],axis=1).dropna();iv.append([t,name,len(q),*q.mean().tolist(),(q.iloc[:,0]-q.iloc[:,1]).mean(),q.corr().iloc[0,1]])
 for name,mm in [('全部',v>0),('倒挂',v>term),('正斜',v<=term),('偏度高',sk>145),('纳波高',n-v>8),('三周五',(dates.weekday==4)&(dates.day>=15)&(dates.day<=21)),('季调',((dates.month%3)==0)&(dates.weekday==4)&(dates.day>=15)&(dates.day<=21))]:
  q=mm&rv.notna()&term.notna()
  test.append([t,name,q.sum(),rv[q].mean(),(rv-v)[q].mean(),100*R[j][q].abs().mean(),fw(x,21)[q].mean()])
 for cond,mask in [('高压',v>=40),('平常',v<20)]:
  g=D[j][mask];liq.append([t,cond,len(g),100*((g.high-g.low)/g.close).median(),(g.volume*g.close/1e9).median(),100*abs(g.open/D[j].close.shift().loc[g.index]-1).median()])
save(5,'上穿',a,'基金 指数 信号 点数 本金低 回撤 季 年 回本 最低日 天数')
save(5,'交易',tr,'基金 指数 日 半导 纳指 换手 前 后');save(5,'账户',acct,'基金 指数 成本 延迟 零息 倍 年化 波动 回撤 仓位 交易')
save(5,'波动',iv,'基金 指数 数 隐含 实现 差 相关');save(5,'形态',test,'基金 情形 数 实现 超出 绝对 收益')
save(5,'成交',liq,'基金 状态 数 振幅 成交 跳空')
pred=[]
for k,t in enumerate(T):
 rv=R[k].rolling(21).std()*np.sqrt(252)*100
 f=pd.DataFrame({'波动':rv,'恐慌':v,'纳波':n,'后':rv.shift(-21)})
 for nm,fields in [('自身',['波动']),('加恐慌',['波动','恐慌']),('加纳波',['波动','纳波']),('两者',['波动','恐慌','纳波'])]:
  trn=f.iloc[21:dates.searchsorted('2020')-21].dropna();test=f.loc['2020':].dropna().iloc[::21]
  coef=np.linalg.lstsq(np.column_stack([np.ones(len(trn)),trn[fields]]),trn.后,rcond=None)[0]
  errors=test.后-np.column_stack([np.ones(len(test)),test[fields]])@coef
  pred.append([t,nm,len(test),np.mean(abs(errors)),np.sqrt(np.mean(errors**2))])
save(5,'增量',pred,'基金 模型 数 绝对 均方根')
