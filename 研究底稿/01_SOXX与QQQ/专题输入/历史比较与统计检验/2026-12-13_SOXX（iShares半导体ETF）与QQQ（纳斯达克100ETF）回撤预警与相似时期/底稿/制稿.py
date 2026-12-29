exec(read(b(1)/'公共.py'))
import docx,subprocess,sys
def fname(i):return f'T{i} SOXX与QQQ'+tn[i-1]+'.docx'
def fmt(x):
 if pd.isna(x):return '暂无'
 if isinstance(x,(float,np.floating)):return f'{x:.2f}' if abs(x)>=.005 else '0.00'
 return str(x)
def p(x):B.append(dict(type='paragraph',text=x))
def h(x):B.append(dict(type='heading',level=1,text=x))
def tb(c,head,r,w=None):
 if isinstance(r,pd.DataFrame):r=r.to_numpy(dtype=object).tolist()
 a=[[fmt(y) for y in x] for x in r];cols=head.split();assert all(len(x)==len(cols) for x in a),(c,a[:1])
 B.append(dict(type='table',title=c,headers=cols,rows=a,widths=w or [1]*len(cols)))
def base(v):return v[(v.成本==1)&(v.延迟==0)&(v.零息==0)]
def end(i):
 d=folder(i);f=d/'报告'/fname(i)
 c=dict(title=title(i),display_title='SOXX（iShares半导体ETF）与QQQ（纳斯达克100ETF）'.replace('与QQQ','与\nQQQ')+tn[i-1],metadata=f'专题 T{i}　{typ(i)}　纽约收盘截至2026年12月11日　12月13日核查',blocks=B)
 put(b(i)/'正文结构.json',json.dumps(c,ensure_ascii=False,indent=1))
 put(b(i)/'正文.md','# '+title(i)+'\n'+c['metadata']+'\n\n'+'\n\n'.join(('## ' if x['type']=='heading' else '')+x['text'] if 'text' in x else x['title']+'\n\n'+'\n'.join('| '+' | '.join(r)+' |' for r in [x['headers'],['---']*len(x['headers']),*x['rows']]) for x in B))
 subprocess.run([sys.executable,'-B','-X','utf8','模板/狂狮怒罡研报/生成研报.py','--root',str(b(i)),'--content',str(b(i)/'正文结构.json'),'--output',str(f)],check=True,stdout=subprocess.DEVNULL)
 doc=docx.Document(f);n=0
 for x in doc.paragraphs:
  if x.style.name=='Heading 1':
   if n:x.paragraph_format.page_break_before=True
   n+=1
 from docx.shared import Pt
 for x in doc.paragraphs:
  if tn[i-1] in x.text and 'SOXX' in x.text:
   for r in x.runs:r.font.size=Pt(17)
   x.paragraph_format.line_spacing=1.1
  if x.style.name=='Normal':x.paragraph_format.line_spacing=1.35
 for idx,table in enumerate(doc.tables):
  for edge in ['top','bottom']:
   table._tbl.tblPr.xpath('./w:tblCellMar/w:'+edge)[0].set(docx.oxml.ns.qn('w:w'),'26' if (i in range(1,9) and idx<2) else '55')
  for row in table.rows:
   for cell in row.cells:
    for x in cell.paragraphs:
     x.paragraph_format.line_spacing=1.05
 doc.save(f);print(i,n,len(doc.tables))
 B.clear()
