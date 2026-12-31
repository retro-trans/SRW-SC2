"""Edit scene captions in the copy actually selected by the file index."""
import struct,re,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from ofl_font import BOLD
import build as g

def render(text):
 im=Image.new("L",(5000,250))
 f=ImageFont.truetype(BOLD,150)
 ImageDraw.Draw(im).text((20,0),text,font=f,fill=255)
 box=im.getbbox()
 assert box[2]<im.width
 im=im.crop(box)
 h=28
 w=min(588,round(im.width*h/im.height))
 assert w*im.height/(h*im.width)>.65,text
 # Three 256-wide strips are drawn 252 pixels apart. Neighbors repeat four columns.
 dst=Image.new('L',(760,36))
 dst.paste(im.resize((w,h),Image.Resampling.LANCZOS),((640-w)//2,4))
 a=14-np.rint(np.asarray(dst)*(14/255)).astype('u1')
 tiles=np.vstack([a[:,x:x+256] for x in (0,252,504)])
 raw=(tiles[:,::2]+16*tiles[:,1::2]).tobytes()
 buf=np.frombuffer(raw,'u1')
 tex=np.stack((buf%16,buf//16),1).reshape(108,256)
 strips=np.vsplit(tex,3)
 assert all(np.array_equal(p[:,252:],q[:,:4]) for p,q in zip(strips,strips[1:]))
 restored=np.hstack([strips[0],strips[1][:,4:],strips[2][:,4:]])
 assert np.array_equal(a,restored)
 return raw,Image.fromarray(np.rint((14-restored)*(255/14)).astype('u1'))

def locations(tables,pack,write):
 patches=[]
 report=[]
 for i,row in enumerate(json.loads(Path("work/translation/en/locations.en.json").read_text('utf8'))):
  name=row["member"]
  table=tables[row['archive']]
  ref=table.index(f"dat/{name}.dat".encode())-8
  n,sector=struct.unpack_from('<II',table,ref)
  assert n>>24==3 and row["offset"]+13824<=(n&0xffffff)*2048
  p=sector*2048+row["offset"]
  old=g.read(3,p,13824)
  assert hashlib.sha256(old).hexdigest()==row["sha256"]
  data,im=render(row['en'])
  assert len(data)==len(old)
  target=pack.get(name)
  if target is None:
   patches.append((3,p,data))
  else:
   buf,start=target
   q=start+row['offset']
   assert buf[q:q+len(old)]==old
   buf[q:q+len(old)]=data
  report.append(dict(member=name,original=p,relocated=target is not None,sha256=hashlib.sha256(data).hexdigest()))
  if write:im.save(f"work/ui/location-{i:02}.png")
 assert len(report)==39
 if write:Path("docs/locations.json").write_text(json.dumps(report,indent=1))
 return patches
