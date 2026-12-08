#!/usr/bin/env python3
"""九宮格簡報建置：
  python3 tools/build.py draft     src/deck.html → draft/index.html（草稿，所有修改先在這）
  python3 tools/build.py preplay   src/deck.html → pre-play/index.html ＋ pre-play/九宮格簡報_離線版.html（定案後才跑）
離線版會重新收字（簡報用字＋Big5 常用字）並把 Google 可變字體切片內嵌，需要能連 fonts.gstatic.com。"""
import os,re,sys,subprocess,datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T=os.path.join(R,'tools'); C=os.path.join(T,'.cache'); os.makedirs(C,exist_ok=True)
LINK_A='<link rel="preconnect" href="https://fonts.googleapis.com">'
LINK_B='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&family=Noto+Serif+TC:wght@500;700;900&display=swap">'
NOINDEX='<meta name="robots" content="noindex,nofollow">'
def src():
    s=open(os.path.join(R,'src','deck.html'),encoding='utf-8').read()
    assert LINK_A in s and LINK_B in s, '找不到 Google Fonts 連結'
    return s.replace('<head>','<head>\n'+NOINDEX,1) if NOINDEX not in s else s
def write(p,s):
    p=os.path.join(R,p); os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'w',encoding='utf-8').write(s); print('寫入',p,round(len(s.encode())/1024/1024,2),'MB')
def stamp(): return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%m/%d %H:%M')
def draft():
    s=src()
    tag=f'<div id="draft-tag" style="position:fixed;left:8px;top:6px;z-index:9999;font:12px/1.4 sans-serif;color:rgba(255,255,255,.55);background:rgba(0,0,0,.35);padding:2px 8px;border-radius:6px;pointer-events:none">草稿 {stamp()}</div>'
    s=s.replace('<div id="viewport">',tag+'\n<div id="viewport">',1)
    write('draft/index.html',s)
def offline(s):
    tmp=os.path.join(C,'deck.html'); open(tmp,'w',encoding='utf-8').write(s)
    subprocess.run([sys.executable,os.path.join(T,'chars.py'),tmp],cwd=C,check=True)
    if not os.path.exists(os.path.join(C,'css.txt')):
        import shutil; shutil.copy(os.path.join(T,'css.txt'),os.path.join(C,'css.txt'))
    subprocess.run([sys.executable,os.path.join(T,'fonts.py'),'chars_all.txt','faces_all.css'],cwd=C,check=True)
    f=open(os.path.join(C,'faces_all.css'),encoding='utf-8').read()
    i=s.index(LINK_A); j=s.index(LINK_B)+len(LINK_B)
    return s[:i]+'<style id="embedded-fonts">\n'+f+'\n</style>'+s[j:]
def preplay():
    s=src(); write('pre-play/index.html',s)
    write('pre-play/九宮格簡報_離線版.html',offline(s))
if __name__=='__main__':
    {'draft':draft,'preplay':preplay}[sys.argv[1]]()
