tags=dict(收入='RevenueFromContractWithCustomerExcludingAssessedTax Revenues SalesRevenueNet',利润='NetIncomeLoss',毛利='GrossProfit',营业='OperatingIncomeLoss',存货='InventoryNet',现金='NetCashProvidedByUsedInOperatingActivities',投资='PaymentsToAcquirePropertyPlantAndEquipment',回购='PaymentsForRepurchaseOfCommonStock',股酬='ShareBasedCompensation',每股='EarningsPerShareDiluted',股数='WeightedAverageNumberOfDilutedSharesOutstanding',折旧='DepreciationDepletionAndAmortization DepreciationAndAmortization Depreciation')
namesCN=dict(AAPL='苹果',MSFT='微软',AMZN='亚马逊',GOOG='谷歌母公司',NVDA='英伟达',INTC='英特尔',AMD='超微半导体',MU='美光',AMAT='应用材料',TXN='德州仪器')
allrows=[];source=[]
for t in namesCN:
 n=8 if t in list(namesCN)[:4] else 7
 j=json.loads(read(b(n)/(t+'.json')))['facts']['us-gaap'];dct={}
 for cn,keys in tags.items():
  for key in keys.split():
   for unit,vs in j.get(key,{}).get('units',{}).items():
    for w in vs:
     if w['form']!='10-K' or w['filed']>'2026-12-11' or (pd.Timestamp(w['filed'])-pd.Timestamp(w['end'])).days>180:continue
     if cn!='存货' and not 349<=(pd.Timestamp(w['end'])-pd.Timestamp(w.get('start',w['end']))).days<=380:continue
     row=dct.setdefault(w['end'],dict(代码=t,公司=namesCN[t],期末=w['end'],披露=w['filed'],索引=w['accn']))
     if cn in row:continue
     row[cn]=w['val']/(1 if cn=='每股' else 1e9);source.append([t,w['end'],w['filed'],cn,key,unit,w['val'],w['accn']])
 allrows+=list(dct.values())
F=pd.DataFrame(allrows).sort_values(['代码','期末']).dropna(subset=['收入','利润'])
F['净率']=F.利润/F.收入*100;F['毛率']=F.毛利/F.收入*100;F['自由']=F.现金-F.投资
F['天数']=(F.存货+F.groupby('代码').存货.shift())/2/(F.收入-F.毛利)*365
F['增速']=F.groupby('代码').收入.pct_change()*100
for n in [7,8]:
 save(n,'财年',F[F.代码.isin(list(namesCN)[:4])==(n==8)])
 save(n,'标签',[x for x in source if (x[0] in list(namesCN)[:4])==(n==8)],'公司 截止 披露 指标 标签 单位 原值 编号')
sep=[]
for t,f in F.groupby('代码'):
 if not (b(3)/(t+'.json')).exists():continue
 j=json.loads(read(b(3)/(t+'.json')))['chart']['result'][0]
 sp=[(dt.datetime.fromtimestamp(x['date'],dt.timezone.utc).strftime('%Y-%m-%d'),x['numerator']/x['denominator']) for x in j.get('events',{}).get('splits',{}).values()]
 pr=prices(t);history=[]
 for _,r in f.iterrows():
  valid=pr.loc[pr.index>r.披露].dropna(subset=['close','adj'])
  if not len(valid) or pd.isna(r.每股) or pd.isna(r.股数):continue
  day0=valid.index[0];p=valid.close.iloc[0];mult=math.prod(k for d,k in sp if d>r.披露)
  eps=r.每股/mult;sh=r.股数*mult
  pe=p/eps if eps>0 else np.nan
  quant=np.mean(np.array(history)<=pe)*100 if len(history)>=5 and eps>0 else np.nan
  if eps>0:history.append(pe)
  v=[t,r.期末,r.披露,day0.date(),p,eps,sh,pe,quant,r.自由/(p*sh)*100,r.收入,r.净率,valid.adj.iloc[0],r.利润]
  for year in (1,3,5,10):
   path=valid.loc[valid.index>=day0+pd.DateOffset(years=year)]
   v.append(100*(path.adj.iloc[0]/valid.adj.iloc[0]-1) if len(path) else None)
  sep.append(v)
V=pd.DataFrame(sep,columns='代码 期末 披露 定价 价格 每股 股数 倍数 分位 现金率 收入 净率 复权 利润 一 三 五 十'.split())
save(9,'估值',V)
G=[]
for k,g in V.groupby('代码'):
 if k not in ['MSFT','AAPL','AMZN','GOOG']:continue
 g=g[(g.期末>='2015')&(g.期末<'2026')&(g.倍数>0)]
 x,y=g.iloc[0],g.iloc[-1]
 fs=[math.log(y[m]/x[m])*100 for m in ['收入','净率','股数','倍数','价格','复权']]
 fs[2]*=-1
 G.append([k,x.定价,y.定价,*fs,fs[5]-fs[4],fs[4]-sum(fs[:4])])
save(8,'分解',G,'代码 开始 结束 收入 净率 股本 倍数 价格 总计 分配 残差')
macro=pd.concat([fred(k) for k in ['IPG3344S','CAPUTLG3344S','PCU334413334413','IPMAN','DGORDER']],axis=1).loc['2000':]
macro['行业同比']=macro.IPG3344S.pct_change(12)*100;macro['制造同比']=macro.IPMAN.pct_change(12)*100
macro['半导体']=S.resample('MS').last();macro['相对']=(S/Q).resample('MS').last()
save(7,'生产',macro.reset_index())
cycles=[]
for d1,d2 in [('2007','2010'),('2018','2020'),('2021','2024')]:
 f=macro.loc[d1:str(int(d2)-1)]
 cycles.append([d1,f.半导体.idxmin().date(),f.行业同比.idxmin().date(),f.行业同比.min(),f.制造同比.idxmin().date()])
save(7,'低点',cycles,'起始 股价 生产 增速 制造')
for t in T:
 print(t,prices(t).adj.iloc[[0,-1]].tolist())
stamp(9,'已按SEC首次年度申报提取财务数据，完成03至09基础计算，待验算和编写。')
