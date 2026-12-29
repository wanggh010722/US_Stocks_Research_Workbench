import urllib.request as u,concurrent.futures as cf,time,hashlib,csv
def fetch(x):
 i,n,url=x;f=b(i)/n
 try:
  if f.exists():return
  data=u.urlopen(u.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=10).read()
  if not data.startswith((b'{',b'DATE',b'observation',b'"DATE',b'iShares',b'\xef\xbb\xbf',b'date')):raise ValueError(data[:20])
  f.write_bytes(data)
  with (b(i)/'下载.tsv').open('a',encoding='utf8') as g:g.write(n+'\t'+url+'\t'+str(dt.datetime.now())+'\t'+hashlib.sha256(data).hexdigest()+'\n')
 except Exception as e:return n
def batch(j):
 with cf.ThreadPoolExecutor(5) as p:
  m=[n for n in p.map(fetch,j) if n];print('missing',len(m),m[:12],flush=True)
def yah(i,k,start):
 return (i,k.replace('%5E','')+'.json','https://query1.finance.yahoo.com/v8/finance/chart/'+k+'?period1='+start+'&period2=1797033600&interval=1d&events=div%2Csplits')
keys=[r[0] for r in list(csv.reader(open('研究底稿/01_SOXX与QQQ/专题输入/历史比较与统计检验/2026-12-13_SOXX（iShares半导体ETF）与QQQ（纳斯达克100ETF）长期收益与风险比较/底稿/股票.csv',encoding='utf-8-sig')))[1:]]
for start in ['0','1577836800','1672531200']:batch([yah(4,k,start) for k in keys])
