import React,{useState,useEffect,useRef} from 'react'
import {Tray,BookOpen,Article,NotePencil,Highlighter,Plus,Link,UploadSimple,TextT,Check,ArrowLeft,DownloadSimple,BookmarkSimple,FileText,ArrowRight,Tag,X,ArrowSquareOut} from '@phosphor-icons/react'
import './personal.css'
import {Material} from './material'
import {Writer} from './writer'
export {msg,kinds}

export const personalNav=[['inbox','收件箱',Tray],['articles','文章收藏',Article],['shelf','我的书架',BookOpen],['notes','摘录与批注',Highlighter],['drafts','原创草稿',NotePencil]] as const
const kinds=['文章','书籍','随记','附件']
const go=route=>location.hash=route
export async function api(path,data?,info?){
 const r=await fetch('/personal'+(path?'/'+path:''),data===undefined?{}:{method:'POST',headers:{'X-Lens':'local',...(info?{'X-Info':encodeURIComponent(JSON.stringify(info))}:{})},body:info?data:JSON.stringify(data)})
 if(!r.ok){const j=await r.json().catch(()=>({}));throw Error(j.error||'资料读取失败，请检查服务')}
 return path.startsWith('preview')||!path.includes('/version')?r.json():r.text()
}
const msg=e=>e.message==='Failed to fetch'?'连接中断，请检查本机服务并重试':e.message
const label=d=>d.ext==='pdf'?'页':'章'
const dest=d=>(d.kind==='草稿'?'write/':'item/')+d.id
const text=d=>[d.title,d.tags.join(' '),d.author,d.reason,d.name,d.excerpt,d.source,...d.annotations.map(a=>a.quote+' '+a.note)].join(' ').toLowerCase()
export function Results({items,q,close}){
 const list=items.filter(d=>text(d).includes(q.trim().toLowerCase()))
 return list.length?<section className="panel"><div className="ph"><h2>个人资料 · {list.length}</h2></div>{list.map(d=><a className="plHit" href={'#'+dest(d)} key={d.id} onClick={close}><b>{d.title}</b><small>{d.kind} · {d.status}</small></a>)}</section>:null
}
function Intake({reload,close,initial}){
 const [mode,setMode]=useState(initial),[value,setValue]=useState(''),[title,setTitle]=useState(''),[reason,setReason]=useState(''),[tags,setTags]=useState(''),[only,setOnly]=useState(false),[files,choose]=useState<File[]>([]),[busy,setBusy]=useState(false),[feedback,log]=useState<any[]>([])
 async function submit(e){
  e.preventDefault();setBusy(true);log([])
  const opt={reason,tags,title}
  const done=[]
  for(const file of mode===1?files:[null]){
   try{
    if(file&&file.size>96*1024*1024)throw Error('文件超过 96 MB')
    const r=file?await api('upload',file,{name:file.name,reason,tags}):await api('collect',{...opt,...(mode===0?{url:value.trim(),linkOnly:only}:{text:value})})
    done.push({item:r.item,title:(r.duplicate?'已存在，保留原记录':'已保存')+' · '+r.item.title,desc:r.item.status+' '+(r.item.warning||'')})
   }catch(e){done.push({title:(file?.name||'')+' '+msg(e),error:true})}
   log([...done])
  }
  await reload();setBusy(false)
 }
 return <form className="panel intake" onSubmit={submit}>
  <div className="bar">{['网址收藏','导入文件','快速随记'].map((s,i)=>{const I=[Link,UploadSimple,TextT][i];return <button type="button" disabled={busy} className={mode===i?'selected':''} key={s} onClick={()=>{setMode(i);setValue('');log([])}}><I/>{s}</button>})}
  <button type="button" className="pclose" disabled={busy} onClick={close} title="关闭"><X/></button></div>
  {mode===1?<label className="drop" onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();choose(Array.from(e.dataTransfer.files))}}>
   <UploadSimple size={26}/>{files.length?files.length+' 个文件 · '+files.map(f=>f.name).join('、'):'拖放文件到这里，或点击选择文件'}
   <small>PDF、EPUB、Word、HTML、图片、文本、表格与脚本　单个文件 ≤ 96 MB</small><input hidden type="file" multiple onChange={e=>choose(Array.from(e.target.files))}/></label>:
  <>{mode===0?<input required type="url" placeholder="https://…" value={value} onChange={e=>setValue(e.target.value)}/>:<textarea required placeholder="记下研究想法、问题或摘录" rows={4} value={value} onChange={e=>setValue(e.target.value)}/>}
  <input placeholder="标题（选填）" value={title} onChange={e=>setTitle(e.target.value)}/></>}
  <div className="pair"><input placeholder="收藏原因（选填）" value={reason} onChange={e=>setReason(e.target.value)}/><input placeholder="标签，用空格分隔" value={tags} onChange={e=>setTags(e.target.value)}/></div>
  <div className="bar">{mode===0&&<label><input type="checkbox" checked={only} onChange={e=>setOnly(e.target.checked)}/> 仅保存链接，不下载正文</label>}<button className="primary" disabled={busy||mode===1&&!files.length}>{busy?'正在保存 '+feedback.length+'…':'保存到收件箱'}</button></div>
  {feedback.map((r,i)=><div key={i} className="result" role="status">{r.error?<span role="alert">{r.title}</span>:<a href={'#'+dest(r.item)}>{r.title}　{r.desc} ↗</a>}</div>)}
 </form>
}

