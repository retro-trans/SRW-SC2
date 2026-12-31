from build import *
from collections import Counter
table=''.join(Path('tools/glyphs.txt').read_text('utf8').splitlines())
extra={993:'書',1362:'差',1272:'源',1077:'失',1146:'敗',636:'一',892:'嬢',893:'聞',894:'揮',897:'片',919:'這',922:'箇',924:'至',800:'関',941:'捕',972:'種',975:'具',978:'柄',995:'者',1002:'詮',1011:'素',1025:'膚',797:'急',2210:"'"}
def decode(k):
 special={495:'児',551:'三',763:'械',331:'囮',1306:'汎',539:'未',589:'金',771:'第',1375:'九',1539:'弓',819:'擬'}
 if k in special:return special[k]
 if k in extra:return extra[k]
 if k<len(table) and table[k]!='?':return table[k]
 return extra.get(k,'{%d}'%k)
def scan(j,b):
 for m in re.finditer(end,b):
  a=m.start()
  if a%4:continue
  ids=[]
  while a>=16:
   flag,k,w,h,x,y=glyph.unpack_from(b,a-16)
   if k%240 or k>=240*2500 or not (j in (3,8) and 8<=w<=48 and 8<=h<=48 and flag in (0,16) or w==h and 8<=w<=48 or h in (16,18,20) and 8<=w<=20 and flag in (0,16) or h==4096 and w>0 or j==2 and w==4096 and 2700<=h<4096 and x==0 and y%h==0 and flag in (0,16) or y==MARK and 0<=w<=4096) or flag>65534:break
   ids.append(k//240)
   a-=16
  if ids:
   ids.reverse()
   raw=b[a:m.end()]
   commands=list(glyph.iter_unpack(raw[:-16]))
   assert b''.join(glyph.pack(*v) for v in commands)+end==raw
   yield dict(id=f'{j:02}:{a:08x}',sha256=hashlib.sha256(raw).hexdigest(),text=''.join(map(decode,ids)),count=len(ids),bytes=len(raw),commands=commands)
def inventory(path,write):
 counts={}
 files={}
 disc=pycdlib.PyCdlib()
 disc.open(str(path))
 for d,dirs,names in disc.walk(iso_path='/'):
  for n in names:
   k=d.rstrip('/')+'/'+n
   rec=disc.get_record(iso_path=k)
   files[k]=[rec.extent_location(),rec.data_length]
 for j in range(10):
  lba,size=files[f'/DATA/DATA{j:02}.DAT;1']
  b=read(-2,lba*2048,size,path)
  rows=list(scan(j,b))
  counts[j]=len(rows)
  print(j,len(rows),[(r['id'],r['count']) for r in rows[:2]],flush=True)
  if write:
   (root/'source'/f'{path.stem[:3]}{j:02}.json').write_text(json.dumps(rows,ensure_ascii=False),'utf8')
  del b
 if write:
  (root/'source'/f'{path.stem[:3]}-inventory.json').write_text(json.dumps(dict(files=files,candidates=counts),indent=2))
if __name__=='__main__':inventory(dst if '--built' in sys.argv else src,'--write' in sys.argv)
