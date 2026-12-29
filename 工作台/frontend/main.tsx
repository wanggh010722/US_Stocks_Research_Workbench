import {ops,Office} from './manage'
import {labs,Laboratory} from './labdata'
import {Desk,titles} from './desk'
import React,{useState as state,useEffect as effect,useRef,useMemo} from 'react'
import {createRoot} from 'react-dom/client'
import {House,Books,BookOpen,Bookmarks,BookmarkSimple,MagnifyingGlass,CaretRight,ArrowUpRight,ArrowLeft,ArrowRight,ClockCounterClockwise,FileText,ListChecks,Stack,List,X,DownloadSimple,Sun,Moon,Globe,ChartBar,Cpu,TrendUp,Target,BookOpenText,CheckCircle} from '@phosphor-icons/react'
import './style.css'
import {Personal,Results,api,personalNav} from './personal'
import {Analysis} from './research'
import {StudyHub} from './studyhub'

type Report={id:string,title:string,board:string,kind:string,date:string,text:string,legacy:boolean,num:string}
type Question={code:string,title:string,status:string,note:string,doc:string,task:string}
type Library={boards:Record<string,string>,docs:Report[],questions:Question[]}
const icons={'00':Globe,'01':Stack,'02':Cpu,'03':TrendUp,'04':ChartBar}
const statusColors={'已检验':'#367767','部分完成':'#cb9f54','受阻':'#ad6960','需历史报价或预期授权':'#8498b0','待到期':'#bbb7ad'}
const pad=n=>String(n).padStart(2,'0')
const label=s=>s=='需历史报价或预期授权'?'需数据授权':s
const norm=s=>s.normalize('NFKC').toLowerCase().replace(/\s/g,'')
const go=(path)=>location.hash=path
const stored=(k,def)=>{try{return JSON.parse(localStorage.getItem('uel.'+k)??'null')??def}catch{return def}}
function pref<T>(k:string,def:T):[T,(v:T)=>void]{
  const [v,set]=state<T>(()=>stored(k,def))
  return [v,next=>{set(next);localStorage.setItem('uel.'+k,JSON.stringify(next))}]
}
const links=[['home','研究首页',House],['reports','全部报告',Books],['series','专题阅读',Stack],['questions','研究问题',ListChecks],['stars','我的书签',Bookmarks],['recent','阅读历史',ClockCounterClockwise]] as const
function Landscape(){
  const lines=useMemo(()=>Array.from({length:54},(_,k)=>{
    let path=''
    for(let i=0;i<=160;i++){
      const x=i*5,t=k/54
      const peak=(center,w)=>Math.exp(-(((x-center)/w)**2))
      const y=209+108*t-peak(269-115*t,104)*(74-48*t)-peak(549+94*t,123)*(160-70*t)-peak(790-380*t,94)*(107-25*t)
        +Math.sin(x*.023+4*t)*13+Math.sin(x*.058+3*t)*4+Math.sin(x*.106+t*5)*2
      path+=(i?'L':'M')+x+','+y.toFixed(1)
    }
    return <path key={k} d={path} opacity={.95-k*.009}/>
  }),[])
  return <svg className="mount" aria-hidden="true" viewBox="0 0 800 265" preserveAspectRatio="none">
    <defs><linearGradient id="gold"><stop stopColor="#c89d57" stopOpacity="0"/><stop offset=".46" stopColor="#ccab6d"/><stop offset=".77" stopColor="#fbe3a0"/><stop offset="1" stopColor="#b5914a"/></linearGradient></defs>
    <g fill="none" stroke="#e1c385" opacity=".22" strokeWidth=".7">
    {[66,92,118,145].map(r=><circle key={r} cx="512" cy="135" r={r}/>)}
    <path d="M512 0 V250 M300 135H740" strokeDasharray="2 6"/></g>
    <g fill="none" stroke="url(#gold)" strokeWidth=".95">{lines}</g>
  </svg>
}
function App({data}:{data:Library}){
 const {boards,docs,questions}=data
 const [route,setRoute]=state(location.hash.slice(1))
 const [page,arg]=route.split('/')
 const section5=labs[page]
 const zone=titles[page]||section5||ops[page]
 const labTitle=({analysis:'文章拆解',study:'证据与分析',convert:'书籍提取',methods:'分析方法库',method:'研究方法'} as any)[page]
 const here=page||'home', home=here=='home', reading=here=='doc'
 const personal=personalNav.find(x=>x[0]===here)?.[1]||(here==='item'?'资料阅读':here==='write'?'草稿编辑':'')
 const [items,setItems]=state([]),[issue,setIssue]=state('')
 async function reload(){try{setItems(await api(''));setIssue('')}catch{setIssue('无法加载个人资料，请检查本机服务。')}}
 effect(()=>{reload();window.addEventListener('focus',reload);return ()=>window.removeEventListener('focus',reload)},[])
 const [dark,setDark]=pref('night',false), [stars,saveStars]=pref<string[]>('stars',[]), [history,saveHistory]=pref<string[]>('history',[])
 const [drawer,showDrawer]=state(false),[query,setQuery]=state(''),[scope,setScope]=state('all'),[kind,setKind]=state('all')
 const [sort,setSort]=state('default')
 const search=useRef<HTMLInputElement>(null)
 const find=id=>docs.find(d=>d.id===id)
 const valid=ids=>ids.map(find).filter(Boolean) as Report[]
 const recent=valid(history),bookmarks=valid(stars),series=docs.filter(d=>d.board==='01')
 const active=find(arg)
 const toggle=id=>saveStars(stars.includes(id)?stars.filter(x=>x!==id):[id,...stars])
 const q=norm(query)
 const matches=s=>norm(s).includes(q)
 const matching=docs.filter(d=>matches([d.title,d.kind,boards[d.board],d.id,d.text].join(' ')))
 const matchingQ=questions.filter(i=>matches([i.code,i.title,i.note,i.status].join(' ')))
 const searching=!!q
 const navigate=()=>{setQuery('');setScope('all');setKind('all');setSort('default');showDrawer(false);window.scrollTo(0,0)}
 effect(()=>{
   function routeChange(){setRoute(location.hash.slice(1));navigate()}
   function keys(e){if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()=='k'){e.preventDefault();search.current?.focus();search.current?.select()}if(e.key==='Escape'){setQuery('');showDrawer(false);search.current?.blur()}}
   window.addEventListener('hashchange',routeChange);window.addEventListener('keydown',keys)
   return ()=>{window.removeEventListener('hashchange',routeChange);window.removeEventListener('keydown',keys)}
 },[])
 effect(()=>{if(reading&&active)saveHistory([arg,...history.filter(s=>s!==arg)].slice(0,100))},[route])
 const heading=zone||labTitle||personal||(reading?'阅读报告':links.find(a=>a[0]==here)?.[1]||'研究首页')
 effect(()=>{document.title=(reading&&active?active.title:heading)+' | US_Equity_Lens'},[route])
 const title=here==='reports'&&boards[arg]?boards[arg]:heading
 function nav(id,text,Icon,count?,selected=here===id&&!arg){
   return <a key={id} onClick={navigate} className={selected?'on':''} href={'#'+id}><Icon size={19}/><span>{text}</span>{count!==undefined&&<small>{count}</small>}</a>
 }
 function row(d:Report){
   const Icon=icons[d.board]||FileText
   const index=d.text.toLowerCase().indexOf(query.trim().toLowerCase())
   return <div className="row" key={d.id}>
     <a href={'#doc/'+d.id} onClick={navigate}>
       <span className={'tile b'+d.board}>{here==='series'&&!searching?d.num:<Icon size={21}/>}</span>
       <div className="rowmid"><strong>{d.title}</strong>
       <div className="sub"><span>{boards[d.board]}</span><i/> {d.kind}</div>
       {searching&&index>=0&&<p className="excerpt">…{d.text.slice(Math.max(0,index-24),index)}<mark>{d.text.slice(index,index+query.trim().length)}</mark>{d.text.slice(index+query.trim().length,index+query.trim().length+42)}…</p>}</div>
       <time title="数据截止">{d.date}</time>
     </a>{bookmark(d)}
   </div>
 }
 function bookmark(d){
   const on=stars.includes(d.id)
   return <button className={'icon '+(on?'saved':'')} aria-pressed={on} title={on?'移除书签':'添加书签'} onClick={()=>toggle(d.id)}><BookmarkSimple size={20} weight={on?'fill':'regular'}/></button>
 }
 function qrow(i:Question){
   return <a key={i.code} className="question" href={'#doc/'+i.doc} onClick={navigate}><b>{i.code}</b><div><strong>{i.title}</strong>
     <p>第 {i.doc.slice(3)} 册 · {find(i.doc)?.title}{i.note?'　'+i.note:''}</p></div>
     <span title={i.status}><i style={{background:statusColors[i.status]}}/>{label(i.status)}</span><CaretRight/></a>
 }
 const status=Object.keys(statusColors)
 const counts=status.map(s=>questions.filter(i=>i.status===s).length)
 let total=0
 const gradient='conic-gradient('+status.map((s,i)=>statusColors[s]+' 0 '+((total+=counts[i])*100/questions.length)+'%').join(',')+')'
 const newest=[...docs].sort((a,b)=>b.date.localeCompare(a.date))
 const picks=valid(['01-16','00-06','02-04','04-08','03-01'])
 const selected=here==='stars'?bookmarks:here==='recent'?recent:here==='series'?series:arg?docs.filter(d=>d.board===arg):docs
 const visible=selected.filter(d=>kind==='all'||d.kind===kind)
 if(sort==='date')visible.sort((a,b)=>b.date.localeCompare(a.date))
 const qstatus=status[Number(arg)]
 const qlist=questions.filter(i=>(!qstatus||i.status===qstatus)&&(scope==='all'||scope===i.doc))
 const featured=recent.find(d=>d.board=='01')
 function card(head,url,rows){
  return <section className="panel"><div className="ph"><h2>{head}</h2><a href={'#'+url}>查看全部 <ArrowRight/></a></div>{rows.map(row)}</section>
 }
 return <div className={'shell '+(dark?'dark':'')}>
  {drawer&&<button className="veil" aria-label="关闭菜单" onClick={()=>showDrawer(false)}/>}
  <aside className={drawer?'show':''}>
    <a href="#home" className="brand" onClick={navigate}><img src="/lion.png" alt=""/><div>US_Equity_Lens<small>美股研究工作台</small></div></a>
    <nav>
     <h4>工作台</h4>{links.slice(0,4).map(([id,t,I],i)=>nav(id,t,I,[null,docs.length,null,questions.length][i]??undefined,here===id&&(!arg||id==='questions')))}
     <h4>数据与实验</h4>{nav('data','数据与时效',Stack)}{nav('recalc','文章复算',ListChecks)}{nav('strategy','策略实验',TrendUp)}{nav('review','历史判断复盘',ClockCounterClockwise)}
     <h4>交叉研究</h4>{nav('topics','标的与问题',Target)}{nav('lookup','跨库检索',MagnifyingGlass)}{nav('debate','观点与引用',ListChecks)}{nav('tasks','研究任务',FileText)}
     <h4>个人资料</h4>{personalNav.map(([id,t,I])=>nav(id,t,I,id==='inbox'?items.filter(x=>x.inbox).length:undefined))}
     <h4>研究方法</h4>{nav('analysis','文章拆解',FileText,undefined,['study','analysis'].includes(page))}{nav('convert','书籍提取',BookOpenText,undefined,page==='convert')}{nav('methods','分析方法库',Target,undefined,['method','methods'].includes(page))}
     <h4>归档与维护</h4>{nav('editions','Word 定稿',FileText)}{nav('period','季度与年度',ClockCounterClockwise)}{nav('archives','备份与恢复',DownloadSimple)}
     <h4>研究板块</h4>{Object.entries(boards).map(([k,v])=>nav('reports/'+k,v,icons[k]||FileText,docs.filter(d=>d.board===k).length,route==='reports/'+k))}
     <h4>个人阅读</h4>{links.slice(4).map(([id,t,I])=>nav(id,t,I,id==='stars'?bookmarks.length:undefined))}
    </nav>
    <footer><span className="dot"/>本地运行中<span>V6.0</span></footer>
  </aside>
  <div className="workspace">
  <header>
    <button className="mobile icon" title="菜单" onClick={()=>showDrawer(true)}><List size={23}/></button>
    <div className="crumb"><a href="#home" onClick={navigate}>工作台</a><CaretRight size={13}/>{searching?'搜索结果':heading}</div>
    <div className="search"><MagnifyingGlass size={19}/><input type="search" aria-label="全局搜索" ref={search} value={query} placeholder="搜索报告、正文或研究问题" onChange={e=>{setQuery(e.target.value);window.scrollTo(0,0)}}/>{!query&&<kbd>Ctrl K</kbd>}</div>
    <button className="icon" title={dark?'浅色模式':'夜间模式'} onClick={()=>setDark(!dark)}>{dark?<Sun size={21}/>:<Moon size={21}/>}</button>
  </header>
  <main>
   {issue&&<p role="alert">{issue}</p>}
   {ops[page]&&<div hidden={searching}><Office key={route} page={page}/></div>}
   {section5&&<div hidden={searching}><Laboratory key={route} page={page}/></div>}
   {titles[page]&&<div hidden={searching}><Desk key={route} route={route}/></div>}
   {labTitle&&<div hidden={searching}>{page==='study'?<Analysis key={route} id={arg} n={Number(route.split('/')[2]||1)} focus={Number(route.split('/')[3]||0)}/>:<StudyHub key={route} route={route} docs={docs} items={items}/>}</div>}
   {personal&&<div hidden={searching}><Personal key={route} here={here} arg={arg} items={items} reload={reload}/></div>}
   {searching?<><h1>搜索结果</h1><a href={'#lookup/'+encodeURIComponent(query)} onClick={navigate}>跨库检索个人资料、方法与正文</a><p className="summary">{matching.length} 篇报告 · {matchingQ.length} 个研究问题</p>
     <Results items={items} q={query} close={navigate}/>
     {!matching.length&&!matchingQ.length&&<div className="empty">没有匹配的正式报告或研究问题。</div>}
     {!!matching.length&&<section className="panel">{matching.map(row)}</section>}
     {!!matchingQ.length&&<section className="panel"><div className="ph"><h2>相关问题</h2></div>{matchingQ.map(qrow)}</section>}</>
    :personal||labTitle||zone?null:home?<><div className="pageTitle"><h1>研究首页</h1><span>{Object.keys(boards).length} 个研究板块 <i/> {docs.length} 篇正式报告</span></div>
      <div className="feature"><Landscape/><div className="intro"><div className="eyebrow"><span/> 专题研究　/　01</div>
       <h2>SOXX <em>与</em> QQQ</h2>
       <p>iShares 半导体 ETF 与纳斯达克 100 ETF 深度研究</p>
       <div className="actions"><a className="gold" href={'#doc/'+(featured?.id||'01-00')}><BookOpen size={18}/>{featured?'继续阅读 · '+featured.num+' 册':'开始阅读'}</a>
       <a href="#series">专题目录<CaretRight size={15}/></a></div></div>
       <div className="stamp">全 {series.length} 册　 /　 数据截至 {series[0]?.date}</div>
      </div>
      <div className="grid"><div>
       {recent.length?card('继续阅读','recent',recent.slice(0,3)):null}
       {card('选读报告','reports',picks.length?picks:newest.slice(0,5))}
      </div><div>
       <section className="panel progress"><div className="ph"><h2>专题研究进度</h2><a href="#questions" title="查看研究问题"><ArrowUpRight size={20}/></a></div>
        <div className="legend"><div className="ring" style={{background:gradient}}><div><b>{questions.length}</b>研究问题</div></div>
        <div>{status.map((s,i)=><a key={s} href={'#questions/'+i} title={s}><i style={{background:statusColors[s]}}/>{label(s)}<b>{counts[i]}</b></a>)}</div></div>
        <div className="foot">SOXX 与 QQQ　·　已检验不代表假设成立</div>
       </section>
       <section className="panel guide"><div className="ph"><h2>按问题阅读</h2></div>{[['两只基金持有什么？','01'],['如何看待长期回报？','08'],['大幅回撤时如何判断？','09'],['如何安排组合仓位？','13']].map(([s,k])=><a key={k} href={'#doc/01-'+k}><span>{k}</span>{s}<CaretRight/></a>)}</section>
      </div></div></>
    :here==='questions'?<>
      <h1>研究问题</h1><p className="summary">SOXX 与 QQQ 专题 · {qlist.length} / {questions.length} 项　点击问题查阅对应报告</p>
      <div className="filters"><select aria-label="问题状态" value={qstatus||'全部状态'} onChange={e=>go(e.target.selectedIndex?'questions/'+(e.target.selectedIndex-1):'questions')}>
        {['全部状态',...status].map(s=><option key={s}>{s}</option>)}</select>
        <select aria-label="报告册号" value={scope} onChange={e=>setScope(e.target.value)}><option value="all">全部册号</option>{series.map(d=><option key={d.id} value={d.id}>{d.num} {d.title}</option>)}</select></div>
      <section className="panel">{qlist.map(qrow)}{!qlist.length&&<div className="empty">该册没有符合状态的问题。</div>}</section></>
    :reading&&active?<Reader key={active.id} d={active} boards={boards} qs={questions.filter(i=>i.doc===arg)} same={docs.filter(d=>d.board===active.board)} bookmark={bookmark(active)}/>
    :reading?<div className="empty">未找到报告。<a href="#reports">返回报告库</a></div>
    :<>
      <h1>{here==='series'?'SOXX 与 QQQ':title}</h1>
      <p className="summary">{here==='series'?'专题阅读 · 按册号排列　':here==='recent'||here==='stars'?'保存在当前浏览器　':'按数据截止日查看研究　'}{visible.length} 篇报告</p>
      <div className="filters">{here==='reports'&&<select aria-label="板块" value={arg||''} onChange={e=>go('reports'+(e.target.value?'/'+e.target.value:''))}><option value="">全部板块</option>{Object.entries(boards).map(([k,t])=><option key={k} value={k}>{t}</option>)}</select>}
        <select aria-label="研究类型" value={kind} onChange={e=>setKind(e.target.value)}><option value="all">全部研究类型</option>{[...new Set(selected.map(d=>d.kind))].map(t=><option key={t}>{t}</option>)}</select>
        {here!=='series'&&<select aria-label="排列方式" value={sort} onChange={e=>setSort(e.target.value)}><option value="default">默认顺序</option><option value="date">数据截止日降序</option></select>}
        {here==='series'&&<a href="#questions">研究问题 <ArrowRight/></a>}
      </div>
      <section className="panel">{visible.map(row)}{!visible.length&&<div className="empty">{here==='stars'?'点击报告旁的书签图标即可收藏。':'暂无记录。'} <a href="#reports">浏览报告</a></div>}</section></>}
  </main></div>
 </div>
}

