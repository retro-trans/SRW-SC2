"""Find other aligned copies of the original scene and attack sector descriptors."""
from collections import Counter
import json
from pathlib import Path
import re
import numpy as np
import build as g

def audit():
    targets = {}
    tables = {j:g.read(j,0,size) for j,size in [(1,0x202000),(2,0x1300000),(9,2048)]}
    def add(j,p,name):
        old = tables[j][p:p+8]
        new = g.read(j,p,8,g.dst)
        if old == new:
            return
        assert targets.setdefault(old,(new,name))[0] == new
    entries = json.loads(Path("docs/dialogue.json").read_text())
    for name,j in {(r["member"],r["index_archive"]) for r in entries.values()}:
        add(j,tables[j].index(f"dat/{name}.dat".encode())-8,name)
    for name,r in json.loads(Path("docs/attacks.json").read_text()).items():
        add(1,r["descriptor"],"attack "+name)
    counts = Counter()
    failures = []
    step = 1<<24
    for off in range(0,g.src.stat().st_size,step):
        buf = g.read(-2,off,step+4)
        words = np.frombuffer(buf,dtype="<u4")
        flags = words[:-1] >> 24
        hits = np.flatnonzero(((flags==3)|(flags==8)) & (words[:-1]&0xffffff < 65536) & (words[1:]<0x200000))
        for i in hits:
            p = int(i)*4
            key = buf[p:p+8]
            if key in targets:
                new,name = targets[key]
                counts[name] += 1
                if g.read(-2,off+p,8,g.dst) != new:
                    failures.append((name,hex(off+p),buf[p:p+32]))
    print(len(targets),"changed descriptors,",sum(counts.values()),"aligned occurrences,",len(failures),"mismatches")
    assert len(counts)==len(targets)
    assert not failures,failures[:12]

if __name__=="__main__":
    audit()

