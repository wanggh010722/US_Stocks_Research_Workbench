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
h('同类基金能否代替原持仓')
p('纳指两只基金的差异，明显小于两只半导体基金之间的差异。下表从对照产品实际存续且双方有行情的首日计算，观察每日收益差的波动。随后分别检验月末、财报季和指数调整，判断这些差异能否转化为交易机会。')
g=get(1,'同类')
tb('表1　同日美元总回报比较，年化收益和差值波动单位为%','原基金 对照 起点 交易日 原年化 对照年化 差值波动',g[['基金','同类','起','日数','年化','同类年化','差波']],[13,12,21,12,13,14,15])
p(f'{link("SMH（范埃克半导体ETF）","soxq0")}跟踪美国上市半导体25指数，费率0.35%。{link("SOXQ（景顺费城半导体ETF）","soxq")}跟踪费城半导体指数，费率0.19%。SOXX现费率0.33%。成分筛选和头部权重有差异，表中的收益差不能全部归于费用。')
p(f'{link("QQQM（景顺纳指100ETF）","peer0")}与QQQ跟踪同一指数，当前费率分别为0.15%和0.18%。按1万美元静态本金，每年费用差约3美元。若买卖合计多付6个基点，约需两年才能抵消。成交成本为假设，缺同刻可成交深度。')
p('差值波动为两基金日回报差的样本标准差乘以252的平方根，不能替代各基金相对自身基准的跟踪误差。'+market)
h('月末与指数调整的收益能否重复')
p('2002至2025年，半导体基金平均最好的月份是11月，涨4.77%，纳指基金为7月，涨2.83%。每年内随机重排十二个月4,000次，以全体月份中偏离均值最大的绝对值比较，得到校正后的概率约0.24和0.65。历史最佳月份没有给出足够强的重复性证据。')
v=get(1,'日历')
tb('表2　自然季度及部分月份平均总回报，单位为%','基金 一季度 二季度 三季度 四季度 12月 财报首月',[[t,*v[(v.基金==t)&(v.类别=='季度')].均值.tolist(),v[(v.基金==t)&(v.组=='12')].均值.iloc[0],v[(v.基金==t)&(v.组=='True')].均值.iloc[0]] for t in T])
p('财报首月以1、4、7、10月代替，未逐家公司匹配财报。每月最后及次月首个交易日的日均回报分别为0.076%和0.070%，其余日期为0.066%和0.058%。两只基金都仅有12年边界日占优。若每月进出各付1基点，两天日均优势大致耗尽。')
f=get(1,'调整')
tb('表3　2024年12月指数调整，市场调整后累计异常收益为%','公司 方向 公告前五日 公告后五日 生效首日 生效起五日',[[l,'纳入' if j<3 else '剔除',x.前五,x.五日,y.当日,y.五日] for j,(l,x,y) in enumerate(zip(['帕兰提尔','微策略','艾克森','因美纳','超微电脑','莫德纳'],f.iloc[::2].itertuples(),f.iloc[1::2].itertuples()))],[18,12,18,18,16,18])
p(f'{link("纳斯达克公告","nas1")}发布于12月13日，公告后从16日计算，23日开盘前生效。用公告前第130至第11个交易日估计个股对纳指基金的截距和贝塔，逐日残差相加。三只纳入股生效首日残差全为负。只核实一轮，无法剥离同日财报、比特币波动与其他公司消息。')
end(1)
h('谁收到了现金，谁还在等投资回报')
p('把芯片卖给云厂商，供应商确认收入，客户通常把设备计入资产并在以后折旧。两笔金额不能相加当成新增需求。本文先比较回款和现金支出，再按同一天的持仓估算供货延后与云端回报不足对两只基金的不同影响。')
f=get(2,'经营')
tb('表1　最近申报财年，金额为十亿美元，回款按天估算','公司 财年末 收入 净利润 经营现金流 应收天数',f.groupby('代码',sort=False).tail(1)[['公司','财年','收入','净利','经营流','天数']],[19,20,14,14,18,15])
p('英伟达收入从1,305亿增加至2,159亿美元，期末应收从231亿增至385亿美元。应收天数由46.2天增至52.0天。美光同期对比由61.4天下降到53.4天。按首末平均应收净额除以全年营收乘365估算，收入高速增长会影响比值，不能据此认定客户拖欠。')
p(f'{link("微软2026年报","ai0")}显示，微软云毛利率降至66%。公司全年经营现金流1,829亿美元，购建固定资产支出1,159亿美元，自由现金流约670亿美元，低于上一财年的716亿。融资租赁负债从462亿升至666亿美元。租赁和现金购置的付款时点不同。')
p('财务口径来自[美国证监会年度申报](https://www.sec.gov/edgar/sec-api-documentation)。各公司财年不同，均为公司整体数字，无法单独识别人工智能投资回收期。')
h('芯片单价降低后，客户多买多少才能抵消')
p(f'{link("谷歌母公司2025年第四季度电话会","asic0")}披露，云收入177亿美元、营业利润53亿美元，利润率约30%。自研加速器与通用图形处理器并行部署。{link("博通披露","broad1")}的2026财年第三季度人工智能半导体收入167亿美元包括定制芯片和网络需求，客户自研仍会向外部设计和制造企业采购。')
p(f'{link("台积电年报","asic1")}显示先进封装需求上升。封装产能、良率、供电与应用采用率都会影响可售算力。{link("英伟达申报","gpu1")}披露，出口许可变化曾导致H20库存和采购义务计提45亿美元。计提损失与当期现金流出不能等同。未取得按客户区分的利用率、关税转嫁和实际交付量。')
tb('表2　假设情景，净利润为十亿美元，基金变化按资产基点计','情景 六家净利润变化 半导体基金 纳指基金',[[l,*x] for l,x in zip(['交付推迟20%','降价10%','降价且增量15%','云端回报不足'],get(2,'情景').groupby('情景',sort=False)[['变化','半导基点','纳指基点']].sum().to_numpy())],[28,29,22,21])
p('假设英伟达、美光、超微半导体分别有100亿、50亿、30亿美元收入受影响，单位变动成本为原价一半，税率20%。降价10%后每单位贡献从0.5降至0.4，销量要增加25%才能持平。末行另假设微软、谷歌母公司和亚马逊各少赚50亿美元，未和上游损失相加。')
p('将净利润变化除以最近财年稀释股数与12月10日股价之积，再按[半导体持仓](https://www.ishares.com/us/products/239705/ishares-semiconductor-etf/latest-holdings.csv)和[纳指持仓](https://www.frenzycap.com/quote/QQQ/holdings)加权，乘一万得到基点。谷歌两类股以同一价格近似。只估算六家对单位资产盈利的直接影响，不代表基金价格跌幅。')
end(2)
