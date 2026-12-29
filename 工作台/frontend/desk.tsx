import React,{useState as use,useEffect} from 'react'
import {ArrowRight,ArrowLeft,MagnifyingGlass,Plus,Check,Link,ArrowsClockwise,PaperPlaneTilt} from '@phosphor-icons/react'
import {call} from './research'
import './desk.css'
export const send=(job,v={})=>call('desk-'+job,v)
export const titles={topics:'标的与问题',topic:'专题档案',lookup:'跨库检索',debate:'观点与引用',tasks:'研究任务'}
function Citations({list}){
 return <div className="cites">{list.map(r=><a href={r.url} key={r.id}><b>{r.title}　{r.meta}</b>{r.quote}</a>)}</div>
}
function Task({task:t,run}){
 const [actor,pick]=use(t.owner||'Codex'),[answer,set]=use(t.answer)
 return <section className="panel form">
 <div className="labbar"><h2>{t.text}</h2><span>{t.status} · {t.owner||'未占用'} · v{t.version}</span></div>
 <small>{t.id}　 ·　正文预算 {t.budget} 字符</small>
 <Citations list={t.refs}/>
 {t.stale&&<p role="alert">引文版本已变化，请重新核对。</p>}
 {t.status==='已完成'?<p>{t.answer}</p>:<>
 {t.answer&&t.status!=='处理中'&&<p>{t.answer}</p>}
 {t.status==='处理中'&&<textarea rows={5} placeholder="记录进展、证据、结论与待核对项" value={answer} onChange={e=>set(e.target.value)}/>}
 <div className="labbar controls"><select aria-label="经手端" value={actor} onChange={e=>pick(e.target.value)}>{['Codex','Antigravity'].map(k=><option key={k}>{k}</option>)}</select>
 {Object.entries(t.status==='处理中'?{savepoint:'保存进展',handoff:'交接',finish:'完成任务'}:{claim:'接手任务'}).map(([job,label])=><button className="outline" key={job} disabled={!!t.owner&&actor!==t.owner} onClick={()=>run(job,{id:t.id,actor,version:t.version,answer})}>{label}</button>)}</div></>}
 <details><summary>交接记录 · {t.history.length}</summary>{t.history.map(h=><div key={h.version} className="case">{h.time.slice(0,16)} · {h.client} · {h.action}<p>{h.answer}</p></div>)}</details>
 </section>
}
export function Desk({route}){
 const [page,arg]=route.split('/')
 const [db,load]=use(null),[error,fail]=use(''),[q,set]=use(decodeURIComponent(arg||'')),[scope,filter]=use(''),[expanded,expand]=use(true),[hits,list]=use(null),[pageNo,turn]=use(0),[refs,select]=use([]),[text,write]=use(''),[why,reason]=use(''),[rel,relation]=use('观点冲突'),[mode,switchTo]=use('对照证据'),[budget,cap]=use(2000),[pending,busy]=use(false)
 const reload=()=>send('overview').then(load).catch(e=>fail(e.message))
 useEffect(()=>{reload()},[])
 async function run(job,v,url?){
  try{fail('');busy(true);await send(job,v);if(url)location.hash=url;else await reload()}catch(e){fail(e.message)}finally{busy(false)}
 }
 const obj=db?.questions.find(x=>x.code===arg?.toUpperCase())
 const groups=db?Object.assign({},...Object.values(db.topics)):{}
 const title=page==='topic'?obj?.title||decodeURIComponent(arg||''):titles[page]
 const term=page==='topic'?obj?[obj.code,...obj.title.split(/[、，？与及和]/).filter(t=>t.length>=2).map(t=>t.slice(0,6))].join(' '):groups[title]||title:q
 useEffect(()=>{
   if(!db||!['topic','lookup'].includes(page))return
   let on=true
   const delay=setTimeout(()=>send('lookup',{q:term,kind:scope,expand:expanded,any:page==='topic',offset:pageNo*35}).then(r=>{if(on)list(r)}).catch(e=>fail(e.message)),150)
   return ()=>{on=false;clearTimeout(delay)}
 },[term,scope,expanded,pageNo,!!db])
 const selectRef=r=>select(refs.some(x=>x.id===r.id)?refs.filter(x=>x.id!==r.id):[...refs,r])
 if(!db)return <div className="panel empty">{error||'正在读取本地资料…'}</div>
 const links=page==='topic'?db.links.filter(x=>x.refs.some(r=>r.id==='Q:'+obj?.code||term.split(' ').filter(Boolean).some(w=>(r.title+r.quote).includes(w)))):db.links
 return <div className="lab desk">
  <div className="deck"><div className="labbar"><h1>{title}</h1><a href={page==='lookup'?'#topics':'#lookup'}>{page==='lookup'?'查看标的':'跨库检索'} <ArrowRight/></a></div>
   <p>{page==='tasks'?'同一任务仅一端写入。先接手，再保存进展或交接。网页不自动调用模型。':page==='debate'?'从检索结果勾选两条或更多证据，可以并列保留相反观点。':page==='topic'?(obj?obj.code+' · '+obj.status+'　'+obj.note:'按名称和别名匹配提及此主题的材料，关联程度需要核对。'):'搜索报告、文章、书籍、问题、批注、拆解与方法。当前索引 '+db.total.toLocaleString()+' 条记录。'}</p>
   {obj&&<a href={'#doc/'+obj.doc}>查阅主报告 {obj.doc} <ArrowRight/></a>}
  </div>
  {error&&<p role="alert">{error}</p>}
  {page==='topics'&&<>
   {Object.entries(db.topics).map(([name,topics])=><section className="panel form" key={name}><h2>{name}</h2><div className="chips">{Object.keys(topics).map(t=><a key={t} href={'#topic/'+encodeURIComponent(t)}>{t} <ArrowRight/></a>)}</div></section>)}
   <form className="line" onSubmit={e=>{e.preventDefault();location.hash='topic/'+encodeURIComponent(q.trim())}}><input value={q} placeholder="输入其他公司、行业或问题编号" onChange={e=>set(e.target.value)}/><button className="solid" disabled={!q.trim()}>查看档案</button></form>
   <section className="panel form"><h2>研究问题 · {db.questions.length}</h2>{db.questions.filter(i=>(i.code+i.title+i.note).toLowerCase().includes(q.toLowerCase())).map(i=><a className="indexrow" href={'#topic/'+i.code} key={i.code}><b>{i.code}</b><div>{i.title}</div><small>{i.status}</small></a>)}</section>
  </>}
  {['topic','debate'].includes(page)&&links.map(x=><div className="panel form" key={x.id}><small>{x.created.slice(0,10)} · {x.relation}{x.stale?' · 原文已变化':''}</small><h2>{x.text}</h2><Citations list={x.refs}/><p>{x.reason}</p></div>)}
  {page==='tasks'&&db.tasks.map(t=><Task key={t.id+t.version} task={t} run={run}/>)}
  {['debate','tasks'].includes(page)&&<div className="panel empty"><a href="#lookup" style={{justifyContent:'center'}}>检索并选取证据，新增{page==='tasks'?'研究任务':'观点对照'} <ArrowRight/></a></div>}
  {['lookup','topic'].includes(page)&&<>
   <div className="line tools">
   {page==='lookup'?<input aria-label="跨库关键词" value={q} placeholder="输入关键词，多个词以空格分隔" onChange={e=>{turn(0);set(e.target.value)}}/>:<a href="#topics"><ArrowLeft/>返回档案</a>}
   <select aria-label="资料范围" value={scope} onChange={e=>{turn(0);filter(e.target.value)}}><option value="">所有资料</option>{hits?.groups.map(g=><option key={g}>{g}</option>)}</select>
   <label><input type="checkbox" checked={expanded} onChange={e=>{turn(0);expand(e.target.checked)}}/> 同义词扩展</label>
   </div>
   {hits&&<div className="twocol"><div className="panel">
    <div className="ph"><b>{hits.total} 条结果</b><small>共选 {refs.length} 条</small></div>
    {!!hits.skipped.length&&<details className="pad"><summary>未索引的无文字页面</summary>{hits.skipped.join('、')}</details>}
    {hits.results.map(r=><div className="hit" key={r.id}><input type="checkbox" aria-label={'选取 '+r.title} checked={refs.some(x=>x.id===r.id)} disabled={refs.length>=8&&!refs.some(x=>x.id===r.id)} onChange={()=>selectRef(r)}/><div><small>{r.group}　{r.meta}</small><a href={r.url}>{r.title}</a><p>{r.quote}</p></div></div>)}
    <div className="labbar pad"><button disabled={!pageNo} onClick={()=>{turn(pageNo-1);scrollTo(0,0)}}>上一页</button>{pageNo+1} / {Math.max(1,Math.ceil(hits.total/35))}<button disabled={(pageNo+1)*35>=hits.total} onClick={()=>{turn(pageNo+1);scrollTo(0,0)}}>下一页</button></div>
   </div>
   <div className="panel pad pin"><div className="tabs">{['对照证据','生成任务'].map(t=><button key={t} className={mode===t?'here':''} onClick={()=>switchTo(t)}>{t}</button>)}</div>
   <p className="mini">可跨关键词选取，最多 8 条。证据顺序按勾选时间排列。</p>
   {refs.map((r,i)=><button className="citation" key={r.id} onClick={()=>selectRef(r)}>{i+1}. {r.title} {r.meta.slice(0,14)} ×</button>)}
   <textarea placeholder="研究问题或待比较观点" value={text} onChange={e=>write(e.target.value)}/>
   {mode==='对照证据'?<>
    <select value={rel} onChange={e=>relation(e.target.value)}>{['观点冲突','反例','支持','补充','口径不同'].map(t=><option key={t}>{t}</option>)}</select>
    <textarea value={why} onChange={e=>reason(e.target.value)} placeholder="时间、口径差异和待复核事项" rows={4}/>
    <button className="solid" disabled={pending||refs.length<2||!text.trim()} onClick={()=>run('connect',{text,refs,relation:rel,reason:why},'debate')}>保存对照</button></>:<>
    <label>选中 {refs.reduce((n,r)=>n+r.quote.length,text.length)} 字符 · 正文上限<input type="number" value={budget} onChange={e=>cap(+e.target.value)}/></label>
    <button className="solid" disabled={pending||!refs.length||!text.trim()} onClick={()=>run('newtask',{refs,text,budget},'tasks')}>创建任务</button></>}
    {error&&<p role="alert">{error}</p>}
   </div></div>}
  </>}
 </div>
}

