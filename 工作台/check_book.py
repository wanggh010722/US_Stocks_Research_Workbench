from pathlib import Path
import json,zipfile,tempfile
from catalog import ROOT,HERE
from personal import Vault
from research import Research
from book_adapter import engine

def verify(tmp):
    v=Vault(tmp/'private')
    lab=Research(v,tmp/'methods')
    output={}
    for f in [HERE/'database/sample.epub',next((ROOT/'研究底稿').rglob('qqhk.pdf'))]:
        d=v.ingest({'name':f.name},f.read_bytes())['item']
        opt={'key':d['id'],'range':'1-2'}
        r=lab.dispatch('plan',opt)
        output[d['ext']]=[r['spine'],r['count'],r['chars']]
        try:lab.dispatch('package',dict(opt,stamp=r['stamp']))
        except ValueError:pass
        else:raise AssertionError('未经分析生成了候选')
    key=opt['key']
    s,a=lab.retrieve(key,2)
    a['rows']=[dict(role='模型分析',code='A17',no=1,quote=s['parts'][0]['text'][:12],
                    text='提取持仓权重时核对报告日期和单位，再区分基金整体与前十大持仓。分栏以原页为准。')]
    lab.inspect(a,True)
    try: lab.dispatch('package',dict(opt,stamp=r['stamp']))
    except ValueError: pass
    else: raise AssertionError('预览失效')
    r=lab.dispatch('plan',opt)
    package=lab.dispatch('package',dict(opt,stamp=r['stamp']))
    path=next((tmp/'methods').rglob('candidate.zip'))
    with zipfile.ZipFile(path) as z:
        assert not z.testzip()
        assert len(z.namelist())==6
        assert 'A17' in z.read(next(x for x in z.namelist() if 'cheatsheet' in x)).decode()
    output.update(files=package['files'],engine=engine()[2](str(path.parent/'SKILL.md'))[:20],stale_rejected=True)
    return output
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t:
        result=verify(Path(t))
    print(result)
    (HERE/'database/书籍核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')

