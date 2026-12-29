def events(v):
 a=[];p=0
 for j in range(1,len(v)+1):
  if j==len(v) or v[j]>=v[p]:
   if j>p+1:
    low=p+np.argmin(v[p:j]);a.append((p,low,j))
   p=j
 return a
ev=[];st=[];speed=[];relative=[];triggers=[];cases=[];rallies=[];cycles=[]
for k,t in enumerate(T):
 z=D[k];v=z.adj.to_numpy();op=(z.open*z.adj/z.close).to_numpy()
 trend=z.close.rolling(200).mean();states=np.select([(z.close>trend)&(trend>trend.shift(20)),(z.close<trend)&(trend<trend.shift(20))],['升','跌'],'横')
 for name in ['升','跌','横']:
  a=np.diff(np.r_[0,((states==name)&(np.arange(N)>=219))*1,0]);lens=ix(a<0)-ix(a>0);st.append([t,name,len(lens),np.median(lens),max(lens),sum(lens)])
 for i in range(220,N):
  if states[i]!=states[i-1]:cycles.append([t,ds[i],states[i-1],states[i]])
 for sign in [1,-1]:
  x=sign*np.log(v);base=0;l=[]
  for j in range(1,N):
   if x[j]<x[base]:base=j
   elif x[j]-x[base]>=np.log(1.2):l.append(j-base);base=j
  speed.append([t,sign,len(l),np.median(l),max(l)])
 rel=v/spy.to_numpy();p,l,e=max(events(rel),key=lambda a:a[2]-a[0]);relative.append([t,day(p),day(l),day(e),min(N-1,e)-p,100*(rel[l]/rel[p]-1),max(len(x) for x in ''.join('1' if r<0 else ' ' for r in np.diff(v)).split())])
 dd=1-v/np.maximum.accumulate(v);vol=R[k].rolling(60).std()*100*np.sqrt(252)
 def outcome(h,signal,buy,end,mode):
  if buy>=N or buy>end:return
  a=op[buy];u=np.r_[a,v[buy:min(N,end+1)]];rec=ix(u[1:]>=a)
  cases.append([t,h,day(signal),mode,day(buy),day(end) if end<N else '未满',100*(u[-1]/a-1) if end<N else None,100*(min(u)/a-1),mdd(u),rec[0]+1 if len(rec) else None,vol.iloc[signal]])
 for p,l,e in events(v):
  depth=dd[l]*100;end=min(e,N-1);first=next((i for i in range(p+1,l+1) if dd[i]>=.2),None)
  add=None;rebound=None
  if first:
   if first+1<N:
    cost=2/(1/v[p]+1/op[first+1]);a=ix(v[first+1:]>=cost);add=day(first+1+a[0]) if len(a) else '未回本'
   lows=np.minimum.accumulate(v[first:e]);q=ix(v[first:e]/lows>=1.1)
   if len(q):
    r=first+q[0];rebound=day(r);rallies.append([t,day(p),day(r),100*(min(v[r:e])/v[r]-1),min(v[r:e])<lows[q[0]],states[r]])
  ev.append([t,day(p),day(first) if first else '',day(l),day(e),-depth,l-p,end-l,end-p,(dates[end]-dates[p]).days,100*(v[p]/v[l]-1),add,rebound])
  for h in [5,10,15,20,30,40,50]:
   ids=ix(dd[p:l+1]>=h/100)
   if not len(ids):continue
   s=p+ids[0]
   for hold in [63,252,756]:
    end=s+hold
    outcome(h,s,s+1,end,'直接'+str(hold))
    if hold!=252:continue
    u=v[s:min(end,N)];low=np.minimum.accumulate(u)
    for g in [10,20,30]:
     f=ix(u/low>=1+g/100)
     if len(f):outcome(h,s,s+f[0]+1,end,'反弹'+str(g))
     elif end<N:cases.append([t,h,day(s),'反弹'+str(g),'现金',day(end),0,0,0,None,vol.iloc[s]])
   if s+252<N and s>=60:
    mask=(np.abs(vol-vol.iloc[s])<=5).to_numpy().copy();mask[N-252:]=False;ids=ix(mask)
    triggers.append([t,h,day(s),len(ids),pct(v[ids+252]/op[ids+1]-1)])
 for name,signal in [('新高',dd==0),('冷却63',dd>=.2),('年高',v/z.adj.rolling(252).max().to_numpy()<=.8),('任意',np.ones(N,dtype=bool))]:
  for s in neutral(signal,63 if name in ['冷却63','年高'] else 1):outcome(0,s,s+1,s+252,name)
save(3,'回撤',ev,'基金 峰 触发 谷 恢复 深度 跌日 修复 总日 自然日 所需 加仓回本 反弹')
save(3,'阶段',st,'基金 状态 次数 中位 最长 总日');save(3,'转换',cycles,'基金 日期 前 后')
save(3,'速度',speed,'基金 方向 次数 中位 最长');save(3,'相对',relative,'基金 峰 谷 恢复 日数 最低 连跌')
save(3,'反弹',rallies,'基金 峰 反弹 后跌 破低 状态')
save(4,'事件',cases,'基金 档 信号 策略 买 终 收益 本金低 回撤 回本 波动')
save(4,'近波动',triggers,'基金 档 信号 数 收益')
a=get(4,'事件');a=a[a.收益.notna()];a['亏']=a.收益<0;a['续跌']=a.本金低<0;a['等待']=a.买=='现金'
save(4,'汇总',a.groupby(['基金','档','策略']).agg(数=('收益','size'),中位=('收益','median'),最差=('收益','min'),亏=('亏','mean'),再跌=('续跌','mean'),低=('本金低','median'),最深=('本金低','min'),回本=('回本','median'),现金=('等待','sum')).reset_index())
stamp(4,'已提取全部回撤和首次买入路径。')
