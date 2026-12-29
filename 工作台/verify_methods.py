"""第三期隔离验收。除了验收报告，不操作正式方法和个人资料。"""
from datetime import datetime
from tempfile import TemporaryDirectory
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright,expect
from server import LocalServer
from catalog import HERE,ROOT
from research import Research,put
from analysis_source import source
from examples_phase3 import seed,recalc
from verify import fingerprint
from method_store import calc

def refused(op):
    try: op()
    except ValueError:return
    raise AssertionError('未拒绝错误输入')

def run(tmp):
    with LocalServer(0,tmp/'vault') as s,sync_playwright() as pw:
        Thread(target=s.serve_forever,daemon=True).start()
        v=s.vault
        lab=s.lab
        seed(lab)
        rec=recalc(lab)
        db=lab.dispatch('list',{})
        assert len(db['analyses'])==3 and len(db['methods'])==3 and not db['active']
        for a in db['analyses']:
            src=source(v,a['key'])
            assert all(r['quote'] in src['parts'][r['no']-1]['text'] for r in a['rows'])
            refused(lambda:lab.inspect(dict(a,fingerprint='bad'),True))
            refused(lambda:lab.inspect(dict(a,rows=[dict(a['rows'][0],quote='错误摘录')]),True))
        for m in db['methods']:
            assert not m['tests'][0]['warning'] and m['tests'][1]['warning']
            refused(lambda:lab.dispatch('activate',dict(id=m['id'],version=1,enable=True)))
        assert calc('cash',[80,25,95,60])['warning']
        assert calc('shares',[200,2,5,196])['warning']
        assert not calc('time',[20200630,20200701,3])['warning']
        d=v.ingest({'text':'检查估值的分母。\n\n若一次性收益使利润暂时上升，需另看扣除异常项目后的利润。'})['item']
        pdf=next((ROOT/'研究底稿').rglob('qqhk.pdf'))
        book=v.ingest({'name':pdf.name},pdf.read_bytes())['item']
        src,an=lab.retrieve(book['id'],2)
        an['rows']=[dict(no=1,code='A17',role='模型分析',text='分别记录报告日期与持仓权重的分母。',quote=src['parts'][0]['text'][:11])]
        lab.inspect(an,True)
        browser=pw.chromium.launch(channel='msedge')
        p=browser.new_page(viewport={'width':1450,'height':955})
        p.set_default_timeout(9000)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append('external') if not r.url.startswith(s.url) else None)
        p.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
        def go(url): p.goto(s.url+'/#'+url,wait_until='domcontentloaded')
        def click(t):p.get_by_role('button',name=t,exact=True).first.click()
        def snap(name):
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            p.screenshot(path=HERE/'database'/('三期'+name+'.png'),animations='disabled')
        try:
            go('doc/04-08')
            p.get_by_text('拆解文章',exact=True).click()
            p.locator('.citation').first.click()
            expect(p.locator('.focus mark')).to_have_count(1)
            snap('拆解')
            p.get_by_text('金融核查',exact=True).click()
            expect(p.locator('.analysislist textarea')).to_have_count(6)
            p.get_by_text('提取方法',exact=True).click()
            p.locator('label').filter(has_text='方法名称').locator('input').fill('复核净减少')
            click('保存候选方法')
            p.locator('.versions').wait_for()
            go('methods')
            p.locator('.grid a').filter(has_text='回购后股数').wait_for()
            snap('方法库')
            p.locator('.grid a').filter(has_text='回购后股数').click()
            click('本地计算')
            expect(p.locator('[role=status]')).to_contain_text('净减少 5')
            p.locator('input[type=checkbox]').check()
            click('保存新版本')
            expect(p.locator('.versions')).to_have_value('2')
            click('启用此版')
            p.get_by_text('已启用第 2 版',exact=True).first.wait_for()
            p.select_option('.versions','1')
            expect(p.locator('fieldset input').first).to_be_disabled()
            p.select_option('.versions','2')
            expect(p.locator('.versions')).to_have_value('2')
            click('停用当前方法')
            p.get_by_text('候选方法',exact=True).first.wait_for()
            assert not lab.dispatch('list',{})['active']
            go('study/'+d['id']+'/1')
            click('添加第一条分析')
            p.locator('.analysislist textarea').last.fill('核对异常收益是否影响分母。')
            click('加入分析')
            click('保存拆解')
            p.get_by_text('已保存 · 第 1 版',exact=True).wait_for()
            assert Research(v,lab.root).retrieve(d['id'],1)[1]['rows'][0]['role']=='个人判断'
            go('convert/'+book['id'])
            p.locator('[aria-label=范围]').fill('1-2')
            click('预览范围')
            click('生成候选包')
            with p.expect_download() as zipfile:
                p.get_by_text('下载候选 ZIP').click()
            assert zipfile.value.path().stat().st_size>400
            snap('书籍')
            go('analysis')
            p.locator('[aria-label=查找资料]').fill('04-08')
            p.set_viewport_size({'width':390,'height':844})
            snap('窄屏')
            assert not errors,errors
        except Exception:
            print(p.url,p.locator('body').inner_text()[-400:],errors)
            p.screenshot(path=HERE/'database/三期排查.png')
            raise
        finally:
            browser.close()
            s.shutdown()
        return dict(tested_rows=rec,sources=len(db['analyses']),quotes=sum(len(x['rows']) for x in db['analyses']),reviewed_cases=6,
                    enable_disable=True,history_readonly=True,personal_comment=True,book_download=True,external_requests=0)
if __name__=='__main__':
    h=fingerprint()
    with TemporaryDirectory() as base:
        result=run(Path(base))
    assert fingerprint()==h
    result.update(protected=h,checked=datetime.now().astimezone().isoformat())
    put(HERE/'database/第三期验收.json',result)
    print('W13-W18 PASS')

