"""Repack repeated fixed-point labels within each original menu member."""
from weapons import fixed
from story import *
from inventory import scan
def menu_blob(s,r,*,column=None):
 h=r['commands'][0][3]
 prefix=b''
 if s.startswith('{'):
  assert int(s[1:5])==r['commands'][0][1]//240
  prefix=g.glyph.pack(*r['commands'][0])
  s=s[6:]
 lines=s.split('|')
 if h==4096:
  units=max(43000,min(117000,max(sum(1 for v in r['commands'] if v[5]==y) for y in set(v[5] for v in r['commands']))*4096))
  if s.endswith((' units only',' Robots only')):
   units=37300
  w=min(3500,max(1600,units//max(map(len,lines))))
  if column is not None:
   assert prefix and len(lines)==1
   w=min(w,column//len(s))
   assert w>=1600 and w*len(s)<=column,s
  assert max(map(len,lines))*w<131072,s
 else:
  units=186 if h==16 else 320 if len(s)<23 else 425
  w=min(h,max(9,units//max(map(len,lines))))
  if column is not None:
   assert h in (16,18) and not prefix and len(lines)==1
   w=min(w,column//len(s))
   assert w>=9 and w*len(s)<=column,s
  # Chapter 9 Unit Pick uses the 16-high copy at EE 0x1203940.
  # Keep the last glyph clear of the team badge, 197 pixels from X.
  if h==16 and s=='Deathscythe Hell Custom':
   w=8
  # Chapter 13C briefing places the effect value 93 px after the heading.
  if h==18 and s=='Effects':
   w=12
  assert w*max(map(len,lines))<=500,s
 return prefix+g.spaced(lines,w,h)+g.end

def tables(write=False,verify=False):
 g.codes.update({'%':11,'+':13,'※':1214})
 tr=json.loads(Path('work/translation/en/tables.en.json').read_text())
 report={}
 patches=[]
 for base in [0x266800,0x43a800,0x9a8000]:
  size=word(g.read(2,base,4),0)
  b=bytearray(g.read(2,base,size))
  entries={int(r['id'][3:],16):r for r in scan(2,b)}
  refs={a:[] for a,r in entries.items() if r['sha256'] in tr}
  low=0
  for high,r in entries.items():
   for p in range(low,high,4):
    v=word(b,p)
    if v in refs and 0<v-p<0x20000:refs[v].append(p)
   low=high+r['bytes']
  holes=[]
  work=[]
  for a,pp in refs.items():
   if len(pp)!=1:
    print("unresolved",hex(a),pp[:3],tr[entries[a]["sha256"]])
    continue
   r=entries[a]
   s=tr[r['sha256']]
   # Unit Mods at 640x480. Unit text starts around x114 and pilot at x403.
   # Only restrict the two 18-high lists shown side by side in this member.
   column=None
   if base==0x43a800:
    if 3990640<=pp[0]<=3991624:column=242
    if 4024016<=pp[0]<=4024928:column=222
    # Attack names start at x60, the upgrade gauge at x325 (18px/em).
    if s.startswith(('{2196}','{2197}')):
     column=55000
   # Items Pick has a two-digit stock count at x581.
   if base==0x266800 and 843296<=pp[0]<=843320:column=160
   blob=menu_blob(s,r,column=column)
   if holes and holes[-1][1]==a:holes[-1][1]+=r['bytes']
   else:holes.append([a,a+r['bytes']])
   work.append((a,pp[0],blob,s))
  spans=[(lo,hi) for lo,hi in holes]
  used={}
  for a,p,blob,s in sorted(work,key=lambda item:-len(item[2])):
   if blob not in used:
    h=min((z for z in holes if z[1]-z[0]>=len(blob)),key=lambda z:z[1]-z[0])
    pos=h[0]
    used[blob]=pos
    b[pos:pos+len(blob)]=blob
    h[0]+=len(blob)
   pos=used[blob]
   put(b,p,pos)
   spans.append((p,p+4))
   report[f'02:{base+a:08x}']=[base,p,pos,s]
  for lo,hi in holes:b[lo:hi]=bytes(hi-lo)
  if verify:
   actual=g.read(2,base,size,g.dst)
   for lo,hi in spans:assert actual[lo:hi]==b[lo:hi]
  patches.extend((2,base+lo,b[lo:hi]) for lo,hi in spans)
  print('Menu',hex(base),len(work),'of',len(refs),'free',sum(hi-lo for lo,hi in holes))
 if write:Path('docs/tables.json').write_text(json.dumps(report,indent=1))
 return patches
if __name__=='__main__':tables()

