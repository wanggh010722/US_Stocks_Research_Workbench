sector=P('研究底稿/01_SOXX与QQQ/专题输入/行业与公司基本面研究')
fin=pd.concat([pd.read_csv(x) for x in sector.glob('*/底稿/财年.csv')]);weights=pd.read_csv(old/'公司暴露.csv').set_index('公司')
op=[];rows=[];ref=[]
for t in ['NVDA','MU','MSFT','GOOG','AMZN','AMD']:
 f=next(sector.glob('*/底稿/'+t+'.json'));j=json.loads(read(f))['facts']['us-gaap']
 g=fin[fin.代码==t].tail(4)
 def take(key,v):
  vals=[u['val']/1e9 for u in j.get(key,{}).get('units',{}).get('USD',[]) if u['end']==v.期末 and u['accn']==v.索引]
  return vals[0] if vals else np.nan
 last=None
 for r in g.itertuples():
  ar=take('AccountsReceivableNetCurrent',r);lease=take('FinanceLeaseLiability',r)
  op.append([t,r.公司,r.期末,r.收入,r.利润,r.现金,r.投资,r.自由,r.折旧,ar,365*(ar+last)/2/r.收入 if last else np.nan,lease,r.索引]);last=ar
 q=float(prices(t).close.loc['2026-12-10']);w=weights.loc[t]
 ref.append([t,r.公司,q,w['100'],w['0'],r.股数,r.利润,r.每股,r.披露])
for g,d,vol in [('推迟',1,.8),('降价',.9,1),('放量',.9,1.15),('回报不足',1,1)]:
 for t,n,p,ws,wq,sh,ni,eps,day1 in ref:
  if g=='回报不足':delta={'MSFT':-5,'GOOG':-5,'AMZN':-5}.get(t,0)
  else:delta={'NVDA':10,'MU':5,'AMD':3}.get(t,0)*((d-.5)*vol-.5)*.8
  rows.append([g,n,delta,delta/ni*100,ws*delta/sh/p*100,wq*delta/sh/p*100])
save(2,'经营',op,'代码 公司 财年 收入 净利 经营流 投资 自由 折旧 应收 天数 租赁 申报')
save(2,'映射',ref,'代码 公司 价格 半导 纳指 股数 净利 每股 披露')
save(2,'情景',rows,'情景 公司 变化 净利变化 半导基点 纳指基点')