export function Personal({here,arg,items,reload}){
 const [adding,setAdding]=useState(here==='inbox'&&!items.length),[q,query]=useState(''),[tag,filter]=useState(''),[kind,group]=useState(''),[picked,pick]=useState<string[]>([]),[tags,setTags]=useState(''),[err,error]=useState('')
 const inbox=here==='inbox',books=here==='shelf',drafts=here==='drafts',notes=here==='notes'
 if(here==='item')return <Material id={arg} reload={reload}/>
 if(here==='write')return <Writer id={arg} reload={reload}/>
 const header=personalNav.find(i=>i[0]===here)?.[1]
 const source=items.filter(d=>inbox?kind==='all'?d.kind!=='草稿':d.inbox:notes?d.annotations.length:books?d.kind==='书籍':drafts?d.kind==='草稿':d.kind==='文章'||d.kind==='随记'||d.kind==='附件')
 const list=source.filter(d=>(!tag||d.tags.includes(tag))&&text(d).includes(q.trim().toLowerCase())&&(!kind||kind==='all'||d.kind===kind))
 const checked=list.filter(d=>picked.includes(d.id)).map(d=>d.id)
 const toggle=id=>pick(picked.includes(id)?picked.filter(k=>k!==id):[...picked,id])
 async function batch(action){
  try{await api('batch',{ids:checked,...action});pick([]);setTags('');await reload()}catch(e){error(msg(e))}
 }
 const allTags=[...new Set<string>(source.flatMap(d=>d.tags))]
 return <div className="pl">
  <div className="pageTitle"><h1>{header}</h1>{!notes&&<button className="primary" onClick={async()=>{if(!drafts)return setAdding(!adding);try{const d=await api('draft',{text:''});await reload();go('write/'+d.id)}catch(e){error(msg(e))}}}><Plus/>{drafts?'新建草稿':books?'导入书籍':'添加资料'}</button>}</div>
  {adding&&<Intake key={here} reload={reload} close={()=>setAdding(false)} initial={books?1:0}/>}
  <div className="filters"><input aria-label="筛选资料" placeholder="搜索标题、作者、标签、批注" value={q} onChange={e=>query(e.target.value)}/>
   {(inbox||here==='articles')&&<select aria-label="资料类型" value={kind} onChange={e=>group(e.target.value)}><option value="">{inbox?'待整理':'全部类型'}</option>{inbox&&<option value="all">全部收件记录</option>}{kinds.filter(k=>inbox||k!=='书籍').map(k=><option key={k}>{k}</option>)}</select>}
   <select aria-label="筛选标签" value={tag} onChange={e=>filter(e.target.value)}><option value="">全部标签</option>{allTags.map(t=><option key={t}>{t}</option>)}</select><small>{list.length} 份资料</small>
   {!notes&&!drafts&&list.length>0&&<button onClick={()=>pick(checked.length===list.length?[]:list.map(d=>d.id))}>{checked.length===list.length?'取消全选':'全选本页'}</button>}</div>
  {!!checked.length&&<div className="panel bar ops"><b>已选 {checked.length} 份</b><input placeholder="批量添加标签" value={tags} onChange={e=>setTags(e.target.value)}/><button disabled={!tags.trim()} onClick={()=>batch({tags})}>添加标签</button><select value="" aria-label="批量分类" onChange={e=>batch({kind:e.target.value})}><option disabled value="">修改分类</option>{kinds.map(k=><option key={k}>{k}</option>)}</select>
    <button onClick={()=>batch({inbox:!inbox})}>{inbox?'完成整理':'移回收件箱'}</button></div>}
  {err&&<p role="alert">{err}</p>}
  {!list.length?<section className="panel empty"><BookOpen size={34}/><p>{q||kind||tag?'没有符合筛选条件的资料':notes?'阅读收藏和书籍时，选中文字即可添加摘录与批注。':books?'导入 PDF 或 EPUB，开始阅读第一本书。':drafts?'创建一份 Markdown 草稿，写下你的研究。':inbox?'没有待整理的资料。':'保存网页、文件或随记后，在这里阅读。'}</p></section>:
  <div className={books?'bookgrid':'panel'}>{list.map(d=>notes?<div className="notes" key={d.id}><h3>{d.title}</h3>{d.annotations.map(a=><a key={a.id} href={'#item/'+d.id+'/'+a.id}><small>第 {a.page} {label(d)} · {a.created.slice(0,10)}</small><blockquote>{a.quote}</blockquote>{a.note}</a>)}</div>:
  <div className={'pentry '+(books?'book panel':'')} key={d.id}>{!drafts&&<input type="checkbox" aria-label={'选择 '+d.title} checked={picked.includes(d.id)} onChange={()=>toggle(d.id)}/>}
    <a href={'#'+dest(d)}>{books?<div className="cover">{d.ext==='pdf'?<img src={'/personal/'+d.id+'/1.png'} alt=""/>:d.cover?<img src={d.cover} alt=""/>:<><BookOpen size={29}/><b>{d.title}</b></>}</div>:<span className="tile"><FileText size={23}/></span>}
    <div className="details"><strong>{d.title}</strong><small>{d.author?d.author+' · ':''}{d.ext.toUpperCase()}　{books?d.page+' / '+d.count+' '+label(d):d.updated.slice(0,10)}　{d.status}{d.annotations.length?' · '+d.annotations.length+' 条批注':''}</small>
    {(d.reason||d.excerpt)&&<p>{d.reason||d.excerpt}</p>}{d.tags.map(t=><span className="chip" key={t}>{t}</span>)}</div>{!books&&<ArrowRight/>}</a></div>)}</div>}
 </div>
}

