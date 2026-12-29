import itertools
months=dates.to_period('M');weeks=dates.to_period('W-FRI');quarters=dates.to_period('Q');years=dates.year
def start(g):return np.r_[0,ix(g[1:]!=g[:-1])+1]
mi=start(months);wi=start(weeks);qi=start(quarters);yi=start(years)
A=np.array([x.adj.to_numpy() for x in D]);O=np.array([(x.open*x.adj/x.close).to_numpy() for x in D]);overn=np.ones_like(A);overn[:,1:]=O[:,1:]/A[:,:-1];intr=A/O
# signal dates supply next opening allocations
def run(w,fee=1,delay=0,zero=False,lo=0,hi=N):
 n=hi-lo;h=0.;q=0.;c=1.;v=np.empty(n);tr=0.;history=[];ca=0.
 for i in range(lo,hi):
  if i>lo:h*=overn[0,i];q*=overn[1,i];c*=cash[i] if not zero else 1
  if i-delay in w and i-delay>=lo:
   a,bx=w[i-delay];tot=h+q+c
   turn=abs(a*tot-h)+abs(bx*tot-q)
   if turn>1e-11:
    tr+=turn/tot;net=tot-turn*fee/10000
    history.append([ds[i],a,bx,turn/tot,tot,net]);h=a*net;q=bx*net;c=net-h-q
  h*=intr[0,i];q*=intr[1,i];v[i-lo]=h+q+c;ca+=c/v[i-lo]
 assert min(v)>0 and min(c,h,q)>-1e-7
 return v,tr,history,ca/n,[h/v[-1],q/v[-1]]
def report(v,lo=0):
 a=np.r_[1,v];r=a[1:]/a[:-1]-1;y=(dates[lo+len(v)-1]-dates[lo]).days/365.25
 return [v[-1],100*(v[-1]**(1/y)-1),100*r.std(ddof=1)*np.sqrt(252),mdd(a)]
def wt(k,a):return (a,0.) if k==0 else (0.,a)
def changes(k,s):return {i+1:wt(k,float(s[i])) for i in ix(np.diff(np.r_[0,s])!=0) if i+1<N}
def ema(x,n):return x.ewm(span=n,adjust=False).mean()
def tf(x,g,fun):
 a=x.groupby(g).tail(1);return fun(a).reindex(dates).ffill().fillna(0)
