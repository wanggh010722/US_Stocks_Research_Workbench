weights=pd.read_csv(old/'证券映射.csv');weights=weights[weights.代码.notna()&(weights.代码!='USD')]
ps=pd.DataFrame({k:prices(k).close.reindex(dates) for k in weights.代码.unique()})
save(4,'价格',ps.loc['2014':].reset_index())
for col in ['GOOGL']:ps=ps.drop(columns=col)
wide=[];checks=[];hist=[];corrs=[];current=[]
for k,t in enumerate(T):
 w=weights[weights.基金==t].groupby('公司')['占净资产%'].sum()
 x=ps[w.index];z=x.pct_change(fill_method=None)
 base=(x.notna()&x.shift().notna());adv=(z>0).sum(axis=1);dec=(z<0).sum(axis=1)
 d=pd.DataFrame(index=dates);d['数']=base.sum(axis=1);d['涨']=adv;d['跌']=dec;d['累计']=(adv-dec).loc['2015':].cumsum()
 for h in [20,50,200]:
  ma=x.rolling(h).mean();d['上'+str(h)]=(x>ma).sum(axis=1)/ma.notna().sum(axis=1)*100;d['分母'+str(h)]=ma.notna().sum(axis=1)
 d['年高']=(x>=x.rolling(252).max()).sum(axis=1);d['年低']=(x<=x.rolling(252).min()).sum(axis=1);d['满年']=x.rolling(252).max().notna().sum(axis=1)
 d['等权']=z.mean(axis=1)*100;d['基金']=100*R[k];d['方向']=D[k].close>D[k].close.rolling(200).mean();d['弱']=d.上50<30
 d['日期']=ds;d['背离']=(d.基金>0)&(d.等权<0)
 for j in np.r_[mi[mi>60]-1,N-2,N-1]:
  l=z.iloc[j-59:j+1].dropna(axis=1);m=l.corr().to_numpy()
  if len(m)>3:d.loc[dates[j],'相关']=np.nanmean(m[np.triu_indices(len(m),1)])
 d['后跌']=[mdd(D[k].adj.iloc[i:i+64].values) if i+63<N else np.nan for i in range(N)]
 save(4,t+'宽度',d.loc['2015':])
 for j in [-2,-1]:current.append([t,*d.iloc[j][['日期','数','涨','跌','上20','上50','上200','年高','年低','满年','等权','基金','相关']]])
 g=d.loc['2015':].dropna(subset=['后跌']).copy();g['事故']=g.后跌<=-10
 for name,m in [('全体',g.数>0),('弱',g.弱),('背离',g.背离),('高相关',g.相关>=.5),('常规月',g.相关.notna()&(g.相关<.5))]:
  s=g[m];wide.append([t,name,len(s),pct(s.事故),s.后跌.median(),s.后跌.min()])
 tr=g.loc[:'2019-09'];ts=g.loc['2020':]
 for cols in [['方向'],['方向','弱'],['方向','弱','背离']]:
  model=tr.groupby(cols).事故.agg(['sum','size']);model['预']=(model['sum']+1)/(model['size']+2)
  pred=ts.join(model.预,on=cols).预.fillna(tr.事故.mean());checks.append([t,len(cols),len(tr),len(ts),pred.mean(),ts.事故.mean(),np.mean((pred-ts.事故)**2)])
 for j in [N-1]:
  q=z.iloc[j];hist.append([t,sum(w),sum(w*q),d.基金.iloc[j],(q*w).nlargest(5).sum(),q.isna().sum()])
save(4,'截面',current,'基金 日 数 涨 跌 上20 上50 上200 年高 年低 满年 等权 基金收益 相关')
save(4,'条件',wide,'基金 条件 数 比例 中位 最差');save(4,'检验',checks,'基金 变量 训练 测试 预测 实际 误差')
save(4,'核对',hist,'基金 权重 重建 价格 前五 缺')
