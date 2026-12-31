"""Read local PCSX2 snapshots to reproduce English battle scenes on SLPS-25750."""
import argparse
import struct
import zipfile

def memory(path):
 with zipfile.ZipFile(path) as z:
  info=z.getinfo("eeMemory.bin")
  if info.compress_type!=93:
   return z.read(info)
  import zstandard
  f=z.fp
  f.seek(info.header_offset+26)
  f.read(sum(struct.unpack("<HH",f.read(4))))
  return zstandard.ZstdDecompressor().decompress(f.read(info.compress_size),info.file_size)

def read_units(mem):
 for team,address in [('ally',0x4d6b34),('enemy',0x516ff4)]:
  for i in range(20):
   p=address+i*0x3370
   hp,_,cap=struct.unpack_from('<iii',mem,p)
   if not 0<hp<=cap:continue
   x,y,z=struct.unpack_from('<3f',mem,p-0x17c4)
   yield team,i,hp,cap,round(x),round(y),round(z)

def fleet(mem):
 """Candidate object HP for each stationary ship in 9A. Includes the hull."""
 for i in range(7):
  x,_,z=struct.unpack_from('<3f',mem,0x5ae270+48*i)
  offsets=[0xb20314+0x2a40*i+k for k in (0,0x180,0x300,0x12c0,0x1dc0,0x28c0)]
  if i==0:
   offsets[:5]=[0x9194d4+384*j for j in range(5)]
  yield i,round(x),round(z),*(struct.unpack_from('<i',mem,p)[0] for p in offsets)

if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('state')
 ap.add_argument('--boarding',action='store_true')
 ap.add_argument('--fleet',action='store_true',help='Chapter 9A object status')
 opt=ap.parse_args()
 mem=memory(opt.state)
 print('Team Slot HP MaxHP X Y Z')
 for row in read_units(mem):print(*row)
 if opt.fleet:
  print('Ship X Z HP fields')
  for row in fleet(mem):print(*row)
 if opt.boarding:print('Ch.2 distance',struct.unpack_from('<I',mem,0xb49784)[0])
