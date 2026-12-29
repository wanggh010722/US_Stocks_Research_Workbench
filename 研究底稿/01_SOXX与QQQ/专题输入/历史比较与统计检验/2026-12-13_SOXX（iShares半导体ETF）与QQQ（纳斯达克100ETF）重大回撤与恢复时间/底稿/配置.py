exec(read(b(3)/'账户.py'))
def irr(cf,final):
 y=(dates[-1]-dates[mi]).days.to_numpy()/365.25
 lo=-.99;hi=2
 for _ in range(70):
  m=(lo+hi)/2
  if sum(cf*(1+m)**y)<final:lo=m
  else:hi=m
 return 100*(lo+hi)/2
plan=[];coh=[];acc=[];ex=[];trades=[]
for k,t in enumerate(T):
 d=D[k];p=d.close;dd=1-d.adj/d.adj.cummax();ma=p.rolling(200).mean();r=R[k]
 atr=pd.concat([d.high-d.low,abs(d.high-p.shift()),abs(d.low-p.shift())],axis=1).max(axis=1).rolling(14).mean()
 for kind in ['初始','工资']:
  flow=np.zeros(N);flow[mi if kind=='工资' else [0]]=1/(len(mi) if kind=='工资' else 1)
  for label,grid in [('即投',mi if kind=='工资' else [0]),('每周',wi),('每月',mi),('每季',qi),('跌时加投',mi),('等两成',mi),('右侧',mi)]:
   for cost,delay,zero in [(1,0,False),(0,0,False),(5,0,False),(10,0,False),(1,1,False),(1,0,True)]:
    units=c=v=0.;path=[];tw=[];cum=1.;un=0.;spent=0.;z=set(grid)
    for i in range(N):
     base=v+flow[i];c*=cash[i] if not zero else 1;c+=flow[i]
     j=i-delay
     if j in z:
      q=min(max(0,1-spent),c);pre=dd.iat[j-1] if j else 0
      if kind=='初始' and label in ['每周','每月','每季']:q=min(q,1/len(grid))
      if label=='等两成' and pre<.2:q=0
      if label=='跌时加投':q=min(q,(2 if pre>=.1 else .8)/len(mi))
      if label=='右侧' and (not j or not p.iat[j-1]>ma.iat[j-1]):q=0
      units+=q*(1-cost/1e4)/O[k,i];c-=q;spent+=q
     v=c+units*A[k,i];cum*=v/base if base else 1;tw.append(cum);path.append(v);un+=c/v
    plan.append([t,kind,label,cost,delay,int(zero),v,irr(flow[mi],v),report(np.array(tw))[1],mdd(np.r_[1,tw]),spent,c,100*un/N])
 for h in [5,10]:
  w={0:wt(k,.2)};lev=0
  for i in range(N-1):
   if dd.iat[i]*100>=(lev+1)*h and lev<4:lev+=1;w[i+1]=wt(k,.2+.2*lev)
  v,tr,his,c,_=run(w);ex.append([t,'分档'+str(h),*report(v),len(his),100*c])
 for name in ['趋势','核心','波动','固定止损','移动止损','限时','波幅','分批止盈','新高减持']:
  level=0;w={};hi=buy=age=0;prev=False
  for i in range(N-1):
   flag=p.iat[i]>ma.iat[i]
   if flag and not prev:level=1;buy=hi=p.iat[i];age=0
   if flag and prev and level:
    hi=max(hi,p.iat[i]);age+=1
    if (name=='固定止损' and p.iat[i]<buy*.9) or (name=='移动止损' and p.iat[i]<hi*.9) or (name=='限时' and age>=63) or (name=='波幅' and p.iat[i]<hi-3*atr.iat[i]):level=0
    if name=='分批止盈':level=min(level,.25 if hi>=1.4*buy else .5 if hi>=1.2*buy else 1)
    if name=='新高减持' and dd.iat[i]==0:level=.5
   if not flag:level=0
   val=(.5+.5*level if name=='核心' else level)
   if not w or val!=last:w[i+1]=wt(k,val)
   last=val;prev=flag
  if name=='波动':w={i:wt(k,min(1,.15/x)) for i,x in enumerate((r.rolling(60).std()*np.sqrt(252)).shift()) if i in set(mi) and x>0}
  v,tr,his,c,_=run(w);ex.append([t,name,*report(v),len(his),100*c])
  trades.extend([[t,name,*x] for x in his])
 for i in mi:
  if i+1260>N:break
  end=i+1259;g=mi[(mi>=i)&(mi<=end)]
  ca=np.cumprod(cash[i:end+1]);ca=ca/ca[0]
  units=sum(.9999/O[k,g])/len(g)
  coh.append([t,ds[i],ds[end],100*(.9999*A[k,end]/O[k,i]-1),100*(units*A[k,end]+(ca[-1]-sum(ca[-1]/ca[g-i])/len(g))-1)])
