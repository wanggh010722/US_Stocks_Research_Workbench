from pathlib import Path as P
import sys,subprocess,json,datetime as dt
def read(p):return P(p).read_text(encoding='utf-8-sig')
def put(p,s):P(p).write_text(s,encoding='utf8')
def src(s):return next(P('研究底稿/01_SOXX与QQQ/专题输入').glob('*/*'+s+'/底稿'))
tn=['SOXX（iShares半导体ETF）阶段判断','QQQ（纳斯达克100ETF）阶段判断','SOXX（iShares半导体ETF）与QQQ（纳斯达克100ETF）相对价值与组合风险']
def title(i):return tn[i-13]
def typ(i):return '综合阶段判断'
def folder(i):return P('研究底稿/01_SOXX与QQQ/专题输入')/typ(i)/('2026-12-13_'+title(i))
def b(i):return folder(i)/'底稿'
def mark(s):
 f='项目交接.md';put(f,'# 项目交接\n\n北京时间 '+dt.datetime.now().strftime('%Y-%m-%d %H:%M')+'，ChatGPT 桌面版（Codex）写入。\n\n## 当前状态\n\n01至12、T1至T8已交付。用户授权任务13至15，核实数据、复算、逐页验收三份Word后停止。'+s+'\n\n## 已确认的工作方式'+read(f).split('## 已确认的工作方式')[1])
import urllib.request as ur,time,hashlib
a=src('持仓和长期风险')
u={k+'.json':f'https://data.sec.gov/api/xbrl/companyfacts/CIK{v:010d}.json' for k,v in dict(AVGO=1730168,META=1326801,ADI=6281,QCOM=804328,TSLA=1318605,WMT=104169).items()}
for r in read(a/'来源.tsv').splitlines():
 k,url,*_=r.split('\t')
 if k in ['latest.csv','SOXX.json','QQQ.json','QQQf.html','so.html']:u[k]=url
for k,url in u.items():
 try:
  z=ur.urlopen(ur.Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'}),timeout=12).read()
  if k.endswith('.json'):json.loads(z)
  p=a/k
  if not p.exists() or p.read_bytes()!=z:p=b(13)/k;p.write_bytes(z)
  with (b(13)/'核查.tsv').open('a',encoding='utf8') as f:print(p.as_posix(),url,dt.datetime.now(),hashlib.sha256(z).hexdigest(),sep='\t',file=f)
  print(k,len(z),p.parent==a)
 except Exception as e:print(k,str(e)[:80])
 time.sleep(.25)
