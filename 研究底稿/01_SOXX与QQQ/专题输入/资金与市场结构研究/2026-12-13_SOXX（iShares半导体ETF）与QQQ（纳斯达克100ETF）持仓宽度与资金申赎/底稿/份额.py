import urllib.request as u,concurrent.futures as cf,time,hashlib,csv
def fetch(x):
 i,n,url=x;f=b(i)/n
 try:
  if f.exists():return
  data=u.urlopen(u.Request(url,headers={'User-Agent':'Research data review contact research@example.com'}),timeout=10).read()
  if not data.startswith((b'{',b'DATE',b'observation',b'"DATE',b'iShares',b'\xef\xbb\xbf',b'date')):raise ValueError(data[:20])
  f.write_bytes(data)
  with (b(i)/'下载.tsv').open('a',encoding='utf8') as g:g.write(n+'\t'+url+'\t'+str(dt.datetime.now())+'\t'+hashlib.sha256(data).hexdigest()+'\n')
 except Exception as e:return n
def batch(j):
 with cf.ThreadPoolExecutor(5) as p:
  m=[n for n in p.map(fetch,j) if n];print('missing',len(m),m[:12],flush=True)
def yah(i,k,start):
 return (i,k.replace('%5E','')+'.json','https://query1.finance.yahoo.com/v8/finance/chart/'+k+'?period1='+start+'&period2=1797033600&interval=1d&events=div%2Csplits')
batch([(4,d+'.csv','https://www.ishares.com/us/products/239705/ishares-semiconductor-etf/1464253357814.ajax?fileType=csv&fileName=SOXX_holdings&dataType=fund&asOfDate='+d) for d in ['20261209','20261208','20261130','20261030','20260930','20260630','20260331','20251231']])
batch([(4,'qqshares.json','https://data.sec.gov/api/xbrl/companyfacts/CIK0001067839.json')])