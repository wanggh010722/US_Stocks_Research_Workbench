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
h('恐慌指数超过40后，买入还可能亏多少')
p('芝加哥期权交易所波动率指数（VIX）收盘从40以下升至40及以上，下一交易日开盘买入。共同期内按至少63个交易日间隔取11次。两只基金各有10次在252日后盈利，途中相对买价最深却分别跌了42.7%和32.2%。')
f=get(5,'上穿');g=f[f.指数=='恐慌']
tb('表1　触发后252个交易日内的最低收盘回报与期末回报，单位为%','触发日 半导最低 半导期末 纳指最低 纳指期末',[[l,*x[['本金低','年']].to_numpy().ravel()] for l,x in g.groupby('信号')],[24,19,19,19,19])
p('最低值从买入当日收盘开始计算，可以为正。首次收盘回本中位数两边均为第1天，最长为半导体89天、纳指14天。途中从浮盈峰值再跌的最大回撤达到56.8%和50.0%。危机可反复触发，年度窗口仍有重叠。')
p('改用纳斯达克100波动率指数（VXN），有10个完整信号，两只基金一年回报中位数分别为30.66%和27.76%，均低于VIX信号的38.18%和33.65%。'+market)
h('达到30入场、回到14退出的连续账户')
p('以收盘达到30为买入条件，持有至收盘不高于14。仓位没有变化时不重复买卖，末日按市值计。'+trade)
v=get(5,'账户')
tb('表2　连续账户，年化、波动、回撤及平均股票仓位为%','基金 信号 年化 波动 回撤 仓位 交易数',base(v)[['基金','指数','年化','波动','回撤','仓位','交易']])
tb('表3　恐慌指数规则年化复利，单位为%','基金 0基点 1基点 5基点 10基点 晚一天 零息',[[t,*x.年化.to_numpy()[[1,0,2,3,4,5]]] for t,x in v[v.指数=='恐慌'].groupby('基金',sort=False)])
p('相同开盘起点的买入持有，半导体基金年化12.57%，纳指基金11.93%。30至14规则在高波动时进场，发生系统性危机时仍会保持高仓位。交易次数少，单边成本提高到10基点影响有限，现金不计息反而使年化复利下降超过1个百分点。')
tb('表4　同日VIX分组，振幅与开盘跳空为中位数，单位为%','基金 条件 日数 振幅 绝对跳空',get(5,'成交')[['基金','状态','数','振幅','跳空']])
p('高压指VIX至少40，平常指低于20。日内高低差除以收盘价衡量振幅，跳空以开盘相对前收计算。两者是成交环境指标，不能当成买卖价差。日终压力分组也无法提前在当日开盘识别。')
h('指数波动率与基金期权相差多少')
p('12月11日收盘，[半导体基金](https://www.stocknear.com/etf/SOXX/options/volatility)与[纳指基金](https://www.stocknear.com/etf/QQQ/options/volatility)约30天平值隐含波动率分别为55.3%和27.8%。同页过去30天实现波动为91.5%和42.8%。纳指页图表显示27.9%，采用摘要并保留0.1个百分点差异。过去的高波动不能用来断言新合约便宜。')
q=get(5,'波动')
tb('表5　指数点数与随后21日基金年化波动率的比较','基金 指数 指数均值 实现均值 平均差 相关系数',q[['基金','指数','隐含','实现','差','相关']])
p('使用[VIX](https://fred.stlouisfed.org/series/VIXCLS)和[VXN](https://fred.stlouisfed.org/series/VXNCLS)各自对应大盘和纳指的约30个自然日风险预期，21个交易日近似一个月。表中差值不是基金自身期权风险溢价。共同期各有6,371个完整窗口。')
tb('表6　2020年起83段互不重叠的平均绝对预测误差，单位为百分点','基金 自身波动 加VIX 加VXN 两者同时',[[t,*x.绝对] for t,x in get(5,'增量').groupby('基金',sort=False)])
p('用2020年前数据做线性回归，解释随后21日的波动。起点变量为过去21日波动，逐项加入指数。VXN降低纳指预测误差，却扩大半导体误差。VIX高于三个月指数时，半导体随后波动均值42.11%，其他时候27.35%。')
p('12月11日[Cboe汇总](https://www.cboe.com/markets/us/options/market-statistics/)看跌看涨成交比0.92。偏度指数高于145时，半导体随后波动均值33.42%。季度末第三个周五的半导体绝对涨跌均值1.09%，全部可比日1.44%。缺历史逐档价格、同Delta合约及实际到期调整，不能推断可成交收益。')
end(5)
h('指引超预期，为什么股价仍会下跌')
p('英伟达两次给出高于市场预期的收入指引，次日股价一次涨24.37%，另一次跌6.38%。要解释这种分歧，需要把刚结束的季度、下一季度指引、交易前的涨幅和公告后第一个可成交价格分开。')
v=get(6,'事件');g=v[v.事件=='英伟达']
tb('表1　英伟达盘后公告，收入及下一季收入指引为十亿美元','日期 当季收入 当季预期 下季指引 指引预期 超出比例% ',[[x.发布,a,c,x.实际,x.预期,100*(x.实际/x.预期-1)] for x,a,c in zip(g[g.标的=='NVDA'].itertuples(),[5.93,7.19,30.04],[5.8,6.52,28.7])],[22,15,15,15,15,18])
tb('表2　公告后首个常规交易日，收盘相对公告前收盘，单位为%','交易日 英伟达 半导体基金 纳指基金',[[l,*x.当日.to_numpy()[[2,0,1]]] for l,x in g.groupby('日')])
p('2022年当季超预期，下季指引偏低，半导体基金仍涨0.78%。2023年指引比预期高约54%，2024年仅约2.3%。后者同时公布回购计划。预期差大小是可能解释，三次事件不足以估计因果关系。')
p('核查[2022年公告报道](https://www.investing.com/news/stock-market-news/nvidia-shares-up-3-on-revenue-beat-guidance-misses-expectations-432SI-2946192)、[2023年当季数据](https://www.marketbeat.com/earnings/reports/2023-5-24-nvidia-co-stock/)及[指引](https://finance.yahoo.com/news/nvidia-forecasts-second-quarter-revenue-202143887.html)、[2024年当季数据](https://www.inc.com/phil-rosen/nvidia-earnings-stock-market-ai-outlook-chips-tech-nasdaq-sp500.html)及[指引](https://www.investing.com/news/stock-market-news/nvidia-forecasts-thirdquarter-revenue-above-estimates-3591882)。预期采用当时报道的共识值，未取得完整逐笔修订记录。')
h('等到开盘才下单，能得到哪一段回报')
tb('表3　盘后指引的交易窗口，收益单位为%','公告日 标的 前五日 隔夜 日内 五日 开后五日',[[x.发布,{'NVDA':'英伟达','SOXX':'半导体','QQQ':'纳指'}[x.标的],x.前五,x.隔夜,x.日内,x.五日,x.开后] for x in g.itertuples()],[21,14,12,12,12,12,17])
p('隔夜为公告前收盘到下一开盘，日内为该开盘至收盘。五日从公告前收盘计，最后一列从下一开盘计至同一终点。2023年半导体基金五日上涨12.52%，若等开盘才买则是7.58%。英伟达开盘已经上涨26.15%，当天到收盘反而跌1.41%。')
p('2024年8月29日半导体基金高开0.53%，日内跌0.81%。投资者若只看收盘结果会错过开盘时曾有正反应的事实。2022年11月17日则恰好相反，半导体基金低开后上涨。收益分段需用倍数连乘，不能直接相加。')
p('报价取自[英伟达](https://finance.yahoo.com/quote/NVDA/history/)、[半导体基金](https://finance.yahoo.com/quote/SOXX/history/)及[纳指基金](https://finance.yahoo.com/quote/QQQ/history/)。均按美元复权行情测算，常规开盘价为可比观察点，不假设能按盘后第一笔价格成交。未扣点差和滑点。')
h('就业强于预期和通胀低于预期，市场反应不同')
q=v[(v.事件!='英伟达')&(v.标的!='NVDA')]
tb('表4　纽约时间8时30分公布，通胀为同比%，就业为万人，回报为%','日期 类型 公布 预期 半导收盘 纳指收盘 半导日内',[[l,x.事件,x.实际,x.预期,x.当日,y.当日,x.日内] for l,r in q[q.时间=='08:30'].groupby('发布') for x,y in [list(r.itertuples())]],[21,10,12,12,15,15,15])
p('2023年2月就业增加远超预期，两只基金却下跌。就业强劲可能提高利率预期。2024年8月就业低于预期，基金也下跌，市场还可能担忧增长。两种解释都需要配合利率和行业消息验证，不能从收盘价直接识别动机。')
tb('表5　纽约时间14时政策声明，当日与随后五日回报为%','公告日 动作 半导当日 纳指当日 半导五日 纳指五日',[[l,x.事件,x.当日,y.当日,x.五日,y.五日] for l,r in q[q.时间=='14:00'].groupby('发布') for x,y in [list(r.itertuples())]],[22,13,16,16,16,17])
p('政策声明在常规时段内发布，日线无法剥离14时之前的变动。政策行动只作描述，未凭事后评论补写政策预期。所有样本均为指定历史案例，不计算统一胜率。')
p('来源见[美联储会议记录](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)、[2022年通胀](https://think.ing.com/downloads/pdf/article/october-us-inflation-brings-some-cheer#page=1)、[2024年通胀](https://www.coindesk.com/business/2024/04/10/us-cpi-comes-in-faster-than-hoped-rising-04-in-march)、[2023年就业](https://apnews.com/article/f53c7dc42f996cfa96c80c9128de2831)及[2024年就业](https://lifetimeasset.com/wp-content/uploads/2024/08/CFN-WeeklyMarketUpdate-2024-08-05.pdf#page=2)。')
end(6)
