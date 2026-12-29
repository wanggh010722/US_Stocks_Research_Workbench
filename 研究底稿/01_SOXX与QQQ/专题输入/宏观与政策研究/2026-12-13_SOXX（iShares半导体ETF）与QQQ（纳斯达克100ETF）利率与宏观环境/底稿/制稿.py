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
h('利率上行时，科技股一定下跌吗')
p('十年期美债收益率在63个交易日内上升超过0.5个百分点的26个样本中，此后63日半导体基金有16次上涨，纳指基金有15次上涨。利率的水平、变化原因与信用压力需要分别判断。下表按每一类条件首次满足后至少间隔63日再观察，保留完整窗口。')
a=get(3,'环境')
tb('表1　后续63日回报中位数与上涨比例，单位为%','环境 样本 半导回报 纳指回报 半导上涨 纳指上涨',a.iloc[[0,1,2,3,4,5,11,12,13,14,15]],[20,10,18,18,17,17])
p('加息、降息和平息按[联邦基金目标区间上限](https://fred.stlouisfed.org/series/DFEDTARU)或2008年以前的单一目标较63日前的净变化划分。分档按十年期收益率低于2%、2%至不足4%、4%及以上。转正指十年减两年从负转为非负。')
p('利率升、实际升、补偿升、溢价升均为63日升幅超过0.5个百分点。同组窗口不重复计收益日，不同组可能落在同一危机。'+market)
h('相同的名义利率，可以有不同的解释')
p('2023年7月末往前63日，[十年期收益率](https://fred.stlouisfed.org/series/DGS10)上升0.53个百分点，半导体和纳指基金同期反而上涨30.06%和19.11%。随后63日内最大回撤分别达到17.64%和10.30%。这两段表现可以同时成立。')
v=get(3,'利率')
tb('表2　利率上行且两只基金同涨的月末案例，单位为%','观察日 名义 实际 补偿 溢价 半导回报 纳指回报',v.query('变动>.5 and 半导>0 and 纳指>0').tail(5)[['日','名义','实际','补偿','溢价','半导','纳指']],[21,11,11,11,11,18,17])
p('第一种拆法把名义收益率分为[实际利率](https://fred.stlouisfed.org/series/DFII10)与[通胀补偿](https://fred.stlouisfed.org/series/T10YIE)。第二种从名义利率扣除[零息债期限溢价估计](https://fred.stlouisfed.org/series/THREEFYTP10)，余项近似未来短率路径。2023年7月末分别约为1.60%加2.37%，以及3.82%加0.15%。后者混用了票息与零息口径，两种分解不可相加。')
v=get(3,'降息')
tb('表3　此前约半年无降息后的首次下调，随后126日回报为%','目标变动日 目标% 半导体 纳指 期间有衰退',[[x.起,x.上限,x.半导,x.纳指,'是' if x.衰退 else '否'] for x in v.itertuples()])
p('以目标生效日为准，可能晚于发布日。按[美国衰退事后日期](https://fred.stlouisfed.org/series/USREC)分组，只有2007年这一例在窗口内进入衰退。其余不能仅凭后续没有衰退就判定当时属于预防式降息。')
h('信用收紧比单看债券利率更值得警惕')
tb('表4　美元、原油、资产负债表及信用环境，表头口径同表1','环境 样本 半导回报 纳指回报 半导上涨 纳指上涨',a.iloc[6:11],[20,10,18,18,17,17])
p('按63日内[广义美元](https://fred.stlouisfed.org/series/DTWEXBGS)涨逾3%、[西得州油价](https://fred.stlouisfed.org/series/DCOILWTICO)涨逾20%、[美联储资产](https://fred.stlouisfed.org/series/WALCL)增逾2%或[穆迪Baa级利差](https://fred.stlouisfed.org/series/BAA10Y)扩大超过0.5个百分点分别取样。资产数值滞后两交易日。倒挂看十年减两年首次转负。')
p('利差扩大后的半导体回报中位数为负。但只看月末利差是否达到2.5个百分点，随后63日最大回撤中位数为负11.60%，低于该利差时为负12.14%。利差水平本身没有稳定预警作用。美元和央行资产也不等于全球美元融资总量。')
g=get(3,'经济').dropna()
tb('表5　美国制造业产量与通胀分组，后续63日中位回报为%','产量同比 消费通胀 月数 半导体 纳指',[['正' if x else '非正','至少3%' if y else '不足3%',len(q),q.半导.median(),q.纳指.median()] for (x,y),q in g.groupby([g.产量>0,g.通胀>=3])])
p('按月末滞后两个月对齐[工业生产](https://fred.stlouisfed.org/series/IPMAN)、[耐用品订单](https://fred.stlouisfed.org/series/DGORDER)、[失业率](https://fred.stlouisfed.org/series/UNRATE)与[消费物价](https://fred.stlouisfed.org/series/CPIAUCSL)。订单同比下降的102个月后半导体中位回报为7.42%，失业率半年升至少0.5个百分点的38个月后为9.50%。坏数据也可能临近反弹。窗口重叠且为修订值，未取得全球采购经理指数首发历史。')
h('政策公布与交易回报怎样对齐')
q=get(3,'公告')
tb('表6　纽约公布日及收盘反应，基金回报为%','日期 事件 时间 实际 预期 半导体 纳指',[[d0,r.事件,r.时间,r.实际,r.预期,*y.当日.tolist()] for d0,y in q.groupby('发布') for r in [y.iloc[0]]],[20,11,12,13,13,16,15])
p('加息和降息列为百分点，消费物价为同比百分数，就业为当时公布的新增非农万人。政策预期暂无同一截止时点的完整可用记录，因此不计算政策意外。表中回报从前收盘到当日收盘，包含政策公布前的行情。')
p('2022年3月16日加息，纳指基金仍涨3.71%。2024年9月18日降息，纳指基金反跌0.43%。方向相反提示，政策动作不能单独决定一天涨跌。要判断收盘前资金对措辞的反应，需另取公布前后的分钟行情。')
p('政策时间见[美联储2022年3月声明](https://www.federalreserve.gov/newsevents/pressreleases/monetary20220316a.htm)、[2023年7月声明](https://www.federalreserve.gov/newsevents/pressreleases/monetary20230726a.htm)及[2024年9月声明](https://www.federalreserve.gov/newsevents/pressreleases/monetary20240918a.htm)。通胀预期取[2022年11月市场记录](https://think.ing.com/downloads/pdf/article/october-us-inflation-brings-some-cheer#page=1)与[2024年4月市场记录](https://www.coindesk.com/business/2024/04/10/us-cpi-comes-in-faster-than-hoped-rising-04-in-march)，非农取[2023年2月报道](https://apnews.com/article/f53c7dc42f996cfa96c80c9128de2831)与[2024年8月周报](https://lifetimeasset.com/wp-content/uploads/2024/08/CFN-WeeklyMarketUpdate-2024-08-05.pdf#page=2)。')
p('以上为可逐条核实的公告案例，不能替代全历史统计。对持有数月的风险判断，较有用的做法是同时记录实际利率和信用利差变化，并检查企业盈利能否吸收融资成本上升。')
end(3)
h('上涨的公司很多，趋势恢复的公司有多少')
p('12月11日半导体基金30家公司中有29家上涨，只有3家站上50日线。纳指基金100家公司中59家上涨，33家站上50日线。单日反弹覆盖范围很广，尚未使多数公司的中期趋势转正。')
a=get(4,'截面')
tb('表1　按12月10日持仓回看，均线栏为站上比例，单位为%','基金 日期 涨 跌 20日 50日 200日 年高 年低',[[x.基金,x.日[5:],x.涨,x.跌,x.上20,x.上50,x.上200,x.年高,x.年低] for x in a.itertuples()],[14,13,8,8,13,13,13,9,9])
p('用[贝莱德持仓](https://www.ishares.com/us/products/239705/ishares-semiconductor-etf/latest-holdings.csv)与[景顺持仓转录](https://www.frenzycap.com/quote/QQQ/holdings)匹配112只证券。按公司计数，谷歌母公司用无投票权类别代表。收盘价仅调整拆股，需满足完整均线或252日历史。200日及年度高低点可用公司分别为28家和98家。')
tb('表2　单日价格表现，等权与基金为%，相关性为60日均值','基金 日期 涨跌家数差 等权 基金 相关性',[[x.基金,x.日[5:],x.涨-x.跌,x.等权,x.基金收益,x.相关] for x in a.itertuples()])
p('纳指基金上涨1.26%，等权只涨0.74%。按前一交易日权重，贡献最大的五家公司合计约0.92个百分点。半导体公司的平均两两相关系数约0.78，纳指约0.20。前者即使多数公司同涨，仍可能共同承受一轮行业冲击。')
h('宽度恶化能提前识别回撤吗')
p('按当前名单回看2015年以来每个交易日，在有价格的公司中，站上50日线的比例不足30%记为弱。基金上涨而等权下跌记为背离。随后63日内以含起点的收盘财富峰谷跌幅达到10%为事件。')
g=get(4,'条件')
tb('表3　随后63日的风险，回撤和发生率为%','基金 状态 样本 发生率 回撤中位 最深回撤',g)
p('相关性在月末用过去60日完整的公司收益计算，至少0.50为高相关。两种基金的比较方向并不一致。累计涨跌线按上涨家数减下跌家数逐日累加，样本公司会随上市时间变化，因此只比较同日净家数。')
v=get(4,'检验')
tb('表4　2020年起留出检验，概率均方误差越小越好','基金 仅趋势 加入弱宽度 再加背离',[[t,*x.误差.map(lambda y:f'{y:.4f}')] for t,x in v.groupby('基金',sort=False)])
p('以2015年初至2019年9月训练，按基金是否站上200日线及表列条件分组。事件数加1、组内数量加2估计频率。后续1,683个起点中，半导体误差略降，纳指反而上升。名单含幸存者偏差，且权重公布晚于部分观察日，只能做事后检验。')
h('成交量和申赎是两笔不同的账')
p('基金份额在一级市场创设或赎回，投资者在交易所换手不一定改变总份额。以下只核对拆股后的相邻披露日，避免把拆股带来的份额增加误算成申购。')
tb('表5　半导体基金份额变动，份额为百万份，估算金额为百万美元','日期 份额 份额变化 估算单价 估算净额',[['12月9日','277.30','起点','135.80','起点'],['12月10日','276.20','−1.10','128.74','−141.61'],['12月11日','280.00','3.80','133.79','508.40']])
p('按[9日页面](https://www.ishares.com/us/products/239705/ishares-us-technology-etf)、[10日页面](https://www.ishares.com/us/products/overview-v3-ishares-fund-data?portfolioId=239705&seoSlug=ishares-semiconductor-etf)和[11日页面](https://www.ishares.com/us/products/239705/ishares-semiconductor-etf)核对。以份额差乘当日净值近似资金规模。10日没有核实同口径净值，单独以收盘价代理。实物申赎和披露时间差意味着该换算并非实收现金。11日约5,074万份二级市场成交量，也远高于净增380万份。')
p('纳指基金12月10日的[概览页](https://www.invesco.com/qqq-etf/en/about.html)与[产品报价页](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html)分别显示7.008亿和6.982亿份。口径尚未对齐，不按两个页面相减推算赎回。')
p('机构[13F季度申报](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f)通常可晚于季末45日。[空头持仓](https://www.finra.org/filing-reporting/regulatory-filing-systems/short-interest)也有独立结算与发布时间。缺长期份额、历史名单、融资和实际公开时间，尚不能验证净申购伴随下跌的频率或净流量的增量预测价值。')
end(4)
