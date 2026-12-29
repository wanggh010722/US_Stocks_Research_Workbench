import urllib.request as u,concurrent.futures as cf,time,hashlib,csv
def fetch(x):
 i,n,url=x;f=b(i)/n
 try:
  if f.exists():return
  data=u.urlopen(u.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=22).read()
  if not data.startswith((b'{',b'DATE',b'observation',b'"DATE',b'iShares',b'\xef\xbb\xbf',b'date')):raise ValueError(data[:20])
  f.write_bytes(data)
  with (b(i)/'下载.tsv').open('a',encoding='utf8') as g:g.write(n+'\t'+url+'\t'+str(dt.datetime.now())+'\t'+hashlib.sha256(data).hexdigest()+'\n')
 except Exception as e:print(n,str(e)[:70]);return n
def batch(j):
 with cf.ThreadPoolExecutor(5) as p:
  m=[n for n in p.map(fetch,j) if n];print('missing',len(m),m[:12],flush=True)
def yah(i,k,start):
 return (i,k.replace('%5E','')+'.json','https://query1.finance.yahoo.com/v8/finance/chart/'+k+'?period1='+start+'&period2=1797033600&interval=1d&events=div%2Csplits')
batch([(3,k+'.csv','https://fred.stlouisfed.org/graph/fredgraph.csv?id='+k) for k in 'DFII10 T10YIE DGS2 T10Y2Y WALCL DTWEXBGS DCOILWTICO BAMLH0A0HYM2 UNRATE PAYEMS CPIAUCSL FEDFUNDS DFEDTARU DFEDTAR DFF THREEFYTP10 THREEFYTP10 CCSA NFCI USREC VIXCLS VXNCLS VXVCLS'.replace('THREEFYTP10 THREEFYTP10','THREEFYTP10').split()])
for start in ['0','946684800']:
 batch([yah(1,k,start) for k in ['SMH','QQQM','SOXQ','XSD','QQEW','AVGO','WMT','AZN','PLTR','MSTR','ILMN','MRNA','SMCI','AXON','DASH','ABNB','AMD','WBD','ARM','APP','SNDK','ANSS','WBA','PANW','ENPH','CEG','VRSK']]+[yah(5,'%5E'+k,start) for k in ['VIX','VXN','VIX3M','SKEW','VIX9D']])
