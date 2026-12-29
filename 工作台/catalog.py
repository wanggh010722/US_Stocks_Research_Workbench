"""生成可重建的只读研报索引。索引只收录正式发布的报告。"""
import html
import json
import re
import sqlite3
import struct
from pathlib import Path
from urllib.parse import unquote, urlsplit
import mistune
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPORTS = ROOT / '研究报告'
NOTES = ROOT / '研究底稿'
PLAN = ROOT / '研究计划/01_SOXX与QQQ/选题进度.md'
LOGO = ROOT / '模板/狂狮怒罡研报/资源/狂狮怒罡_狮子图标.png'
DB = HERE / 'database/catalog.sqlite3'
md = mistune.create_markdown(escape=True, hard_wrap=True, plugins=['table', 'strikethrough'])

def read(path):
    return path.read_text('utf-8-sig')

def inside(base, name):
    p = (base / name).resolve(strict=True)
    if not p.is_relative_to(base.resolve()) or not p.is_file():
        raise ValueError(name)
    return p

def series_html(data):
    # 系列正文中的竖线表格没有 Markdown 分隔行，使用出版时的结构化源文件。
    out = ['<p>'+html.escape(data['metadata'])+'</p>']
    for b in data['blocks']:
        if b['type'] == 'paragraph':
            out.append(md(b['text']))
        elif b['type'] == 'heading':
            level = min(6, int(b['level'])+1)
            out.append(f'<h{level}>'+html.escape(b['text'])+f'</h{level}>')
        elif b['type'] == 'table':
            out.append('<table><caption>'+html.escape(b['title'])+'</caption><thead>')
            for i,row in enumerate([b['headers'], *b['rows']]):
                tag = 'td' if i else 'th'
                out.append('<tr>'+''.join(f'<{tag}>'+html.escape(str(v))+f'</{tag}>' for v in row)+'</tr>')
                if not i:
                    out.append('</thead><tbody>')
            out.append('</tbody></table>')
        else:
            raise ValueError(b)
    return '\n'.join(out)

def render(folder, cfg, key, paths):
    if cfg.get('content','').endswith('.json'):
        src=series_html(json.loads(read(inside(folder,cfg['content']))))
    else:
        src=md(read(inside(folder,cfg['final_markdown'])))
    soup=BeautifulSoup(src,'html.parser')
    if soup.h1:
        soup.h1.decompose()
    for i,h in enumerate(soup.select('h2,h3,h4,h5,h6')):
        h['id']=f's{i}'
    for a in soup.find_all('a'):
        if urlsplit(a.get('href','')).scheme not in ('http','https'):
            a.unwrap()
        else:
            a['target']='_blank'
            a['rel']='noopener noreferrer'
    for i,img in enumerate(soup.select('img')):
        name=unquote(img['src'])
        p=inside(folder,name)
        if p.suffix.lower() not in {'.png','.jpg','.jpeg','.webp'}:
            raise ValueError(name)
        img['src']=f'/img/{key}/{i}'
        img['loading']='lazy'
        if p.suffix.lower()=='.png':
            with p.open('rb') as stream:
                width,height=struct.unpack('>II',stream.read(24)[16:])
            img['width'],img['height']=str(width),str(height)
        paths[img['src']]=p
        # 迁入的 Markdown 常把图片替代文字再写作下一行图注。
        if img.get('alt') and img['alt'].strip() not in img.parent.get_text(strip=True):
            caption=soup.new_tag('span')
            caption['class']='caption'
            caption.string=img['alt']
            img.insert_after(caption)
    for t in soup.select('table'):
        t.wrap(soup.new_tag('div',attrs={'class':'table-box'}))
    return str(soup), ' '.join(soup.stripped_strings)

def load_questions(docids):
    for line in read(PLAN).splitlines():
        if not re.match(r'^\| [A-Z]+\d+',line):
            continue
        code,task,title,status,ref=[x.strip() for x in line.strip('|').split('|',4)]
        m=re.match(r'\[(\d+)册\]\((.+?)\)\s*(.*)',ref)
        doc='01-'+m[1].zfill(2)
        if (PLAN.parent/unquote(m[2])).resolve()!=docids.get(doc):
            raise ValueError(f'问题 {code} 未对应正式报告')
        yield dict(code=code,task=task,title=title,status=status,doc=doc,note=m[3])

def build(db=DB):
    db.parent.mkdir(exist_ok=True,parents=True)
    paths={'/lion.png':LOGO}
    docids={}
    docs=[]
    boards={}
    for f in sorted(NOTES.glob('[0-9][0-9]_*/[0-9][0-9]_*/研究配置.json')):
        cfg=json.loads(read(f))
        if cfg['status']!='已交付':
            continue
        folder=f.parent
        board,label=folder.parent.name.split('_',1)
        idx=int(cfg['id'])
        key=f'{board}-{idx:02d}'
        if key in docids:
            raise ValueError('重复编号 '+key)
        word=(folder/cfg['final_word']).resolve(strict=True)
        if not word.is_relative_to(REPORTS / folder.parent.name) or word.suffix.lower()!='.docx':
            raise ValueError(word)
        docids[key]=word
        paths['/word/'+key]=word
        boards[board]=label
        body,plain=render(folder,cfg,key,paths)
        doc=dict(id=key,title=cfg['title'].replace('_','　'),date=cfg['as_of'],kind=cfg['type'],
                 board=board,num=f'{idx:02d}',text=plain,legacy=bool(cfg.get('migrated_from')))
        docs.append((key,json.dumps(doc,ensure_ascii=False),body))
    if not docs:
        raise ValueError('未找到已交付报告')
    questions=list(load_questions(docids))
    with sqlite3.connect(db) as conn:
        conn.execute('create table if not exists docs(id text primary key, meta text, body text)')
        conn.execute('delete from docs')
        conn.executemany('insert into docs values(?,?,?)',docs)
        saved=[json.loads(row[0]) for row in conn.execute('select meta from docs order by id')]
    conn.close()
    return dict(boards=boards,docs=saved,questions=questions),paths

if __name__=='__main__':
    data,paths=build()
    print(len(data['docs']),len(data['questions']),len(paths))