B=[]
market='共同样本为2001年7月13日至2026年12月11日，含6,392个交易日。采用雅虎财经[半导体基金](https://finance.yahoo.com/quote/SOXX/history/)及[纳指基金](https://finance.yahoo.com/quote/QQQ/history/)美元分配再投资行情。'
trade='共同期从2001年7月13日开盘起。收盘信号在下一交易日开盘成交，单边按成交额收1基点，计分配再投资，不计个人税费。闲置资金按上个交易日[美国三个月期国债收益率](https://fred.stlouisfed.org/series/DGS3MO)和实际日数除以365估息，实际可得利率可能更低。'
price='价格来自雅虎财经[半导体基金](https://finance.yahoo.com/quote/SOXX/history/)与[纳指基金](https://finance.yahoo.com/quote/QQQ/history/)。年化复利按实际天数和365.25天折年，波动按252日折年，回撤按每日收盘财富相对历次最高值计算。'
sec='[美国证监会财报数据库](https://www.sec.gov/edgar/sec-api-documentation)中以财年结束后180天内提交的10-K为准，按财年而非自然年对齐。自由现金流按经营现金流减购建固定资产现金支出计算。'
proxy='估值代理取美光、英特尔、英伟达、德州仪器、应用材料一组，苹果、微软、谷歌母公司、亚马逊一组。按年报提交后首个交易日收盘价除以拆股调整后的稀释每股收益，与此前至少五个正盈利年度的倍数相比。每组至少两家，取历史分位中位数。固定样本有事后选择偏差，无法替代基金历史估值。'