save(11,'投入',plan,'基金 资金 节奏 成本 延迟 零息 倍 资金 年时 回撤 已投 现金 平均现金'.replace('倍 资金','倍 内回'))
save(11,'退出',ex,'基金 方式 倍 年化 波动 回撤 交易 现金')
save(11,'交易',trades,'基金 方式 日期 半导体 纳指 换手 前 后');save(11,'起月',coh,'基金 起 止 即投 分批')
weights=[(100,0),(90,10),(80,20),(70,30),(60,40),(50,50),(30,70),(0,100),(60,20),(50,20),(80,0),(0,70)]
W={}
for q,s in weights:
 for tag,g in [('漂移',[0]),('月',mi),('季',qi),('年',yi)]:W[tag+str(q)+'/'+str(s)]={i:(s/100,q/100) for i in g}
rel=(S/Q).pct_change(63);vol=[r.rolling(60).std()*np.sqrt(252) for r in R]
W['轮动']={i:wt(0 if rel.iat[i-1]>0 else 1,1.) for i in mi if i>63}
W['趋势']={i:((.3 if S.iat[i-1]>S.iloc[i-200:i].mean() else 0),(.7 if Q.iat[i-1]>Q.iloc[i-200:i].mean() else 0)) for i in mi if i>=200}
for q,s in [(100,0),(70,30),(0,100)]:
 std=(R[0]*s/100+R[1]*q/100).rolling(60).std()*np.sqrt(252)
 W['控波'+str(q)]={i:(s/100*min(1,.15/std.iat[i-1]),q/100*min(1,.15/std.iat[i-1])) for i in mi if i>60}
ip=fred('IPG3344S').pct_change(12).shift(3).reindex(dates,method='ffill')
W['生产修订']={i:((.3,.7) if ip.iat[max(0,i-1)]>0 else (0,1)) for i in mi}
out=[];paths={};weights_end=[];led=[]
for name,w in W.items():
 for cost,delay,zero in [(1,0,False),(0,0,False),(5,0,False),(10,0,False),(1,1,False),(1,0,True)]:
  v,tr,his,c,ends=run(w,cost,delay,zero)
  if (cost,delay,zero)==(1,0,False):
   paths[name]=v;led.extend([[name,*x] for x in his])
   i=N-2;j=next(j for j in sorted(w,reverse=True) if j<=i)
   a,bb=w[j];w1=a*A[0,i]/O[0,j];w2=bb*A[1,i]/O[1,j];wc=(1-a-bb)*np.prod(cash[j+1:i+1]);weights_end.append([name,w1/(w1+w2+wc),w2/(w1+w2+wc)])
  r=v[yi[1:]-1];ar=100*(r[1:]/r[:-1]-1);five=100*(v[1260:]/v[:-1260]-1)
  dd=v/np.maximum.accumulate(v)-1;low=dd.argmin();peak=v[:low+1].argmax();a1=ix(v[low:]>=v[peak])
  out.append([name,cost,delay,int(zero),*report(v),tr,100*c,min(ar),years[yi[1+np.argmin(ar)]],min(five),np.median(five),ds[peak],ds[low],ds[low+a1[0]] if len(a1) else '未复',*ends])
save(12,'组合',out,'方案 成本 延迟 零息 倍 年化 波动 回撤 换手 现金 最差年 年 五低 五中 峰 谷 复 期末半 期末纳')
save(12,'净值',pd.DataFrame({'日':ds,**paths}));save(12,'明细',led,'方案 日期 半导体 纳指 换手 前 后')
co=pd.read_csv(old/'公司暴露.csv');save(12,'公司',pd.DataFrame({'公司':co.iloc[:,0],**{name:a*co['100']+bb*co['0'] for name,a,bb in weights_end}}))
stamp(12,'03至12首批计算已落盘，正在检查账户和编制报告。')
