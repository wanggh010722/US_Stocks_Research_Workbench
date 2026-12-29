import React,{useEffect,useRef,useState} from 'react'
import {ArrowLeft,DownloadSimple,FloppyDisk,Eye} from '@phosphor-icons/react'
import {api,msg} from './personal'
import './writer.css'

export function Writer({id,reload}){
 const [data,show]=useState(null),[status,report]=useState(''),[err,error]=useState(''),[body,preview]=useState(''),[split,setSplit]=useState(true)
 const area=useRef<HTMLTextAreaElement>(null)
 const current=useRef(null),dirty=useRef(false),saving=useRef(false),timer=useRef(0)
 const key='uel.unsaved.'+id
 function change(v){
   current.current={...current.current,...v}
   dirty.current=true
   show(current.current);report('等待保存')
   try{localStorage.setItem(key,JSON.stringify(current.current))}catch{}
   clearTimeout(timer.current)
   timer.current=window.setTimeout(save,1700)
 }
 async function save(){
   clearTimeout(timer.current)
   if(!dirty.current||saving.current)return
   const pending=current.current
   saving.current=true;report('正在保存')
   try{
     const d=await api('draft',pending)
     dirty.current=current.current!==pending
     current.current={...current.current,revision:d.revision}
     show(current.current)
     if(!dirty.current){
       if(localStorage.getItem(key)===JSON.stringify(pending))localStorage.removeItem(key)
       report('已保存 · 第 '+d.revision+' 版')
     }else{
       try{localStorage.setItem(key,JSON.stringify(current.current))}catch{}
       timer.current=window.setTimeout(save,1200)
     }
     error('');reload()
   }catch(e){error(msg(e));report('未保存')}
   finally{saving.current=false}
 }
 useEffect(()=>{
  let live=true
  async function load(){
   try{
    const items=await api(''),d=items.find(x=>x.id===id&&x.kind==='草稿')
    if(!d)throw Error('未找到草稿，请返回草稿列表')
    const text=await api(id+'/version'+d.revision)
    if(!live)return
    const fields={id,title:d.title==='未命名草稿'?'':d.title,revision:d.revision,text,tags:d.tags.join(' ')}
    current.current=fields;show(fields);report('已保存 · 第 '+d.revision+' 版')
    const raw=localStorage.getItem(key)
    if(raw){
      const old=JSON.parse(raw)
      if(old.text===fields.text&&old.title===fields.title&&old.tags===fields.tags)localStorage.removeItem(key)
      else if(confirm('本浏览器有未写入的修改，是否恢复为新版本？'))change({text:old.text,title:old.title,tags:old.tags})
    }
   }catch(e){error(msg(e))}
  }
  load()
  const keydown=e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){e.preventDefault();save()}}
  const leave=e=>{if(dirty.current){e.preventDefault();e.returnValue=true}}
  window.addEventListener('keydown',keydown);window.addEventListener('beforeunload',leave)
  return ()=>{live=false;window.removeEventListener('keydown',keydown);window.removeEventListener('beforeunload',leave);if(dirty.current)save()}
 },[id])
 useEffect(()=>{
   if(!data||!split)return
   let on=true
   const t=setTimeout(()=>api('preview',{text:data.text}).then(x=>{if(on)preview(x.body)}).catch(()=>{if(on)preview('预览失败，请检查本地服务。')}),260)
   return ()=>{on=false;clearTimeout(t)}
 },[data?.text,split])
 function insert(before,after='',hint=''){
   const a=area.current,s=a.selectionStart,end=a.selectionEnd
   const word=a.value.slice(s,end)||hint
   change({text:a.value.slice(0,s)+before+word+after+a.value.slice(end)})
   requestAnimationFrame(()=>{a.focus();a.setSelectionRange(s+before.length,s+before.length+word.length)})
 }
 async function restore(e){
  const v=e.target.value
  if(!v||!confirm('将第 '+v+' 版正文恢复到当前编辑区？已保存的版本会保留。'))return
  try{change({text:await api(id+'/version'+v)})}catch(e){error(msg(e))}
 }
 return <div className="pl writer">
  <div className="bar toolrow"><a href="#drafts"><ArrowLeft/>原创草稿</a>
    <small role="status">{status}</small><button onClick={()=>setSplit(!split)}><Eye/>{split?'专注写作':'显示预览'}</button>
    {data&&<a href={'/personal/'+id+'/original'} download onClick={e=>{if(dirty.current){e.preventDefault();error('请保存后再下载')}}}><DownloadSimple/>导出 Markdown</a>}
    <button className="primary" onClick={save}><FloppyDisk/>保存</button>
  </div>
  {err&&<p role="alert">{err}</p>}
  {data&&<section className="panel editor">
    <input className="draftTitle" aria-label="草稿标题" placeholder="写下文章标题" value={data.title} onChange={e=>change({title:e.target.value})}/>
    <input className="draftTags" placeholder="添加标签，以空格分隔" value={data.tags} onChange={e=>change({tags:e.target.value})}/>
    <div className="bar format">
      <button onClick={()=>insert('## ','','小标题')}>小标题</button>
      <button onClick={()=>insert('**','**','重点')}>加粗</button>
      <button onClick={()=>insert('> ','','引文')}>引用</button>
      <button onClick={()=>insert('- ','','条目')}>列表</button>
      <button onClick={()=>insert('[','](https://)','出处')}>链接</button>
      <button onClick={()=>insert('\n| 指标 | 结果 |\n| --- | --- |\n| ',' | 待核对 |\n','名称')}>表格</button>
      <select value="" aria-label="恢复正文版本" onChange={restore}><option value="" disabled>历史正文</option>{Array.from({length:data.revision},(_,i)=><option key={i} value={data.revision-i}>第 {data.revision-i} 版</option>)}</select>
    </div>
    <div className={split?'split':''}>
      <textarea ref={area} placeholder="开始写作，支持 Markdown 格式…" aria-label="草稿正文" value={data.text} onChange={e=>change({text:e.target.value})}/>
      {split&&<article><div className="eyebrow">阅读预览</div><h2>{data.title||'未命名草稿'}</h2><div dangerouslySetInnerHTML={{__html:body}}/></article>}
    </div><small>正文 {data.text.replace(/\s/g,'').length} 字符　·　停笔后自动保存　·　Ctrl + S 手动保存</small>
  </section>}
 </div>
}

