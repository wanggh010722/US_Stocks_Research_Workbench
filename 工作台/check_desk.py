from verify_methods import *
import sys,subprocess,json,time
with TemporaryDirectory() as base,LocalServer(0,Path(base)/'vault') as s,sync_playwright() as pw:
    Thread(target=s.serve_forever,daemon=True).start()
    seed(s.lab)
    d=s.desk
    result=d.dispatch('overview',{})
    assert len(result['questions'])==179
    evidence={}
    for q,id in [('FCF','04-06'),('buyback','04-08'),('过拟合','04-04')]:
        pair=[]
        for expand in [False,True]:
            rows=d.dispatch('lookup',dict(q=q,expand=expand,kind='报告'))
            pair.append(next((i+1 for i,r in enumerate(rows['results']) if r['id'].startswith(id+':')),None))
        evidence[q]=pair
    print(evidence,flush=True)
    refs=[d.search(dict(q=q,kind='报告'))['results'][0] for q in ['自由现金流','回购']]
    d.dispatch('connect',dict(text='口径复核',relation='观点冲突',refs=refs))
    refused(lambda:d.dispatch('newtask',dict(text='test',refs=[dict(refs[0],stamp='abc')])))
    task=d.dispatch('newtask',dict(text='核对两项定义',refs=refs))
    f=Path(base)/'response.txt'
    def cli(job,actor,version,ok=True):
        f.write_text(actor+str(version),'utf8')
        cp=subprocess.run([sys.executable,'-X','utf8',str(HERE/'desk.py'),job,task['id'],'--actor',actor,'--version',str(version),'--file',str(f),'--port',str(s.server_port)],capture_output=True)
        assert (cp.returncode==0)==ok,cp.stderr
        if ok:return json.loads(cp.stdout)
    cli('claim','Codex',1)
    cli('savepoint','Codex',2)
    assert cli('task','Antigravity',3)['answer']=='Codex2'
    cli('finish','Antigravity',3,False)
    cli('handoff','Codex',3)
    cli('claim','Antigravity',4)
    cli('finish','Antigravity',4,False)
    assert cli('finish','Antigravity',5)['status']=='已完成'
    b=pw.chromium.launch(channel='msedge')
    p=b.new_page(viewport={'width':1320,'height':850})
    p.set_default_timeout(6000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    try:
        for route,selector in [('topics','.indexrow'),('topic/C03','.deck a[href^="#doc"]'),('tasks','.cites'),('debate','.cites'),('lookup/自由现金流','.hit a')]:
            p.goto(s.url+'/#'+route)
            p.locator(selector).first.wait_for()
        p.screenshot(path=str(HERE/'database/四期.png'))
        p.locator('.hit a[href^="#study"]').first.click()
        p.wait_for_url('**/#study/**')
        assert not errors,errors
    finally:
        print(errors,p.locator('body').inner_text()[-170:])
        b.close();s.shutdown()
    assert all(x[1] for x in evidence.values())
    put(HERE/'database/第四期验收.json',dict(time=datetime.now().isoformat(),index=result['total'],top35=evidence,roles='CLI 独立进程模拟双端，中断回读、拒绝越权和过期版本、交接完成',browser=True))
    print('第四期通过')

