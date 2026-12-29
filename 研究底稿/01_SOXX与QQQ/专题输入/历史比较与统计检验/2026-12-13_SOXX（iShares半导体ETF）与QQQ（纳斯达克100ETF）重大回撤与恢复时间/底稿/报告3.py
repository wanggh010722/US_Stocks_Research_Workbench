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
h('同样是市盈率，分母可能相差很大')
p('在能核实的资料里，没有两只基金覆盖二十多年的同口径逐日估值。本文先对照发行人披露，再用当时已经申报的公司盈利检验不同估值后的收益。最后反推，假定倍数回落，盈利需要增长多少才能守住现价。')
tb('表1　发行人披露与同日十年期美债，收益率单位为%','基金 估值日 市盈率 盈利收益率 美债 差额百分点',[[l,d,x,100/x,r,100/x-r] for l,d,x,r in [('半导体','2026-12-09',31.41,4.92),('标普500','2026-12-09',27.11,4.92),('半导体','2026-12-10',32.82,4.93),('纳指','2026-09-30',29.48,5.29)]],[16,22,13,18,12,19])
p('12月9日半导体基金比标普500基金贵约15.9%，按市盈率之比减1计算。次日市盈率已变为32.82倍。纳指基金9月末的数值不能直接与12月半导体基金比较。盈利收益率仅为倍数倒数，与债券收益率的差额未含盈利增长、再投资或信用风险，不能称作股权风险溢价。')
p('资料来自[贝莱德半导体基金](https://www.ishares.com/us/products/239705/ishares-semiconductor-etf)、[标普500基金](https://www.ishares.com/us/products/239726/ishares-core-sp-5)、[景顺9月末资料](https://www.invesco.com/content/dam/invesco/hk/en/pdf/factsheet/Invesco_QQQ_factsheet_EN.pdf)及[美债收益率](https://fred.stlouisfed.org/series/DGS10)。景顺按过去12个月盈利计算。未能逐项复核亏损股处理和跨发行人权重合成，不自行拼成长序列。')
h('低倍数买入，后来是否赚得更多')
p('公司样本按最近已报财年稀释每股收益计算静态倍数，价格用年报提交后首个交易日的收盘价。滚动估值需连续四季，远期估值还需要当日可见的一致预期。本次不以事后盈利替代预测。')
v=get(9,'估值')
tb('表2　个股累计回报中位数，括号内为完整样本数，单位为%','历史分位 1年 3年 5年 10年',[[l,*[f'{g[k].median():.1f}（{g[k].count()}）' for k in ['一','三','五','十']]] for l,(_,g) in zip(['不高于33','33至67','高于67'],v.groupby(pd.cut(v.分位,[-1,33,67,101])))],[18,19,20,21,22])
p(proxy+'谷歌母公司可用年份太少，实际进入分组的共八家。分位为过去有效倍数不高于本次的比例。按日历周年后首个交易日计算含分配收益，窗口交叠，十年组仅11个观测，不能由此断言高估值更好。')
tb('表3　美光年报后首日，每股数据为美元','日期 收盘价 已报每股盈利 市盈率',[[x.定价,x.价格,x.每股,x.倍数 if pd.notna(x.倍数) else '亏损'] for x in v[v.代码=='MU'].tail(5).itertuples()])
p('2022年美光仅6.63倍，下一财年每股亏5.34美元。2026年以五年每股盈利中位数7.59美元作正常化假设，989.04美元对应约130倍，远高于按当年盈利计算的13.31倍。周期利润能否维持对判断影响极大。财务数据取自[SEC年度申报](https://www.sec.gov/edgar/sec-api-documentation)。')
h('估值收缩时需要多少盈利增长')
p('将基期价格设为100，假设不分配，期末价格等于100乘盈利变化倍数，再乘期末市盈率与期初市盈率之比。分别使用表1两只基金各自最近一期倍数，不把两者当作同日市价。')
tb('表4　期末价格情景，基期为100','基金 期末倍数 盈利降20% 盈利不变 盈利增20% 盈利增40%',[[l,m,*[100*f*m/x for f in [.8,1,1.2,1.4]]] for l,x in [('半导体',32.82),('纳指',29.48)] for m in [20,25,30,35]])
p('若半导体基金从32.82倍降至25倍，盈利需累计增长31.28%才能抵消。若每年增长10%，约2.86年才能达到。纳指基金由29.48倍降至25倍需增长17.92%，按相同速度约1.73年。用所需增长倍数的对数除以1.10的对数计算。')
p('再作一个单独假设，盈利不变，投资者要求的盈利收益率随美债利率一比一上移1个百分点。半导体基金倍数降至约24.71倍，纳指基金降至约22.77倍。该假设固定了增长和其他风险补偿，不能用作实际利率预测。')
p('以最新年报后首日价格和当年稀释股数估算，苹果、微软的自由现金流收益率分别约为2.6%和2.0%。它们的报告期和股本口径不同，不能代替整个纳指基金。缺少历史一致预期、盈利修订和逐期现金流权重，未能识别修订相对估值的预测增量。')
end(9)
h('哪条规则能少亏，同时留住上涨')
p('半导体基金的50日均线高于200日线时持有，否则持有现金。按此规则，年化复利从12.57%升至13.69%，最大回撤从70.21%缩至43.44%。纳指基金的同一规则也减少回撤，年化复利却略低于持有。下文把降低风险和增加收益分别检验。')
a=get(10,'账户');g=base(a)
for t in T:
 if t=='QQQ':
  p('在单边10基点的压力下，半导体双均线账户年化仍有13.57%。延迟一个交易日成交时为13.70%，而现金不计息时降到13.00%。较少交易让成本影响有限，空仓期间能否获得利息影响更大。')
  h('纳指基金的同一规则能否复制优势')
  p('双均线在纳指基金上降低最大回撤约26个百分点，但年化复利比持有少约0.08个百分点。延迟一个交易日后，年化复利进一步降至10.86%。')
 tb(('表1　半导体基金' if t=='SOXX' else '表2　纳指基金')+'账户结果，收益与风险为%','规则 年化 波动 回撤 交易数 持有%',g[g.基金==t][['规则','年化','波动','回撤','交易','持有']],[22,15,15,16,15,17])
