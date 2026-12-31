from pathlib import Path
import os,sys
sys.path.insert(0,os.environ.get('PCSX2_GSRUNNER','E:/Projects/PCSX2/pcsx2-gsrunner'))
from headless import Session
from build import *
with Session(Path(sys.argv[1]),dst.resolve()) as g:
 g.step(600)
 g.step(600)
 ram=b''.join(g.read_memory(i,65536) for i in range(0,2**25,65536))
 data=read(2,0x33b60,80,dst)
 for m in re.finditer(b'....'.join(re.escape(data[i+4:i+8]) for i in range(0,80,16)).replace(b'....',b'.{12}'),ram,re.S):
  print(hex(m.start()),ram[m.start():m.start()+96].hex(' ',4))
  base=m.start()-4
 g.set_watchpoint(0xad26e0,80,access="read")
 print(g.run_until_breakpoint(max_frames=4))
 print(g.disassemble(g.get_registers()['pc']-48,24))

