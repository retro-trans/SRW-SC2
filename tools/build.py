import os,sys,json,struct,re,hashlib,shutil
from pathlib import Path
from functools import lru_cache
import pycdlib
from PIL import Image
root=Path('work')
src=next(Path('.').glob('*.iso'))
dst=Path(os.environ.get('SC2_OUTPUT',root/'output'))/'SC2-EN-v0.8.0.iso'
sha='2ff68834cbceb45506bb7c7bf7d2a3d7f56ede33c696be28db00d5448a92b00a'
iso=pycdlib.PyCdlib()
iso.open(str(src))
def offset(j):
 if j==-2:return 0
 if j==-1:return iso.get_record(iso_path='/SLPS_257.50;1').extent_location()*2048
 return iso.get_record(iso_path=f'/DATA/DATA{j:02}.DAT;1').extent_location()*2048
def read(j,start,n,path=src):
 with path.open('rb') as f:
  f.seek(offset(j)+start)
  return f.read(n)
FONT=0x3913800
original_font=read(7,FONT,240*2268)
glyph=struct.Struct('<IIHHHH')
end=glyph.pack(65535,0,0,0,0,0)
def tile(k):
 raw=font[k*240:k*240+240]
 return Image.frombytes('L',(24,20),bytes(min(255,51*v) for b in raw for v in (b&15,b>>4)))
abc='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
codes={c:189+i for i,c in enumerate(abc)}
codes.update({str(i):1+i for i in range(10)})
codes.update({'.':246,',':247,'?':62,'!':61,'…':60,'-':12,':':253})
from ofl_font import replace_latin
font=replace_latin(original_font,codes|{'/':242,'+':13,'(':145,')':146,'%':11,'"':244,"'":2210,'\uff25':2211})
def latin():
 """Changed font tiles only. The rest of the atlas stays as shipped."""
 return [(7,FONT+k*240,font[k*240:k*240+240]) for k in range(2268) if font[k*240:k*240+240]!=original_font[k*240:k*240+240]]
# Y is unused by the text renderer. This value marks X as a proportional advance.
MARK=0x5343
WIDTH_SHA='45ec0152c1be780e270513c38e7bb158540e57cb0b66ad869812c3d45e170552'
@lru_cache(None)
def extent(k):
 l,r=tile(k).getbbox()[::2]
 # The spaced E keeps its built-in gap.
 return (3 if k==2211 else l),r
def advances(line,w):
 """Proportional cell advances for (code or None for a space) at cell width w."""
 pos=0
 xs=[]
 for i,k in enumerate(line):
  if k is None:
   xs.append(None)
   # A leading space holds the place of an icon.
   pos+=6 if i else 20
   continue
  l,r=extent(k)
  x=max(0,pos-l)
  xs.append(x)
  pos=x+r+1.6
 for i in range(len(xs)-1,-1,-1):
  if xs[i] is None:xs[i]=xs[i+1] if i+1<len(xs) else pos
 for i in range(1,len(xs)):xs[i]=max(xs[i],xs[i-1])
 xs=[round(x*w/20) for x in xs]+[round(pos*w/20)]
 return [b-a for a,b in zip(xs,xs[1:])]
