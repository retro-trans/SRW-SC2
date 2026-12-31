"""Pool equivalent labels inside DATA01's original command lists."""
from weapons import fixed
from story import *
from inventory import scan
def hud(write=False,verify=False):
 g.codes["※"]=1214
 g.codes["+"]=13
 g.codes["%"]=11
 g.codes['◆']=273
 g.codes['⇒']=260
 # E with a leading gap. No text on the original disc uses this slot.
 g.codes['\uff25']=2211
 base=0xa1000
 b=bytearray(g.read(1,base,0x79f1c))
 tr=json.loads(Path('work/translation/en/hud.en.json').read_text('utf8'))
 holes=[]
 todo={}
 spans=[]
 for r in scan(1,b):
  a=int(r['id'][3:],16)
  key=f'01:{base+a:08x}'
  spans.append((a,a+r['bytes']))
  if key not in tr:continue
  t=tr[key]
  assert t['sha256']==r['sha256']
  n=t['index']
  s=t['en']
  # The reinforcement log wraps after 26 glyphs including its nine-glyph prefix.
  if 355<=n<=558 or 807<=n<=1010:
   assert len(s)<=17,(n,s)
  units=41500 if n>=355 else max(12288,min(40000,r['count']*4096))
  if 88<=n<=95:units=(20480,20480,20480,24576,24576,24576,12288,12288)[n-88]
  if n in (35,36,37,38,39,40,41,42,59,60,61,62,63,64,65,66):units=24000
  if n==28:units=15500
  if n in range(59,67):units=16900
  if n==70:units=6100
  if n==71:units=6500
  if 76<=n<=79:units=18000
  if 207<=n<=215:
   s='◆'+s+(' ⇒' if n==215 else '')
   units=r["count"]*4096
  if 217<=n<=310:
   lines=s.split('|')
   w=min(4096,(80000 if n<250 else 113000)//max(map(len,lines)))
   assert w>=1550,(n,w)
   blob=g.spaced(lines,w,4096)+g.end
  else:
   blob=fixed(s,max(units,1650*len(s)))
  if 207<=n<=215:
   assert len(s)==r['count'],(n,s)
   blob=fixed(s,len(s)*3500)
  if n==91:blob=fixed(s,23500)
  if holes and holes[-1][1]==a:holes[-1][1]+=r['bytes']
  else:holes.append([a,a+r['bytes']])
  todo[a]=(key,blob)
 assert len(todo)==len(tr)
 refs={a:[] for a in todo}
 for lo,hi in zip([0]+[e for _,e in spans],[a for a,_ in spans]):
  for p in range(lo,hi,4):
   v=word(b,p)
   if v in refs:refs[v].append(p)
 used={}
 report={}
 for a,(key,blob) in sorted(todo.items(),key=lambda pair:-len(pair[1][1])):
  candidates=[p for p in refs[a] if 0<a-p<0x10000]
  assert len(candidates)==1,(key,candidates,refs[a])
  p=candidates[0]
  if blob not in used:
   hole=min((h for h in holes if h[1]-h[0]>=len(blob)),key=lambda h:h[1]-h[0])
   pos=hole[0]
   b[pos:pos+len(blob)]=blob
   used[blob]=pos
   hole[0]+=len(blob)
  pos=used[blob]
  put(b,p,pos)
  report[key]=[p,pos,tr[key]['en']]
 for a,e in holes:b[a:e]=bytes(e-a)
 assert len(b)==0x79f1c
 old=g.read(1,base,len(b))
 patches=[(1,base+a,b[a:z]) for a,z in spans if a in todo]
 patches.extend((1,base+p,b[p:p+4]) for p,_,_ in report.values())
 if verify:
  actual=g.read(1,base,len(b),g.dst)
  for _,p,piece in patches:assert actual[p-base:p-base+len(piece)]==piece
 if write:Path('docs/hud.json').write_text(json.dumps(report,indent=1))
 print('HUD',len(report),'free',sum(e-a for a,e in holes))
 return patches
if __name__=='__main__':hud()


