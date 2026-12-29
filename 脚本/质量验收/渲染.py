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
exec(read('脚本/数据获取/补充.py').split('import urllib')[0])
titles='从这里开始_研究导读与核心结论 投资逻辑与持仓结构 长期收益与风险比较 半导体产业与历史周期 成分公司盈利与AI产业链 纳指长期增长与龙头更替 科技巨头盈利质量与AI投资回报 历史估值与周期正常化盈利 当前估值与未来长期回报 重大回撤与底部识别 宏观经济与市场风险 技术指标与交易策略检验 回撤买入与退出策略 组合配置与资金管理 SOXX当前阶段判断 QQQ当前阶段判断 两只基金相对投资价值 风险预警与预测复盘'.split()
groups='入口 认识两只基金 SOXX深度研究 QQQ深度研究 估值与未来回报 牛熊周期与重大回撤 宏观环境与市场风险 技术分析与买卖策略 组合配置与资金管理 当前投资判断 预测跟踪与复盘'.split()
idx=[0,1,1,2,2,3,3,4,4,5,6,7,7,8,9,9,9,10]
def path(i):
 j=idx[i];return (R/f'{j:02}_{groups[j]}' if j else R)/(f'{i:02}_'+titles[i]+'.docx')
keys='持仓和长期 长期收益 重大回撤 回撤买入 市场顶部 相对强弱 半导体股价 纳指长期 估值与未来 技术信号 投入节奏 组合配置 体ETF）阶段判断 100ETF）阶段判断 相对价值 基金调仓 AI产业 利率与宏观 持仓宽度 波动率与成交 消息与价格 回撤预警 前瞻判断'.split()
mapping=[[],[1,16],[2],[7],[17],[8],[],[9],[],[3,4,5],[18,19,20,21],[10],[11],[6,12],[13],[14],[15],[22,23]]
def root(k):return b(keys[k-1])
def df(k,n):return pd.read_csv(root(k)/(n+'.csv'))
def work(i):return B/f'{i:02}_{titles[i]}'
ids=list(map(int,sys.argv[1:])) or list(range(18))
import tempfile,shutil,concurrent.futures as cf,io,base64,docx,pypdfium2 as pdf
from PIL import Image,ImageDraw
def render(i):
 f=(work(i)/path(i).name).resolve()
 with tempfile.TemporaryDirectory() as t:
  a=P(t);subprocess.run([shutil.which('soffice.com'),'-env:UserInstallation='+(a/'lo').as_uri(),'--headless','--convert-to','pdf','--outdir',t,str(f)],creationflags=subprocess.CREATE_NO_WINDOW,capture_output=True,timeout=150,check=True)
  return (a/(f.stem+'.pdf')).read_bytes()
imgs=[]
with cf.ThreadPoolExecutor(3) as pool:
 for i,z in zip(ids,pool.map(render,ids)):
  with pdf.PdfDocument(z) as d:
   n=len(d);arr=[]
   for j,page in enumerate(d):
    tp=page.get_textpage();s=tp.get_text_range();arr.append(len(s));tp.close()
    im=page.render(scale=.255).to_pil().convert('RGB');ImageDraw.Draw(im).text((2,2),str(i)+'/'+str(j+1),fill='red');imgs.append(im);page.close()
   print(i,n,sum(x.style.name=='Heading 1' for x in docx.Document(work(i)/path(i).name).paragraphs),arr,flush=True)
   put(work(i)/'分页.json',json.dumps(arr))
w,h=imgs[0].size;g=Image.new('RGB',((w+2)*7,(h+2)*((len(imgs)+6)//7)),'#aaa')
for j,im in enumerate(imgs):g.paste(im,((j%7)*(w+2),(j//7)*(h+2)))
g.save(B/'检查用临时预览.jpg',quality=90)
