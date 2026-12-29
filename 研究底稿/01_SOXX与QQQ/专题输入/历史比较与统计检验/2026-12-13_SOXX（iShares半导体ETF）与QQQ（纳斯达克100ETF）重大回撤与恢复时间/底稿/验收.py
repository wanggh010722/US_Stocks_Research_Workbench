exec(read(b(3)/'公共.py'))
import docx,zipfile,re
assert len(dates)==6392 and ds[-1]=='2026-12-11'
for k,t in enumerate(T):
 x=D[k];v=x.adj.values;e=get(3,'回撤');assert abs(e[e.基金==t].深度.min()-mdd(v))<1e-5
 pth=get(4,'事件');a=pth[(pth.基金==t)&(pth.档==20)&(pth.策略=='直接252')].dropna(subset=['收益'])
 assert len(a)==6
 for r in a.itertuples():
  p=x.loc[r.买];assert abs(100*(x.at[r.终,'adj']*p.close/(p.open*p.adj)-1)-r.收益)<1e-5
 z=get(10,'账户');ref=z[(z.基金==t)&(z.规则=='持有')].iloc[0]
 assert abs(ref.倍-.9999*v[-1]/x.open.iloc[0]*x.close.iloc[0]/v[0])<1e-6
 d=get(11,'投入');assert d.已投.max()<=1.000001 and d.现金.min()>=-1e-7
 assert abs(ref.倍-d.query('基金==@t and 节奏=="即投" and 成本==1 and 资金=="初始" and 零息==0 and 延迟==0').倍.iloc[0])<1e-6
assert len(get(5,'配对').dropna())==8
assert abs(get(6,'相对').比值.iloc[-1]-S.iloc[-1]*Q.iloc[0]/Q.iloc[-1]/S.iloc[0])<1e-6
for j in [7,8]:
 g=get(j,'财年')
 assert (g.净率-g.利润/g.收入*100).abs().max()<1e-4
 assert (g.现金-g.投资-g.自由).abs().max()<1e-4
v=get(8,'分解');assert (v.收入+v.净率+v.股本+v.倍数+v.分配+v.残差-v.总计).abs().max()<1e-4
v=get(9,'估值');assert (v.价格/v.每股-v.倍数).abs().max()<.002
for n,x in [(10,'交易'),(12,'明细')]:
 d=get(n,x);assert (d.半导体+d.纳指).max()<1.00001
 if n==10:assert (d.成交前*(1-d.换手/1e4)-d.成交后).abs().max()<1e-5
 else:assert (d.前*(1-d.换手/1e4)-d.后).abs().max()<1e-5
d=get(12,'净值')
for a in get(12,'组合').query('成本==1 and 零息==0 and 延迟==0').itertuples():
 v=d[a.方案].values;assert abs(v[-1]-a.倍)<1e-5 and abs(mdd(np.r_[1,v])-a.回撤)<1e-4
reports={};tot=0
for i in range(3,13):
 f,=(folder(i)/'报告').glob('*.docx');reports[i]=f
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None
  for part in ['word/document.xml','word/header1.xml','word/footer1.xml']:
   assert set(re.findall('w:(?:ascii|eastAsia|hAnsi)="([^"]+)"',z.read(part).decode()))=={'SimSun'}
 doc=docx.Document(f);c=json.loads(read(b(i)/'正文结构.json'))
 tables=[x for x in c['blocks'] if x['type']=='table']
 assert len(doc.tables)==len(tables)
 for tbl,x in zip(doc.tables,tables):
  assert [[c.text for c in r.cells] for r in tbl.rows]==[x['headers'],*x['rows']]
 assert sum(x.style.name=='Heading 1' for x in doc.paragraphs)==[3,3,2,2,3,3,3,4,4,3][i-3]
 tot+=len(tables)
print('reports',len(reports),'tables',tot)
