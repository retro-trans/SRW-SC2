"""Patch the two end rolls, retaining the original individual attributions."""
from locations import render,Path,np,Image,json,g,hashlib
import crawl,struct,re

def draw(a,y,h,text,left=False):
 parts=text.split('|')
 w=160 if left else 256//len(parts)
 a[y:y+h,:w*len(parts)]=14
 for i,s in enumerate(parts):
  _,pic=render(s)
  im=pic.crop(pic.getbbox())
  width=min(w-9,round(im.width*h/im.height))
  x=5 if left else w*i+(w-width)//2
  a[y:y+h,x:x+width]=14-np.rint(np.asarray(im.resize((width,h),Image.Resampling.LANCZOS))*(14/255)).astype('u1')

def join(tiles):
 for a in tiles:
  assert np.array_equal(a[[0,-1]],a[[1,-2]])
 return np.vstack([tiles[0][:1],*(t[1:-1] for t in tiles),tiles[-1][-1:]])

def credits(tables,packed,write):
 data=json.loads(Path('work/translation/en/credits.en.json').read_text())
 original=[]
 for p,n,key in data['sources']:
  b=g.read(3,p,n)
  assert hashlib.sha256(b).hexdigest()==key
  if n==32768:
   a=crawl.unpack(b)
   assert crawl.pack(a)==b
  else:
   v=np.frombuffer(b,'u1')
   a=np.stack((v%16,v//16),1).reshape(-1,256)
  original.append(a)
 cast=join(original[:7])
 draw(cast,8,14,data['title'])
 for i,s in enumerate(data['cast']):
  y=44+i*17
  assert bool(s)==bool((cast[y:y+14,:160]<8).any()),(i,s)
  if s:draw(cast,y,14,s,True)
 staff=join(original[10:])
 runs={m.start():m.end() for m in re.finditer(b'\x01+',(staff.min(1)<8).tobytes())}
 for i,y,s in data['staff']:
  k=i*254+y
  start=min(runs,key=lambda p:abs(k-p))
  assert abs(start-k)<2,(s,start,k)
  draw(staff,start,runs[start]-start,s)
 for i,s in enumerate(data['roles']):
  draw(original[7+i//10],i%10*24+2,20,s)
 if write:
  for name,a in [('cast',cast),('staff',staff),('roles',np.vstack(original[7:10]))]:
   Image.fromarray(a*17).save(f'work/ui/credits-{name}.png')
 patches=[]
 for i,(p,n,key) in enumerate(data['sources']):
  name='sd38_29' if i<7 else 'sd38_50'
  table=tables[1]
  ref=table.index(f'dat/{name}.dat'.encode())-8
  size,sector=struct.unpack_from('<II',table,ref)
  assert size>>24==3 and sector*2048<=p<p+n<=(sector+(size&0xffffff))*2048
  if 7<=i<10:
   a=original[i]
   b=(a[:,::2]+16*a[:,1::2]).tobytes()
  else:
   y=(i if i<7 else i-10)*254
   a=(cast if i<7 else staff)[y:y+256].copy()
   a[[0,-1]]=a[[1,-2]]
   b=crawl.pack(a)
   assert np.array_equal(crawl.unpack(b),a)
  assert len(b)==n
  if name in packed:
   buf,base=packed[name]
   q=base+p-sector*2048
   assert hashlib.sha256(buf[q:q+n]).hexdigest()==key
   buf[q:q+n]=b
  else:patches.append((3,p,b))
 return patches

if __name__=='__main__':credits({1:g.read(1,0,0x202000)},{},True)