function Reader({d,boards,qs,same,bookmark}){
 const [body,setBody]=state(''),[error,setError]=state(''),[size,resize]=pref('size',18)
 const [toc,setToc]=state([]),[current,setCurrent]=state('')
 const article=useRef<HTMLElement>(null)
 const markup=useMemo(()=>({__html:body}),[body])
 const ix=same.indexOf(d),key='spot.'+d.id
 const back=d.board==='01'?'series':'reports/'+d.board
 effect(()=>{fetch('/api/doc/'+d.id).then(r=>{if(!r.ok)throw Error();return r.text()}).then(setBody).catch(()=>setError('正文读取失败，请检查本机服务。'))},[])
 effect(()=>{
   if(!body)return
   const headers=Array.from(article.current.querySelectorAll('h2,h3,h4,h5,h6')) as HTMLElement[]
   setToc(headers.map(h=>[h.id,h.innerText]))
   const update=()=>{
    const visible=Array.from(article.current?.querySelectorAll('h2,h3,h4,h5,h6')??[])
    const id=visible.filter(h=>h.getBoundingClientRect().top<=135).pop()?.id||''
    setCurrent(id)
    localStorage.setItem('uel.'+key,JSON.stringify(id))
   }
   const saved=stored(key,'')
   if(saved){document.getElementById(saved)?.scrollIntoView();setCurrent(saved)}
   window.addEventListener('scroll',update)
   return ()=>window.removeEventListener('scroll',update)
 },[body])
 async function openWord(){
   try{const r=await fetch('/open/'+d.id,{method:'POST',headers:{'X-Lens':'local'}});if(!r.ok)throw Error();setError('')}
   catch{setError('未能调用本机 Word，可用下载按钮获取副本。')}
 }
 return <>
 <div className="readerbar"><a href={'#'+back}><ArrowLeft/>{boards[d.board]}</a><div>
 <a href={'#study/'+d.id} className="anlink">拆解文章</a>
 <button title="缩小字号" disabled={size<=15} onClick={()=>resize(size-1)}>A−</button>
 <button title="增大字号" disabled={size>=25} onClick={()=>resize(size+1)}>A+</button>{bookmark}
 <a className="icon" href={'/word/'+d.id} title="下载 Word 副本" download><DownloadSimple size={19}/></a>
 <button className="open" onClick={openWord}>打开 Word <ArrowUpRight/></button></div></div>
 {error&&<p role="alert">{error}</p>}
 <div className="readgrid">
 <div className="paper"><div className="eyebrow">{d.board==='01'?'第 '+d.num+' 册　·　':''}{d.kind}　 /　 数据截至 {d.date}</div>
 <h1>{d.title}</h1>
 {!body&&!error&&<p>正在读取正文…</p>}
 <article ref={article} style={{fontSize:size}} dangerouslySetInnerHTML={markup}/>
 {d.legacy&&<p className="notice">历史迁入稿。原交接包未附原始 CSV 与计算脚本，重新计算需补充数据。</p>}
 <div className="prevnext">{[ix-1,ix+1].map((n,k)=>same[n]?<a key={n} href={'#doc/'+same[n].id}>{k?'下一篇':'上一篇'} · {same[n].title}</a>:<span key={n}/>)}</div>
 </div>
 <div className="toc panel"><div className="ph"><h2>文章目录</h2></div>
 <button className={!current?'active':''} onClick={()=>window.scrollTo(0,0)}>开篇</button>
 {toc.map(([id,title])=><button key={id} className={current===id?'active':''} onClick={()=>document.getElementById(id)?.scrollIntoView()}>{title}</button>)}
 {!!qs.length&&<details><summary>相关研究问题（{qs.length}）</summary>{qs.map(i=><p key={i.code}>{i.code} · {i.title}<br/>{i.status}</p>)}</details>}
 </div></div></>
}
window.history.scrollRestoration='manual'
const root=createRoot(document.getElementById('root')!)
fetch('/api/library').then(r=>r.json()).then(data=>root.render(<App data={data}/>)).catch(()=>root.render(<p>无法读取本地索引，请重新启动工作台。</p>))

