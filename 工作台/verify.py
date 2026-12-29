"""第一期验收，使用临时端口、隔离浏览器和只读的本地输入。"""
from collections import Counter
from hashlib import sha256
from datetime import datetime
import json
from threading import Thread
from urllib.request import urlopen
from unittest.mock import patch
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, expect
from server import LocalServer
from catalog import ROOT, HERE, PLAN, NOTES, REPORTS

def fingerprint():
    files=sorted([*REPORTS.rglob('*.docx'),*NOTES.rglob('20261213首次登记.csv'),PLAN])
    files=[p for p in files if not p.name.startswith('~')]
    return sha256(b''.join(sha256(p.read_bytes()).digest() for p in files)).hexdigest()

def verify(s):
    def get(path):
        with urlopen(s.url+path,timeout=5) as r:
            return r.read()
    assert get('/health')==b'US_Equity_Lens/1'
    data=json.loads(get('/api/library'))
    docs=data['docs']
    counts=Counter(d['board'] for d in docs)
    assert counts=={'00':12,'01':18,'02':10,'03':3,'04':8},counts
    assert [d['num'] for d in docs if d['board']=='01']==[f'{n:02d}' for n in range(18)]
    assert sum(d['legacy'] for d in docs)==33
    assert len(set(v for k,v in s.paths.items() if k.startswith('/word/')))==51
    assert len(list((NOTES/'01_SOXX与QQQ/专题输入').rglob('研究配置.json')))==23
    assert len(set(q['code'] for q in data['questions']))==179
    states=Counter(i['status'] for i in data['questions'])
    assert states=={'已检验':96,'部分完成':39,'受阻':37,'需历史报价或预期授权':6,'待到期':1}
    images=tables=series=0
    for d in docs:
        page=BeautifulSoup(get('/api/doc/'+d['id']).decode(),'html.parser')
        assert page.h2 and len(page.get_text())>100,d
        assert not page.find(['script','iframe'])
        assert all(a['href'].startswith(('https://','http://')) for a in page.select('a'))
        for img in page.find_all('img'):
            assert get(img['src']).startswith(b'\x89PNG')
            images+=1
        assert get('/word/'+d['id'])==s.paths['/word/'+d['id']].read_bytes()
        tables+=len(page.select('table'))
        if d['board']=='01':
            series+=len(page.select('table'))
    assert images==51 and series==131,(images,series)
    print('reports, questions, images, tables, series tables',len(docs),len(data['questions']),images,tables,series,flush=True)
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge',headless=True)
        p=b.new_page(viewport={'width':1400,'height':920})
        errors=[]
        p.set_default_timeout(4500)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
        p.on('request',lambda r:errors.append('external '+r.url) if not r.url.startswith(s.url) else None)
        p.goto(s.url,wait_until='networkidle')
        def shot(name):
            assert p.evaluate("document.body.scrollWidth<=innerWidth"),name
            p.screenshot(path=HERE/'database'/f'{name}.png',animations='disabled')
        shot('home')
        p.locator('.gold').click()
        p.wait_for_selector('article table')
        assert '133.75' in p.inner_text('article')
        shot('report')
        with patch('server.os.startfile') as open_doc:
            with p.expect_response('**/open/01-00'):
                p.locator('.open').click()
            open_doc.assert_called_once_with(s.paths['/word/01-00'])
        p.locator('.readerbar [title="添加书签"]').click()
        p.locator('nav a[href="#stars"]').click()
        p.locator('.row').first.wait_for()
        assert p.locator('.row').count()==1
        p.reload(wait_until='networkidle')
        assert p.locator('.row').count()==1
        p.locator('nav a[href="#series"]').click()
        p.wait_for_selector('.row a[href="#doc/01-17"]')
        assert p.locator('.row').count()==18
        p.locator('nav a[href="#reports"]').click()
        p.wait_for_selector('select[aria-label="板块"]')
        assert p.locator('.row').count()==51
        p.select_option('select[aria-label="板块"]','04')
        expect(p.locator('.row')).to_have_count(8)
        p.locator('nav a[href="#questions"]').click()
        p.wait_for_selector('.question')
        assert p.locator('.question').count()==179
        p.select_option('select[aria-label="问题状态"]','受阻')
        expect(p.locator('.question')).to_have_count(37)
        p.select_option('select[aria-label="报告册号"]','01-03')
        p.locator('.question').filter(has_text='C03').first.click()
        p.wait_for_selector('article h2')
        assert '#doc/01-03' in p.url
        p.keyboard.press('Control+k')
        p.locator('input').fill('股数桥接')
        p.wait_for_selector('.excerpt')
        p.locator('.row a[href="#doc/04-08"]').click()
        p.wait_for_selector('article table')
        assert '微软' in p.inner_text('article')
        p.locator('.toc button').nth(1).click()
        expect(p.locator('.toc button').nth(1)).to_have_class('active')
        assert p.evaluate("JSON.parse(localStorage.getItem('uel.spot.04-08'))")=='s0'
        p.reload(wait_until='networkidle')
        expect(p.locator('#s0')).to_be_in_viewport()
        assert p.evaluate("window.scrollY>0")
        p.locator('[title="夜间模式"]').click()
        p.wait_for_selector('.dark')
        shot('night')
        p.locator('[title="浅色模式"]').click()
        p.goto(s.url+'/#doc/00-01')
        img=p.locator('article img').first
        img.wait_for(state='attached')
        img.scroll_into_view_if_needed()
        img.evaluate('img=>img.decode()')
        expect(img).to_be_visible()
        shot('figure')
        p.locator('.toc button').first.click()
        p.set_viewport_size({'width':390,'height':844})
        shot('mobile')
        p.locator('.mobile').click()
        p.locator('nav a[href="#home"]').click()
        p.wait_for_selector('.gold')
        shot('compact')
        assert not errors,errors
        version=b.version
        b.close()
    return dict(boards=counts,questions=states,local_images=images,web_tables=tables,series_tables=series,
                browser='Edge '+version,word='51 files byte matched, os.startfile mocked',external_requests=0)

if __name__=='__main__':
    start=fingerprint()
    assert start=='2c1185a1a4d696610ff6895e5ab8a088a23156b185fc25e38e2a940603e38db9',start
    with LocalServer(0) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        try:
            report=verify(server)
        finally:
            server.shutdown()
    assert fingerprint()==start
    report.update(originals=start,checked=datetime.now().astimezone().isoformat())
    (HERE/'database/第一期验收.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
    print('PASS',report)

