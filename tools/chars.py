import re,sys
s=open(sys.argv[1],encoding='utf-8').read()
s=re.sub(r'data:[^\'"\)\s]+','',s)
cs=set(ch for ch in s if ord(ch)>=0x2000 or 0x20<=ord(ch)<0x7f)
# big5 level-1 common chars
common=set()
for hi in range(0xA4,0xC7):
  for lo in list(range(0x40,0x7F))+list(range(0xA1,0xFF)):
    try: common.add(bytes([hi,lo]).decode('big5'))
    except: pass
print(len(cs),len(common),len(cs|common))
open('chars_deck.txt','w').write(''.join(sorted(cs)))
open('chars_all.txt','w').write(''.join(sorted(cs|common)))
