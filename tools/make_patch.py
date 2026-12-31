"""Encode the release patch without copying original game data into it.

py -3.11 tools/make_patch.py <xdelta3.exe> <original.iso> <built.iso> <new.xdelta>

The build stores edited scenes gigabytes away from their originals. xdelta3
cannot search that far, so a plain run copies the scenes into the patch. This
pairs each part of the built disc with its source range, runs xdelta3 on each
pair and joins the results. The output is one standard VCDIFF file. DJW
compression is used because it restarts with every window.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,mmap,subprocess,sys,tempfile
SECTOR=2048
SPAN=48<<20   # stays inside xdelta3's default 64 MB source buffer
PIECE=256<<20
def number(b,p):
 n=0
 while True:
  c=b[p];p+=1;n=n<<7|c&127
  if c<128:return n,p
def encode(n):
 out=[n&127];n>>=7
 while n:out.append(n&127|128);n>>=7
 return bytes(reversed(out))
def header(b):
 """Return the header length. Only a secondary compressor may be present."""
 assert b[:4]==b'\xd6\xc3\xc4\x00' and b[4] in (0,1),b[:6]
 return 5+(b[4]&1)
def windows(b,move):
 """Yield each window with its source position moved to the full disc."""
 p=header(b)
 while p<len(b):
  kind=b[p];p+=1
  assert kind&2==0 and kind&~5==0
  head=bytes([kind])
  if kind&1:
   size,p=number(b,p);pos,p=number(b,p)
   head+=encode(size)+encode(pos+move)
  start=p
  size,p=number(b,p);p+=size
  assert p<=len(b)
  yield head+b[start:p]
def plan(src,dst):
 """List (target start, target end, source start, source end)."""
 key=lambda m,p:hashlib.blake2b(m[p:p+SECTOR],digest_size=12).digest()
 total=len(dst);blank=bytes(SECTOR)
 moved=[p for p in range(0,total,SECTOR) if src[p:p+SECTOR]!=dst[p:p+SECTOR]]
 # Only the region that the build rewrites wholesale needs a search.
 run=[p for p in moved if p<2<<30]
 low,high=9095168,run[-1]+SECTOR
 index={}
 for p in range(high,total-SECTOR+1,SECTOR):
  if src[p:p+SECTOR]!=blank:index.setdefault(key(src,p),p)
 parts=[];start=low;a=b=None;last=None
 for p in range(low,high,SECTOR):
  hit=None
  if dst[p:p+SECTOR]!=blank:
   # Follow the current run first, so repeated sectors stay together.
   if last is not None and src[last+SECTOR:last+2*SECTOR]==dst[p:p+SECTOR]:hit=last+SECTOR
   else:hit=index.get(key(dst,p))
  last=hit
  if hit is None:continue
  na,nb=(hit,hit+SECTOR) if a is None else (min(a,hit),max(b,hit+SECTOR))
  if a is not None and (nb-na>SPAN or p-start>=PIECE):
   parts.append((start,p,a,b));start=p;na,nb=hit,hit+SECTOR
  a,b=na,nb
 parts.append((start,high,a or 0,b or SECTOR))
 same=[(0,low)]+[(p,min(p+PIECE,total)) for p in range(high,total,PIECE)]
 return sorted(parts+[(p,q,p,q) for p,q in same])
def main():
 exe,original,built,output=sys.argv[1:]
 assert not Path(output).exists(),'Choose a new patch name'
 with open(original,'rb') as f,open(built,'rb') as g,tempfile.TemporaryDirectory(dir=Path(output).resolve().parent) as tmp:
  src=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);dst=mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ)
  parts=plan(src,dst)
  assert parts[0][0]==0 and parts[-1][1]==len(dst) and all(x[1]==y[0] for x,y in zip(parts,parts[1:]))
  print(len(parts),'parts',flush=True)
  def run(item):
   n,(p,q,a,b)=item
   s,t,o=(Path(tmp)/f'{n}.{e}' for e in 'sto')
   s.write_bytes(src[a:b]);t.write_bytes(dst[p:q])
   subprocess.run([exe,'-e','-9','-S','djw','-D','-A','-f','-B',str(512<<20),'-s',str(s),str(t),str(o)],check=True)
   data=o.read_bytes()
   for x in (s,t,o):x.unlink()
   return data[:header(data)],b''.join(windows(data,a))
  with ThreadPoolExecutor(4) as pool:done=list(pool.map(run,enumerate(parts)))
  heads={h for h,_ in done}
  print('headers',heads)
  # A part without compressed sections still decodes under the common header.
  with open(output,'xb') as f:
   f.write(max(heads,key=len))
   for _,data in done:f.write(data)
 print(Path(output).stat().st_size,'bytes')
if __name__=='__main__':main()
