from pathlib import Path as P
import csv,json,datetime as dt,hashlib
old=next(P('../../../资金与市场结构研究').glob('*持仓和长期风险/底稿'))
root=P('../../../..')
def put(f,v):P(f).write_text(v,encoding='utf8')
def read(f):return P(f).read_text(encoding='utf-8-sig')
def rows(f):return list(csv.reader(open(f,encoding='utf-8-sig')))
def mark(s):
 f=root/'项目交接.md';t=read(f);put(f,'# 项目交接\n\n北京时间 '+dt.datetime.now().strftime('%Y-%m-%d %H:%M')+'，ChatGPT 桌面版（Codex）写入。\n\n## 当前状态\n\n[任务02](研究/历史比较与统计检验/2026-12-13_SOXX（iShares半导体ETF）与QQQ（纳斯达克100ETF）长期收益与风险比较/README.md) 用户授权仅执行02，验收Word后停止。'+s+'\n\n## 已确认的工作方式'+t.split('## 已确认的工作方式')[1])
import statistics as st,math,calendar,bisect
from collections import defaultdict
def save(n,a):
 with open(n+'.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(a)
T=['SOXX','QQQ'];D=[];data=[];src=[]
date=dt.date.fromisoformat
for t in T:
 f=old/(t+'.json');j=json.loads(read(f))['chart']['result'][0];q=j['indicators']['quote'][0]
 d={dt.datetime.fromtimestamp(x,dt.timezone.utc).date().isoformat():(o,c,a) for x,o,c,a in zip(j['timestamp'],q['open'],q['close'],j['indicators']['adjclose'][0]['adjclose'])}
 assert len(d)==len(j['timestamp']) and all(min(x)>0 for x in d.values())
 D.append(d);data.extend([[t,k,*v] for k,v in d.items()])
for n in ['SOXX.json','QQQ.json','年度跟踪.csv','证券映射.csv','公司暴露.csv']:
 f=old/n;src.append([str(f),hashlib.sha256(f.read_bytes()).hexdigest()])
save('输入校验',src);save('日行情',[['基金','日期','开','收','复权收']]+data)
ds=list(D[0]);assert ds==[x for x in D[1] if x>=ds[0]]
def calc(d,l):
 p=[d[x][2] for x in l];r=[b/a-1 for a,b in zip(p,p[1:])];years=(date(l[-1])-date(l[0])).days/365.2425
 peak=0;dd=(0,0,0)
 for i,v in enumerate(p):
  if v>p[peak]:peak=i
  dd=min(dd,(v/p[peak]-1,peak,i))
 return [p[-1]/p[0],100*((p[-1]/p[0])**(1/years)-1),100*st.stdev(r)*math.sqrt(252),100*dd[0],st.mean(r)/st.stdev(r)*math.sqrt(252),l[dd[1]],l[dd[2]]]
def out(a):return [round(x,2) if isinstance(x,float) else x for x in a]
A=[]
for lo,hi in [('',ds[-1]),(ds[0],ds[-1]),(ds[0],'2010-10-14'),('2010-10-14','2021-06-18'),('2021-06-18',ds[-1]),('2002-12-31',ds[-1]),('2009-12-31',ds[-1]),('2015-12-31',ds[-1]),('2020-12-31',ds[-1])]:
 for t,d in zip(T,D):
  l=[k for k in d if lo<=k<=hi];A.append([t,l[0],hi,*calc(d,l)])
save('区间',[['基金','从','至','倍','年化%','波动%','最大回撤%','零息夏普','峰','谷']]+A)
def ret(d,a,b):return 100*(d[b][2]/d[a][2]-1)
def stats(v):
 v=sorted(v);n=len(v)
 def pct(p):
  i=(n-1)*p;k=int(i);return v[k]+(i-k)*(v[min(k+1,n-1)]-v[k])
 return [n,sum(x>0 for x in v)*100/n,st.mean(v),v[0],pct(.1),pct(.5),pct(.9),v[-1]]
period=[];summary=[];annual=[]
for m in [1,3,12]:
 groups=defaultdict(list)
 for i,k in enumerate(ds):groups[(k[:4],(int(k[5:7])-1)//m)].append(i)
 for t,d in zip(T,D):
  v=[];vol=[]
  for g in list(groups.values())[1:-1]:
   l=ds[g[0]-1:g[-1]+1];v.append(ret(d,l[0],l[-1]));vol.append(calc(d,l)[2]);period.append([t,m,l[0],l[-1],v[-1],vol[-1]])
   if m==12:annual.append([t,l[-1][:4],v[-1],vol[-1]])
  summary.append([t,m,*stats(v),*stats(vol)[3:]])
save('日历期',[['标的','月数','基期','末日','回报%','年化波动%']]+period)
save('周期统计',[['标的','月数','期数','盈利%','均值','最小','P10','P50','P90','最大','波动最小','P10','P50','P90','最大']]+summary)
W=[];L=[];blocks=[]
for m in [1,3,6,12,36,60,120]:
 a=[];sub=[];last=-1
 for i,k in enumerate(ds):
  z=date(k);y,n=divmod(z.month-1+m,12);y+=z.year;n+=1;target=dt.date(y,n,min(z.day,calendar.monthrange(y,n)[1])).isoformat()
  j=bisect.bisect_left(ds,target)
  if j==len(ds):break
  r=[ret(d,k,ds[j]) for d in D];a.append([k,ds[j],*r,r[0]-r[1]])
  if i>=last:sub.append(a[-1]);last=j;blocks.append([m,*a[-1]])
 L.extend([[m,*x] for x in a])
 for i in [2,3,4]:
  v=[x[i] for x in a];b=[x[i] for x in sub]
  W.append([m,(T+['差'])[i-2],*stats(v),*a[v.index(min(v))][:2],len(ds)-len(a),len(b),sum(x>0 for x in b)])
for n,g in [('滚动',L),('分段样本',blocks)]:save(n,[['月','买入','卖出','S%','Q%','差']]+g)
save('窗口统计',[['月','标的','期数','正%','均','最小','P10','中位','P90','最大','最差起','止','未完成','分段数','正段']]+W)
E=[];X=[];decomp=[];Y=[]
years=(date(ds[-1])-date(ds[0])).days/365.2425
for t,d in zip(T,D):
 r=[ret(d,a,b) for a,b in zip(ds,ds[1:])];f=d[ds[-1]][2]/d[ds[0]][2]
 on=math.prod(d[b][0]/d[a][1] for a,b in zip(ds,ds[1:]));day=math.prod(d[k][1]/d[k][0] for k in ds[1:]);price=d[ds[-1]][1]/d[ds[0]][1];div=f/price
 assert abs(on*day-price)<1e-8
 decomp.append([t,on,day,div,price,f,*[100*math.log(v)/years for v in (on,day,div,f)],100*(price**(1/years)-1)])
 order=sorted(range(len(r)),key=r.__getitem__)
 for n in [5,10,20]:
  top=order[-n:];bottom=order[:n];mix=set(top+bottom)
  for tag,ids in [('高',top),('低',bottom),('双',mix)]:
   rem=f/math.prod(1+r[i]/100 for i in ids)
   E.append([t,n,tag,rem,100*(rem**(1/years)-1),sum(any(0<abs(i-j)<=5 for j in mix) for i in ids),sum(any(abs(i-j)<=5 for j in bottom) for i in top)])
  if n==20:
   for ids in [bottom,top[::-1]]:
    for rank,i in enumerate(ids):X.append([t,rank+1,ds[i+1],r[i],ret(d,ds[max(0,i-5)],ds[i]),ret(d,ds[i+1],ds[min(i+6,len(ds)-1)])])
 for n in [1,3]:
  best=sorted([x for x in annual if x[0]==t],key=lambda x:-x[2])[:n];rem=f/math.prod(1+x[2]/100 for x in best)
  Y.append([t,n,','.join(x[1] for x in best),rem,100*(rem**(1/years)-1)])
save('涨跌极值',[['基金','名次','日','收益','前5日','后5日']]+X)
save('剔除日',[['基金','数量','方向','终值倍','年化%','聚集数','高邻低']]+E)
save('剔除年',[['基金','数量','年份','终值倍','年化%']]+Y)
save('分解',[['基金','隔夜','日内','分配','价格','总计','隔夜对数','日内对数','分配对数','总对数','价格年化%']]+decomp)
C=[];M=[];B=[]
quotes={r[0]:float(r[2])/float(r[1])-1 for r in rows('股票.csv')[1:]}
for j,t in enumerate(T):
 w={};con={}
 for r in rows(old/'证券映射.csv')[1:]:
  if r[0]!=t or not r[1] or r[1]=='USD':continue
  k=r[5];v=float(r[4]);w[k]=w.get(k,0)+v;con[k]=con.get(k,0)+v*quotes[r[1]]
  C.append([t,r[1],k,v,quotes[r[1]]*100,v*quotes[r[1]]])
 if not j:semi=set(w)
 order=sorted(w,key=w.get,reverse=True);gross=sum(w.values());r=ret(D[j],*ds[-2:])
 M.append([t,r,sum(con.values()),r-sum(con.values()),100-gross])
 for tag,omit in [('实际',[]),('等权',[]),('第一',order[:1]),('前五',order[:5]),('英伟达',['NVDA']),('芯片',semi)]:
  keep=set(w)-set(omit);left=sum(w[k] for k in keep)
  new={k:(gross/len(keep) if tag=='等权' else gross*w[k]/left) for k in keep}
  newret=sum(v*con[k]/w[k] for k,v in new.items()) if keep else None
  B.append([t,tag,len(keep),gross-left,newret])
  if keep:assert abs(sum(new.values())-gross)<1e-7
save('贡献',[['标的','证券','公司','权重%','当日%','贡献百分点']]+C)
save('残差',[['标的','基金','股票','残差','非股权重']]+M)
save('重标',[['标的','情景','剩余家数','移除权重','模拟%']]+B)
check=[]
for t,yr,nav,_,_,mr,_ in rows(old/'年度跟踪.csv')[1:]:
 r=next(x[2] for x in annual if x[:2]==[t,yr]);assert round(r,2)==float(mr)
 check.append([t,yr,r,float(nav),r-float(nav)])
save('净值核验',[['标的','年度','市价%','净值%','差']]+check)
assert len(ds)==6392 and len(quotes)==112
for i in range(2):
 d=D[i]
 for g in [L[12],L[-1],min((x for x in L if x[0]==60),key=lambda x:x[3+i])]:
  l=ds[ds.index(g[1]):ds.index(g[2])+1]
  assert abs(100*(math.prod(d[b][2]/d[a][2] for a,b in zip(l,l[1:]))-1)-g[3+i])<1e-7
trunc=[calc(d,[x for x in ds if x<='2025-12-31']) for d in D]
qq=D[1];ql=list(qq);early=[]
for k in ql:
 if k>=ds[0]:break
 target=str(int(k[:4])+10)+k[4:];end=ql[bisect.bisect_left(ql,target)]
 early.append([k,end,ret(qq,k,end)])
save('早期纳指十年',[['起','止','累计%']]+early)