def spaced(lines,w,native):
 """Encode text in no more room than fixed cells of width w would take.

 The cell grows up to nine tenths of the line height, the proportion used in
 the first game. The number of commands and their codes stay the same.
 The engine skips drawing code 0 and moves by its width field, not X.
 """
 rows=[[None if c==' ' else codes[c] for c in line] for line in lines]
 limit=w*max(map(len,rows))
 size=max(native*9//10,1)
 while max(sum(advances(r,size)) for r in rows)>limit:size-=max(1,size//200)
 return b''.join(glyph.pack(16 if y and not i else 0,(k or 0)*240,adv if k is None else size,native,adv,MARK)
  for y,r in enumerate(rows) for i,(k,adv) in enumerate(zip(r,advances(r,size))))
def layout(s,w,limit):
 lines=s.split('|')
 assert len(lines)<=3
 for line,t in enumerate(lines):
  x=0
  for token in re.findall(r'\{\d+\}|.',t):
   if token==' ':
    x+=6
    continue
   k=int(token[1:-1]) if token.startswith('{') else codes[token]
   left,_,right,_=tile(k).getbbox()
   scale=w/20
   u=max(0,x-round(left*scale))
   assert u+round(right*scale)<=limit,(s,u,limit)
   yield (16 if line and x==0 else 0,k*240,w,w,u,line*w)
   x=u+round(right*scale)+1
def digest(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def menus():
 base=0x38000
 buf=bytearray(read(2,base,0x3800))
 assert struct.unpack_from('<I',buf)[0]==0x32b0 and not any(buf[0x32b0:])
 ui=json.loads(Path('work/translation/en/menu.en.json').read_text('utf8'))
 buf[0x2290:0x2a70]=bytes(0x7e0)
 buf[0x2ad0:]=bytes(0xd30)
 pos=0x2ad0
 def put(ref,s,pos):
  struct.pack_into('<I',buf,ref,pos)
  lines=s.split('|')
  assert max(map(len,lines))<=21 and len(lines)<=2
  text=spaced(lines,3200 if s in ('Stereo','Radar','Slide','Show Comms','HP Display') else 4096,4096)
  buf[pos:pos+len(text)]=text
  pos+=len(text)
  buf[pos:pos+16]=end
  return pos+16
 assert len(ui['options'])==20 and len(ui['difficulty'])==4
 for n,s in enumerate(ui['options']):
  pos=put(0x2a70+n*4,s,pos)
 p=0x2290
 for n,s in enumerate(ui['difficulty']):
  if p+16*(len(s.replace('|',''))+1)<=0x2a70:
   p=put(0x2270+n*4,s,p)
  else:pos=put(0x2270+n*4,s,pos)
 print('menu',ui['difficulty'][0],hex(pos),'of 0x3800')
 assert pos<=0x3800
 struct.pack_into('<I',buf,0,pos)
 return (2,base,buf)

def build(write):
 ui=json.loads(Path('work/translation/en/ui.en.json').read_text('utf8'))
 # Commands with MARK in Y hold a proportional advance in X. Others use the width.
 # Main loop, then text inserted into it at run time, then the width sum used
 # for centered and right-aligned lines. All three replace the width by X.
 assert read(-1,0x41f3c,8)==bytes.fromhex('0800ee862000af8f')
 assert read(-1,0xe6744,60)==bytes(60)
 assert read(-1,0x4201c,8)==bytes.fromhex('0800ee862000af8f')
 assert hashlib.sha256(read(-1,0x41610,80)).hexdigest()==WIDTH_SHA
 patches=[(-1,0x41f3c,struct.pack('<I',0x08000000|(0x1e5744>>2))),
          # lhu v0,14(s7) / lhu t5,12(s7) / lh t6,8(s7) / xori v0,MARK / j / movz t6,t5,v0
          (-1,0xe6744,struct.pack('<6I',0x96e2000e,0x96ed000c,0x86ee0008,
           0x38420000|MARK,0x08000000|(0x140f44>>2),0x01a2700a)),
          # s0 is already past the inserted command. lhu v0,-2(s0) / lhu t5,-4(s0) ...
          (-1,0x4201c,struct.pack('<I',0x08000000|(0x1e5760>>2))),
          (-1,0xe6760,struct.pack('<6I',0x9602fffe,0x960dfffc,0x86ee0008,
           0x38420000|MARK,0x08000000|(0x141024>>2),0x01a2700a)),
          (-1,0x41610,struct.pack('<20I',0x0000102d,0x948d000e,0x948e000c,0x848f0008,
           0x39ad0000|MARK,0x01cd780a,0x004f1021,0x24840010,0x848e0000,0x05c00004,
           0x31cf0010,0x11e0fff5,0,0,0x03e00008,0,0,0,0,0))]
 patches.append(menus())
 patches.extend(latin())
 from hud import hud
 from tables import tables
 from objectives import objectives
 from chapters import chapters
 from weapons import weapons
 from crawl import crawl
 patches.extend(hud(write))
 patches.extend(tables(write))
 patches.extend(objectives(write))
 patches.extend(chapters(write))
 patches.extend(weapons(write))
 patches.extend(crawl())
 from missions import missions
 patches.extend(missions(write))
 from labels import labels
 patches.extend(labels(write))
 from battle import quotes
 patches.append(quotes())
 from story import compile_scenes


 patches.extend(compile_scenes(sorted(p.name.split('.')[0] for p in Path('work/translation/en').glob('s[dc]*.en.json')),write,include_attacks=True))
 sim=Image.new('RGB',(640,480),'#0a2060')
 for name,j,p,q,start,stop,w,limit in [('card',2,0x193b0,0x194ac,0x194b0,0x1caf0,18,422),('title',1,0x16b0,0x16c0,0x16d0,0x1af0,4096,400)]:
  old=read(j,0,stop)
  buf=bytearray(old)
  refs=[r for r in range(p,q,4) if any(old[r:r+4])]
  pos=start
  for idx,(r,s) in enumerate(zip(refs,ui[name],strict=True)):
   a=struct.unpack_from('<I',old,r)[0]
   assert start<=a<stop
   b=next(t for t in range(a,stop,16) if old[t:t+16]==end)
   tokens=[k//240 for _,k,*_ in glyph.iter_unpack(old[a:b]) if k//240 in (295,296)]
   assert tokens==list(map(int,re.findall(r'\{(\d+)\}',s)))
   rows=list(layout(s,18,400))
   if name=='title':
    rows=list(glyph.iter_unpack(spaced([s],w,4096)))
   elif idx in (0,2,9,41,42,19):
    ox,oy={0:(110,120),2:(110,141),9:(110,271),41:(142,345),42:(251,345),19:(110,395)}[idx]
    for _,k,_,_,x,y in rows:
     u=ox+round(x*20/18)
     top=oy+round(y*1.17)
     sim.paste('white',(u,top,u+20,top+21),tile(k//240).crop((0,0,20,20)).resize((20,21)))
   if name=='card':
    tagged=[]
    for n,(flag,k,width,height,x,y) in enumerate(rows):
     advance=rows[n+1][4]-x if n+1<len(rows) and rows[n+1][5]==y else width
     assert 0<advance<64
     tagged.append((flag,k,width,height,advance,MARK))
    rows=tagged
   blob=b''.join(glyph.pack(*v) for v in rows)+end
   struct.pack_into('<I',buf,r,pos)
   buf[pos:pos+len(blob)]=blob
   if idx in [0,2,9]:print(name,hex(r),hex(pos),s)
   pos+=len(blob)
  print(name,'free',stop-pos)
  assert pos<=stop
  buf[pos:stop]=bytes(stop-pos)
  patches.append((j,p,buf[p:stop]))
  if name=='card':
   delta=0x1a6b0
   assert read(j,start+delta,stop-start)==old[start:stop]
   for r in refs:
    value=struct.unpack_from('<I',buf,r)[0]+delta-0x27800
    struct.pack_into('<I',buf,r,value)
   patches.append((j,p+delta,buf[p:stop]))
 sim.save(root/'ui/preview.png')
 if not write:return
 # Repeat builds restore the previous patches instead of copying the disc again.
 log=dst.with_suffix('.ranges')
 stamp=[src.stat().st_size,src.stat().st_mtime_ns]
 state=json.loads(log.read_text()) if log.exists() and dst.exists() else None
 if state and state['source']==stamp and state['built']==[dst.stat().st_size,dst.stat().st_mtime_ns]:
  log.unlink()
  with src.open('rb') as f,dst.open('r+b') as t:
   for p,n in state['ranges']:
    f.seek(p);t.seek(p);t.write(f.read(n))
 else:
  assert digest(src)==sha
  log.unlink(missing_ok=True)
  shutil.copyfile(src,dst)
 with dst.open('r+b') as f:
  for j,p,b in patches:
   f.seek(offset(j)+p)
   f.write(b)
 for j,p,b in patches:assert read(j,p,len(b),dst)==b
 log.write_text(json.dumps(dict(source=stamp,built=[dst.stat().st_size,dst.stat().st_mtime_ns],ranges=[[offset(j)+p,len(b)] for j,p,b in patches])))
 print(dst,digest(dst))
if __name__=='__main__':build('--write' in sys.argv)


