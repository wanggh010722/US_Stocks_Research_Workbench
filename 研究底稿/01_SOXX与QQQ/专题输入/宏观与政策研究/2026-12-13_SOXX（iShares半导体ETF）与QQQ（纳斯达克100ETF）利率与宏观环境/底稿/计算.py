events=[('2022-03-16','加息','14:00',.25,None),('2022-11-10','通胀','08:30',7.7,7.9),('2022-11-16','英伟达','盘后',6,6.09),('2023-02-03','就业','08:30',51.7,18.5),('2023-05-24','英伟达','盘后',11,7.15),('2023-07-26','加息','14:00',.25,None),('2024-04-10','通胀','08:30',3.5,3.4),('2024-08-02','就业','08:30',11.4,17.5),('2024-08-28','英伟达','盘后',32.5,31.77),('2024-09-18','降息','14:00',-.5,None)]
ev=[];nv=prices('NVDA').loc[dates]
for dd,n,when,val,cons in events:
 j=ds.get_loc(dd)+int(when=='盘后')
 for t,x in zip(T+['NVDA'],D+[nv]):
  cl=x.adj;op=x.open*x.adj/x.close
  ev.append([dd,n,when,val,cons,t,ds[j],100*(cl.iloc[j-1]/cl.iloc[j-6]-1),100*(op.iloc[j]/cl.iloc[j-1]-1),100*(cl.iloc[j]/op.iloc[j]-1),100*(cl.iloc[j]/cl.iloc[j-1]-1),100*(cl.iloc[j+4]/cl.iloc[j-1]-1),100*(cl.iloc[j+4]/op.iloc[j]-1)])
save(6,'事件',ev,'发布 事件 时间 实际 预期 标的 日 前五 隔夜 日内 当日 五日 开后')
save(3,'公告',[r for r in ev if r[1]!='英伟达' and r[5]!='NVDA'],'发布 事件 时间 实际 预期 标的 日 前五 隔夜 日内 当日 五日 开后')
tar=pd.concat([fred('DFEDTAR'),fred('DFEDTARU')]).sort_index().reindex(dates,method='ffill')
baa=align('BAA10Y');slope=align('T10Y2Y');dollar=align('DTWEXBGS');oil=align('DCOILWTICO');bal=align('WALCL').shift(2)
real=align('DFII10');bei=align('T10YIE');term=align('THREEFYTP10')
out=[];labels=[];curves=[];econ=[];paths=[]
diff=tar.diff(63);z=bond.diff(63)
for label,mask in [('加息',diff>0),('降息',diff<0),('平息',diff==0),('低于2',bond<2),('2至4',(bond>=2)&(bond<4)),('4以上',bond>=4),('美元升',dollar.pct_change(63)>.03),('油涨',oil.pct_change(63)>.2),('扩表',bal.pct_change(63)>.02),('利差扩大',baa.diff(63)>.5),('倒挂',(slope<0)&(slope.shift()>=0)),('转正',(slope>=0)&(slope.shift()<0)),('利率升',z>.5),('实际升',real.diff(63)>.5),('补偿升',bei.diff(63)>.5),('溢价升',term.diff(63)>.5)]:
 ids=neutral(mask&(np.arange(N)+63<N),63)
 for j in ids:paths.append([label,ds[j],ds[j+63],*[fw(x,63).iloc[j] for x in [S,Q]]])
 out.append([label,len(ids),*[fw(x,63).iloc[ids].median() for x in [S,Q]],*[pct(fw(x,63).iloc[ids]>0) for x in [S,Q]]])
for j in ix((tar.diff()<0)&(tar.shift().rolling(126).min()==tar.shift())):
 if j<126 or j+126>=N or tar.diff().iloc[j-125:j].min()<0:continue
 curves.append([ds[j],tar.iloc[j],*[fw(x,126).iloc[j] for x in [S,Q]],fred('USREC').loc[ds[j][:7]:ds[j+126][:7]].max()])
for j in mi[1:]-1:
 if j<63 or j+63>=N:continue
 labels.append([ds[j],tar.iat[j],bond.iat[j],real.iat[j],bei.iat[j],term.iat[j],bond.iat[j]-term.iat[j],z.iat[j],100*(S.iat[j]/S.iat[j-63]-1),100*(Q.iat[j]/Q.iat[j-63]-1),baa.iat[j],mdd(S.iloc[j:j+64].values),mdd(Q.iloc[j:j+64].values)])
ip=fred('IPMAN').pct_change(12);cpi=fred('CPIAUCSL').pct_change(12);orders=fred('DGORDER').pct_change(12);emp=fred('PAYEMS').pct_change(3);jobs=fred('UNRATE').diff(6)
for j in mi[1:]-1:
 if j+63>=N:continue
 m=(dates[j].to_period('M')-2).start_time
 econ.append([ds[j],str(m.date()),*[r.get(m,np.nan)*100 for r in [ip,cpi,orders,emp]],jobs.get(m,np.nan),fw(S,63).iat[j],fw(Q,63).iat[j]])
save(3,'环境',out,'环境 数 半导 纳指 半正 纳正')
save(3,'窗口',paths,'环境 起 止 半导 纳指')
save(3,'降息',curves,'起 上限 半导 纳指 衰退')
save(3,'利率',labels,'日 政策 名义 实际 补偿 溢价 路径 变动 半导 纳指 利差 半跌 纳跌')
save(3,'经济',econ,'日 对应 产量 通胀 订单 就业 失业 半导 纳指')

