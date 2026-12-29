from verify_methods import *
from personal import Vault
from manage import backup,restore
from desk import digest,now
from labdata import inventory,review,prices
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from time import perf_counter
import json,shutil,zipfile,os
from types import SimpleNamespace

def audit():
    orig=fingerprint()
    assert orig=='2c1185a1a4d696610ff6895e5ab8a088a23156b185fc25e38e2a940603e38db9'
    result={}
    with TemporaryDirectory() as base,LocalServer(0,Path(base)/'个人资料库') as s,sync_playwright() as pw:
        Thread(target=s.serve_forever,daemon=True).start()
        d=s.desk
        v=s.vault
        a=v.ingest(dict(text='孤立资料。检查回购和自由现金流。'))['item']
        ann=v.update('note',dict(id=a['id'],quote='回购',note='检查股本变化',page=1))
        doc=v.update('draft',dict(title='本地计算与复核记录',text='本页用于检查表格和正文在本地导出时的排版。\n\n## 复核内容\n\n|项目|输入|结果|\n|---|---|---|\n|表内关系|5 减 2|3|\n\n来源见[本地项目说明](https://example.com)。'))
        start=perf_counter()
        db=d.dispatch('overview',{})
        cold=perf_counter()-start
        start=perf_counter()
        for q in ['自由现金流','回购','SOXX','QQQ','样本外']:
            assert d.dispatch('lookup',dict(q=q))['results']
        times=(perf_counter()-start)/5
        result.update(index=db['total'],cold_seconds=round(cold,3),avg_query_ms=round(times*1000,2))
        print(result,flush=True)
        assert d.dispatch('lookup',dict(q='股本变化',kind='批注'))['total']==1
        for path,origin,code in [('/research/desk-admin-backup','https://example.com',403),('/edition/../word',None,404),('/api/doc/../../AGENTS.md',None,404),('/personal/'+a['id']+'/../../server.py',None,404)]:
            try:urlopen(Request(s.url+path,data=b'{}' if origin else None,headers={'Origin':origin,'X-Lens':'local'} if origin else {}));assert False
            except HTTPError as e:assert e.code==code
        refused(lambda:restore(d,'../bad'))
        b=pw.chromium.launch(channel='msedge')
        p=b.new_page(viewport={'width':1280,'height':860})
        p.set_default_timeout(8000)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url) if not r.url.startswith(s.url) else None)
        try:
            p.goto(s.url+'/#editions')
            p.get_by_text('打开原创草稿').click()
            p.wait_for_url('**/#drafts')
            p.goto(s.url+'/#editions')
            p.locator('.desk select').select_option(doc['id'])
            p.locator('input[type=date]').fill('2026-12-11')
            p.get_by_text('生成逐页预览').click()
            p.locator('.desk img').wait_for(timeout=135000)
            p.wait_for_function('document.querySelector(".desk img").naturalWidth>0')
            info=d.dispatch('admin-editions',{})['pending'][0]
            url=s.url+'/edition/'+info['key']+'/word'
            try:urlopen(url);assert False
            except HTTPError as e:assert e.code==404
            p.locator('.desk input[type=checkbox]').check()
            p.get_by_text('确认定稿',exact=True).click()
            p.get_by_text('下载 Word').last.wait_for()
            content=urlopen(url).read()
            assert digest(content)==info['sha']
            from docx import Document
            from io import BytesIO
            word=Document(BytesIO(content))
            assert len(word.tables)==1 and word.tables[0].cell(1,2).text=='3'
            shutil.copy(d.root/'排版'/info['key']/'1.png',HERE/'database/排版.png')
            result.update(pages=info['pages'],template='SimSun, native table, approved content identical')
            p.goto(s.url+'/#period')
            p.locator('.desk textarea').fill('测试记录')
            p.get_by_text('保存本期记录').click()
            p.get_by_text('复盘记录 · 1').wait_for()
            p.locator('.desk select').select_option('2026')
            p.get_by_text('51',exact=True).last.wait_for()
            p.goto(s.url+'/#archives')
            p.evaluate("localStorage.setItem('uel.test', '[]')")
            p.get_by_text('创建本机备份').click()
            p.get_by_text('恢复到新目录并校验').click()
            p.get_by_text('独立恢复已核对').wait_for()
            target=next((d.maintenance/'恢复').iterdir())
            db2=Vault(target/'个人资料库')
            assert db2.docs[a['id']]['annotations']==ann['annotations']
            assert db2.read(doc['id'],'original')==v.read(doc['id'],'original')
            assert json.loads((target/'工作台/本机维护/浏览器.json').read_text('utf8'))['uel.test']=='[]'
            z=next((d.maintenance/'备份').glob('*.zip'))
            z.write_bytes(b'broken')
            refused(lambda:restore(d,z.stem))
            result.update(notes=1,draft=True,browser=True,blocked='cross-origin, traversal, tampered ZIP, unapproved Word')
            p.set_viewport_size(dict(width=390,height=844))
            for route,sel in [('strategy','.desk button.solid'),('lookup/回购','.hit'),('review','.desk table'),('data','.desk table'),('editions','.desk select'),('period','.desk textarea'),('archives','.desk button.solid')]:
                p.goto(s.url+'/#'+route)
                p.locator(sel).first.wait_for()
                width=p.evaluate('document.documentElement.scrollWidth')
                assert width<=391,(route,width)
            assert not errors,errors
            result.update(mobile='390 px, 7 views',external_requests=0)
        finally:
            print(errors,p.url,p.locator('body').inner_text()[-220:],flush=True)
            b.close();s.shutdown()
    with TemporaryDirectory() as base:
        isolated=SimpleNamespace(maintenance=Path(base)/'本机维护')
        item=backup(isolated,{})
        restored=restore(isolated,item['id'])
        assert item['files']==restored['files']
        copy=Path(restored['path'])
        assert len(list((copy/'研究报告').rglob('*.docx')))==51
        assert next((copy/'研究底稿').rglob('20261213首次登记.csv')).read_bytes()==next((ROOT/'研究底稿').rglob('20261213首次登记.csv')).read_bytes()
        result.update(full_restore=item['files'],bytes=item['size'])
    assert fingerprint()==orig
    result.update(checked=now(),originals=orig)
    put(HERE/'database/第六期验收.json',result)
    print(result)

if __name__=='__main__':audit()

