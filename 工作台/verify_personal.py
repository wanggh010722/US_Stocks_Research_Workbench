"""二期验收。样本、批注及草稿都只写入独立临时目录。"""
import tempfile,json,datetime,sys
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright,expect
from catalog import ROOT,HERE,LOGO
from server import LocalServer
from personal import Vault
from check_collect import run
from verify import fingerprint
from sources import fetch

def test(tmp,phase):
    path=Path(tmp)
    print(run(path/'receipts'),flush=True)
    vault=path/'vault'
    h=next((ROOT/'研究底稿').rglob('SOXXf.html'))
    pdf=next((ROOT/'研究底稿').rglob('qqhk.pdf'))
    book=HERE/'database/sample.epub'
    if not book.exists():
        book.write_bytes(fetch('https://www.gutenberg.org/ebooks/11.epub3.images')[0])
    with LocalServer(0,vault) as s,sync_playwright() as pw:
        Thread(target=s.serve_forever,daemon=True).start()
        b=pw.chromium.launch(channel='msedge')
        p=b.new_page(viewport={'width':1390,'height':920})
        p.set_default_timeout(14000)
        failures=[]
        p.on('pageerror',lambda e:failures.append(str(e)))
        p.on('request',lambda r:failures.append(r.url) if not r.url.startswith(s.url) else None)
        p.on('response',lambda r:failures.append(r.url) if r.status>=400 else None)
        def shot(name):
            p.screenshot(path=HERE/'database'/('二期'+name+'.png'),animations='disabled')
            assert p.evaluate("document.body.scrollWidth<=innerWidth")
        def button(t):
            p.get_by_role('button',name=t,exact=True).first.click()
        def nav(t):
            p.locator('nav a[href="#'+t+'"]').click()
        def restart():
            s.vault=Vault(vault)
            p.reload(wait_until='domcontentloaded')
            p.locator('main h1,main .draftTitle').first.wait_for()
        try:
            p.goto(s.url,wait_until='networkidle')
            nav('inbox')
            button('快速随记')
            p.locator('.intake textarea').fill('验证问题：资本开支增加能否推动利润增长？')
            button('保存到收件箱')
            expect(p.locator('.pentry')).to_have_count(1)
            button('导入文件')
            p.locator('input[type=file]').set_input_files([h,pdf,book,LOGO])
            button('保存到收件箱')
            expect(p.locator('.pentry')).to_have_count(5,timeout=20000)
            shot('收件箱')
            button('保存到收件箱')
            expect(p.locator('.result').filter(has_text='已存在')).to_have_count(4,timeout=15000)
            assert len(Vault(vault).docs)==5
            p.locator('.pentry a').filter(has_text='SOXX').first.click()
            p.locator('.mgrid article').wait_for()
            assert '图像有缺失' in p.locator('.paper').inner_text()
            assert p.locator('article script').count()==0
            nav('shelf')
            expect(p.locator('.book')).to_have_count(2)
            p.locator('.cover img').first.evaluate('img=>img.decode()')
            shot('书架')
            p.locator('.book a').filter(has_text='PDF').click()
            p.locator('.pdfpage').evaluate('img=>img.decode()')
            p.locator('button[title="下一页"]').click()
            p.locator('img[alt="PDF 第 2 页"]').wait_for()
            button('切换文字摘录')
            p.locator('.mgrid article pre').wait_for()
            p.locator('article pre').evaluate("""e=>{let r=document.createRange();r.setStart(e.firstChild,0);r.setEnd(e.firstChild,12);let s=getSelection();s.removeAllRanges();s.addRange(r);e.dispatchEvent(new MouseEvent('mouseup',{bubbles:true}))}""")
            p.locator('.jot textarea').fill('复查原文第 2 页')
            button('保存高亮摘录')
            p.locator('.annotation').wait_for()
            shot('阅读')
            restart()
            expect(p.locator('[aria-label="页码"]')).to_have_value('2')
            p.locator('.annotation').wait_for()
            assert p.evaluate("CSS.highlights.get('excerpt')?.size")==1
            assert len(Vault(vault).docs)==5
            nav('shelf')
            p.locator('.book a').filter(has_text='EPUB').click()
            p.locator('select[aria-label="目录"]').select_option('3')
            expect(p.locator('[aria-label="页码"]')).to_have_value('3')
            p.locator('.jot textarea').fill('章节笔记')
            button('保存批注')
            p.locator('.annotation').wait_for()
            restart()
            expect(p.locator('[aria-label="页码"]')).to_have_value('3')
            assert len(p.locator('article').inner_text())>100
            nav('notes')
            expect(p.locator('.notes')).to_have_count(2)
            p.locator('.notes a').filter(has_text='复查原文').click()
            expect(p.locator('[aria-label="页码"]')).to_have_value('2')
            for f in (h,pdf,book,LOGO):
                d=next(d for d in s.vault.listing() if d['name']==f.name)
                assert p.request.get(s.url+'/personal/'+d['id']+'/original').body()==f.read_bytes()
            print('W07-W10 PASS',flush=True)
            if phase==12:
                from check_write import editing
                editing(p,nav,button,restart,shot,vault)
            assert not failures,failures
        except Exception:
            print(p.url,p.locator('body').inner_text()[-360:],failures[:3])
            p.screenshot(path=HERE/'database/二期排查.png')
            raise
        finally:
            b.close()
            s.shutdown()
    return dict(through=phase,roundtrip=4,duplicate=4,notes=2,pdf_page=2,epub_section=3,offline_requests=0)

if __name__=='__main__':
    start=fingerprint()
    phase=int(sys.argv[1]) if len(sys.argv)>1 else 12
    with tempfile.TemporaryDirectory() as tmp:
        result=test(tmp,phase)
    assert start==fingerprint()
    result.update(time=datetime.datetime.now().astimezone().isoformat(),originals=start)
    (HERE/'database'/f'二期W{phase}验收.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    print(result)

