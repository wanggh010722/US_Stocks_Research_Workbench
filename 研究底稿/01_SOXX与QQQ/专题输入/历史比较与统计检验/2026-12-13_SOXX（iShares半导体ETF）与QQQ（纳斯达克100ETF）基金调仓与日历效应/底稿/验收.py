from pathlib import Path as P
exec((P(__file__).parent/'公共.py').read_text(encoding='utf8'))
import zipfile,re,docx,hashlib
assert ds[-1]=='2026-12-11'
assert get(1,'调整').groupby('代码').size().tolist()==[2]*6
assert len(get(2,'情景'))==24 and len(get(3,'环境'))==16
a=get(4,'截面');assert (a.涨+a.跌<=a.数).all()
a=get(5,'交易');assert np.allclose(a.后,a.前*(1-a.换手/10000))
a=get(6,'事件');assert np.allclose((1+a.隔夜/100)*(1+a.日内/100),1+a.当日/100)
keys=['基金','模型','窗','阈']
h=get(7,'留出');q=get(7,'检验').set_index(keys)
for key,g in h.groupby(keys):
 r=q.loc[key];truth=g.回撤>=g.阈
 assert len(g)==r.数 and truth.sum()==r.实际 and np.isclose(((g.概率-truth)**2).mean(),r.误差)
 assert ((g.概率<.30)&truth).sum()==r.漏报
a=get(8,'首期待复盘');l=get(8,'20261213首次登记')
pd.testing.assert_frame_equal(a[l.columns],l)
assert len(l)==72 and not l.duplicated(keys).any() and a.实际收益.isna().all()
for k,t in enumerate(T):
 assert np.allclose(l[l.基金==t].基价,D[k].adj.iat[-1])
 for n,g in get(7,'邻居').groupby('窗'):
  for r in l[(l.基金==t)&(l.窗==n)&(l.模型=='联合')].itertuples():
   assert np.isclose(r.概率,100*(g[g.基金==t].回撤>=r.阈).mean())
print(l.query("模型=='联合' and 窗==63")[['基金','阈','概率']])
reports={};tot=0
for i in range(1,9):
 f,=(folder(i)/'报告').glob('*.docx');reports[i]=f;print(f.as_posix())
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None
  for part in ['word/document.xml','word/header1.xml','word/footer1.xml']:
   assert set(re.findall('w:(?:ascii|eastAsia|hAnsi)="([^"]+)"',z.read(part).decode()))=={'SimSun'}
 doc=docx.Document(f);c=json.loads(read(b(i)/'正文结构.json'))
 tables=[x for x in c['blocks'] if x['type']=='table']
 assert len(doc.tables)==len(tables)
 for tbl,x in zip(doc.tables,tables):
  assert [[c.text for c in r.cells] for r in tbl.rows]==[x['headers'],*x['rows']]
 assert sum(x.style.name=='Heading 1' for x in doc.paragraphs)==[2,2,4,3,3,3,3,3][i-1]
 tot+=len(tables)
print('reports',len(reports),'tables',tot)
