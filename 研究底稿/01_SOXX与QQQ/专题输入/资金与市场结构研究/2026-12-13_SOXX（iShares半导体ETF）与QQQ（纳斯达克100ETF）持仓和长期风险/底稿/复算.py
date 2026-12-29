from pathlib import Path as P
from lxml import html
import pypdfium2 as pdf,re,json
def read(f):return P(f).read_text('utf-8-sig',errors='ignore')
def pg(f,k=0):
 d=pdf.PdfDocument(f);return d[k].get_textpage().get_text_range().replace('\r','')
def tab(f):return [' '.join(r.text_content().split()) for r in html.parse(f).xpath('//tr')]
import csv,datetime as dt,hashlib,statistics as st,math
def put(f,s):P(f).write_text(s,encoding='utf8')
def save(f,rows):
 with open(f+'.csv','w',encoding='utf-8-sig',newline='') as h:csv.writer(h).writerows(rows)
def day(x):return dt.datetime.fromtimestamp(x,dt.timezone.utc).date().isoformat()
S,Q='SOXX','QQQ'
D={};ev=[];cover=[];audit=[]
for t in [S,Q]:
 j=json.loads(read(t+'.json'))['chart']['result'][0];e=j['events']
 acts={day(v['date']):v.get('amount',v.get('splitRatio')) for k in ('splits','dividends') for v in e[k].values()}
 z=j['indicators'];d=D[t]={day(x):(c,a) for x,c,a in zip(j['timestamp'],z['quote'][0]['close'],z['adjclose'][0]['adjclose']) if c and a}
 days=list(d);print(t,day(j['meta']['firstTradeDate']),days[0],days[-1],len(days))
 cover.append([t,'市价及含分配复权价',days[0],days[-1],'日，美元',len(d)])
 cover.append([t,'分配及拆股',min(acts),max(acts),'事件，美元或比例',len(acts)])
 for k in sorted(acts):
  ev.append([t,k,acts[k]])
  if ':' in str(acts[k]) or k==max(acts):
   i=days.index(k);print(k,acts[k],*[round(d[x][0],4) for x in days[i-1:i+2]])
 for i,k in enumerate(days):
  if i and (k in acts or k in ['2010-10-15','2021-06-21','2025-12-22','2026-05-01'] or abs(d[k][1]/d[days[i-1]][1]-1)>.09 or i<3 or i>=len(days)-2):audit.append([t,k,acts.get(k,''),d[days[i-1]][0],*d[k],d[k][1]/d[days[i-1]][1]-1])
save('核验样本',[['基金','交易日','事件','前收','收盘','复权','涨跌比例']]+audit)
save('公司行动',[['基金','日期','分配美元或拆股比例']]+ev)
save('数据覆盖',[['标的','字段','始','末','频率或限制','条数']]+cover+[['两基金','持仓','2026-12-10','2026-12-10','完整截面，历史仅部分变动',''],['两基金','净值和基准总回报',2021,2025,'自然年，日序列待核',''],['两基金','份额及单位净值','2026-12-10','2026-12-11','仅快照',''],['两基金','历史一致预期与完整历期持仓','','','无已核可用序列，订阅权限未确认','']])
assert 'Dec 10, 2026' in read('latest.csv') and 'Dec 10, 2026' in read('QQQf.html')
raw=list(csv.DictReader(read('latest.csv').splitlines()[9:44]))
num=lambda x:float(x.replace(',',''))
tot=sum(num(x['Market Value']) for x in raw)
print('NAV est',tot/276200000,49734400/tot*100)
for t in [S,Q]:
 a=html.parse(t+'f.html').xpath('//table')[0].xpath('.//tr')[1:]
 print(t,len(a),sum(float(r[3].get('data-sort')) for r in a))
