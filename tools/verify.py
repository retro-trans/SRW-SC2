from build import *
from inventory import scan
from collections import Counter

def verify():
 assert src.stat().st_size==dst.stat().st_size==4689395712
 ui={}
 for f in ['menu','ui']:
  ui.update(json.loads((root/f'translation/en/{f}.en.json').read_text('utf8')))
 checked={}
 for name,j,start,ptr,stop in [('card',2,0,0x193b0,0x194ac),('card',2,0x27800,0xc260,0xc35c),('title',1,0,0x16b0,0x16c0),('difficulty',2,0x38000,0x2270,0x2280),('options',2,0x38000,0x2a70,0x2ac0)]:
  n=struct.unpack('<I',read(j,start,4,dst))[0]
  b=read(j,start,n,dst)
  old=read(j,start,n)
  refs=[r for r in range(ptr,stop,4) if any(old[r:r+4])]
  for i,(r,s) in enumerate(zip(refs,ui[name],strict=True)):
   a=struct.unpack_from('<I',b,r)[0]
   orig=struct.unpack_from('<I',old,r)[0]
   assert a%16==0 and 0<a<n
   key=f'{j:02}:{start+orig:08x}'
   rec=[]
   for x in range(a,n-15,16):
    if b[x:x+16]==end:break
    flag,k,w,h,u,v=glyph.unpack_from(b,x)
    assert k%240==0 and k<len(font) and flag in (0,16)
    if name=='card':assert v==MARK and 0<u<64
    rec.append((flag,k//240))
   else:raise ValueError(key)
   expected=[]
   for row,line in enumerate(s.split('|')):
    if name=='card':line=line.replace(' ','')
    for col,t in enumerate(re.findall(r'\{\d+\}|.',line)):
     expected.append((16 if row and not col else 0,int(t[1:-1]) if t.startswith('{') else 0 if t==' ' else codes[t]))
   assert rec==expected,(key,s,rec)
   checked[key]=dict(group=name,index=i,offset=start+a,source=hashlib.sha256(old[orig:old.index(end,orig)+16]).hexdigest())
 assert len(checked)==120
 print('Verified',Counter(x['group'] for x in checked.values()))
 for j in (1,2):
  size=iso.get_record(iso_path=f'/DATA/DATA{j:02}.DAT;1').data_length
  before=list(scan(j,read(j,0,size)))
  after=list(scan(j,read(j,0,size,dst)))
  edits=json.loads(Path("docs/hud.json").read_text()) if j==1 else json.loads(Path("docs/tables.json").read_text())
  if j==1:
   from hud import hud
   hud(verify=True)
   distinct={v[1] for v in edits.values()}
   assert len(after)==len(before)-len(edits)+len(distinct)
  else:
   from tables import tables
   tables(verify=True)
   from objectives import objectives
   objectives(verify=True)
   from chapters import chapters
   chapters(verify=True)
   edits.update(json.loads(Path("docs/chapters.json").read_text()))
   edits.update(json.loads(Path("docs/objectives.json").read_text()))
   distinct={(v[0],v[2]) for v in edits.values()}
   assert len(after)==len(before)-len(edits)+len(distinct),(len(after),len(before),len(edits),len(distinct))
  unchanged=Counter(x['sha256'] for x in before if x['id'] not in checked and x['id'] not in edits)
  assert not unchanged-Counter(x['sha256'] for x in after)
  print(j,len(before),len(after))
 if '--write' in sys.argv:Path('docs/inserted.json').write_text(json.dumps(checked,indent=2))
if __name__=='__main__':verify()
