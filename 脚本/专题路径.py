from pathlib import Path as P
import json,sys,subprocess,re,os,datetime as dt
def read(f):return P(f).read_text(encoding='utf-8-sig')
def put(f,s):f=P(f);f.parent.mkdir(exist_ok=True,parents=True);f.write_text(s,encoding='utf8')
tag='01_SOXX与QQQ'
R=P('研究报告')/tag;B=P('研究底稿')/tag;D=P('共享数据');W=P('研究计划')/tag
O=B/'专题输入' if (B/'专题输入').exists() else P('研究')
def b(s):return next(O.glob('*/*'+s+'*/底稿'))
def mark(s):
 p='项目交接.md';put(p,'# 项目交接\n\n北京时间 '+dt.datetime.now().strftime('%Y-%m-%d %H:%M')+' ChatGPT桌面版。授权P01至P37，18份Word验收后停。'+s+'\n\n## 已确认的工作方式'+read(p).split('## 已确认的工作方式')[-1])
