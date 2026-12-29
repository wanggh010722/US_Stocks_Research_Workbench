"""隔离目录内验证收藏和重复识别。--online 额外检查公开网页。"""
import sys,tempfile,base64,json
from pathlib import Path
from personal import Vault
from catalog import ROOT,HERE,LOGO
from sources import digest

def run(root,online=False):
    v=Vault(root)
    h=next((ROOT/'研究底稿').rglob('SOXXf.html'))
    raw=h.read_bytes()
    d=v.ingest(dict(name=h.name),raw)['item']
    assert v.read(d['id'],'original')[0]==raw
    assert v.ingest(dict(name='copy.html'),raw)['duplicate']
    assert v.ingest(dict(url='http://127.0.0.1'))['item']['status']=='仅链接'
    png=base64.b64encode(LOGO.read_bytes()).decode()
    x=v.ingest(dict(name='图.html'),('<article><h1>图表</h1><script>bad()</script><img onerror="fail" src="data:image/png;base64,'+png+'"><table><tr><td>值</td></tr></table></article>').encode())['item']
    body=json.loads(v.read(x['id'],'1')[0])['body']
    assert '<table>' in body and 'bad()' not in body and 'onerror' not in body and x['images']==1
    assert v.read(x['id'],digest(LOGO.read_bytes())+'.png')[0]==LOGO.read_bytes()
    results=dict(local_html=d['status'],duplicate=True,inline_images=x['images'],unsafe_markup_removed=True,link_fallback=True)
    if online:
        r=v.ingest(dict(url='https://www.python.org/'))['item']
        assert r['hash'] and r.get('excerpt'),r
        assert Vault(root).read(r['id'],'original')[0]
        results['public_html']=[r['status'],r['images'],r['missing']]
    return results
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as base:
        result=run(base,'--online' in sys.argv)
    (HERE/'database/收件验收.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    print(result)

