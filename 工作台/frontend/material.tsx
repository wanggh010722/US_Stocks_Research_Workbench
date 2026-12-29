import React,{useState,useEffect,useRef,useMemo} from 'react'
import {ArrowLeft,ArrowRight,DownloadSimple,Highlighter,NotePencil,X} from '@phosphor-icons/react'
import {api,msg,kinds} from './personal'

function retrieve(el,a){
 if(!a.quote||a.start<0||el.textContent.slice(a.start,a.start+a.quote.length)!==a.quote)return null
 let walk=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),node,at=0,r=document.createRange()
 while(node=walk.nextNode()){
  const end=at+node.length
  if(at<=a.start&&a.start<end)r.setStart(node,a.start-at)
  if(at<a.start+a.quote.length&&end>=a.start+a.quote.length){r.setEnd(node,a.start+a.quote.length-at);return r}
  at=end
 }
 return null
}
function Metadata({d,save,close}){
 return <form className="panel intake" onSubmit={e=>{e.preventDefault();const data=Object.fromEntries(new FormData(e.currentTarget));save({...data,inbox:data.inbox==='on'})}}>
  <div className="bar"><h2>整理资料</h2><button type="button" onClick={close}><X/></button></div>
  <label>标题<input required name="title" defaultValue={d.title}/></label>
  <div className="pair"><label>作者<input name="author" defaultValue={d.author}/></label><label>发表时间<input name="published" defaultValue={d.published}/></label></div>
  <div className="pair"><label>分类<select name="kind" defaultValue={d.kind}>{kinds.map(k=><option key={k}>{k}</option>)}</select></label>
  <label>标签<input name="tags" defaultValue={d.tags.join(' ')}/></label></div>
  <label>收藏原因<textarea name="reason" defaultValue={d.reason}/></label>
  <div className="bar"><label><input name="inbox" type="checkbox" defaultChecked={d.inbox}/> 保留在收件箱</label><button className="primary">保存修改</button></div>
 </form>
}
export function Material({id,reload}){
 const [d,set]=useState(null),[body,html]=useState(''),[p,page]=useState(1),[mode,view]=useState('text')
 const [editing,edit]=useState(false),[err,error]=useState(''),[note,write]=useState(''),[selection,select]=useState(null)
 const [loading,load]=useState(true),[size,resize]=useState(18),[jump,target]=useState(location.hash.split('/')[2])
 const ref=useRef<HTMLElement>(null),seq=useRef(0),ratio=useRef(0),keep=useRef(false)
 const markup=useMemo(()=>({__html:body}),[body])
 async function open(num=0,focus=''){
  const rev=++seq.current
  load(true);error('');select(null);write('')
  try{
   let r=await api(id+'/'+(num||1))
   const mark=r.item.annotations.find(a=>a.id===focus)
   const n=mark?.page||num||r.item.page
   if(n!==(num||1))r=await api(id+'/'+n)
   if(seq.current!==rev)return
   ratio.current=num||mark?0:r.item.ratio
   set(r.item);page(n);html(r.body);target(focus)
   view(mark?.quote?'text':r.item.ext==='pdf'?(num?mode:r.item.mode||'page'):'text')
   window.scrollTo(0,0)
  }catch(e){error(msg(e))}finally{if(seq.current===rev)load(false)}
 }
 useEffect(()=>{open(0,jump)},[id])
 useEffect(()=>{
  if(!d||loading)return
  let timer,dirty=false
  function store(){
   clearTimeout(timer)
   if(!dirty)return
   dirty=false
   fetch('/personal/spot',{method:'POST',headers:{'X-Lens':'local'},body:JSON.stringify({id,page:p,mode,ratio:ratio.current}),keepalive:true}).then(r=>{if(!r.ok)error('未保存进度')}).catch(()=>error('连接中断，进度未保存'))
  }
  const restore=()=>{
   if(jump){
    const a=d.annotations.find(a=>a.id===jump)
    if(a)retrieve(ref.current,a)?.startContainer.parentElement.scrollIntoView({block:'center'})
   }else if(ratio.current)window.scrollTo(0,ratio.current*Math.max(0,document.documentElement.scrollHeight-innerHeight))
   dirty=true;store()
  }
  const image=ref.current?.querySelector('img.pdfpage')
  if(image&&!image.complete)image.addEventListener('load',restore);else restore()
  const scroll=()=>{ratio.current=Math.min(1,Math.max(0,scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight)));dirty=true;clearTimeout(timer);timer=setTimeout(store,350)}
  window.addEventListener('scroll',scroll);window.addEventListener('pagehide',store)
  return ()=>{image?.removeEventListener('load',restore);window.removeEventListener('scroll',scroll);window.removeEventListener('pagehide',store);store()}
 },[p,loading,mode])
 useEffect(()=>{
  if(!d||loading||!ref.current||!CSS.highlights)return
  const spans=d.annotations.filter(a=>a.page===p).map(a=>retrieve(ref.current,a)).filter(Boolean)
  CSS.highlights.set('excerpt',new Highlight(...spans))
  return ()=>{CSS.highlights.delete('excerpt')}
 },[d,p,loading,mode,body])
 function capture(){
  const sel=window.getSelection()
  if(!sel?.rangeCount||sel.isCollapsed)return
  const range=sel.getRangeAt(0)
  if(!ref.current?.contains(range.commonAncestorContainer))return
  const pre=document.createRange()
  pre.selectNodeContents(ref.current);pre.setEnd(range.startContainer,range.startOffset)
  select({start:pre.toString().length,quote:range.toString().slice(0,8000)})
 }
 async function change(job,data){
  try{const changed=await api(job,{id,...data});set(changed);edit(false);error('');select(null);write('');reload()}catch(e){error(msg(e))}
 }
 if(!d)return <div className="empty">{err||'正在打开资料…'}</div>
 const pdf=d.ext==='pdf'&&d.status!=='仅原件',book=d.kind==='书籍',unit=pdf?'页':'节'
 const prev=()=>open(p-1),next=()=>open(p+1)
 const controls=<div className="bar pager">
  {d.count>1&&<><button disabled={p===1||loading} title="上一页" onClick={prev}><ArrowLeft/></button>
  <label>第 <input aria-label="页码" type="number" key={p} min="1" max={d.count} defaultValue={p} onBlur={e=>{let n=Number(e.target.value);if(n>0&&n<=d.count&&n!==p&&Number.isInteger(n))open(n);else e.target.value=String(p)}} onKeyDown={e=>{if(e.key==='Enter')e.currentTarget.blur()}}/> / {d.count} {unit}</label>
  <button title="下一页" disabled={p===d.count||loading} onClick={next}><ArrowRight/></button></>}
  {pdf&&<button onClick={()=>{ratio.current=0;view(mode==='page'?'text':'page')}}>{mode==='page'?'切换文字摘录':'查看 PDF 原页'}</button>}
  {mode==='text'&&<><button onClick={()=>resize(Math.max(14,size-1))}>A−</button><button onClick={()=>resize(Math.min(28,size+1))}>A+</button></>}
 </div>
 return <div className="pl">
  <div className="bar toolrow"><a href={d.inbox?'#inbox':book?'#shelf':'#articles'}><ArrowLeft/> {d.inbox?'收件箱':book?'我的书架':'文章收藏'}</a>
    <button onClick={()=>edit(!editing)}><NotePencil/>整理资料</button>
    {body&&<a className="anlink" href={'#study/'+id+'/'+p}>拆解原文</a>}
    {book&&<a className="anlink" href={'#convert/'+id}>提取方法</a>}
    {d.hash&&<a href={'/personal/'+id+'/original'} download><DownloadSimple/>下载原件</a>}</div>
  {editing&&<Metadata d={d} close={()=>edit(false)} save={v=>change('edit',v)}/>}
  {err&&<div role="alert">{err}</div>}
  <div className="mgrid">
   <div className="paper">
    <div className="eyebrow">{d.ext.toUpperCase()}　 /　 {d.status}{!!(d.images||d.missing)&&' · 已保存 '+d.images+' 张图，缺失 '+d.missing+' 张'}</div>
    <h1>{d.title}</h1><small>{[d.author,d.published,'收藏于 '+d.created.slice(0,10)].filter(Boolean).join('　·　')}</small>
    {d.source&&<p className="source"><a href={d.source} target="_blank" rel="noreferrer">{d.source} ↗</a></p>}
    {d.warning&&<p className="notice">{d.warning}</p>}
    {d.status==='仅链接'&&<button className="primary" disabled={loading} onClick={async()=>{load(true);try{const result=await api('collect',{url:d.source,title:d.title});await reload();if(result.item.id!==id)location.hash='item/'+result.item.id;else await open()}catch(e){error(msg(e));load(false)}}}>重新获取网页</button>}
    {d.reason&&<blockquote>{d.reason}</blockquote>}
    {!!d.toc?.length&&<select aria-label="目录" value={d.toc.find(t=>t[0]===p)?.[0]||''} onChange={e=>open(Number(e.target.value))}><option disabled value="">跳转目录</option>{d.toc.map(([i,t],n)=><option value={i} key={n}>{i}　{t}</option>)}</select>}
    {controls}
    {pdf&&mode==='text'&&<p className="notice">此处供摘录。分栏、表格和特殊字符可能错位，核对数据请查看 PDF 原页。</p>}
    {loading?<p>正在读取…</p>:pdf&&mode==='page'?<article ref={ref}><img className="pdfpage" src={'/personal/'+id+'/'+p+'.png'} alt={'PDF 第 '+p+' 页'} onError={()=>error('无法读取本页')}/></article>:
     <article ref={ref} style={{fontSize:size}} onMouseUp={capture} onTouchEnd={capture} onKeyUp={capture} dangerouslySetInnerHTML={markup}/>}
    {d.count>1&&<div className="prevnext"><button disabled={p===1} onClick={prev}>上一{unit}</button>{p} / {d.count}<button disabled={p===d.count} onClick={next}>下一{unit}</button></div>}
   </div>
   <div className="panel jot">
    <h2><Highlighter/>摘录与批注</h2>
    {selection?<blockquote>{selection.quote}<button onClick={()=>select(null)} title="取消选取"><X/></button></blockquote>:<small>{mode==='page'?'可写整页批注。切换文字模式可选取摘录。':'选中正文即可高亮摘录，也可单独写批注。'}</small>}
    <textarea placeholder="写下你的理解或疑问" value={note} onChange={e=>write(e.target.value)}/>
    <button className="primary" disabled={loading||(!selection&&!note.trim())} onClick={()=>change('note',{page:p,note,...selection})}>{selection?'保存高亮摘录':'保存批注'}</button>
    {d.annotations.map(a=><div className="annotation" key={a.id}>
     <button onClick={()=>open(a.page,a.id)}>第 {a.page} {unit} · 回到原文</button>{a.quote&&<blockquote>{a.quote}</blockquote>}
     <p>{a.note}</p><button className="remove" onClick={()=>{if(confirm('删除这一条摘录和批注？'))change('remove-note',{noteId:a.id})}}>删除</button>
    </div>)}
   </div>
  </div></div>
}

