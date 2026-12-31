from story import *
from inventory import scan
from tables import menu_blob
def chapters(write=False,verify=False):
 tr=json.loads(Path('work/translation/en/chapters.en.json').read_text())
 patches=[]
 report={}
 for base,p in [(0,0x16d20),(0x27800,0x9bd0)]:
  for x,y,a,e in [(p,p+160,p+176,p+0x2260),(p+0x2260,p+0x22b0,p+0x22b0,p+0x2690)]:
   table=bytearray(g.read(2,base+x,y-x))
   old=g.read(2,base+a,e-a)
   pool=bytearray()
   for ref in range(0,len(table),4):
    pos=word(table,ref)
    if pos in (0,0x90909090):continue
    assert a<=pos<e
    key=f'02:{base+pos:08x}'
    t=tr[key]
    stop=old.index(g.end,pos-a)+16
    assert hashlib.sha256(old[pos-a:stop]).hexdigest()==t['sha256']
    put(table,ref,a+len(pool))
    report[key]=[base,x+ref,a+len(pool),t['en']]
    pool+=encode(t['en'])[0]
   assert len(pool)<=len(old)
   pool+=bytes(len(old)-len(pool))
   patches.extend([(2,base+x,table),(2,base+a,pool)])
 if verify:
  for _,a,b in patches:assert g.read(2,a,len(b),g.dst)==b
 assert set(report)==set(tr)
 if write:Path('docs/chapters.json').write_text(json.dumps(report,indent=1))
 return patches

def bonus(pack,write=False):
 g.codes.update({'%':11,'+':13})
 tr=json.loads(Path('work/translation/en/bonus.en.json').read_text())
 b=bytearray(g.read(2,0x3b800,0x25610))
 rows=list(scan(2,b))
 assert len(rows)==len(tr)
 refs={}
 occupied={int(r['id'][3:],16)+k for r in rows for k in range(0,r['bytes'],4)}
 for p in range(0,len(b),4):
  v=word(b,p)
  if p not in occupied and p<v<len(b) and v%16==0:refs.setdefault(v,[]).append(p)
 report={}
 pool=bytearray()
 used={}
 for r in rows:
  a=int(r['id'][3:],16)
  key=f'02:{0x3b800+a:08x}'
  t=tr[key]
  assert t['sha256']==r['sha256']
  pp=[p for p in refs.get(a,[]) if 0<a-p<0x10000]
  assert len(pp)==1,(key,pp)
  msg=menu_blob(t['en'],r)
  if msg not in used:
   used[msg]=len(b)+len(pool)
   pool+=msg
  put(b,pp[0],used[msg])
  report[key]=[pp[0],used[msg],t['en']]
 b+=pool
 put(b,0,len(b))
 b+=bytes(-len(b)%2048)
 desc=struct.pack('<II',0x9000000+len(b)//2048,len(pack)//2048)
 pack+=b
 patches=[]
 for off in [0x73ad4,0x1faba0]:
  assert g.read(1,off,17)==struct.pack('<II',0x0200004b,119)+b'dat/bonus'
  patches.append((1,off,desc))
 if write:Path('docs/bonus.json').write_text(json.dumps(report,indent=1))
 return patches
if __name__=='__main__':chapters();bonus(bytearray(2048))



