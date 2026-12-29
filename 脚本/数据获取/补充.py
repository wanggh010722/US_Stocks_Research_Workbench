from pathlib import Path as P
import json,sys,subprocess,re,os,datetime as dt
def read(f):return P(f).read_text(encoding='utf-8-sig')
def put(f,s):f=P(f);f.parent.mkdir(exist_ok=True,parents=True);f.write_text(s,encoding='utf8')
tag='01_SOXX与QQQ'
R=P('研究报告')/tag;B=P('研究底稿')/tag;D=P('共享数据');W=P('研究计划')/tag
O=B/'专题输入' if (B/'专题输入').exists() else P('研究')
def b(s):return next(O.glob('*/*'+s+'*/底稿'))
def mark(s):
 p='项目交接.md';put(p,'# 项目交接\n\n北京时间 '+dt.datetime.now().strftime('%Y-%m-%d %H:%M')+' ChatGPT桌面版。授权P01至P37，18份Word验收后停。'+s+'\n\n## 已确认的工作方式'+read(p).split('## 已确认的工作方式')[-1])
import urllib.request as ur,time,hashlib,concurrent.futures as cf
urls={f'04_企业财务/{t}.json':f'https://data.sec.gov/api/xbrl/companyfacts/CIK{v:010}.json' for t,v in dict(MPWR=1280452,KLAC=319201,LRCX=707549,MRVL=1835632,ON=1097864,MCHP=827054,COST=909832,NFLX=1065280,CSCO=858877,PLTR=1321655,PEP=77476,ADBE=796343,INTU=896878,ISRG=1035267,TMUS=1283699,AMGN=318154).items()}
for t,k in [('SOXX','0001100663'),('QQQ','0001067839')]:urls['03_基金持仓/'+t+'.json']='https://data.sec.gov/submissions/CIK'+k+'.json'
for t in ['INDPRO','AWHMAN','USSLIND','NEWORDER','DRTSCILM','IPG3344S','NFCI']:urls['06_宏观经济/'+t+'.csv']='https://fred.stlouisfed.org/graph/fredgraph.csv?id='+t
def fetch(it):
 n,url=it;f=D/n
 for l in range(2):
  try:
   if not f.exists():
    time.sleep(.55);z=ur.urlopen(ur.Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'}),timeout=15).read()
    if n.endswith('.json'):json.loads(z)
    else:assert b'date' in z[:80].lower()
    f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z)
   return n+'\t'+url+'\t'+hashlib.sha256(f.read_bytes()).hexdigest()
  except Exception as e:err=str(e)
 return n+'\t'+url+'\t'+err
with cf.ThreadPoolExecutor(3) as pool:put(D/'下载.tsv','\n'.join(pool.map(fetch,urls.items())))
print(len(list(D.glob('*/*'))))
