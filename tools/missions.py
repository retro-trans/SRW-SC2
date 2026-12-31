"""Rebuild mission banners in their original 4-bit direct-upload texture slots."""
from pathlib import Path
import hashlib,json,re,struct
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from ofl_font import BOLD
import build as g
from functools import lru_cache

@lru_cache(None)
def perm8(w,h):
 y,x=np.indices((h,w))
 return (y&~15)*w+(x&~15)*2+((((y&~3)>>1)+(y&1))&7)*w*2+((x+(((y+2)>>2)&1)*4)&7)*4+((y>>1)&1)+((x>>2)&2)

@lru_cache(1)
def defeat(buf):
 assert hashlib.sha256(buf).hexdigest()=='2967efc6d6e49e320b37c7dd31af9aaa66ced51cf20945b20fc676f5eee33e5a'
 rows,cols=slice(32,62),slice(65,255)
 tex=np.frombuffer(buf,'u1',65536,128).copy()
 lookup=perm8(256,256)[rows,cols]
 used=np.unique(tex[lookup])
 ix=used.astype(int)
 clut=(ix&~24)+((ix&8)<<1)+((ix&16)>>1)
 palette=np.frombuffer(buf,'u1',1024,0x100e0).reshape(256,4)[clut,0].astype(int)
 nearest=used[np.argmin(abs(palette[:,None]-np.arange(256)),axis=0)]
 im=Image.new('L',(900,220))
 f=ImageFont.truetype(BOLD,160)
 ImageDraw.Draw(im).text((20,0),'DEFEAT',font=f,fill=255)
 label=Image.new('L',(190,30))
 label.paste(im.crop(im.getbbox()).resize((178,26),Image.Resampling.LANCZOS),(6,2))
 tex[lookup]=nearest[np.asarray(label)]
 assert np.all(np.isin(tex[lookup],used))
 return tex.tobytes()

HEADER=struct.pack('<12I',16,0x7e70,0,0,27,0,256,20,0,0,256,252)
# Original 597 x 80 draw, including the UV offsets used by all five passes.
STRIPS=((2,2,253),(1,86,254),(1,170,90))
def unpack(b):
 v=np.frombuffer(b,'u1')
 return np.stack((v%16,v//16),1).reshape(252,256)
def stitch(a):
 return np.hstack([a[y:y+80,x:x+w] for x,y,w in STRIPS])
def draw(lines):
 assert 1<=len(lines)<=2
 h=80//len(lines)
 a=np.full((80,597),14,'u1')
 font=ImageFont.truetype(BOLD,144)
 inks=[]
 for line in lines:
  tmp=Image.new('L',(4500,300))
  ImageDraw.Draw(tmp).text((40,10),line,font=font,fill=255)
  box=tmp.getbbox()
  assert box and box[2]<tmp.width and box[3]<tmp.height
  inks.append(tmp.crop(box))
 # Reduce the type size of long banners before squeezing it past 82 percent.
 height=min([h-6,48]+[int(580/.82*im.height/im.width) for im in inks])
 assert height>=30,lines
 for j,(line,tmp) in enumerate(zip(lines,inks)):
  width=min(580,round(tmp.width*height/tmp.height))
  assert width*tmp.height/(height*tmp.width)>.8,line
  x=(597-width)//2
  y=h*j+(h-height)//2
  ink=np.asarray(tmp.resize((width,height),Image.Resampling.LANCZOS))
  a[y:y+height,x:x+width]=14-np.rint(ink*(14/255)).astype('u1')
 return a
def pack(a):
 t=np.full((252,256),14,'u1')
 pos=0
 for x,y,w in STRIPS:
  t[y:y+80,x:x+w]=a[:,pos:pos+w]
  if pos:t[y:y+80,x-1]=a[:,pos-1]
  if pos+w<597:t[y:y+80,x+w]=a[:,pos+w]
  pos+=w
 b=(t[:,::2]+16*t[:,1::2]).tobytes()
 assert len(b)==0x7e00 and np.array_equal(stitch(unpack(b)),a)
 return b
def missions(write=False):
 tr=json.loads(Path('work/translation/en/missions.en.json').read_text('utf8'))
 idx=g.read(2,0,0x1300000)
 seen={}
 patches=[]
 report={}
 for m in re.finditer(rb'dat/sd\w+ms\d\d\.dat',idx):
  k=m[0][4:-4].decode()
  n,s=struct.unpack_from('<II',idx,m.start()-8)
  assert n>>24==3
  if k in seen:
   assert seen[k]==(n,s)
   continue
  seen[k]=(n,s)
  b=g.read(3,s*2048,(n&0xffffff)*2048)
  header=struct.pack('<4I',32,0x10080,0x104e0,0x10940)
  assert b.count(header)==1
  h=b.index(header)
  patches.append((3,s*2048+h+128,defeat(b[h:h+0x10da0])))
  for num,r in enumerate(re.finditer(re.escape(HEADER),b)):
   p=r.start()+0x70
   a=unpack(b[p:p+0x7e00])
   assert a.max()==14
   key=hashlib.sha256(a.tobytes()).hexdigest()
   text=tr[key]
   pixel=draw(text)
   patches.append((3,s*2048+p,pack(pixel)))
   report[f'{k}-{num}']=dict(offset=s*2048+p,key=key,en=text)
   if write:
    Image.fromarray(pixel*17).save(f'work/ui/{k}-{num}.png')
 assert len(seen)==102 and len(report)==214 and {r['key'] for r in report.values()}==set(tr)
 if write:Path('docs/missions.json').write_text(json.dumps(report,indent=1))
 print(len(tr),'distinct banners in',len(report),'slots')
 return patches
if __name__=='__main__':missions(True)
