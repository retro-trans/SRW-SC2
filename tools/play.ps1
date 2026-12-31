param([switch]$TestCard,[switch]$SceneCard,[switch]$ReplayCard,[string]$Disc=(Get-Item *.iso).FullName,[string]$Steps='300,300,300,300')
$bios=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'PCSX2\bios\scph39001.bin'
$env:PYTHONPATH=if($env:PCSX2_GSRUNNER){$env:PCSX2_GSRUNNER}else{'E:/Projects/PCSX2/pcsx2-gsrunner'}
@'
from headless import Session
from pathlib import Path
import sys,time
def dialogue(im):
 if im is None or im.size!=(640,480):return False
 import numpy as np
 a=np.asarray(im,dtype=np.int16)
 for y in [18,396]:
  panel=a[y:y+64,230:410,:3]
  if (np.max(abs(panel-[196,215,196]),axis=2)<6).mean()>.22:return True
 return False
def results(im):
 # English 640x480 results page. Wait for Bonus, Rank and the Next prompt.
 if im is None or im.size!=(640,480):return False
 import numpy as np
 a=np.asarray(im)
 boxes=((502,597,13,42,236),(413,490,421,444,316),(52,92,435,458,151))
 return all((a[y:Y,x:X,:3].min(2)>210).sum()==count for x,X,y,Y,count in boxes)
