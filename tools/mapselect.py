"""Relocate the map selection interface using its DATA01 descriptor."""
from weapons import fixed
from story import *
from inventory import scan
def maps(pack,write=False):
 base=0x15d800
 b=bytearray(g.read(2,base,0x108b30))
 idx=g.read(1,0,0x202000)
 p=idx.index(b'dat/fselect.dat')-8
 assert struct.unpack_from('<II',idx,p)==(0x02000212,base//2048)
 tr=json.loads(Path('work/translation/en/map.en.json').read_text())
 report={}
 rows=list(scan(2,b))
 refs={}
 for off in range(0,0x10a50,4):
  refs.setdefault(word(b,off),[]).append(off)
 for n,r in enumerate(rows):
  a=int(r['id'][3:],16)
  key=f'02:{base+a:08x}'
  if key not in tr:continue
  t=tr[key]
  assert r['sha256']==t['sha256'] and t['index']==n
  s=t['en']
  h=r['commands'][0][3]
  lo,hi=next((lo,hi) for stop,lo,hi in [(204,0x15ec,0x19d0),(213,0x99b8,0x99e0),(222,0x9cd0,0x9d00),(233,0xa328,0xa340),(241,0xf5f0,0xf620),(452,0x106e4,0x10a50)] if n<stop)
  pp=[v for v in refs[a] if lo<=v<hi]
  assert len(pp)==1,(key,pp)
  if h==4096:
   blob=fixed(s,max(40500 if '/' in s or s.endswith(' only') else 61000,len(s)*1650))
  else:
   w=min(h, (208 if h==16 else 70 if n in (231,232) else 300)//len(s))
   assert w>=8,(s,w)
   blob=g.spaced([s],w,h)+g.end
  put(b,pp[0],len(b))
  report[key]=[pp[0],len(b),s]
  b+=blob
 assert set(tr)==set(report)
 put(b,0,len(b))
 b+=bytes(-len(b)%2048)
 desc=struct.pack('<II',0x9000000+len(b)//2048,len(pack)//2048)
 pack+=b
 if write:Path('docs/map.json').write_text(json.dumps(report,indent=1))
 print('Map selection',len(tr),len(b))
 return 1,p,desc
if __name__=='__main__':maps(bytearray(2048))

