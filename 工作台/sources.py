"""将外部材料转换为受限的本地阅读副本。原件从不作为网页执行。"""
from base64 import b64decode
from hashlib import sha256
from html import escape
from http.client import HTTPSConnection, HTTPConnection
import ipaddress
from io import BytesIO
import socket
import re
import time
from urllib.parse import urlsplit,urljoin,quote,unquote
from bs4 import BeautifulSoup, Comment
from PIL import Image
import mistune

def digest(b):
    return sha256(b).hexdigest()

def public(url):
    u=urlsplit(url)
    if (u.scheme not in ('http','https') or not u.hostname or u.username is not None
            or u.password is not None or u.port not in (None,80,443)
            or re.search(r'[\x00-\x20\\]',url)):
        raise ValueError('只支持公开的 HTTP 或 HTTPS 网址')
    return u

def fetch(url,limit=8_000_000,timeout=10):
    for _ in range(5):
        u=public(url)
        cls=HTTPSConnection if u.scheme=='https' else HTTPConnection
        conn=cls(u.hostname.encode('idna').decode(),u.port,timeout=timeout)
        addresses=socket.getaddrinfo(conn.host,conn.port,type=socket.SOCK_STREAM)
        for addr in addresses:
            ip=ipaddress.ip_address(addr[4][0])
            if not ip.is_global or ip.is_multicast:
                raise ValueError('仅允许访问公网地址')
        # 使用已核对的目标地址，TLS 证书和 Host 仍校验原域名。
        conn._create_connection=lambda address,*args,**kw: socket.create_connection((addresses[0][4][0],conn.port),timeout)
        try:
            conn.request('GET',quote(u.path or '/',safe='/%:@!$&()*+,;=-._~')+
                ('?'+quote(u.query,safe='=&%/?+;:,') if u.query else ''),
                headers={'User-Agent':'US_Equity_Lens/2 offline reader','Accept-Encoding':'identity'})
            res=conn.getresponse()
            if res.status in (301,302,303,307,308) and res.getheader('Location'):
                url=urljoin(url,res.getheader('Location'))
                continue
            if res.status!=200:
                raise ValueError('网站返回 HTTP '+str(res.status))
            content=res.read(limit+1)
            if not content or len(content)>limit:
                raise ValueError('网页为空或超过大小限制')
            return content,res.headers.get_content_type(),url
        finally:
            conn.close()
    raise ValueError('重定向过多')

def photo(raw,folder):
    if len(raw)>20000000:
        raise ValueError('图片过大')
    with Image.open(BytesIO(raw)) as im:
        ext={'PNG':'png','JPEG':'jpeg','WEBP':'webp','GIF':'gif','BMP':'bmp'}[im.format]
        if im.width*im.height>45_000_000:
            raise ValueError('图片像素过多')
        im.verify()
    name=digest(raw)+'.'+ext
    (folder/name).write_bytes(raw)
    return '/personal/'+folder.name+'/'+name

