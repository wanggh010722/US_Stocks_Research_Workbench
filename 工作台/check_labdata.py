from verify_methods import *
from labdata import *
from collections import Counter
with TemporaryDirectory() as base,LocalServer(0,Path(base)/'vault') as s,sync_playwright() as pw:
    Thread(target=s.serve_forever,daemon=True).start()
    d=s.desk
    idx=inventory()
    assert all(r['status']=='一致' for r in idx)
    results=arithmetic(s.lab)
    assert all(r['ok'] for r in results)
    db,h=prices()
    rows,lock=review(db)
    assert len(rows)==72 and all(r['left'] for r in rows)
    test=dict(基金='A',基期='1',窗=2,基价=100,阈=20,概率=70,警=1)
    a=evaluate(test,{'A':{'1':100,'2':125,'3':100}})
    assert a['event']==1 and abs(a['brier']-.09)<1e-8
    # 第 2 个价格高于均线，第 3 个成交，持有至第 4 个，下一期空仓
    x=simulate([100,110,90,99,150],3,5,2,10)
    assert x['trades']==2 and abs(x['ret']/100+1-1.1*.999**2)<1e-9,x
    b=pw.chromium.launch(channel='msedge')
    p=b.new_page(viewport={'width':1340,'height':910})
    p.set_default_timeout(7500)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    try:
        for page,term in [('data','594 / 594'),('recalc','全部相符'),('review','72 条登记'),('strategy','运行并保存')]:
            p.goto(s.url+'/#'+page)
            p.get_by_text(term).first.wait_for()
        p.locator('input[type=number]').first.fill('0')
        p.get_by_text('运行并保存').click()
        p.get_by_text('未完成，已留存').wait_for()
        p.locator('input[type=number]').first.fill('120')
        p.get_by_text('运行并保存').click()
        p.get_by_text('样本外净值').wait_for()
        p.screenshot(path=str(HERE/'database/五期.png'))
        p.reload()
        p.get_by_text('实验记录 · 2').wait_for()
        p.get_by_text('失败').last.click()
        p.get_by_text('未完成，已留存').wait_for()
        assert not errors,errors
    finally:
        print(errors,p.locator('body').inner_text()[-130:])
        b.close();s.shutdown()
    checks=d.records('实验')
    assert any(len(t.get('result',[]))==12 for t in checks)
    assert verified('20261213首次登记.csv')[1]==lock
    put(HERE/'database/第五期验收.json',dict(time=now(),items=Counter(x['group'] for x in idx),prices=h,registration=lock,waiting=len(rows),recalced=len(results),cases=['峰值重置和触阈','延时成交和双边计费','浏览器重开成功和失败实验']))
    print('第五期通过')

