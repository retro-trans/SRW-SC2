from weapons import fixed
from story import *
from inventory import scan
def objectives(write=False,verify=False):
 tr=json.loads(Path('work/translation/en/objectives.en.json').read_text())
 report={}
 patches=[]
 base=0xd61000
 while base<0x1370000:
  l=word(g.read(2,base,4),0)
  assert l>0
  limit=(l+2047)&~2047
  b=bytearray(g.read(2,base,limit))
  rows=list(scan(2,b[:l]))
  if rows:
   first=int(rows[0]['id'][3:],16)
   assert l-first==sum(r['bytes'] for r in rows)
   header=bytes(b[:first])
   pos=first
   for r in rows:
    a=int(r['id'][3:],16)
    key=f'02:{base+a:08x}'
    t=tr[key]
    assert r['sha256']==t['sha256']
    refs=[m.start() for m in re.finditer(re.escape(struct.pack('<I',a)),header) if m.start()%4==0 and first-m.start()<=0x400]
    assert len(refs)==1,(key,refs)
    ref=refs[0]
    vertical=len({v[5] for v in r['commands']})>1
    assert vertical==('vertical' in t),key
    label=t.get('vertical',t['en'])
    if vertical:
     assert all(v[4]==0 and v[5]==i*4096 for i,v in enumerate(r['commands']))
     g.codes['+']=13
     step=min(4096,max(7,r['count'])*4096//len(label))
     assert step>=2700
     blob=b''.join(g.glyph.pack(16 if i else 0,0 if c==' ' else g.codes[c]*240,4096,step,0,i*step) for i,c in enumerate(label))+g.end
    else:blob=fixed(label,81000)
    assert pos+len(blob)<=limit
    put(b,ref,pos)
    b[pos:pos+len(blob)]=blob
    patches.append((2,base+ref,b[ref:ref+4]))
    report[key]=[base,ref,pos,label]
    pos+=len(blob)
   put(b,0,pos)
   b[pos:]=bytes(limit-pos)
   patches.extend([(2,base,b[:4]),(2,base+first,b[first:])])
  base+=limit
 assert len(report)==228 and set(report)==set(tr)
 if verify:
  b=g.read(2,0,0x1370000,g.dst)
  for j,x,r in patches:assert b[x:x+len(r)]==r
 if write:Path('docs/objectives.json').write_text(json.dumps(report,indent=1))
 return patches
if __name__=='__main__':print(len(objectives()))


