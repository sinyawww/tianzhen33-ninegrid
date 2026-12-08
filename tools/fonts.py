import re,os,sys,base64,subprocess,urllib.request
chars=set(open(sys.argv[1]).read())
css=open('css.txt').read()
blocks=re.findall(r'@font-face\s*\{(.*?)\}',css,re.S)
os.makedirs('slices',exist_ok=True);os.makedirs('sub',exist_ok=True)
def rng(u):
  out=set()
  for part in u.split(','):
    part=part.strip()[2:]
    if '-' in part: a,b=part.split('-'); out|=set(range(int(a,16),int(b,16)+1))
    else: out.add(int(part,16))
  return out
faces=[];tot={}
for b in blocks:
  fam=re.search(r"font-family:\s*'([^']+)'",b).group(1)
  w=re.search(r'font-weight:\s*([^;]+);',b).group(1)
  url=re.search(r'url\((https[^)]+)\)',b).group(1)
  ur=rng(re.search(r'unicode-range:\s*([^;]+);',b).group(1))
  need=sorted(c for c in chars if ord(c) in ur)
  if not need: continue
  fn='slices/'+url.split('/')[-3]+'_'+url.split('/')[-1]
  if not os.path.exists(fn): urllib.request.urlretrieve(url,fn)
  out='sub/'+os.path.basename(fn)
  open('t.txt','w').write(''.join(need))
  subprocess.run(['pyftsubset',fn,'--text-file=t.txt','--flavor=woff2','--output-file='+out,'--layout-features=*','--no-hinting'],check=True)
  d=open(out,'rb').read(); tot[fam]=tot.get(fam,0)+len(d)
  urs=','.join('U+%X'%ord(c) for c in need)
  faces.append("@font-face{font-family:'%s';font-style:normal;font-weight:%s;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s}"%(fam,w,base64.b64encode(d).decode(),urs))
open(sys.argv[2],'w').write('\n'.join(faces))
print(len(faces),{k:round(v/1024) for k,v in tot.items()},'KB')
