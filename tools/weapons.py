"""Compact duplicate weapon labels inside their original sector budgets."""
from story import *
from inventory import scan
def fixed(s,units):
 assert s
 w=min(4096,units//len(s))
 assert w>=1550,(s,w)
 return g.spaced([s],w,4096)+g.end
def weapons(write=False,verify=False):
 tr=json.loads(Path('work/translation/en/weapons.en.json').read_text())
 patches=[]
 report={}
 idx=g.read(1,0,0x202000)
 x=0x13446000
 for n in range(205):
  size=word(g.read(8,x,4),0)
  sectors=(size+2047)//2048
  key=struct.pack('<II',0x8000000+sectors,x//2048)
  assert idx.count(key)==1
  b=bytearray(g.read(8,x,sectors*2048))
  rows=list(scan(8,b[:size]))
  if rows:
   first=int(rows[0]['id'][3:],16)
   assert sum(r['bytes'] for r in rows)==size-first
   used={}
   pos=first
   old=bytes(b[:first])
   for r in rows:
    a=int(r['id'][3:],16)
    refs=[v for v in range(0,first,4) if word(old,v)==a]
    assert len(refs)==1,(n,a,refs)
    name=tr[r['sha256']]
    blob=fixed(name,43000)
    if blob not in used:
     used[blob]=pos
     b[pos:pos+len(blob)]=blob
     pos+=len(blob)
    put(b,refs[0],used[blob])
    report[f'08:{x+a:08x}']=[x,refs[0],used[blob],name]
   assert pos<=sectors*2048,(n,pos)
   put(b,0,pos)
   b[pos:]=bytes(len(b)-pos)
   if verify:assert g.read(8,x,len(b),g.dst)==b
   patches.append((8,x,b))
  x+=sectors*2048
 assert x==323856384 and len(report)==2291
 if write:Path('docs/weapons.json').write_text(json.dumps(report,indent=1))
 print('Verified weapon labels' if verify else 'Weapon labels',len(report))
 return patches
if __name__=='__main__':weapons()


