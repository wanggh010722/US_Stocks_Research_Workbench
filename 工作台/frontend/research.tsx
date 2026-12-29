import React,{useEffect,useState,useRef} from 'react'
import {BookOpen,ArrowRight,ArrowLeft,Plus,Check,FloppyDisk,Quotes,MagnifyingGlass,FileText,Bookmarks,Trash} from '@phosphor-icons/react'
import './research.css'

export async function call(job,p={}){
 const r=await fetch('/research/'+job,{method:'POST',headers:{'X-Lens':'local'},body:JSON.stringify(p)})
 const j=await r.json().catch(()=>({error:'请检查本机服务与资料格式'}))
 if(!r.ok)throw Error(j.error)
 return j
}
export const jump=(k,n=1,i=0)=>'#study/'+k+'/'+n+'/'+i
const unit=s=>s.ext==='pdf'?'页':'节'
const short=a=>a.length>120?a.slice(0,120)+'…':a
const route=s=>s.key.length===5?'doc/':s.kind==='草稿'?'write/':'item/'
export function Analysis({id,n,focus}){
 const [data,setData]=useState(null),[a,show]=useState(null),[err,error]=useState(''),[info,tell]=useState('')
 const [no,choose]=useState(1),[code,field]=useState('A03'),[role,author]=useState('个人判断'),[text,write]=useState(''),[quote,select]=useState('')
 const [tab,view]=useState('分析记录'),[search,query]=useState(''),[busy,wait]=useState(false),[dirty,change]=useState(false)
 const [loc,find]=useState(''),[editing,edit]=useState(-1)
 const cache='uel.study.'+id+'.'+n
 const area=useRef(null)
 useEffect(()=>{call('read',{key:id,page:n}).then(r=>{
    setData(r)
    let doc=r.analysis
    const pending=JSON.parse(localStorage.getItem(cache)||'null')
    if(pending&&pending.version===doc.version&&pending.fingerprint===r.source.fingerprint){doc=pending;change(true);tell('已恢复本机未保存修改')}
    show(doc)
    const p=focus||doc.rows[0]?.no||1
    if(r.source.parts[p-1]){choose(p);select(r.source.parts[p-1].text.slice(0,160))}
 }).catch(e=>error(e.message))},[id,n])
 useEffect(()=>{if(a)document.getElementById('para-'+no)?.scrollIntoView({block:'nearest'})},[no,!!data])
 if(!a)return <div className="panel empty">{err||'正在定位资料…'}　<a href="#analysis">返回拆解列表</a></div>
 const {source:s,names,hints,roles,audit}=data
 const stale=s.fingerprint!==a.fingerprint
 function update(delta){
  const doc={...a,...delta}
  show(doc);change(true);tell('有未保存修改')
  try{localStorage.setItem(cache,JSON.stringify(doc))}catch{tell('请立即保存，本机临时空间不足')}
 }
 function locate(i,excerpt?){
   choose(i);select(excerpt||s.parts[i-1].text.slice(0,160));find('')
   requestAnimationFrame(()=>document.getElementById('para-'+i)?.scrollIntoView({block:'nearest'}))
 }
 function add(){
   if(!quote.trim()||!s.parts[no-1].text.includes(quote.trim()))return error('请在对应段落中选取连续原文')
   const row={code,no,quote:quote.trim(),role,text:role==='作者原文'?quote.trim():text.trim()}
   if(!row.text)return error('请填写判断，或将观点归属设为作者原文')
   update({rows:editing<0?[...a.rows,row]:a.rows.map((r,i)=>i===editing?row:r)})
   edit(-1);write('');error('');view('分析记录')
 }
 async function save(){
   wait(true);error('')
   try{const r=await call('save',a);show(r);change(false);localStorage.removeItem(cache);tell('已保存 · 第 '+r.version+' 版')}
   catch(e){error(e.message)}finally{wait(false)}
 }
 function capture(b){
  const sel=window.getSelection()
  locate(b.no,sel&&!sel.isCollapsed&&b.text.includes(sel.toString())?sel.toString().slice(0,800):undefined)
 }
 return <div className="lab">
  <div className="labbar"><a href={'#'+route(s)+s.key}><ArrowLeft/>阅读原文</a><span className="muted">{s.author} {s.date}　{info||('第 '+a.version+' 版')}</span>
    <button className="solid" disabled={!dirty||stale||busy} onClick={save}><FloppyDisk/>保存拆解</button>
    {a.version>0&&!dirty&&!stale&&<a className="outline" href={'#method/new/'+id+'/'+n}>提取方法 <ArrowRight/></a>}
  </div>
  <h1>{s.title}</h1>
  {err&&<p role="alert">{err}</p>}
  {stale&&<p role="alert">原文已变更，旧版仍保留。请按新原文重新选择证据。<button onClick={()=>{update({rows:[],audit:{},fingerprint:s.fingerprint});view('添加分析')}}>新建修订</button></p>}
  <div className="study">
   <section className="panel">
    <div className="labbar"><b>原文定位</b><span>{s.parts.length} 段</span>
    {s.count>1&&<label>第 <input className="pageN" type="number" defaultValue={n} min="1" max={s.count} onKeyDown={e=>{if(e.key==='Enter')e.currentTarget.blur()}} onBlur={e=>{if(e.target.checkValidity()&&e.target.value)location.hash=jump(id,+e.target.value)}}/> / {s.count} {unit(s)}</label>}
    <input className="find" value={loc} placeholder="查找原文" onChange={e=>find(e.target.value)}/></div>
    <div className="evidence" ref={area}>
    {s.parts.filter(b=>b.text.toLowerCase().includes(loc.toLowerCase())).map(b=><div id={'para-'+b.no} key={b.no} className={'para '+(no===b.no?'focus ':'')+b.tag} onMouseUp={()=>capture(b)} onTouchEnd={()=>capture(b)}>
     <button onClick={()=>locate(b.no)}>§{b.no}</button>
     <div>{no===b.no&&quote&&b.text.includes(quote)?<>{b.text.slice(0,b.text.indexOf(quote))}<mark>{quote}</mark>{b.text.slice(b.text.indexOf(quote)+quote.length)}</>:b.text}
       {b.links.map((l,i)=><a target="_blank" rel="noreferrer" href={l.url} key={i}>{l.title} ↗</a>)}</div></div>)}
    </div>
   </section>
   <section className="panel">
    <div className="tabs">{['分析记录','添加分析','金融核查'].map(t=><button className={tab===t?'here':''} onClick={()=>view(t)} key={t}>{t}{t==='分析记录'?' '+a.rows.length:''}</button>)}</div>
    <div className="analysislist">
    {tab==='分析记录'?<>
      {!a.rows.length&&<div className="helper"><h2>从一段证据开始</h2><p>在原文中选取文字，再写下你对作者推理的判断。也可以从下方匹配到的段落开始。</p><button className="solid" onClick={()=>view('添加分析')}><Plus/>添加第一条分析</button></div>}
      {a.rows.map((r,i)=><div key={i} className="entry"><div className="labbar"><b>{r.code}　{names[r.code]}</b><span className="chip">{r.role}</span></div>
       <p>{r.text}</p><button className="citation" disabled={stale} onClick={()=>locate(r.no,r.quote)}>§{r.no}　{short(r.quote)}</button>
       <div className="labbar"><button onClick={()=>{edit(i);field(r.code);author(r.role);write(r.role==='作者原文'?'':r.text);locate(r.no,r.quote);view('添加分析')}}>编辑</button>
       <button onClick={()=>{if(confirm('从本版移除这条分析？'))update({rows:a.rows.filter((_,j)=>j!==i)})}}>移除</button></div></div>)}
      <h3>本地匹配 · 待核对</h3><small>按词语和表格定位，尚未形成判断。</small>
      {Object.entries(hints).map(([key,h]:any)=><button key={key} className="hint" onClick={()=>{field(key);locate(h.no,h.quote);edit(-1);author('个人判断');write('');view('添加分析')}}>{key}　{names[key]} <span>§{h.no}　＋</span></button>)}
      </>:tab==='添加分析'?<>
        <label>拆解内容<select value={code} onChange={e=>field(e.target.value)}>{Object.keys(names).map(k=><option key={k} value={k}>{k}　{names[k]}</option>)}</select></label>
        <label>原文摘录 · §{no}<textarea rows={5} maxLength={800} value={quote} onChange={e=>select(e.target.value)}/></label>
        <label>观点归属<select value={role} onChange={e=>author(e.target.value)}>{roles.map(r=><option key={r}>{r}</option>)}</select></label>
        {role!=='作者原文'&&<textarea rows={5} placeholder="解释证据怎样支持判断，哪些条件会推翻它" value={text} onChange={e=>write(e.target.value)}/>}
        <div className="labbar"><button className="solid" onClick={add}>{editing>=0?'更新记录':'加入分析'}</button><button onClick={()=>{edit(-1);write('');view('分析记录')}}>取消</button></div>
      </>:<>
       <small>逐项记录证据。资料不足时写明缺口，不能据此宣称方法有效。</small>
       {Object.entries(audit).map(([k,label])=><label key={k}>{label}<textarea value={a.audit[k]||''} rows={3} onChange={e=>update({audit:{...a.audit,[k]:e.target.value}})}/></label>)}
      </>}
    </div>
   </section>
  </div>
 </div>
}

