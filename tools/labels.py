"""Replace individual menu labels, preserving both direct and PSMCT32 uploads."""
from ofl_font import BOLD
import build as g, crawl
import json, hashlib, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path

SCALE=8
FACE=ImageFont.truetype(BOLD,100*SCALE)
TALL=-FACE.getbbox('d',anchor='ls')[1]/100/SCALE
DEEP=FACE.getbbox('p',anchor='ls')[3]/100/SCALE
NARROW=.9

def size(height):
 """One em size for each band of heights, so neighbouring labels match."""
 fit=(height-1)/(TALL+DEEP)
 if height<20:return min(17,fit)
 if height<=22:return 19
 return int((height-3)/(TALL+DEEP))

def natural(label,em):
 x0,_,x1,_=ImageFont.truetype(BOLD,round(em*SCALE)).getbbox(label,anchor='ls')
 return (x1-x0)/SCALE*NARROW

def draw(label,width,height,blur=False,max=0,em=0,align='c',x=None,base=None):
 """Draw at a fixed size on a shared baseline. Letters are never stretched to fill
 the region. A label too long for its space is narrowed, and the ratio returned.
 max is the widest ink its sprite shows. align puts a word beside its neighbour."""
 if not label.strip():return np.zeros((height,width),'u1'),1
 em=em or (height*.5 if blur else size(height))
 font=ImageFont.truetype(BOLD,round(em*SCALE))
 out=Image.new('L',(width,height))
 x0,_,x1,_=font.getbbox(label,anchor='ls')
 w=natural(label,em)
 ratio=min(1,min(max or width-2,width-2)/w)
 if base is None:base=round(height/2+em*(TALL-DEEP)/2)
 im=Image.new('L',(x1-x0,height*SCALE))
 ImageDraw.Draw(im).text((-x0,base*SCALE),label,font=font,fill=255,anchor='ls')
 w=round(w*ratio)
 if x is None:x=dict(l=2,c=(width-w)//2,r=width-3-w)[align] if w<=width-5 else (width-w)//2
 assert 0<=x and x+w<=width,label
 out.paste(im.resize((w,height),Image.Resampling.LANCZOS),(x,0))
 if blur:out=out.filter(ImageFilter.GaussianBlur(1.55))
 return np.rint(np.asarray(out)/17).astype('u1'),ratio

def labels(write=False):
 patches=[]
 report={}
 tight=[]
 tables=json.loads(Path('work/translation/en/labels.en.json').read_text('utf8'))
 for k,table in tables.items():
  p=table['header']
  tag,_,_,fmt,_,_,w,h=struct.unpack('<8I',g.read(7,p,32))
  assert tag==27 and (fmt==20 or (fmt,w,h)==(0,128,64))
  b=g.read(7,p+96,w*h//2 if fmt else 32768)
  assert hashlib.sha256(b).hexdigest()==table['sha256']
  if fmt:
   a=np.frombuffer(b,'u1')
   a=np.stack((a%16,a//16),1).reshape(h,w)
  else:a=crawl.unpack(b)
  mask=np.zeros_like(a)
  for x,y,r,s,t,*opts in table['regions']:
   assert 0<=x<r<=a.shape[1] and 0<=y<s<=a.shape[0]
   assert not mask[y:s,x:r].any(),(k,t)
   mask[y:s,x:r]=1
   a[y:s,x:r],ratio=draw(t.lstrip('~'),r-x,s-y,t.startswith('~'),**(opts[0] if opts else {}))
   if ratio<.8:tight.append((k,t,round(ratio,2)))
  if write:
   Image.fromarray(a*17).save(f'work/ui/menu-{k}.png')
  after=(a[:,::2]+a[:,1::2]*16).tobytes() if fmt else crawl.pack(a)
  assert len(after)==len(b)
  if not fmt:assert np.array_equal(crawl.unpack(after),a)
  patches.append((7,p+96,after))
  report[k]=dict(offset=p+96,bytes=len(after),sha256=hashlib.sha256(after).hexdigest(),regions=len(table['regions']))
 for row in json.loads(Path('work/translation/en/sprites.en.json').read_text()):
  p=row['offset']
  original=bytes.fromhex(row['before'])
  j=row.get('archive',2)
  assert g.read(j,p,len(original))==original
  patches.append((j,p,struct.pack('<5H2h',*row['sprite'])))
 if write:Path('docs/labels.json').write_text(json.dumps(report,indent=1))
 print('Menu labels',sum(r['regions'] for r in report.values()),'in',len(report),'textures')
 if write:print('Narrowed below 80%',tight)
 return patches

if __name__=='__main__':labels(True)
