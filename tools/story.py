"""Relocate expanded stories into a sector-aligned DATA09 extension."""
import binascii,sys,struct,re,json,hashlib
from pathlib import Path
from functools import lru_cache
from PIL import Image
import build as g
PADDING=0x1159
PAD_SECTORS=1024000
UDF_BASE=268
APOS=2210
g.codes["'"]=APOS
g.codes.update({'+':13,'%':11,'♪':2198,'★':2199,'○':255,'×':256,'△':257,'□':258,'(':145,')':146,'"':244,'/':242})
def word(b,n):return struct.unpack_from('<I',b,n)[0]
def put(b,n,v):struct.pack_into('<I',b,n,v)
def rawread(a,size,path=g.src):
 with path.open('rb') as f:
  f.seek(a)
  return f.read(size)
def relocate_files(payload):
 assert len(payload)%2048==0
 n=len(payload)//2048
 assert 0<n<PAD_SECTORS
 patches=[(-2,PADDING*2048,payload)]
 for name,directory,entry,old,oldsize,new,size in [
 ('DUMMY0.DAT',261,304,PADDING,PAD_SECTORS,PADDING+n,PAD_SECTORS-n),
 ('DATA09.DAT',262,308,g.offset(9)//2048,1,PADDING,n)]:
  b=bytearray(rawread(directory*2048,2048))
  a=b.index((name+';1').encode())-33
  assert word(b,a+2)==old and word(b,a+10)==oldsize*2048
  for off,v in [(2,new),(10,size*2048)]:
   put(b,a+off,v)
   struct.pack_into('>I',b,a+off+4,v)
  patches.append((-2,directory*2048,b))
  b=bytearray(rawread(entry*2048,2048))
  assert word(b,312)+UDF_BASE==old and word(b,308)==oldsize*2048
  assert word(b,56)==oldsize*2048 and word(b,64)==oldsize
  for off,v in [(56,size*2048),(64,size),(308,size*2048),(312,new-UDF_BASE)]:put(b,off,v)
  length=struct.unpack_from('<H',b,10)[0]
  struct.pack_into('<H',b,8,binascii.crc_hqx(b[16:16+length],0))
  b[4]=0
  b[4]=sum(b[:16])&255
  patches.append((-2,entry*2048,b))
 return patches

@lru_cache(None)
def shape(c):return g.tile(g.codes[c])
@lru_cache(None)
def extent(c):return shape(c).getbbox()[::2]
def line(s,w):
 pos=0
 for c in s:
  if c==' ':
   pos+=6
   continue
  l,r=extent(c)
  x=max(0,pos-round(l*w/20))
  pos=x+round(r*w/20)+1
  yield c,x,pos
def wrap(s,limit,name,height=20):
 for w in range(round(17*height/20),11,-1):
  lines=['']
  for token in s.split():
   candidate=(lines[-1]+' '+token).strip()
   if list(line(candidate,w))[-1][2]<=limit:lines[-1]=candidate
   else:lines.append(token)
  if len(lines)<=(1 if name else 60//height) and all(t and list(line(t,w))[-1][2]<=limit for t in lines):return lines,w
 raise ValueError(s)
def encode(s,name=False,height=20,top=0):
 lines,w=wrap(s,215 if name else 405,name,height)
 blob=bytearray()
 for y,t in enumerate(lines):
  run=list(line(t,w))
  for i,(c,x,right) in enumerate(run):
   adv=run[i+1][1]-x if i+1<len(run) else w
   assert 0<adv<64,(s,c,adv)
   blob+=g.glyph.pack(16 if (top or y) and not i else 0,g.codes[c]*240,w,height,adv,g.MARK)
 return blob+g.end,lines,w
def preview(s,filename,height=20):
 im=Image.open('work/ui/1798645655697949400/59.png').convert('RGB')
 im.paste((197,215,198),(48,396,465,459))
 lines,w=wrap(s,405,False,height)
 for y,t in enumerate(lines):
  for c,x,_ in line(t,w):
   a=shape(c).crop((0,0,20,20)).resize((w,height+1))
   u=49+x;v=396+(height+1)*y
   im.paste('#222222',(u,v,u+w,v+height+1),a)
 im.save(filename)

def compile_scenes(names,write=False,include_attacks=False):
 from inventory import scan
 import numpy as np
 index=g.read(1,0,0x202000)
 pack=bytearray(g.read(9,0,2048))
 tables={1:index,9:bytes(pack),2:g.read(2,0,0x1300000)}
 patches=[]
 tracker={}
 packed_members={}
 for name in names:
  key=('dat/'+name+'.dat').encode()
  j=9 if name in ('scs210a','scs220a') else 2 if name.startswith('scs') or re.fullmatch(r'sd[0-9x]\dg[a-z]\d\d',name) else 1
  index=tables[j]
  refs_index=[m.start()-8 for m in re.finditer(re.escape(key),index)]
  assert refs_index and len({index[p:p+8] for p in refs_index})==1,name
  ptr=refs_index[0]
  count,sector=struct.unpack_from('<II',index,ptr)
  assert count>>24==3
  base=sector*2048
  original=g.read(3,base,(count&0xffffff)*2048)
  b=bytearray(original[:word(original,0)])
  records={base+int(r['id'][3:],16):r for r in scan(3,b)}
  operands={off for a,r in records.items() for off in range(a-base,a-base+r['bytes'],4)}
  texts=json.loads(Path('work/translation/en/'+name+'.en.json').read_text('utf8'))
  offsets={z-base for z in records}
  words=np.frombuffer(original,dtype='<u4')
  pointers={k:[] for k in offsets}
  for slot in np.flatnonzero(np.isin(words,list(offsets))):
   off=int(slot)*4
   if off not in operands:
    pointers[int(words[slot])].append(off)
  pool=bytearray()
  for i,t in enumerate(texts):
   a=int(t['id'][3:],16)
   r=records[a]
   assert r['sha256']==t['sha256']
   assert all(v[0] in (0,16) and 8<=v[2]<=48 and v[3] in (20,25,28,30,40) for v in r['commands'])
   heights=list(dict.fromkeys(v[3] for v in r['commands']))
   refs=pointers[a-base]
   if len(refs)>1:
    # Select the only pointer with an adjacent entry in the same text table.
    refs=[p for p in refs if word(original,p-4) in offsets or word(original,p+4) in offsets]
   assert len(refs)==1,(t['id'],refs)
   isname=t.get('name',name=='sd01_00' and i>=19)
   if len(heights)==1:
    msg,lines,w=encode(t['en'],isname,heights[0])
    heights*=len(lines)
   else:
    lines=t['en'].splitlines()
    assert len(lines)==len(heights)==2,(name,i,'split emphasis with newline')
    parts=[encode(s,False,h,sum(heights[:k])) for k,(s,h) in enumerate(zip(lines,heights))]
    assert all(len(z[1])==1 for z in parts),(name,i,lines)
    msg=parts[0][0][:-16]+parts[1][0]
    w=[z[2] for z in parts]
   pos=((len(b)+15)&~15)+len(pool)
   put(b,refs[0],pos)
   tracker[t['id']]=dict(index_archive=j,member=name,ref=refs[0],offset=pos,lines=lines,width=w,heights=heights,sector=len(pack)//2048)
   pool+=msg
   if i in (0,1,9) or max(heights)>20:
    print(name,t['id'],hex(refs[0]),hex(pos),w,lines)
    if write and '--previews' in sys.argv and len(set(heights))==1:preview(t['en'],f'work/ui/{name}-{i}.png',heights[0])
  b+=bytes(-len(b)%16)+pool
  put(b,0,len(b))
  b+=bytes(-len(b)%2048)
  desc=struct.pack('<II',0x09000000+len(b)//2048,len(pack)//2048)
  for ptr in refs_index:
   if j==9:pack[ptr:ptr+8]=desc
   else:patches.append((j,ptr,desc))
  packed_members[name]=(pack,len(pack))
  pack+=b
  print(name,len(texts),len(original),'->',len(b))
 if include_attacks:
  from locations import locations
  patches+=locations(tables,packed_members,write)
  from credits import credits
  patches+=credits(tables,packed_members,write)
  from controller import controller
  patches+=controller(packed_members,write)
  from attacks import attacks
  patches+=attacks(pack,write)
  from mapselect import maps
  patches.append(maps(pack,write))
  from chapters import bonus
  patches+=bonus(pack,write)
 if write:Path('docs/dialogue.json').write_text(json.dumps(tracker,indent=2))
 return patches+relocate_files(pack)
if __name__=='__main__':compile_scenes(['sd01_00'])