def clean(raw,folder=None,base='',load=None,stats=None):
    if stats is None:
        stats=[0,0]
    soup=BeautifulSoup(raw,'html.parser')
    def meta(*keys):
        for k in keys:
            m=soup.find('meta',attrs={'name':k}) or soup.find('meta',property=k)
            if m and m.get('content'):
                return m['content'].strip()[:240]
        return ''
    title=meta('og:title') or (soup.title or soup.h1 or soup).get_text(' ',strip=True)[:160]
    info=dict(title=title,author=meta('author','article:author'),published=meta('article:published_time','date'))
    for x in soup.select('head,script,style,link,button,form,input,iframe,object,embed,nav,aside,noscript,template,video,audio,canvas,svg,math,footer'):
        x.decompose()
    root=soup.find(id='js_content') or soup.find('article') or soup.find('main') or soup.body or soup
    for t in root.find_all(string=lambda x:isinstance(x,Comment)):
        t.extract()
    allowed=set('p div section span figure figcaption blockquote h1 h2 h3 h4 h5 h6 b i em strong s sub sup hr br pre code small ul ol li a table caption thead tbody tfoot tr th td img dl dt dd mark'.split())
    for x in root.find_all(True):
        if x.name not in allowed:
            x.unwrap()
            continue
        attrs=x.attrs
        x.attrs={}
        if x.name=='a':
            href=urljoin(base,attrs.get('href',''))
            if href.startswith(('https://','http://')):
                x.attrs=dict(href=href,target='_blank',rel='noopener noreferrer')
        if x.name in ('td','th'):
            for k in ('colspan','rowspan'):
                if str(attrs.get(k,'')).isdigit():
                    x[k]=attrs[k]
        if x.name=='img':
            alt=attrs.get('alt','')[:200]
            src=attrs.get('data-src') or attrs.get('data-original') or attrs.get('src','')
            try:
                if not folder or not src:
                    raise ValueError()
                if src.startswith('data:image/') and ';base64,' in src:
                    blob=b64decode(src.split(',',1)[1])
                elif load:
                    blob=load(src)
                else:
                    raise ValueError()
                x.attrs={'src':photo(blob,folder),'alt':alt,'loading':'lazy'}
                stats[0]+=1
            except Exception:
                x.replace_with('〔图片未保存 '+alt+'〕')
                stats[1]+=1
    for t in root.find_all('table'):
        t.wrap(soup.new_tag('div',attrs={'class':'table-box'}))
    return root.decode_contents(),info,root.get_text(' ',strip=True)

def preview(text):
    return clean(mistune.create_markdown(escape=True,plugins=['table','strikethrough'])(text))[0]

def article(raw,folder,base=''):
    start=time.monotonic()
    stats=[0,0]
    budget=45_000_000
    def image(src):
        nonlocal budget
        if time.monotonic()-start>25 or stats[0]+stats[1]>=48 or budget<=0:
            raise ValueError()
        blob,_,_=fetch(urljoin(base,src),min(budget,8_000_000),4)
        budget-=len(blob)
        return blob
    body,info,plain=clean(raw,folder,base,image if base else None,stats)
    info.update(images=stats[0],missing=stats[1],excerpt=plain[:150])
    if not plain and not stats[0]:
        info['status']='仅原件'
        info['warning']='页面没有可提取的静态正文'
    elif stats[1]:
        info['status']='图像有缺失'
    else:
        info['status']='可离线阅读'
    (folder/'1.html').write_text(body,'utf8')
    return info

def convert(raw,ext,folder,base=''):
    if ext in ('htm','html'):
        return article(raw,folder,base)
    if ext in ('epub','pdf'):
        from books import load_book
        return load_book(raw,ext,folder)
    if ext in ('jpg','jpeg','png','gif','webp','bmp'):
        body='<img src="'+photo(raw,folder)+'" alt="收藏原图">'
    elif ext=='docx':
        from docx import Document
        from docx.table import Table
        doc=Document(BytesIO(raw))
        def tohtml(item):
            if isinstance(item,Table):
                return '<div class="table-box"><table>'+''.join('<tr>'+''.join('<td>'+escape(c.text)+'</td>' for c in row.cells)+'</tr>' for row in item.rows)+'</table></div>'
            tag='h2' if item.style and item.style.name.startswith('Heading') else 'p'
            return '<'+tag+'>'+escape(item.text)+'</'+tag+'>'
        body=''.join(map(tohtml,doc.iter_inner_content()))
        (folder/'1.html').write_text(body,'utf8')
        return dict(status='文字与表格',warning='插图、公式及原排版请下载原件查看')
    elif ext in ('txt','md','csv','py','json'):
        try:
            text=raw.decode('utf-8-sig')
        except UnicodeDecodeError:
            text=raw.decode('gb18030')
        body=preview(text) if ext=='md' else '<pre>'+escape(text)+'</pre>'
    elif ext in ('xlsx','xls'):
        return dict(status='仅原件',warning='请下载原件查看工作表')
    else:
        raise ValueError('暂不支持此格式')
    (folder/'1.html').write_text(body,'utf8')
    return dict(status='可离线阅读')

