import React,{useState as use,useEffect} from 'react'
import {send} from './desk'
export const labs={data:'数据与时效',recalc:'文章复算',strategy:'策略实验',review:'历史判断复盘'}
export function Grid({head,rows}){
 return <div className="wide"><table><thead><tr>{head.split(' ').map((t,i)=><th key={i}>{t}</th>)}</tr></thead><tbody>{rows.map((row,i)=><tr key={i}>{row.map((cell,j)=><td key={j}>{cell}</td>)}</tr>)}</tbody></table></div>
}
const pct=x=>x.toFixed(2)+'%'
function Curve({list}){
 const top=Math.max(...list.flatMap(x=>x.curve))*1.03
 return <section><p>样本外净值　<b style={{color:'#b28a44'}}>均线</b>　<b style={{color:'#46998b'}}>持有</b>　·　起点 1，最高刻度 {top.toFixed(2)}</p>
 <svg viewBox="0 0 800 195" width="100%" aria-label="样本外净值比较">{[0,1,2,3,4].map(k=><path key={k} d={'M0 '+(190-46*k)+'H800'} stroke="var(--line)"/>)}{list.map((x,i)=><polyline key={i} points={x.curve.map((c,j)=>4*j+','+(190-c/top*184)).join(' ')} stroke={i?'#46998b':'#b28a44'} strokeWidth="2" fill="none"/>)}</svg>
 <div className="labbar"><small>{list[0].base}</small><small>{list[0].end}</small></div></section>
}
function Experiment({history,reload,report}){
 const [v,set]=use({symbol:'SOXX',start:'2005-01-01',split:'2018-01-01',end:'2026-12-11',window:120,fee:5}),[run,view]=use(null),[busy,wait]=use(false)
 const row=run||history[0]
 async function start(){
   wait(true);try{view(await send('data-run',v));reload()}catch(e){report(e.message)}finally{wait(false)}
 }
 return <>
 <div className="panel form">
 <h2>日线均线择时</h2><p>收盘复权价高于含当天的均线，下一交易日收盘持有，反之空仓。分界日归入样本外收益。两段独立从现金起算，使用此前交易日预热，期末平仓。买入持有按相同单边费率计算。</p>
 <div className="line"><label>基金<select value={v.symbol} onChange={e=>set({...v,symbol:e.target.value})}><option value="SOXX">SOXX（iShares半导体ETF）</option><option value="QQQ">QQQ（纳斯达克100ETF）</option></select></label>
 {Object.entries({start:'收益起日',split:'分界日',end:'结束日'}).map(([k,t])=><label key={k}>{t}<input type="date" value={v[k]} onChange={e=>set({...v,[k]:e.target.value})}/></label>)}</div>
 <div className="line">{Object.entries({window:'均线交易日数',fee:'单边成本（基点）'}).map(([k,t])=><label key={k}>{t}<input type="number" value={v[k]} onChange={e=>set({...v,[k]:e.target.value})}/></label>)}
 <button className="solid" disabled={busy} onClick={start}>{busy?'计算中…':'运行并保存'}</button></div>
 <small>参数仅供演示。252 日年化，空仓利率为零，未计税。每段至少 63 日。复看样本外结果后调参会削弱独立性。</small>
 </div>
 {row&&<div className="panel form"><h2>{row.params.symbol} · {row.params.window} 日 · 单边 {row.params.fee} 基点</h2>
 <small>{row.created}　{row.params.start} 至 {row.params.end}　分界 {row.params.split}</small>
 {row.error?<p role="alert">未完成，已留存参数。{row.error}</p>:<>
 <Curve list={row.result.filter(x=>x.label==='样本外').slice(0,2)}/>
 <Grid head="区间 均线 成本bp 天数 单边次数 在场 总收益 年化收益 年化波动 最大回撤" rows={row.result.map(x=>[x.label,x.window||'持有',x.fee,x.n,x.trades,...[x.exposure,x.ret,x.ann,x.vol,x.dd].map(pct)])}/>
 <small>追加零成本、双倍成本及半窗、双窗测试，重复组合只列一次。净值等距抽取 201 点，指标使用完整日序列。</small>
 <details><summary>输入与版本</summary><p>{row.model}　{row.id}</p><p>数据 {row.sha}</p><p>代码 {row.code}</p></details></>}</div>}
 <section className="panel form"><h2>实验记录 · {history.length}</h2>{history.map(x=><button className="indexrow" key={x.id} onClick={()=>{view(x);set(x.params)}}>{x.created}　{x.params.symbol}　{x.params.window} 日　{x.params.fee} bp　{x.error?'失败':'完成'}</button>)}</section>
 </>
}
export function Laboratory({page}){
 const [db,load]=use(null),[rows,list]=use(null),[q,set]=use(''),[group,filter]=use(''),[error,fail]=use('')
 const reload=()=>send('data-'+({data:'dates',strategy:'history',review:'review',recalc:'check'})[page]).then(load).catch(e=>fail(e.message))
 useEffect(()=>{reload();if(page==='data')send('data-stocks').then(list).catch(e=>fail(e.message))},[])
 const found=rows?.filter(r=>(!group||group===r.group)&&(r.path+r.status+r.sha).toLowerCase().includes(q.toLowerCase()))
 return <div className="lab desk"><div className="deck"><h1>{labs[page]}</h1><p>{{data:'读取本地索引并核对文件内容。日期仅反映当前存档，报告日期不代表行情更新。',strategy:'使用本地日行情.csv 的复权收盘价。实验不会触发交易或改动报告。',recalc:'复核两篇报告第 6 段的表内关系，单位沿用原表。未重取财报。',review:'保留首次登记原文。按基期之后的实际交易日计数，预计到期日仅供参考。'}[page]}</p></div>
 {error&&<p role="alert">{error}</p>}{!db&&!error&&<p>正在核对本地记录…</p>}
 {db&&page==='data'&&<>
 <div className="panel form"><h2>日行情 · 本机日期 {db.today}</h2><Grid head="基金 起始日 截止日 记录数 时效" rows={db.series.map(x=>[x.symbol,x.start,x.end,x.n,'相距 '+x.age+' 个自然日'])}/>
 <small>未联网更新。分析新时点前请检查行情与当日披露。</small>
 <details><summary>各篇报告的日期</summary>{db.docs.map(x=><a key={x.id} className="indexrow" href={'#doc/'+x.id}>{x.date}　{x.title}</a>)}</details></div>
 <div className="panel form"><h2>共享数据索引 {rows?'· '+found.length+' / '+rows.length+' 条，异常 '+rows.filter(r=>r.status!=='一致').length:'核对中…'}</h2>
 {rows&&<><div className="line"><input placeholder="筛选文件、指纹、缺失或变化" value={q} onChange={e=>set(e.target.value)}/><select value={group} onChange={e=>filter(e.target.value)}><option value="">全部数据组</option>{Array.from(new Set<string>(rows.map(x=>x.group))).map(g=><option key={g}>{g}</option>)}</select></div>
 {found.map((x,i)=><details key={i}><summary>{x.status}　{x.group}　{x.path.split('/').pop()}</summary><p>原任务 {x.num}　{x.path}</p><small>SHA256　{x.sha}</small></details>)}</>}</div></>}
 {db&&page==='strategy'&&<Experiment history={db} reload={reload} report={fail}/>}
 {db&&page==='recalc'&&['04-08','04-06'].map(k=>{
 const a=db.filter(x=>x.doc===k);return <section className="panel form" key={k}><h2><a href={'#study/'+k+'/1/6'}>{k==='04-08'?'回购减发行':'经营现金流减资本开支'} · 返回原表</a></h2>
 <small>{a[0].header}</small><Grid head="原表项目 口径 算式 复算 原表 差额" rows={a.map(x=>[x.name,x.period,x.expr,x.actual,x.expected,x.diff])}/>
 <p>{a.every(x=>x.ok)?'以表内精度复算，全部相符。':'存在差异，请核对舍入、单位和列定义。'}</p></section>})}
 {db&&page==='review'&&<section className="panel form"><h2>行情截至 {db.last} · {db.rows.length} 条登记</h2>
 <p>当前 {db.rows.filter(r=>r.status==='可复盘').length} 条可复盘。窗口内从基期重新计算峰值，最大跌幅达到阈值记 1。Brier 分数为概率与实际结果之差的平方。</p>
 <div className="line"><input placeholder="筛选基金、模型或预计日期" value={q} onChange={e=>set(e.target.value)}/></div>
 <Grid head="基金 模型 基期 窗口 阈值 概率 预警 预计到期 状态 收益 回撤 Brier" rows={db.rows.filter(r=>(r.基金+r.模型+r.due).includes(q)).map(r=>[r.基金,r.模型,r.基期,r.窗,r.阈+'%',pct(+r.概率),+r.警?'是':'否',r.due,r.left?'缺 '+r.left+' 日':r.hit?'命中':'未命中',r.left?'待定':pct(r.ret),r.left?'待定':pct(r.dd),r.left?'待定':r.brier.toFixed(4)])}/>
 <small>登记指纹　{db.sha}</small></section>}
 </div>
}

