"""Audit English sidecar records against the original disc and known member descriptors."""
import json,re,struct
from pathlib import Path
import build as g
def audit():
 rows=json.loads(Path("work/translation/en/unindexed.en.json").read_text("utf8"))
 members={}
 for j in (3,8):
  size=g.iso.get_record(iso_path=f"/DATA/DATA{j:02}.DAT;1").data_length
  pos=0
  while pos<size:
   length=int.from_bytes(g.read(j,pos,4),'little')
   assert 4<=length<=size-pos
   sectors=(length+2047)//2048
   ids=[r["id"] for r in rows if r["id"].startswith(f'{j:02}:') and pos<=int(r["id"][3:],16)<pos+length]
   if ids:
    key=struct.pack("<II",(j<<24)|sectors,pos//2048)
    members[key]=dict(archive=j,start=pos,size=length,count=len(ids),first=ids[0],last=ids[-1],matches=[])
   pos+=sectors*2048
 assert sum(t['count'] for t in members.values())==len(rows)
 pattern=re.compile(b"|".join(map(re.escape,members)))
 for j in range(-1,10):
  k='/SLPS_257.50;1' if j<0 else f'/DATA/DATA{j:02}.DAT;1'
  size=g.iso.get_record(iso_path=k).data_length
  for start in range(0,size,1<<24):
   b=g.read(j,start,min(size-start,(1<<24)+7))
   for m in pattern.finditer(b):
    if m.start()<(1<<24) and not m.start()%4:members[m[0]]['matches'].append([j,start+m.start()])
 assert not any(t['matches'] for t in members.values())
 print(len(rows),'occurrences across',len(members),'members, no aligned sector descriptor found')
 Path('docs/unindexed.json').write_text(json.dumps(list(members.values()),indent=1))
if __name__=='__main__':audit()
