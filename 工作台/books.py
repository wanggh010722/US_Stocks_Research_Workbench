from html import escape
from io import BytesIO
import posixpath
from urllib.parse import unquote
from zipfile import ZipFile
from threading import Lock
from defusedxml.ElementTree import fromstring
from bs4 import BeautifulSoup
import pymupdf
from sources import clean,photo

pdf_lock=Lock()

def load_book(raw,ext,folder):
    if ext=='pdf':
        with pdf_lock,pymupdf.open(stream=raw,filetype='pdf') as pdf:
            if pdf.needs_pass or not pdf.page_count:
                raise ValueError('无法读取受保护或空白 PDF')
            toc=[[page,title] for level,title,page in pdf.get_toc() if 1<=page<=len(pdf)]
            return dict(title=pdf.metadata.get('title',''),author=pdf.metadata.get('author',''),
                        count=len(pdf),toc=toc,status='可离线阅读')
    with ZipFile(BytesIO(raw)) as z:
        if sum(i.file_size for i in z.infolist())>300_000_000:
            raise ValueError('书籍解压体积超过 300 MB')
        opf=fromstring(z.read('META-INF/container.xml')).find('.//{*}rootfile').get('full-path')
        package=fromstring(z.read(opf))
        def resolve(parent,ref):
            return posixpath.normpath(posixpath.join(posixpath.dirname(parent),unquote(ref.split('#')[0])))
        files={i.get('id'):resolve(opf,i.get('href')) for i in package.findall('.//{*}manifest/{*}item')}
        cover=next((files[i.get('id')] for i in package.findall('.//{*}item') if 'cover-image' in i.get('properties','')),None)
        if not cover:
            meta=package.find('.//{*}meta[@name="cover"]')
            cover=files.get(meta.get('content')) if meta is not None else None
        toc=[]
        stats=[0,0]
        info=dict(title=package.findtext('.//{*}title',''),author=package.findtext('.//{*}creator',''),
                  published=package.findtext('.//{*}date','')[:10],status='可离线阅读')
        if cover:
            try:
                info['cover']=photo(z.read(cover),folder)
            except (ValueError,KeyError,OSError):
                pass
        for entry in package.findall('.//{*}spine/{*}itemref'):
            path=files[entry.get('idref')]
            page=BeautifulSoup(z.read(path),'html.parser')
            for svg in page.find_all('svg'):
                img=svg.find('image')
                if img and (img.get('xlink:href') or img.get('href')):
                    svg.replace_with(page.new_tag('img',src=img.get('xlink:href') or img.get('href')))
            title=page.find(['h1','h2','h3']) or page.title
            html,_,plain=clean(str(page),folder,load=lambda src:z.read(resolve(path,src)),stats=stats)
            if not plain and '<img' not in html:
                continue
            n=len(toc)+1
            toc.append([n,((title.get_text(' ',strip=True) if title else '') or plain or f'第 {n} 节')[:84]])
            (folder/f'{n}.html').write_text(html,'utf8')
        if not toc:
            raise ValueError('未找到可读章节')
        info.update(toc=toc,count=len(toc),images=stats[0],missing=stats[1])
        if stats[1]:
            info['status']='图像有缺失'
        return info

def pdf_page(folder,p,image):
    with pdf_lock,pymupdf.open(folder/'原件.pdf') as pdf:
        page=pdf[p-1]
        if image:
            scale=min(2,1800/max(1,page.rect.width,page.rect.height))
            return page.get_pixmap(matrix=pymupdf.Matrix(scale,scale),alpha=False).tobytes('png')
        text=page.get_text(sort=True).strip()
        return '<pre>'+escape(text)+'</pre>' if text else '<p>本页没有可选文字，可切换至原页并添加整页批注。</p>'