W=[];mapping=[]
for t in [S,Q]:
 w={};W.append(w)
 for i,r in enumerate(html.parse(t+'f.html').xpath('//table')[0].xpath('.//tr')[1:]):
  x=''.join(r.xpath('.//a/text()'));v=float(r[3].get('data-sort'));k='GOOG' if x=='GOOGL' else x
  if t==S:
   assert x==raw[i]['Ticker'] or i>=30
   v=num(raw[i]['Market Value'])/tot*100
  mapping.append([t,x,r[1].text_content(),r[2].text_content(),v,k])
  if x and x!='USD':w[k]=w.get(k,0)+v
save('证券映射',[['基金','代码','名称','类别','占净资产%','公司']]+mapping)
s,q=W;u=s.keys()|q.keys();both=s.keys()&q.keys()
print(len(both),sum(min(s[k],q[k]) for k in both),sum(s[k] for k in both),sum(q[k] for k in both))
print('smaller',[(k,s[k],q[k]) for k in both if q[k]>s[k]])
Ptf=[];heads=[]
for a in [0,.1,.25,.5,1]:
 w={k:a*s.get(k,0)+(1-a)*q.get(k,0) for k in sorted(u)};Ptf.append(w)
 top=sorted(w,key=w.get,reverse=True)[:10];h=sum(v*v for v in w.values())
 vals=[sum(w.values()),sum(w[k] for k in top[:5]),sum(w[k] for k in top),h,sum(w.values())**2/h,sum(w[k] for k in s),w[top[0]],w['NVDA'],w['AVGO'],w['AMD']]
 print(a,top[0],*[round(z,3) for z in vals]);heads.append([f'{z:.2f}' for z in vals])
 if a in [0,1]:print([(k,round(w[k],2)) for k in top])
save('公司暴露',[['公司','重叠%','0','10','25','50','100']]+[[k,min(q.get(k,0),s.get(k,0)),*[w[k] for w in Ptf]] for k in sorted(u)])
days=sorted(D[S].keys()&D[Q].keys());print(len(days),len(set(D[Q])-set(days)-{x for x in D[Q] if x<days[0]}))
save('共同日',[['美股日','S收','S复权','Q收','Q复权']]+[[k,*D[S][k],*D[Q][k]] for k in days])
risk=[]
for lo,hi in [(days[0],days[-1]),(days[0],'2010-10-14'),('2010-10-14','2021-06-18'),('2021-06-18',days[-1])]:
 ds=[x for x in days if lo<=x<=hi];R=[];row=[lo,hi]
 for t in D:
  p=[D[t][x][1] for x in ds];r=[y/x-1 for x,y in zip(p,p[1:])];R.append(r);peak=0;dd=(0,0,0)
  for i,x in enumerate(p):
   if x>p[peak]:peak=i
   dd=min(dd,(x/p[peak]-1,peak,i))
  row.extend([round(st.stdev(r)*math.sqrt(252)*100,2),round(dd[0]*100,2),ds[dd[1]],ds[dd[2]]])
 row.append(round(st.correlation(*R),3));print(row);risk.append(row)
save('风险',[['始','末','S波动','S回撤','峰','谷','Q波动','Q回撤','峰','谷','相关']]+risk)
perf=[]
for t,nav,bm in [(S,[44,-35.03,66.90,12.97,40.71],[44.70,-34.77,67.61,13.41,41.22]),(Q,[27.25,-32.51,54.73,25.58,20.81],[27.51,-32.38,55.13,25.88,21.02])]:
 diff=[]
 for yr,n,b in zip(range(2021,2026),nav,bm):
  end=lambda y:D[t][max(k for k in days if k.startswith(str(y)))][1]
  m=100*(end(yr)/end(yr-1)-1);diff.append(n-b);perf.append([t,yr,n,b,round(n-b,2),round(m,2),round(m-n,2)])
 print(t,st.mean(diff),st.stdev(diff),D[t][days[-2]],D[t][days[-1]])
print(perf)
save('年度跟踪',[['ETF','年','净值','指数','偏离','复权市价','市价减净值']]+perf)
save('原件校验',[['文件','SHA256']]+[[x.name,hashlib.sha256(x.read_bytes()).hexdigest()] for x in sorted(P('.').iterdir()) if x.suffix in ('.html','.pdf') or x.name in ('SOXX.json','QQQ.json','latest.csv')])
