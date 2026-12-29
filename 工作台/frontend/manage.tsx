import React,{useState as use,useEffect} from 'react'
import {send} from './desk'
export const ops={editions:'Word 定稿',period:'季度与年度',archives:'备份与恢复'}
const date=new Date()
const year=date.getFullYear()
const periods=Array.from({length:12},(_,i)=>year-i).flatMap(y=>['','Q4','Q3','Q2','Q1'].map(s=>y+s))
export function Office({page}){
 const [db,load]=use(null),[error,fail]=use(''),[busy,wait]=use(''),[id,pick]=use(''),[cut,set]=use(''),[doc,show]=use(null),[ok,confirm]=use(false),[period,choose]=use(year+'Q'+(Math.floor(date.getMonth()/3)+1)),[note,write]=use(''),[rest,display]=use(null),[message,tell]=use('')
 useEffect(()=>{let on=true;send('admin-'+page,{period}).then(d=>{if(on)load(d)}).catch(e=>fail(e.message));return()=>{on=false}},[period])
 async function run(job,v){
  wait(job);fail('');tell('')
  try{
   const r=await send('admin-'+job,v)
   if(job==='create'){show(r);confirm(false)}
   if(job==='approve'){show(null);tell('当前定稿已确认，请在下方下载 Word。')}
   if(job==='restore')display(r)
   if(job==='record'){write('');tell('记录已保存。')}
   if(job==='backup')tell('备份已生成，可在下方验证恢复。')
   load(await send('admin-'+page,{period}))
  }catch(e){fail(e.message)}finally{wait('')}
 }
 const draft=db?.drafts?.find(x=>x.id===id)
 return <div className="lab desk">
 <div className="deck"><h1>{ops[page]}</h1><p>{{editions:'将已保存的草稿排成单栏宋体 Word。定稿仅供本机下载，不会覆盖研究报告目录。',period:'按报告日期和个人记录创建日期汇总。保存时保留当时的统计和说明。',archives:'本机 ZIP 包含研究原件、批注、草稿、方法、实验、应用和当前浏览器的工作台阅读记录。备份未加密，请妥善保管。'}[page]}</p></div>
 {busy&&<p role="status">{busy==='create'?'正在生成 Word 并逐页渲染，请稍候…':'正在处理，请稍候…'}</p>}{error&&<p role="alert">{error}</p>}{message&&<p role="status">{message}</p>}
 {db&&page==='editions'&&<>
 <section className="panel form"><h2>草稿排版</h2>
 <a href="#drafts">打开原创草稿</a>
 {db.drafts.length>0&&<><div className="line"><label>已保存版本<select value={id} onChange={e=>pick(e.target.value)}><option value="">选择草稿</option>{db.drafts.map(x=><option key={x.id} value={x.id}>{x.title} · v{x.revision}</option>)}</select></label>
 <label>资料截止<input type="date" value={cut} onChange={e=>set(e.target.value)}/></label></div>
 <button className="solid" disabled={!!busy||!draft||!cut} onClick={()=>run('create',{...draft,date:cut})}>生成逐页预览</button></>}
 <small>支持标题、段落、列表、网页来源和原生表格。图片及复杂图表请用专题底稿和模板单独排版。</small>
 {db.pending.length>0&&<details><summary>查看排版记录</summary>{db.pending.map(x=><button className="indexrow" key={x.key} onClick={()=>{show(x);confirm(false)}}>{x.title} · v{x.revision} · {x.created}</button>)}</details>}
 </section>
 {doc&&<section className="panel form"><h2>{doc.title} · v{doc.revision} · {doc.pages} 页</h2>
 {Array.from({length:doc.pages},(_,i)=><img style={{width:'100%'}} key={i} alt={'校样第 '+(i+1)+' 页'} src={'/edition/'+doc.key+'/'+(i+1)}/>)}
 <label><input type="checkbox" checked={ok} onChange={e=>confirm(e.target.checked)}/> 已核对来源、计算、内容和每页版式，同意将此版设为该草稿的当前定稿。</label>
 <button className="solid" disabled={!ok||!!busy} onClick={()=>run('approve',{key:doc.key,sha:doc.sha,confirmed:ok})}>确认定稿</button></section>}
 <section className="panel form"><h2>当前定稿 · {db.docs.length}</h2>{db.docs.map(x=><a className="indexrow" key={x.key} href={'/edition/'+x.key+'/word'}>下载 Word　{x.title} · v{x.revision} · 截至 {x.date}</a>)}</section></>}
 {db&&page==='period'&&<><section className="panel form"><div className="labbar"><h2>研究记录</h2>
 <select aria-label="统计期间" value={period} disabled={!!busy} onChange={e=>choose(e.target.value)}>{periods.map(k=><option key={k}>{k}</option>)}</select></div>
 <div className="stats">{Object.entries(db.stats).map(([k,v])=><div key={k}>{k}<b>{String(v)}</b></div>)}</div>
 <details><summary>本期报告与本期创建的未完成任务</summary>{db.docs.map(x=><a className="indexrow" href={'#doc/'+x.id} key={x.id}>{x.date}　{x.title}</a>)}{db.open.map((x,i)=><p key={i}>{x}</p>)}</details>
 <textarea rows={5} placeholder="记录判断变化、证据缺口和下期安排" value={note} onChange={e=>write(e.target.value)}/>
 <button className="solid" disabled={!!busy||!note.trim()||db.period!==period} onClick={()=>run('record',{period,note})}>保存本期记录</button></section>
 <section className="panel form"><h2>复盘记录 · {db.history.length}</h2>{db.history.map((x,i)=><details key={i}><summary>{x.period}　{x.created}</summary><small>{Object.entries(x.stats).map(([k,v])=>k+' '+v).join('　')}</small><p style={{whiteSpace:'pre-wrap'}}>{x.note}</p></details>)}</section></>}
 {db&&page==='archives'&&<>
 <section className="panel form"><h2>本机备份</h2><small>{db.path}</small>
 <p>不包含旧备份、恢复副本、缓存、依赖和本机环境。请先保存编辑内容，暂停另一端写入。恢复会新建独立目录并逐文件校验，原项目不变。</p>
 <button className="solid" disabled={!!busy} onClick={()=>run('backup',{browser:Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('uel.')).map(k=>[k,localStorage.getItem(k)]))})}>创建本机备份</button>
 <small>仅监听本机。报告阅读和分析可离线使用，主动收藏网址时会访问来源。建议另存一份备份及同名 JSON 到受保护的外部存储。</small></section>
 {rest&&<section className="panel form"><h2>独立恢复已核对</h2><p>{rest.files} 个文件 · {rest.items} 份资料 · {rest.notes} 条批注</p><small>{rest.path}</small>
 <button className="outline" onClick={()=>{for(const [k,v] of Object.entries(rest.browser))if(k.startsWith('uel.')&&localStorage.getItem(k)===null)localStorage.setItem(k,String(v));tell('已补入缺少的阅读记录，刷新后可见。')}}>只补入浏览器缺少的阅读记录</button></section>}
 <section className="panel form"><h2>可恢复的备份 · {db.items.length}</h2>
 {db.items.map(x=><div className="case" key={x.id}><p>{x.created}　{x.files} 个文件　{(x.size/1048576).toFixed(1)} MB</p><small>{x.id}.zip</small><div className="cardline"><button className="outline" disabled={!!busy} onClick={()=>run('restore',{id:x.id})}>恢复到新目录并校验</button></div></div>)}</section></>}
 </div>
}

