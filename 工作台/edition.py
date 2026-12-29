"""工作台草稿转原生 Word。导出与读者归档分开。"""
import re,uuid,importlib.util,tempfile,subprocess,shutil,zipfile
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET
import fitz,mistune
from bs4 import BeautifulSoup
from desk import ROOT,require,put,read,digest,now

BASE=ROOT/'模板/狂狮怒罡研报'
def convert(text,title):
    md=mistune.create_markdown(escape=True,plugins=['table'])
    soup=BeautifulSoup(md(text),'html.parser')
    require(not soup.find('img'),'草稿含图片，请在专题底稿内用正式模板配置图注和图片后生成')
    for a in soup.find_all('a'):
        url=a.get('href','')
        require(url.startswith(('http://','https://')),'仅支持网页来源链接，请核对草稿')
        a.replace_with('['+a.get_text()+']('+url+')')
    blocks=[]
    for el in soup.find_all(recursive=False):
        t=el.get_text().strip()
        if not t:continue
        if el.name=='table':
            cells=[[cell.get_text(strip=True) for cell in tr.find_all(['th','td'])] for tr in el.find_all('tr')]
            blocks.append(dict(type='table',headers=cells[0],rows=cells[1:]))
        elif el.name in ('ol','ul'):
            for i,line in enumerate(el.find_all('li',recursive=False),int(el.get('start',1))):
                blocks.append(dict(type='paragraph',text=(str(i)+'．' if el.name=='ol' else '· ')+line.get_text().strip()))
        elif el.name.startswith('h'):
            if blocks or t!=title:blocks.append(dict(type='heading',level=1 if el.name in ('h1','h2') else 2,text=t))
        else:blocks.append(dict(type='paragraph',text=t))
    require(blocks,'草稿无正文')
    return blocks

def render(folder):
    file=folder/'研报.docx'
    with zipfile.ZipFile(file) as z:
        require(z.testzip() is None,'Word 结构损坏')
        fonts=set()
        for name in z.namelist():
            if not re.fullmatch(r'word/(?:document|styles|footer\d+|header\d+)\.xml',name):continue
            for el in ET.fromstring(z.read(name)).iter():
                if el.tag.endswith('}rFonts'):
                    fonts.update(v for k,v in el.attrib.items() if k.split('}')[-1] in ['ascii','hAnsi','eastAsia','cs'])
        require(fonts and fonts<={'SimSun','宋体'},'存在非宋体设置 '+str(fonts))
    exe=shutil.which('soffice.com') or shutil.which('soffice')
    require(exe,'未找到 LibreOffice，暂时无法分页检查')
    with tempfile.TemporaryDirectory() as tmp:
        try:
            subprocess.run([exe,'-env:UserInstallation='+Path(tmp).as_uri(),'--headless','--convert-to','pdf','--outdir',tmp,str(file)],
                  creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=120,capture_output=True,check=True)
        except subprocess.SubprocessError as e:raise ValueError('分页渲染失败，请检查本机 LibreOffice') from e
        with fitz.open(Path(tmp)/'研报.pdf') as pdf:
            for p in pdf:
                require(p.get_text().strip(),'存在空白页')
                require(all(x[0]>=-1 and x[2]<p.rect.width+1 and x[3]<p.rect.height+1 for x in p.get_text('words')),'文字超出纸张范围')
                p.get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(folder/f'{p.number+1}.png')
            return len(pdf)

def draft(d,v):
    doc=d.lab.vault.docs[v['id']]
    require(doc['kind']=='草稿' and doc['revision']==v['revision'],'草稿版本变化，请刷新')
    return doc,d.lab.vault.read(v['id'],'original')[0]

def create(d,v):
    doc,raw=draft(d,v)
    title=doc['title']
    cutoff=date.fromisoformat(v['date'])
    require(cutoff<=date.today(),'截止日期不可晚于今天')
    content=dict(title=title,metadata=f'深度研究　资料截止 {cutoff}',blocks=convert(raw.decode('utf-8-sig'),title))
    key=uuid.uuid4().hex
    folder=d.root/'排版'/key
    file=folder/'研报.docx'
    spec=importlib.util.spec_from_file_location('lens_template',BASE/'生成研报.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.generate_report(content,BASE,file,BASE/'狂狮怒罡_研报模板.dotx')
    pages=render(folder)
    record=dict(id=v['id'],revision=v['revision'],title=title,source=digest(raw),key=key,created=now(),pages=pages,
                date=str(cutoff),sha=digest(file.read_bytes()))
    put(folder/'排版.json',record)
    return record

def approve(d,v):
    require(re.fullmatch('[0-9a-f]{32}',v['key']),'无效编号')
    path=d.root/'排版'/v['key']
    info=read(path/'排版.json')
    doc,raw=draft(d,info)
    require(v.get('confirmed') is True and v['sha']==info['sha']==digest((path/'研报.docx').read_bytes()) and
            doc['title']==info['title'] and digest(raw)==info['source'],'未确认或文件已变动，请重新生成')
    info['approved']=now()
    put(d.root/'定稿'/(doc['id']+'.json'),info)
    return info

def download(d,key,name):
    path=d.root/'排版'/key
    info=read(path/'排版.json')
    if name=='word':
        current=read(d.root/'定稿'/(info['id']+'.json'))
        raw=(path/'研报.docx').read_bytes()
        require(current['key']==key and digest(raw)==current['sha'],'定稿已变更')
        title=re.sub(r'[\\/:*?"<>|\x00-\x1f]','_',info['title'])[:90]
        return raw,'application/vnd.openxmlformats-officedocument.wordprocessingml.document',title+'.docx'
    require(1<=int(name)<=info['pages'],'页码无效')
    return (path/(name+'.png')).read_bytes(),'image/png'

