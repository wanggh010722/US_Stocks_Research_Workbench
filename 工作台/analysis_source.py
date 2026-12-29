"""供网页和两端 Skill 使用的共同原文定位与拆解格式。"""
import json,re,sqlite3
from pathlib import Path
from bs4 import BeautifulSoup
from catalog import DB
from sources import digest,preview

FIELDS=[
 ('文章与出处','资料核查|数据截至|年报|来源|published'),
 ('要回答的问题','[？?]|问题|是否|能否|why '),
 ('核心结论','结论|判断|意味着|支持|发现|conclusion'),
 ('论证结构','本篇|本文|先看|随后|接下来|本章|chapter'),
 ('推理步骤','因为|因此|进而|所以|导致|如果|because'),
 ('关键假设','假设|假定|前提|恒定|保持不变|assum'),
 ('指标选择','比率|指标|分母|回撤|毛利率|每股|ratio'),
 ('数据与期间','来源|财年|报告期|披露|样本|数据|data'),
 ('公式与参数','[=÷×]|公式|参数|减去|期初减|计算|formula'),
 ('图表证据','^图|^表|单位|figure|table'),
 ('因果与相关','相关|因果|影响|驱动|解释|cause'),
 ('证据质量','范围|样本|误差|差异|偏差|未取得|不足'),
 ('反例与失效条件','并非|未必|不等于|无法|不能|不代表|例外|反例|unless'),
 ('其他解释','还可能|也可能|可能用于|另一个|替代|季节性'),
 ('适用边界','适用|仅|不构成|限于|不适合|局限|限制'),
 ('可复算程度','复算|检验|验证|原始|对照|未获得'),
 ('可复用步骤','方法|核对|先把|步骤|检查|应当|procedure'),
 ('关联研究','参见|详见|专题|参考|关联'),
 ('写作与表达','图示|案例|本篇|比较|对比'),
 ('后续问题','后续|还需|还要|未来|观察|追踪|进一步|待验证')]
NAMES={f'A{i:02}':v[0] for i,v in enumerate(FIELDS,1)}
AUDIT={'period':'资料可用日期与观察期间','unit':'币种、单位与会计口径','formula':'计算公式及输入','bias':'样本选择、费用和前视偏差','counter':'反例或失效条件','limit':'适用范围及未解决问题'}
ROLES=('作者原文','个人判断','模型分析')
def require(ok,message):
    if not ok:
        raise ValueError(message)

def source(vault,key,n=1):
    if re.fullmatch(r'\d{2}-\d{2}',key):
        with sqlite3.connect(DB) as db:
            row=db.execute('select meta,body from docs where id=?',(key,)).fetchone()
        db.close()
        require(row and n==1,'未找到指定报告')
        d=json.loads(row[0]);body=row[1]
        meta=dict(title=d['title'],date=d['date'],count=1,kind='正式报告',ext='docx',author='',source='',legacy=d['legacy'])
    else:
        require(re.fullmatch('[a-f0-9]{32}',key) and key in vault.docs,'未找到收藏资料')
        d=vault.docs[key]
        require(1<=n<=d['count'],'超出页码或章节范围')
        if d['kind']=='草稿':
            body=preview(vault.read(key,'version0')[0].decode())
        else:
            body=json.loads(vault.read(key,str(n))[0])['body']
        meta=dict(title=d['title'],date=d['published'],count=d['count'],kind=d['kind'],ext=d['ext'],
                  author=d['author'],source=d['source'],edition=d.get('hash',''),toc=d.get('toc',[]),revision=d['revision'])
    soup=BeautifulSoup(body,'html.parser')
    parts=[]
    def add(tag,text,links=None):
        if text.strip():
            parts.append(dict(no=len(parts)+1,tag=tag,text=text.strip(),links=links or []))
    # 不重复计入表格内的段落。PDF 保留物理页，EPUB 保留阅读分段。
    for x in soup.select('h1,h2,h3,h4,h5,h6,p,table,li,pre,blockquote,figcaption,div,section'):
        if x.find_parent(['li','table','blockquote','pre','p']):continue
        if x.name in ['div','section'] and x.find(['p','div','section','h1','h2','h3','table','li','blockquote','pre']):continue
        links=[dict(url=a['href'],title=a.get_text(strip=True)) for a in x.select('a[href]') if a['href'].startswith(('http://','https://'))]
        if x.name=='table':
            rows=[' | '.join(c.get_text(' ',strip=True) for c in r.find_all(['th','td'])) for r in x.select('tr')]
            add('table',(x.caption.get_text(strip=True)+'\n' if x.caption else '')+'\n'.join(rows),links)
        elif x.name=='pre':
            for s in re.split(r'\n\s*\n',x.get_text()):
                add('p',s)
        else:
            add(x.name,x.get_text(' ',strip=True),links)
    if not parts:add('p',soup.get_text(' ',strip=True))
    require(parts,'没有可解析文字。请先获取正文，或选择有文字的页面。')
    return dict(key=key,page=n,parts=parts,fingerprint=digest(body.encode()),**meta)

def suggest(src):
    parts=src['parts']
    result={}
    for i,(_,pattern) in enumerate(FIELDS,1):
        hits=[]
        for b in parts:
            matches=list(re.finditer(pattern,b['text'],re.I))
            score=min(len(matches),4)+(5 if i==10 and b['tag']=='table' else 0)+(3 if i==8 and b['links'] else 0)
            if score:
                pos=max(0,matches[0].start()-60) if matches else 0
                hits.append((score,b['no'],b['text'][pos:pos+160]))
        if hits:
            _,no,quote=max(hits,key=lambda x:(x[0],-x[1]))
            result[f'A{i:02}']=dict(no=no,quote=quote)
    return result

def check_rows(src,rows):
    require(isinstance(rows,list) and 0<len(rows)<=150,'至少添加一条带出处的分析')
    out=[]
    for r in rows:
        code,role,no=r['code'],r['role'],int(r['no'])
        require(code in NAMES and role in ROLES and 1<=no<=len(src['parts']),'核对分析类别、观点归属与原文段号')
        quote=r['quote'].strip()
        require(0<len(quote)<=800 and quote in src['parts'][no-1]['text'],'摘录必须能在所选段落逐字定位，最多 800 字')
        text=r.get('text','').strip()
        if role=='作者原文':
            require(not text or text==quote,'作者原文栏仅保存逐字摘录，推断请另选归属')
            text=quote
        require(0<len(text)<=4000,'请填写分析内容')
        out.append(dict(code=code,role=role,no=no,quote=quote,text=text))
    return out

