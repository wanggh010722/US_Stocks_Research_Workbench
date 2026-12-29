import urllib.request as u,concurrent.futures as cf,time
def fetch(x):
 i,n,url=x;f=b(i)/n
 try:
  if f.exists():return
  data=u.urlopen(u.Request(url,headers={'User-Agent':'Research data review contact research@example.com'}),timeout=15).read()
  if not data.startswith((b'{',b'DATE',b'observation',b'"DATE')):raise ValueError(data[:20])
  f.write_bytes(data);print(n,len(data))
  with (b(i)/'下载.tsv').open('a',encoding='utf8') as g:g.write(n+'\t'+url+'\t'+str(dt.datetime.now())+'\n')
 except Exception as e:print(n,str(e)[:50])
def batch(j):
 with cf.ThreadPoolExecutor(4) as p:list(p.map(fetch,j))
symbols=['SPY','%5ETNX','%5EIRX','%5ESOX','%5ENDX','BIL','AAPL','MSFT','GOOG','AMZN','META','NVDA','MU','INTC','TXN','AMAT','AMD']
for start in ['0','915148800','946684800']:
 batch([(3,k.replace('%5E','')+'.json','https://query1.finance.yahoo.com/v8/finance/chart/'+k+'?period1='+start+'&period2=1797033600&interval=1d&events=div%2Csplits') for k in symbols])
batch([(3,k+'.csv','https://fred.stlouisfed.org/graph/fredgraph.csv?id='+k) for k in ['DGS3MO','DGS10','IPG3344S','IPMAN','PCU334413334413','CAPUTLG3344S','DGORDER']])
for k,id in zip(symbols[6:],[320193,789019,1652044,1018724,1326801,1045810,723125,50863,97476,6951,2488]):
 fetch((8 if k in symbols[6:11] else 7,k+'.json',f'https://data.sec.gov/api/xbrl/companyfacts/CIK{id:010d}.json'));time.sleep(.25)