bios,disc,steps,card,scene,replay=sys.argv[1:]
replay=replay=="True"
scene=scene=="True"
if replay:assert not scene and card=="True" and Path('work/source/replaycard/memcards/Mcd001.ps2').is_file()
if scene:assert card=="True" and Path('work/source/scenecard/memcards/Mcd001.ps2').is_file()
out=Path('work/ui')/str(time.time_ns())
print(disc, out,flush=True)
if steps=='dry':sys.exit()
out.mkdir()
storage=Path("work/source/scenecard" if scene else "work/source/cardqa")
if replay:storage=Path("work/source/replaycard")
with Session(Path(bios),Path(disc).resolve(),storage=storage if card=="True" else None) as game:
 def restore_hp(j):
  import struct
  if assist=='duel24':
   # The Gran Garan is safe. Only the two Ascalons and the original live allies.
   if not all(struct.unpack('<i',game.read_memory(0x516ffc+i*0x3370,4))[0]==38000 for i in (3,4)):return
   caps=(16000,0,27200,32000,32000,27200)
   threshold=.70
  elif assist in ('pair20','ruins22'):
   if game.read_memory(0x516ffc,4)!=struct.pack('<I',80000):return
   caps=(30400,28800) if assist=='pair20' else (32000,30400,35200,27200,32000,32000)
   threshold=.35
  if assist in ('duel24','pair20','ruins22'):
   for u,maximum in enumerate(caps):
    addr=0x4d6b34+u*0x3370
    data=game.read_memory(addr,12)
    hp,_,limit=struct.unpack('<iii',data)
    if limit==maximum and 0<hp<maximum*threshold:
     replacement=struct.pack('<I',maximum)
     with (out/'hp.log').open('a') as f:print(i,j,hex(addr),data[:4].hex(),replacement.hex(),file=f)
     game.write_memory(addr,replacement)
     assert game.read_memory(addr,4)==replacement
   return
  if assist=='plant19':
   addr=0x919b54
   before=game.read_memory(addr,4)
   hp=struct.unpack("<i",before)[0]
   assert game.read_memory(addr-4,4)==struct.pack("<I",19246640) and 0<=hp<=20000
   if 0<hp<13000:
    replacement=struct.pack("<i",20000)
    with (out/"hp.log").open("a") as f:print(i,j,hex(addr),before.hex(),replacement.hex(),file=f)
    game.write_memory(addr,replacement)
    assert game.read_memory(addr,4)==replacement
   return
  for u in range(6):
   addr=0xb3c794 if u==5 else 0x4d6b34+u*0x3370
   data=game.read_memory(addr,12)
   hp,_,maximum=struct.unpack("<iii",data)
   if u==5:
    assert game.read_memory(0xb3c740,4)==struct.pack("<i",18098304) and 0<=hp<=10000
    maximum=10000
   if 0<hp<maximum*.65 and 1000<=maximum<=50000:
    replacement=struct.pack("<i",maximum)
    with (out/"hp.log").open("a") as f:print(i,j,hex(addr),data[:4].hex(),replacement.hex(),file=f)
    game.write_memory(addr,replacement)
    assert game.read_memory(addr,4)==replacement
 assist=False
 sequence=steps.rstrip(',').split(',')
 compact=sequence[0]=='compact'
 for i,s in enumerate(sequence):
  if i==0 and compact:continue
  if s in ('escort18','plant19','pair20','ruins22','duel24'):
   assert scene and Path(disc).stem=='SC2-EN-v0.1.'+{'pair20':'52','ruins22':'53','duel24':'54'}.get(s,'51')
   if s=='duel24':
    import struct
    assert [struct.unpack('<i',game.read_memory(a,4))[0] for a in (0x4d6b34,0x4dd214,0x516ff4+3*0x3370,0x516ff4+4*0x3370)]==[4199,10406,38000,38000]
   if s=='ruins22':
    import struct
    assert [struct.unpack('<i',game.read_memory(a,4))[0] for a in (0x4d6b34,0x4d9ea4,0x516ff4)]==[786,1183,38145]
   if s=='pair20':
    import struct
    assert [struct.unpack('<i',game.read_memory(a,4))[0] for a in (0x4d6b34,0x4d9ea4,0x516ff4)]==[18928,6764,48909]
   game.save_state(str((out/'before.p2s').resolve()))
   assist=s
   if assist in ('duel24','ruins22'):restore_hp(-1)
   continue
  if s.startswith(('aim=','old=')):
   # Estimate camera rotation from one short stick movement.
   import struct,math
   assert card=="True"
   if s=='aim=passage':
    marker=struct.unpack('<I',game.read_memory(0x3df358,4))[0]
    assert marker in (15,22,29,36,43),marker
    tx,_,tz=struct.unpack('<3f',game.read_memory(0x5adfa0+marker*48,12))
   else:
    tx,tz=map(float,s[4:].split('/'))
   im,_,_=game.step(1,[])
   rotation=0
   legacy=s.startswith('old=')
   for attempt in range(4 if legacy else 6):
    x,y,z=struct.unpack('<3f',game.read_memory(0x48fd90,12))
    assert all(math.isfinite(v) and abs(v)<5000 for v in (x,y,z,tx,tz))
    print('cursor',round(x),round(z),'target',tx,tz,flush=True)
    dx,dz=tx-x,tz-z
    distance=math.hypot(dx,dz)
    if distance<6:break
    angle=math.atan2(dz,dx)-rotation
    stick=(round(127+127*math.cos(angle)),round(127-127*math.sin(angle)))
    game.step(min(500 if attempt or legacy else 6,round(distance/7.55)),[],left=stick)
    im,_,_=game.step(12,[])
    nx,_,nz=struct.unpack('<3f',game.read_memory(0x48fd90,12))
    if not legacy and math.hypot(nx-x,nz-z)>6:
     rotation=math.atan2(nz-z,nx-x)-angle
   im.save(out/f'{i}.png')
   continue
  if s.startswith(("watch-","shift-","until-")):
   # Sample a battle and advance dialogue only on recognized story panels.
   assert card=="True"
   im,_,_=game.step(35,[])
   if s.startswith("shift-"):
    previous=game.read_memory(0x3df358,4)
   for j in range(int(s[6:])):
    seen=dialogue(im)
    if s.startswith("until-") and results(im):break
    if assist:restore_hp(j)
    if seen or not s.startswith("until-") or j%(16 if compact else 4)==0:
     im.save(out/f'{i}-{j:03}.png')
    if seen:game.step(5,["circle"])
    im,_,_=game.step(114 if seen else 210,[])
    if s.startswith("shift-") and game.read_memory(0x3df358,4)!=previous and not dialogue(im):
     im,_,_=game.step(70,[])
     break
   im.save(out/f'{i}.png')
   print(i,s,im.size,flush=True)
   continue
  if s.startswith(('save-','load-')):
   mode,tag=s.split('-',1)
   assert tag.isalnum()
   dest=(Path('work/source')/(Path(disc).stem+'-'+tag+'.p2s')).resolve()
   (game.save_state if mode=='save' else game.load_state)(str(dest))
   continue
  n,*keys=s.split()
  left=(127,127)
  right=(127,127)
  if keys and keys[0].startswith('stick='):
   left=tuple(map(int,keys.pop(0)[6:].split('/')))
  if keys and keys[0].startswith('camera='):
   right=tuple(map(int,keys.pop(0)[7:].split('/')))
  n=int(n)
  while n>600:
   game.step(600,keys,left=left,right=right)
   n-=600
  im,_,_=game.step(n,keys,left=left,right=right)
  if not compact or i+1==len(sequence) or sequence[i+1].startswith('save-'):
   im.save(out/f'{i}.png')
  print(i,s,im.size,flush=True)
'@ | py -3.11 -u - $bios $Disc $Steps $TestCard.IsPresent $SceneCard.IsPresent $ReplayCard.IsPresent
if ($LASTEXITCODE -ne 0) { throw "PCSX2 input run failed with exit code $LASTEXITCODE" }

