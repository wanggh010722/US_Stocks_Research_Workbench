import React,{useState,useEffect} from 'react'
import {ArrowRight,Books,Check,FileText,BookOpen,DownloadSimple,ArrowLeft,ArrowUpRight,Plus} from '@phosphor-icons/react'
import {Analysis,call,jump} from './research'
const ruleLabel={manual:'手工核对',shares:'股数勾稽',cash:'简化自由现金流',time:'回测信息时点'}
const format=s=>s.ext==='pdf'?'页':'节'
export function StudyHub({route,docs,items}){
 const [page,id,k,n]=route.split('/')
 const [db,set]=useState(null),[error,fail]=useState('')
 function load(){call('list').then(set).catch(e=>fail(e.message))}
 useEffect(load,[])
 return <div className="lab">
 {error&&<p role="alert">{error}</p>}
 {db&&(page==='analysis'?<Library db={db} docs={docs} items={items}/>:page==='convert'?<Convert items={items} active={id}/>:page==='methods'?<Methods db={db}/>:<EditMethod db={db} id={id} sourceKey={k} page={n} refresh={load}/>)}
 </div>
}

function Library({db,docs,items}){
 const [q,set]=useState(''),[filter,show]=useState('全部资料')
 const data=[...items.filter(x=>!['仅原件','仅链接'].includes(x.status)&&!['jpg','png','webp','jpeg','gif','bmp'].includes(x.ext)),...docs.map(d=>({...d,kind:'正式报告'}))]
 const list=data.filter(d=>(filter==='全部资料'||d.kind===filter)&&[d.id,d.title,d.author].join(' ').toLowerCase().includes(q.toLowerCase()))
 return <>
  <div className="deck"><div className="labbar"><h1>文章拆解</h1><a href="#methods">分析方法库 <ArrowUpRight/></a></div><p>选择原文，核对分析依据。已保存 {db.analyses.length} 份拆解，涵盖 {new Set(db.analyses.map(x=>x.key)).size} 份资料。</p></div>
  {!!db.analyses.length&&<><h2>已有拆解</h2><div className="panel" style={{margin:'15px 0 25px'}}>{db.analyses.map(a=><a key={a.key+a.page} className="indexrow" href={jump(a.key,a.page)}><span className="tile b01"><FileText size={21}/></span><div><strong>{a.title}</strong><small>{a.key.length===5?a.key:'页或分段 '+a.page}　·　{a.rows.length} 条分析　·　金融核查已填写 {Object.values(a.audit).filter(Boolean).length}/6　·　第 {a.version} 版</small></div><ArrowRight/></a>)}</div></>}
  <div className="labbar"><h2>选择资料</h2><small>{list.length} 份可选</small></div>
  <div className="line" style={{margin:'14px 0'}}><input aria-label="查找资料" placeholder="搜索标题、作者或编号" value={q} onChange={e=>set(e.target.value)}/>
   <select aria-label="资料分类" value={filter} onChange={e=>show(e.target.value)}>{['全部资料',...new Set(data.map(d=>d.kind))].map((t:string)=><option key={t}>{t}</option>)}</select></div>
  <section className="panel">{list.map(d=><a className="indexrow" key={d.id} href={jump(d.id,d.page||1)}><div><strong>{d.title}</strong><small>{d.kind}　{d.date||d.author}　{d.id.length===5?d.id:''}</small></div><ArrowRight/></a>)}{!list.length&&<p className="empty">没有找到可分析的正文</p>}</section>
 </>
}
function Convert({items,active}){
 const books=items.filter(d=>d.kind==='书籍'&&d.hash),[selected,pick]=useState(active||''),[range,choose]=useState('1'),[plan,show]=useState(null),[error,fail]=useState(''),[busy,setBusy]=useState(false),[pack,complete]=useState(null)
 const d=books.find(b=>b.id===selected)||books[0]
 function reset(){show(null);complete(null);fail('')}
 async function run(job){
  fail('');setBusy(true);complete(null)
  try{const result=await call(job,{key:d.id,range,stamp:plan?.stamp});if(job==='plan')show(result);else complete(result)}catch(e){fail(e.message)}finally{setBusy(false)}
 }
 return <>
  <div className="deck"><div className="labbar"><h1>书籍提取</h1><a href="#shelf">我的书架 <ArrowRight/></a></div>
   <p>Book-to-Skill 2.2.0　 ·　 本地处理　 ·　 按选定页或分段生成候选 Skill</p></div>
  {!d?<section className="panel empty"><Books size={35}/><p>先导入一本书，再选择要提炼的内容。</p><a style={{justifyContent:'center'}} href="#shelf">前往书架 <ArrowRight/></a></section>:
  <><section className="panel form">
    <h2>选择书籍与范围</h2>
    <label>书籍<select disabled={busy} value={d.id} onChange={e=>{pick(e.target.value);choose('1');reset()}}>{books.map(b=><option key={b.id} value={b.id}>{b.title}</option>)}</select></label>
    <label>共 {d.count} {format(d)}。输入 1-3,5 可选取不连续范围，all 代表全部。</label>
    <div className="line"><input disabled={busy} aria-label="范围" value={range} onChange={e=>{choose(e.target.value);reset()}}/><button className="solid" disabled={busy} onClick={()=>run('plan')}>{busy?'处理中…':'预览范围'}</button></div>
    <p className="mini">先在拆解页核对原文，记录 A17 可复用步骤。此处只汇编已有记录，不自动调用模型。内容有变更时重新预览。</p>
   </section>
   {error&&<p role="alert">{error}</p>}
   {plan&&<section className="panel form"><h2>本次提取范围</h2>
   <p>{plan.sections.length} {format(d)}　约 {plan.chars.toLocaleString()} 字符　{plan.spine?'原书书脊 '+plan.spine+' 项，阅读器保留 '+plan.count+' 节':''}</p>
   {plan.sections.map(s=><div className="case labbar" key={s.p}><div>第 {s.p} {format(d)}　{s.title}<small style={{display:'block'}}>{s.error||s.chars+' 字符　·　'+s.rows+' 条分析　·　'+s.methods+' 条可复用步骤'}</small></div>{!s.error&&<a href={jump(d.id,s.p)}>拆解原文 <ArrowRight/></a>}</div>)}
   <p className="mini">未知或未分析的部分将标为未提取。候选文件保存在分析方法库，未经审阅不会启用。</p>
   <button className="solid" disabled={busy} onClick={()=>run('package')}>生成候选包</button>
   {pack&&<div className="audit"><b>已生成 {pack.files.length} 个文件，含 {pack.coverage} 条可复用步骤</b><p>{pack.files.join(' · ')}</p><a href={pack.url} download><DownloadSimple/>下载候选 ZIP</a></div>}
   </section>}</>}
 </>
}
function Methods({db}){
 const [q,set]=useState(''),[group,choose]=useState('全部分类'),[active,filter]=useState(false)
 const list=db.methods.filter(m=>(!active||db.active[m.id])&&(group==='全部分类'||m.category===group)&&[m.title,m.inputs,m.question,m.steps,m.sourceTitle].join(' ').toLowerCase().includes(q.toLowerCase()))
 return <>
  <div className="deck"><div className="labbar"><h1>分析方法库</h1><a href="#analysis"><Plus/>从文章提取</a></div>
   <p>{db.methods.length} 种方法　·　已启用 {Object.keys(db.active).length} 种　·　每次修订保留来源、案例及原有版本</p></div>
  <div className="line" style={{marginBottom:15}}><input aria-label="搜索方法" placeholder="搜索研究问题、方法、来源" value={q} onChange={e=>set(e.target.value)}/>
  <select value={group} onChange={e=>choose(e.target.value)}>{['全部分类',...new Set(db.methods.map(m=>m.category))].map((s:string)=><option key={s}>{s}</option>)}</select><label><input type="checkbox" checked={active} onChange={e=>filter(e.target.checked)}/> 只看已启用</label></div>
  <div className="grid">{list.map(m=><a key={m.id} className="panel" href={'#method/'+m.id}>
    <div className="labbar"><b>{m.category}</b><span>{db.active[m.id]?'已启用第 '+db.active[m.id]+' 版':'候选方法'}</span></div>
    <h2 style={{color:'var(--ink)'}}>{m.title}</h2><p className="mini">{m.question}</p>
    <small>来源　{m.sourceTitle}</small><div className="labbar">查看第 {m.version} 版 <ArrowRight/></div>
   </a>)}</div>
  {!list.length&&<div className="panel empty">没有符合条件的方法。保存文章拆解后可在详情页提取候选。</div>}
 </>
}
function Calculator({db,m}){
 const [result,set]=useState(null),labels=db.rules[m.rule]
 if(!labels)return <p className="mini">此方法按下方记录的案例人工复核。</p>
 return <div className="audit"><h3>换一组数据核查</h3><form onSubmit={async e=>{
  e.preventDefault();const values=Array.from(new FormData(e.currentTarget).values())
  try{set(await call('compute',{rule:m.rule,values}))}catch(e){set({warning:e.message})}
 }}>
 <div className="line">{labels.map((k,i)=><label key={k}>{k}<input required name={'v'+i} defaultValue={m.tests?.[0]?.values[i]??''}/></label>)}</div>
 <button className="solid">本地计算</button></form>
 {result&&<p role="status">{result.result}　{result.warning}</p>}
 {m.tests?.length>0&&<><p className="mini">下列为程序测试用的假设数据，输入顺序同上。</p>{m.tests.map((t,i)=><div key={i} className="case">{i?'反例':'示例'}　{t.values.join(' / ')}<br/>{t.result}　{t.warning}</div>)}</>}
 </div>
}
function EditMethod({db,id,sourceKey,page,refresh}){
 const [d,set]=useState(null),[state,show]=useState(null),[err,fail]=useState(''),[dirty,change]=useState(false),[busy,wait]=useState(false)
 const back=()=>location.hash='methods'
 async function load(version=0){
  try{
   if(id==='new'){set(await call('prefill',{key:sourceKey,page}));change(true)}
   else{const result=await call('get',{id,version});set(result.method);show(result);change(false)}
  }catch(e){fail(e.message)}
 }
 useEffect(()=>{load()},[id])
 function edit(v){set({...d,...v,reviewed:false});change(true);fail('')}
 async function save(){
  wait(true);fail('')
  try{const saved=await call('method',d);change(false);if(id==='new')location.hash='method/'+saved.id;else{await load();refresh()}}catch(e){fail(e.message)}finally{wait(false)}
 }
 async function enable(enable){
  wait(true)
  try{await call('activate',{id,version:d.version,enable});await load();refresh();fail('')}catch(e){fail(e.message)}finally{wait(false)}
 }
 if(!d)return <div className="empty">{err||'正在读取方法…'}</div>
 const older=state&&d.version<state.current
 return <>
  <div className="labbar"><a href="#methods"><ArrowLeft/>方法库</a>
  {state&&<><span>{state.active?'已启用第 '+state.active+' 版':'候选方法'}</span>
    <select aria-label="方法版本" className="versions" value={d.version} onChange={e=>{if(!dirty||confirm('放弃未保存修改？'))load(+e.target.value)}}>{Array.from({length:state.current},(_,i)=><option key={i} value={i+1}>第 {i+1} 版</option>)}</select></>}
  <button className="solid" disabled={busy||older||!dirty} onClick={save}>{id==='new'?'保存候选方法':'保存新版本'}</button></div>
  {err&&<p role="alert">{err}</p>}
  <section className="panel form">
   <h2>{older?'历史版本 · 只读':id==='new'?'从分析提取候选方法':d.title}</h2>
   <p className="mini">来源　{d.sourceTitle}　·　拆解第 {d.sourceVersion} 版</p>
   <details><summary>核对 {d.rows.length} 条依据</summary>{d.rows.map((r,i)=><div className="case" key={i}><p>{r.role}　{r.text}</p><a href={jump(d.key,d.page,r.no)}>§{r.no}　{r.quote.slice(0,120)}</a></div>)}</details>
   <fieldset disabled={older||busy} style={{margin:0,padding:0,border:0,minWidth:0}}>
   <div className="line">{[['title','方法名称'],['category','分类']].map(([k,l])=><label key={k}>{l}<input value={d[k]} onChange={e=>edit({[k]:e.target.value})}/></label>)}</div>
   {Object.entries({question:'适用问题',inputs:'所需输入',steps:'操作步骤',limit:'适用边界'}).map(([k,l])=><label key={k}>{l}<textarea rows={k==='steps'?5:2} value={d[k]} onChange={e=>edit({[k]:e.target.value})}/></label>)}
   <label>配套核查<select value={d.rule} onChange={e=>edit({rule:e.target.value,tests:[]})}>{Object.keys(ruleLabel).map(k=><option key={k} value={k}>{ruleLabel[k]}</option>)}</select></label>
   </fieldset>
   <Calculator key={d.rule+d.version} m={d} db={db}/>
   <h2>金融研究核查</h2>
   {Object.entries(db.audit).map(([k,l]:any)=><label key={k}>{l}<textarea rows={2} disabled={older||busy} value={d.audit[k]||''} onChange={e=>edit({audit:{...d.audit,[k]:e.target.value}})}/></label>)}
   {Object.entries({normal:'独立应用案例与结果',counter:'反例与判断调整'}).map(([k,l])=><label key={k}>{l}<textarea rows={2} disabled={older||busy} value={d[k]||''} onChange={e=>edit({[k]:e.target.value})}/></label>)}
   <label><input type="checkbox" disabled={older||busy} checked={!!d.reviewed} onChange={e=>{set({...d,reviewed:e.target.checked});change(true)}}/> 我已核对原文、应用案例与反例</label>
   <small>修改后需重新核对。只有手动启用的版本才写入项目启用清单，历史候选不自动替换。</small>
   {err&&<p role="alert">{err}</p>}
   <div className="labbar" style={{marginTop:15}}><button className="solid" disabled={busy||older||!dirty} onClick={save}>{id==='new'?'保存候选':'另存新版'}</button>
   {state?.active>0&&<button disabled={busy||dirty} onClick={()=>enable(false)}>停用当前方法</button>}
   {state&&!older&&state.active!==d.version&&<button className="outline" disabled={busy||dirty} onClick={()=>enable(true)}>启用此版</button>}</div>
  </section>
 </>
}

