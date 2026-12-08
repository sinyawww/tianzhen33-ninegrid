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
    cmp='''<div id="cmpbar" style="position:fixed;left:8px;top:30px;z-index:9999;font:13px/1 sans-serif;display:flex;gap:4px;align-items:center;background:rgba(0,0,0,.4);padding:4px 6px;border-radius:8px;color:rgba(255,255,255,.6)">內頁背景
<button data-bg="">原本</button><button data-bg="b">B 深色遮罩</button><button data-bg="c">C 山水下移（簡單版）</button><button data-bg="d">D 主視覺桃枝（選定）</button><span style="margin-left:10px">介面粉</span><button data-ui="">A 淺</button><button data-ui="deep">A 深 #DB5B94</button><button data-ui="lightb">B 淺</button><button data-ui="deepb">B 深 #DF5A85（選定）</button><span style="margin-left:10px">封面粉</span><button data-pk="">現行</button><button data-pk="warm">B 暖桃紅（選定）</button></div>
<style>#cmpbar button{font:inherit;color:rgba(255,255,255,.7);background:none;border:1px solid rgba(255,255,255,.25);border-radius:6px;padding:4px 8px;cursor:pointer}#cmpbar button[aria-pressed=true]{color:#fff;border-color:#FF9EC4;background:rgba(255,158,196,.25)}</style>
<script>(function(){const bar=document.getElementById('cmpbar'),st=()=>document.getElementById('stage');
function set(v){ if(v) st().dataset.bg=v; else delete st().dataset.bg; try{localStorage.setItem('ng-draft-bg3',v)}catch(e){}
 bar.querySelectorAll('button[data-bg]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.bg===v)); }
['click','mousedown','pointerdown','keydown'].forEach(t=>bar.addEventListener(t,e=>e.stopPropagation()));
function setUI(v){ if(v) st().dataset.ui=v; else delete st().dataset.ui; try{localStorage.setItem('ng-draft-ui2',v)}catch(e){}
 bar.querySelectorAll('button[data-ui]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.ui===v)); }
function setPK(v){ if(v) st().dataset.pk=v; else delete st().dataset.pk; try{localStorage.setItem('ng-draft-pk2',v)}catch(e){}
 bar.querySelectorAll('button[data-pk]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.pk===v)); }
bar.addEventListener('click',e=>{const b=e.target.closest('button'); if(!b) return; if('ui' in b.dataset) setUI(b.dataset.ui); else if('pk' in b.dataset) setPK(b.dataset.pk); else set(b.dataset.bg); b.blur();});
addEventListener('DOMContentLoaded',()=>{let v=st().dataset.bg||'';try{const x=localStorage.getItem('ng-draft-bg3');if(x!==null)v=x}catch(e){} const q=new URLSearchParams(location.search); set(q.get('bg')??v); let u=st().dataset.ui||'';try{const x=localStorage.getItem('ng-draft-ui2');if(x!==null)u=x}catch(e){} setUI(q.get('ui')??u); let k=st().dataset.pk||'';try{const x=localStorage.getItem('ng-draft-pk2');if(x!==null)k=x}catch(e){} setPK(q.get('pk')??k);});})();</script>'''
    s=s.replace('<div id="viewport">',tag+'\n'+cmp+'\n<div id="viewport">',1)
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
