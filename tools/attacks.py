"""Expand indexed DATA08 attack scenes without touching the two unused placeholders."""
from story import *
from inventory import scan
def attacks(pack,write=False):
 translations=json.loads(Path('work/translation/en/attacks.en.json').read_text('utf8'))
 index=g.read(1,0,0x202000)
 missions=g.read(2,0,0x1370000)
 x=0
 cursor=0
 patches=[]
 report={}
 for n in range(114):
  size=word(g.read(8,x,4),0)
  sectors=(size+2047)//2048
  key=struct.pack('<II',0x8000000+sectors,x//2048)
  if n in (84,113):
   assert key not in index and cursor<=x
   x+=sectors*2048
   cursor=x
   continue
  p=index.index(key)
  assert index.count(key)==1 and index[p+8:p+12]==b'dat/'
  original=g.read(8,x,size)
  b=bytearray(original)
  b+=bytes(-size%16)
  rows=list(scan(8,original))
  refs={int(r['id'][3:],16):[] for r in rows}
  if rows:
   lower=min(refs)
   for off,(v,) in enumerate(struct.iter_unpack('<I',original[:size//4*4])):
    if v>=lower and v in refs:refs[v].append(off*4)
  sub={}
  for r in rows:
   a=int(r['id'][3:],16)
   t=translations[r['sha256']]
   refs[a]=[v for v in refs[a] if 0<a-v<0x4000]
   assert len(refs[a])==1,(n,hex(a),refs[a])
   ref=refs[a][0]
   assert ref<a
   h=r['commands'][0][3]
   msg,lines,w=encode(t['en'],t['name'],h if h>30 else 20)
   assert len(lines)<=2,t
   for k in range(0,len(msg)-16,16):
    struct.pack_into('<H',msg,k+10,h)
   put(b,ref,len(b))
   sub[f'08:{x+a:08x}']=[ref,len(b),r['sha256'],h,lines]
   b+=msg
  put(b,0,len(b))
  b+=bytes(-len(b)%2048)
  boundary=0x8b48000 if n<84 else 0xb613000
  if cursor+len(b)>boundary:
   j=9
   out=len(pack)
   pack+=b
  else:
   j=8
   out=cursor
   patches.append((8,out,b))
   cursor+=len(b)
  descriptor=struct.pack('<II',(j<<24)+len(b)//2048,out//2048)
  patches.append((1,p,descriptor))
  # Scripted transformations also load via a mission-local descriptor.
  copies=[]
  for hit in re.finditer(re.escape(key),missions):
   q=hit.start()
   assert q%4==0 and missions[q:q+24]==index[p:p+24]
   copies.append(q)
   patches.append((2,q,descriptor))
  report[n]=dict(descriptor=p,mission_offsets=copies,archive=j,start=out,size=len(b),records=sub)
  x+=sectors*2048
 assert x==0xb654800
 assert sum(len(v['mission_offsets']) for v in report.values())==10
 print('Attack scenes',len(report),'records',sum(len(s['records']) for s in report.values()))
 if write:Path('docs/attacks.json').write_text(json.dumps(report,indent=1))
 return patches
if __name__=='__main__':attacks(bytearray(2048))

