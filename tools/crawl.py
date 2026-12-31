"""Opening crawl, eight 4-bit GS textures uploaded as PSMCT32."""
from ofl_font import BOLD
import build as g,json
from pathlib import Path
from PIL import ImageDraw,ImageFont
import numpy as np
from PIL import Image
def perm(w,h):
 y,x=np.indices((h,w))
 pg=y//128*(w//128)+x//128
 col=(y>>1&1)|(x>>2&6)|(x&1)<<3|(y&1)<<4|(x&2)<<4|((x>>2^y>>1^y>>2)&1)<<6|(y&12)<<5
 block=(y>>4&1)|(x>>4&2)|(y>>3&4)|(x>>3&8)|(y>>2&16)
 u=(block&1)*8+(block&4)*4+(block&16)*2+((col>>3)&1)+((col>>4)&6)
 v=(block&2)*4+(block&8)*2+((col>>4)&1)+((col>>6)&6)
 return ((pg//(w//128)*32+v)*(w//2)+pg%(w//128)*64+u)*8+(col&7)
def unpack(b):
 a=np.frombuffer(b,'u1');return np.stack((a%16,a//16),1).ravel()[perm(256,256)]
def images(b):
 return [unpack(b[0x18040+j*0x8060:0x20040+j*0x8060]) for j in range(8)]

BASE=0x9641800
START=0x18040
STRIDE=0x8060
def pack(tile):
 v=np.empty(65536,'u1')
 v[perm(256,256)]=tile
 return (v[::2]+v[1::2]*16).tobytes()
# Each 256 x 256 tile holds 254 x 254 of the picture. The outer pixels repeat their
# neighbours for filtering, and the game lays the tiles out 254 pixels apart.
CELL=254
def render():
 rows=json.loads(Path('work/translation/en/crawl.en.json').read_text('utf8'))
 im=Image.new('L',(CELL*2,CELL*4),0)
 for i,(para,y,cap) in enumerate(zip(rows,[5,117,251,431,566,724,836,881],[4,5,7,5,6,4,1,6],strict=True)):
  assert len(para)==cap
  for pt in range(22,16,-1):
   big=ImageFont.truetype(BOLD,pt*8)
   # Whole-pixel advances close up the word gaps at this size. Set the line at
   # eight times the size with a wider space, then reduce it.
   gap=round(pt*8*.3)
   def measure(s):return sum(big.getlength(v) for v in s.split(' '))+gap*s.count(' ')
   if all(measure(s)<495*8 for s in para):break
  print('crawl',i,pt,para[0])
  for j,s in enumerate(para):
   base=y-1-y//256*2+round(j*22.5)+16
   strip=Image.new('L',(512*8,32*8))
   pen=ImageDraw.Draw(strip)
   x=CELL*8-measure(s)/2
   for v in s.split(' '):
    pen.text((round(x),22*8),v,font=big,fill=255,anchor='ls')
    x+=big.getlength(v)+gap
   small=strip.resize((512,32),Image.Resampling.LANCZOS)
   x0,y0,x1,y1=small.getbbox()
   assert 4<=x0<x1<=CELL*2-4 and 0<=base-22+y0<base-22+y1<=CELL*4,(s,x0,y0,x1,y1)
   im.paste(255,(0,base-22),small)
 return (14-np.rint(np.array(im)* (14/255))).astype('u1')
def crawl():
 b=g.read(3,BASE,0x5d000)
 assert b[:4]==bytes.fromhex('78cf0500')
 a=render()
 patches=[]
 for i,old in enumerate(images(b)):
  p=START+STRIDE*i
  assert pack(old)==b[p:p+32768]
  assert np.array_equal(np.pad(old[1:-1,1:-1],1,'edge'),old)
  y=i//2*CELL;x=i%2*CELL
  tile=np.pad(a[y:y+CELL,x:x+CELL],1,'edge')
  raw=pack(tile)
  assert np.array_equal(unpack(raw),tile)
  patches.append((3,BASE+p,raw))
 Image.fromarray(a*17).save('work/ui/crawl-preview.png')
 return patches
if __name__=='__main__':crawl()