p('交易数按单向调仓笔数计。持有比例按收盘股票市值占比逐日平均，冷启动资金留在现金。表中指数信号仍交易基金。')
tb('表2附　收盘在20日线上方后的20日平均回报，2020年起','基金 上升期 样本 震荡期 样本 下降期 样本',[['SOXX','2.16%','57','−0.44%','6','0.72%','12'],['QQQ','1.35%','60','3.41%','6','2.61%','7']])
p('上升期要求收盘位于200日线上方且均线高于20日前，下降期两项相反，其他为震荡。同类观察至少间隔20日。趋势行情之外的样本小，纳指震荡期3.41%仅来自6段，也没有扣除进出成本。')
p('53种规则分别检查两只基金。先固定连续账户名单，均线不同周期、动量、反转与形态的其他变体只看方向，避免把偶然表现最好的变体当作已证实的策略。')
h('二十日线最怕频繁交易和延迟')
p(trade+'除复权及指数对照外，均按仅调整拆股的基金收盘生成信号。指数20分别取[费城半导体指数](https://finance.yahoo.com/quote/%5ESOX/history/)及[纳斯达克100指数](https://finance.yahoo.com/quote/%5ENDX/history/)，均以收盘高于20日均线持有。费城指数不等同于半导体基金历任基准。')
tb('表3　基金价格20日线年化复利，单位为%','基金 零成本 1基点 5基点 10基点 延迟一天 现金零息',[[t,*a[(a.基金==t)&(a.规则=='20日')].年化.to_numpy()[[1,0,2,3,4,5]]] for t in T])
p('即使把交易费用清零，20日线也没有追上持有。延迟一天会使半导体基金年化复利降至4.07%。相比之下，50日线与200日线的交叉只产生30次半导体交易和33次纳指交易。')
tb('表4　50日与200日交叉账户对比持有，年度回报为%','年份 半导体交叉 半导体持有 纳指交叉 纳指持有',[[y,*a1[['策略','持有']].to_numpy().ravel()] for y,a1 in get(10,'年份').query("规则=='50/200'").groupby('年')])
p('2026年仅计至12月11日。交叉规则避开部分2008和2022年跌幅，但2020和2023年恢复持仓偏迟。周DIF为12周与26周指数均线之差，取正时持有。它和交叉规则同时持有的信号日占至少一方持有日的89.5%和90.6%，两种信号多数时候在承担相同风险。')
h('留出期能否重复早期经验')
p('按趋势动量、反转形态、突破及跨期分组。用2001至2019年观察，2020年起单独核查，同一规则信号至少间隔20日。结果取次日开盘至第20日收盘的未扣费平均回报。方向检验没有把相邻信号拼成连续账户。')
v=get(10,'信号');v=v[(v.日数==20)]
tab=[]
for l in ['20日','50/200','40/180','60/220','周DIF','动量63','低位反转','上轨','放量跌','双底','头肩底','海龟','跨期']:
 row=[l]
 for t in T:
  x=v[(v.标的==t)&(v.规则==l)]
  row.extend([x.收益.iloc[0],x.收益.iloc[1],x.数.iloc[1]])
 tab.append(row)
tb('表5　20日回报为%，次数仅列留出期','规则 半导早期 半导留出 次数 纳指早期 纳指留出 次数',tab,[18,15,15,10,15,15,12])
p('留出期任意日对照均值为2.28%和1.46%。纳指头肩底仅一次，不足以评价。双底要求两段十日最低价相隔20日、差距小于3%，收盘突破前20日高点且高于近期低点5%。头肩底用中间低点低于两肩各5%、两肩差距小于4%且突破确认。')
p('斜率比较200日线和20日前。海龟简化为突破前20日最高收盘入场、跌破前10日最低收盘退出。跨期改用周DIF不再为正退出。其他形态仅用于方向核查，未按留出表现挑选账户。'+price)
end(10)
