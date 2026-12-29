exec(read(b(3)/'公共.py'))
import docx,subprocess,sys
def fname(i):return f'{i:02d} SOXX与QQQ'+names[i-3]+'.docx'
def fmt(x):
 if pd.isna(x):return '未满'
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
 c=dict(title=title(i),display_title='SOXX（iShares半导体ETF）与QQQ（纳斯达克100ETF）'.replace('与QQQ','与\nQQQ')+names[i-3],metadata=f'专题 {i:02d}　{typ(i)}　纽约收盘截至2026年12月11日　12月13日核查',blocks=B)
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
  if names[i-3] in x.text and 'SOXX' in x.text:
   for r in x.runs:r.font.size=Pt(17)
   x.paragraph_format.line_spacing=1.1
  if x.style.name=='Normal':x.paragraph_format.line_spacing=1.35
 for idx,table in enumerate(doc.tables):
  for edge in ['top','bottom']:
   table._tbl.tblPr.xpath('./w:tblCellMar/w:'+edge)[0].set(docx.oxml.ns.qn('w:w'),'26' if (i in (3,4,10,11,12) and idx<2) else '55')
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
h('半导体大幅领先后，还会继续领先吗')
p('过去63个交易日半导体基金相对纳指基金的财富比值上升至少10%，记为强势。此后60日平均多赚4.55个百分点。但按此前波动调整资金后只剩0.71个百分点，且优势集中在2020年以后。单日背离提供的信息更少。')
a=get(6,'状态');v=a[a.区间=='全期']
tb('表1　随后半导体回报减纳指回报的均值，单位为百分点','起始状态 5日 20日 60日 120日 250日',[[l,*v[v.情况==x].平均.tolist()] for x,l in zip(v.情况.unique(),['同涨','同跌','仅半导体涨','仅纳指涨','63日强势','63日弱势'])],[26,14,15,15,15,15])
p('弱势指比值下跌至少10%。单日状态取当日涨跌方向，零收益日不入四种方向组。表中以信号日收盘为起点衡量之后的表现，不代表能在知道信号后以该收盘价成交。')
tb('表2　强势后的60日检验，比例为%，收益差为百分点','起始区间 窗口数 胜率 均值 等波差 分段数 分段均值',[[label,x.数,x.胜率,x.平均,x.等波,x.分段数,x.分段] for label,x in zip(['全期','2001至09','2010至19','2020起'],a.query("情况=='强' and 期限==60").itertuples())],[19,13,13,13,14,13,15])
h('相对收益中有多少来自共同风险')
p('表2每个子期排除跨界窗口。分段列从首次出现信号起至少间隔60日再取下一次。早期和中期在去除重叠后连收益差的正负也会变化。'+market)
g=v[v.期限==60]
tb('表3　60日收益差的分布及调整，单位为百分点','状态 下十分位 中位 上十分位 等波差 市场调整 去极端年',g[['情况','P10','中位','P90','等波','市调','去极']],[21,14,12,14,12,14,13])
p('等波列用过去60个交易日的纳指波动除以半导体波动，调整半导体名义本金，余款及借款按零息。市场调整用两者日收益差相对[标普500基金](https://finance.yahoo.com/quote/SPY/history/)的60日贝塔扣除后续市场回报。去掉接触2003、2009、2023或2026年的窗口，强势组的均值接近零。这是事后敏感性检验。')
p('两只基金各从1美元开始，期末财富之比为1.145。最后63日比值下降10.72%。最近60个交易日，日收益相关系数0.949，限于纳指下跌日为0.926，半导体对纳指的贝塔为2.02，高于历史滚动中位数1.26。高贝塔能放大反弹，也会放大急跌。')
tb('表4　同期背景，资本支出为十亿美元，其余为%','财年标签 三家公司资本支出 相对财富变化 美国制造业同比',get(6,'同期').tail(5)[['年','投资','相对','制造']],[17,30,26,27])
p('按[年报](https://www.sec.gov/edgar/sec-api-documentation)汇总苹果、微软和谷歌母公司的购建固定资产支出，财年结束月不同，不能全部视为人工智能采购。2024和2025年资本支出均增加，相对收益却一负一正。[制造业产出](https://fred.stlouisfed.org/series/IPMAN)为美国12月修订值，缺全球实时序列，不能据此作因果或交易判断。')
end(6)
h('股价先于生产增速见底，但领先期不固定')
p('在三个事后划定的下行阶段中，半导体基金月末复权价格均先于美国半导体及电子元件生产同比增速触底。领先4至9个月。这个区间描述已发生的周期，不足以推定下一轮股价会提前几个月转向。')
g=get(7,'低点')
tb('表1　区间内月末股价最低月与同比增速最低月','年份 股价 行业生产 领先月数 增速% 制造业',[[l,x.股价[:7],x.生产[:7],n,x.增速,x.制造[:7]] for x,l,n in zip(g.itertuples(),['2007至09','2018至19','2021至23'],[4,9,9])],[19,17,17,15,15,17])
p('2019年的最低增速仍略高于零，说明增速放缓不等于绝对产量收缩。2021至2023年，美国制造业同比最低点还早于半导体股价。换用整个制造业判断芯片行业底部，顺序可能相反。')
p('对照全球销售，[行业协会](https://www.semiconductors.org/global-semiconductor-sales-decrease-8-2-in-2023-market-rebounds-late-in-year/)报告2023年销售额下降8.2%。2024年最初公布为6,276亿美元，后被修订为6,305亿美元。[2025年销售](https://www.semiconductors.org/global-annual-semiconductor-sales-increase-25-6-to-791-7-billion-in-2025/)达到7,917亿美元，按修订基数增长25.6%。')
p('采用[基金月末价](https://finance.yahoo.com/quote/SOXX/history/)、[美国行业产出](https://fred.stlouisfed.org/series/IPG3344S)与[制造业产出](https://fred.stlouisfed.org/series/IPMAN)。低点日期是经济活动发生月，统计序列使用最新修订版，缺完整首次发布档案。')
h('存储、设备和模拟芯片处于不同阶段')
g=get(7,'财年')
tb('表2　各公司截至核查日已申报的最近财年，金额为十亿美元','公司 财年末 营收 同比% 毛利率% 存货天数',[[x.公司,x.期末,x.收入,x.增速,x.毛率,x.天数] for x in g.groupby('代码').tail(1).itertuples()],[22,20,14,14,15,15])
p('美光代表存储，英伟达和超微半导体代表设计，英特尔兼有制造，德州仪器以模拟业务为主，应用材料提供设备。各公司还有其他业务，表内公司整体收入不能直接相加估计芯片需求。存货天数按期初期末平均库存除以当年销售成本乘365，不同生产方式下不宜简单排名。')
tb('表3　美光的现金流与存货，金额为十亿美元','年报提交日 毛利率% 存货天数 净利润 资本支出 自由现金流',g[g.代码=='MU'].tail(5)[['披露','毛率','天数','利润','投资','自由']],[21,15,15,15,16,18])
p('2024财年美光已转盈，但存货天数仍在162天附近，自由现金流仅约1.2亿美元。到2026财年，利润、现金流和周转才同时显著改善。'+sec)
p('按12月10日的[持仓表](https://www.ishares.com/us/products/239705/ishares-semiconductor-etf/latest-holdings.csv)，美光和爱思开海力士合计约10.8%。两家公司当期利润不能直接代表全基金历史盈利。')
h('如何判断最新一轮扩张')
p('2026年12月4日，[半导体行业协会](https://www.semiconductors.org/global-semiconductor-sales-increase-5-9-month-to-month-in-october/)披露10月全球销售1,827亿美元，环比增长5.9%，同比增长149.9%。这是三个月移动平均的名义销售额。同期美国相关行业产量同比增长13.50%，地域、价格和产品构成都不同，差额不能直接当成存储芯片涨价幅度。')
v=get(7,'生产').dropna(subset=['行业同比']).tail(6)
tb('表4　美国近期月度数据，增速和利用率为%','月份 生产同比 产能利用率 行业出厂价指数 制造业同比',[[x[0][:7],x[6],x[2],x[3],x[7]] for x in v.to_numpy()],[17,19,20,25,19])
p('表中[利用率](https://fred.stlouisfed.org/series/CAPUTLG3344S)覆盖半导体及其他电子元件，[出厂价指数](https://fred.stlouisfed.org/series/PCU334413334413)覆盖半导体及相关器件，保留发布序列的指数点。它不能替代特定容量和规格的DRAM、NAND合约价格。')
p('[国际半导体产业协会](https://www.semi.org/en/SEMI-Reports-Global-Semiconductor-Equipment-Billings-Reached-135-Billion-in-2025)披露2025年全球设备销售约1,350亿美元，同比增长15%。销售确认发生在订单之后，不能用这项数字证明新订单领先股价。[美光业绩公告](https://investors.micron.com/news/press-release/2026/Micron-Technology-Inc--Reports-Record-Fiscal-Fourth-Quarter-and-Full-Year-2026-Results/default.aspx)对下一财季收入的指引是615亿上下15亿美元，仍需核对实际交付、价格和回款。')
p('目前证据支持部分周期股价早于产出增速见底。缺连续设备订单、分产品价格、终端库存和历史盈利预期，尚不能排列估值、盈利修订与全行业利润的完整先后顺序。')
end(7)
h('经营增长很重要，能解释多少基金回报')
p('从1999年3月10日至本期末，纳指基金含分配财富约为起点的14.90倍。无法直接把这个倍数分给收入、利润率和估值。指数历次换股和权重调整会改变每股盈利的构成。下面先看同一时期的指数证据，再把公司层面的增长逐项拆开。')
p('[纳斯达克的二十年比较](https://indexes.nasdaq.com/docs/NDX%20Extended%20Presentation.pdf#page=6)显示，2005至2025年纳斯达克100指数加权每股收入、每股利润和自由现金流累计增幅均高于标普500。按原图表述，每股盈利增长约13倍，标普不到3倍。该区间与基金全期不同，不能拿两个倍数相除反推估值。')
g=get(8,'分解')
tb('表1　年报披露后首个交易日定价，贡献单位为对数百分点','公司 起年 止年 收入 净利率 股数 估值 总回报',[[l,x.开始[:4],x.结束[:4],x.收入,x.净率,x.股本,x.倍数,x.总计] for l,x in zip(['苹果','亚马逊','谷歌母公司','微软'],g.itertuples())],[18,10,10,12,13,11,13,13])
p('股价等于收入乘以净利率，除以稀释股数，再乘以市盈率。取各项期末与期初比值的自然对数乘100，股数项取反。表内总回报还含分配与每股盈利取整残差。亚马逊起点利润率低，经营改善大幅抵消了倍数压缩。谷歌母公司能匹配股数的区间较短。')
p('公司与基金均取[美元行情](https://finance.yahoo.com/quote/QQQ/history/)，按年报可配对区间测算。'+sec)
h('苹果和微软的回报来源不同')
p('苹果从2015年10月29日至2025年11月3日，净利率、收入和股本变化合计贡献约117.6个对数百分点，估值扩张另贡献101.5。微软从2015年8月3日至2025年7月31日，经营和股本三项合计约222.2，估值仅贡献21.2。分配再投资分别贡献10.7和14.3，取整残差分别约负0.1和负0.2。')
g=get(8,'财年')
tb('表2　资本支出及股东回报，金额为十亿美元','公司 财年 净利率% 资本支出 自由现金流 回购 股份支付',[[x.公司,x.期末[:4],x.净率,x.投资,x.自由,x.回购,x.股酬] for x in g[g.代码.isin(['AAPL','MSFT','GOOG'])].groupby('公司').tail(3).itertuples()],[19,11,14,14,16,12,14])
p('微软2024至2026财年净利润从881亿增至1,337亿美元，但资本支出从445亿升至1,159亿美元，自由现金流从741亿降至670亿美元。若云业务收入增长不能覆盖新增投资，净利润增速会高估可分配现金的改善。苹果回购支出高于股份支付，真实股本效应仍要看股数，不能将两种会计金额相减当成净回购。')
p('[谷歌母公司2023年报](https://www.sec.gov/Archives/edgar/data/1652044/000130817924000614/lgoog2023_ars.pdf#page=42)披露，延长服务器等使用寿命减少折旧39亿美元，增加净利润30亿美元。折旧年限改变了费用确认时间，未减少购置时的现金支出。')
h('把公司结论放回纳指基金')
co=pd.read_csv(old/'公司暴露.csv').nlargest(10,'0')
tb('表3　2026年12月10日公司权重及本次年报覆盖','公司 权重% 主要业务 样本情况',[[l,x,m,'已分解' if i in [0,1,2,4] else '未分解'] for i,(l,x,m) in enumerate(zip(['苹果','微软','谷歌母公司','英伟达','亚马逊','美光','元平台','超微半导体','特斯拉','沃尔玛'],co['0'],['硬件与服务','软件与云','广告与云','芯片设计','电商与云','存储','广告','芯片设计','汽车','零售']))],[24,18,31,27])
p('四家样本在[当日组合](https://www.frenzycap.com/quote/QQQ/holdings)中合计约24.91%。同一公司的不同投票权类别合并，权重只表示当前覆盖率。硬件更新、广告需求和云计算的资本支出约束各不相同。沃尔玛等非科技企业也可能改变基金的下行表现。')
p('谷歌母公司的可比区间为2025年2月6日至2026年2月6日，亚马逊为2016年2月1日至2026年2月9日。四家公司均以财年标签2015至2025内可配对的首末年报为边界，不按现有权重回填。')
p('有证据说明经营增长是长期回报的重要来源，但还不能给出全基金百分比。要识别龙头更替、非科技公司防御作用与调仓收益，需要每期初权重、退市和并购处理、分行业盈利与交易记录。用今天的赢家重建历史会漏掉退出样本。')
end(8)