u={"peer0":"https://www.invesco.com/us/en/financial-products/etfs/invesco-nasdaq-100-etf.html","peer3":"https://www.vaneck.com/us/en/latam/investments/semiconductor-etf-smh/overview/","soxq0":"https://www.vaneck.com/us/en/investments/semiconductor-etf-smh","asic0":"https://abc.xyz/investor/events/event-details/2026/2025-Q4-Earnings-Call-2026-Dr_C033hS6/default.aspx?categoryid=2849219","asic1":"https://investor.tsmc.com/sites/ir/annual-report/2025/2025%20Annual%20Report_E.pdf#page=54","nas1":"https://ir.nasdaq.com/node/108396/pdf#page=1","nv7":"https://www.investing.com/news/stock-market-news/nvidia-forecasts-thirdquarter-revenue-above-estimates-3591882","nv8":"https://www.livemint.com/news/nvidia-forecasts-third-quarter-revenue-in-line-with-market-shares-fall/amp-11724877859942.html","nv9":"https://finance.yahoo.com/news/nvidia-forecasts-second-quarter-revenue-202143887.html","jobs9":"https://lifetimeasset.com/wp-content/uploads/2024/08/CFN-WeeklyMarketUpdate-2024-08-05.pdf#page=2","cpi14":"https://www.coindesk.com/business/2024/04/10/us-cpi-comes-in-faster-than-hoped-rising-04-in-march","cpi16":"https://think.ing.com/downloads/pdf/article/october-us-inflation-brings-some-cheer#page=1","ai0":"https://www.microsoft.com/investor/reports/ar26/","gpu1":"https://www.sec.gov/Archives/edgar/data/1045810/000104581026000075/nvda-20260726.htm?ftag=MSFd61514f","broad1":"https://investors.broadcom.com/news-releases/news-release-details/broadcom-inc-announces-third-quarter-fiscal-year-2026-financial","opts2":"https://cdn.cboe.com/api/global/us_indices/governance/VIX_Methodology.pdf#page=6","flow20":"https://www.ishares.com/us/products/239705/ishares-us-technology-etf","flow21":"https://www.ishares.com/us/products/overview-v3-ishares-fund-data?portfolioId=239705&seoSlug=ishares-semiconductor-etf","soxq":"https://www.invesco.com/us-rest/contentdetail?contentId=336a7929-1799-4793-9553-b1143fa1492e#page=1"}
def link(label,k):return '['+label+']('+u[k]+')'
h('预警没有响，仍然可能出现两成回撤')
p('2020年起共有80个可观察随后63个交易日的月末起点。半导体基金有20次从窗口内高点跌去至少20%，纳指基金有7次。以相似样本中至少30%发生回撤为预警线，联合模型两边都没有发出一次两成回撤预警。')
f=get(7,'检验');g=f[f.模型=='联合']
tb('表1　未来63日的不同跌幅，预测与实际频率单位为%','基金 跌幅档 预测均值 实际频率 命中 误报 漏报',g[g.窗==63][['基金','阈','预测率','实际率','命中','误报','漏报']])
p('降低所预测的回撤幅度，会得到另一种错误。半导体基金一成回撤共54次，模型全部报出，同时另报错25次。80个起点中79个都在预警。若每次都退出，误报窗口的期末基金回报平均为正19.0%。这只衡量错失上涨，不是连续交易账户收益。')
p('每月末用含分配收盘财富为起点，向后寻找任一高点到其后低点的最大跌幅。即使期末上涨，途中仍可能达到回撤线。21、63和126个交易日分别近似一个、三个和六个月。只用已结束窗口。'+market)
h('相似时期比无条件频率更准确吗')
p('从2003年起选取月末数据。训练窗口的终点必须早于2020年，测试起点从2020年开始。各变量按训练均值和标准差处理，在训练段内找欧氏距离最近的24个月末，以达到回撤条件的比例预测。训练集固定，未用测试结果改选阈值。')
v=f[f.阈==20]
tb('表2　预测两成回撤的概率均方误差，越低越好','基金 日数 起点 无条件 价格 加波动 联合 分段数',[[t,h0,int(q.数.iloc[0]),*[f'{a:.3f}' for a in q.误差],int(q.分段.iloc[0])] for (t,h0),q in v.groupby(['基金','窗'],sort=False)],[13,10,10,14,13,14,13,13])
p('无条件组使用训练段总体发生率。价格组看相对历史高点的回撤、63日动量和21日实现波动。波动组再加[VIX](https://fred.stlouisfed.org/series/VIXCLS)与[VXN](https://fred.stlouisfed.org/series/VXNCLS)。联合组还纳入滞后两个交易日的[Baa信用利差](https://fred.stlouisfed.org/series/BAA10Y)与[十年美债收益率](https://fred.stlouisfed.org/series/DGS10)63日变化。未输入事后成分股名单和修订后的工业产量。')
p('误差为预测概率与实际0或1之差的平方再取平均。半导体基金63日联合误差0.199，低于无条件的0.215。按不重叠窗口取24段，分别为0.247和0.249，差距缩小。纳指同口径分段误差0.085，高于无条件的0.079。')
p('756日窗口虽然有47个月末起点，但只有两段互不重叠的路径，且两只基金47次都出现过两成回撤。常数预测也可能看似准确，无法证明模型能识别危机。')
h('漏报发生在哪里，误报又错过了什么')
tb('表3　联合模型的半年检验，每只基金77个起点','基金 回撤档 实际次数 命中 误报 漏报 平均估计%',g[g.窗==126][['基金','阈','实际','命中','误报','漏报','预测率']])
p('2026年8月31日，半导体基金的63日两成回撤估计仅12.5%。第43个交易日已经碰线，随后整个窗口最大回撤37.20%。2020年1月31日估计仅4.17%，到5月1日窗口内实际回撤34.25%。少数极端事件容易被相似月份的平均值掩盖。')
p('相反，2025年11月28日半导体基金半年两成回撤估计为33.33%，超过预警线。随后126日最大回撤只有15.77%，期末却上涨104.31%。半年两成回撤的24次命中，触发提前量中位数为59.5个交易日，另有29次误报。')
z=get(7,'校准').query("模型=='联合' and 窗==63 and 阈==10")
tb('表4　63日一成回撤校准，按预报概率分组，单位为%','基金 概率区间 样本 平均预报 实际频率',[[x.基金,{0:'不足10',.1:'10至不足30',.3:'30至不足50',.5:'至少50'}[x.下限],x.数,x.估,x.实] for x in z.itertuples()],[16,27,13,22,22])
p('纳指的10%至不足30%组实际发生率35.71%。误差不仅体现在方向，还体现在概率偏低。短期可以用这些结果检查风险假设，不能把未报警当作降低风险准备的理由。')
end(7)
h('首期判断及其有效期')
p('以北京时间2026年12月13日可见的信息登记，纽约最后收盘为12月11日。首期判断是，未来63个交易日内，半导体基金出现一成回撤的风险高于纳指基金。但对两成以上回撤，历史检验显示两者都有严重漏报，不能由低频率判断为安全。')
v=get(8,'首期待复盘');g=v[v.模型=='联合']
tb('表1　相似样本中达到各档回撤的比例，单位为%','基金 交易日 预计到期 10%回撤 20%回撤 30%回撤',[[t,d0,x.预计到期.iloc[0],*x.概率] for (t,d0),x in g.groupby(['基金','窗'],sort=False)],[14,13,22,17,17,17])
p('各栏是24个历史相似月末的样本频率，阈值为30%。半导体基金三个期限的一成回撤触发预警，纳指基金只有126日的一成回撤触发。其余均未触发。零表示未在24个相似窗口观察到，不排除实际发生。')
p('预计到期日按[纽约证券交易所休市日历](https://www.nyse.com/markets/hours-calendars)计算，临时停市时以实际交易日序号为准。起点不计天数。三个期限均未到期，原始概率、阈值和参考收盘价已经登记，未来另列实际结果。')
p('本期登记日为周末，使用周五收盘。训练和检验用月末，周中或月中观测与训练频率不同。回撤从观察起点重新计算，不把已发生的亏损并入新窗口。')
h('登记时可以看到哪些信息')
tb('表2　12月11日的观察值，价格为美元，其余为%','基金 基期收盘 距历史高点 63日动量 21日年化波动',[[t,D[k].close.iat[-1],*[100*x for x in get(7,t+'指标').iloc[-1,1:4]]] for k,t in enumerate(T)])
p('半导体基金已经比历史最高财富低约38.70%，纳指基金低约15.68%。当天VIX为23.25，VXN为31.02。按留出检验口径，使用滞后两日的Baa信用利差1.57个百分点及十年期利率63日变化负0.03个百分点。')
p('参考行情取自[半导体基金](https://finance.yahoo.com/quote/SOXX/history/)、[纳指基金](https://finance.yahoo.com/quote/QQQ/history/)、[波动率指数](https://finance.yahoo.com/quote/%5EVIX/history/)、[信用利差](https://fred.stlouisfed.org/series/BAA10Y)与[美债利率](https://fred.stlouisfed.org/series/DGS10)。相似窗口只在2003至2019年已结束的样本中选取。')
tb('表3　63日最相似的三个历史起点，收益与回撤为%','基金 历史月末 最大跌幅 期末回报',get(7,'邻居').query('窗==63').groupby('基金',sort=False).head(3)[['基金','日期','回撤','收益']])
p('半导体基金24个相似起点的63日累计回报中位数为8.43%，最低负32.75%。纳指分别为5.49%和负30.05%。这些历史回报不是本轮收益目标。相似月份可以来自同一次下跌，能代表的独立经济情景更少。')
h('到期时怎样判断这次预警是否有效')
tb('表4　预先登记的两成回撤比较基准，单位为%','基金 交易日 训练总体 价格模型 加波动 联合模型',[[t,d0,*x.概率] for (t,d0),x in v[v.阈==20].groupby(['基金','窗'],sort=False)])
p('到期用同一组复权收盘价，逐日计算相对窗口内前高的最大损失，另算从起点出发的最低回报。复权供应商如因分红或拆股重标，重新取同一版本的起点和终点，核对原始收盘，不能拿两个版本直接相除。')
p('每个期限分别记录含分配总收益、半导体减纳指的收益差、最深本金亏损、峰谷回撤和首次触发日。回撤达到对应阈值记1，未达到记0。将事前概率与实际值之差平方，与表4同一档的三种对照比较。未到期不提前记为成功。')
p('63日内若只有纳指触及一成回撤，方向与本期判断相反。若两者同时达到或同时未达到，只能比较各自误差，单次不能确认风险排序。若半导体单独达到，方向相符，仍需后续多期检验。')
p('如遇基准重大调整、长期停牌或价格断档，原判断保留，标出不可比区间和原因。定期调仓、财报意外和政策冲击仍属于真实风险，不能据此删除失败记录。首期只登记，不将历史检验写作已发生的前瞻成绩。')
end(8)
