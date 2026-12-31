from story import *

def check_runs(b,refs,name):
 # The strings form contiguous pointer tables, typically dialogue and names.
 # Guard both boundaries so a dropped leading, middle or trailing line fails.
 slots=set(refs)
 assert len(slots)==len(refs),name
 starts=slots-{r+4 for r in slots}
 for start in starts:
  previous=word(b,start-4)
  assert previous==0 or previous>>24==0x90 or previous>>16==0x5c,(name,start,hex(previous))
  p=start
  while p in slots:p+=4
  assert word(b,p)==0,(name,p,hex(word(b,p)))
 return len(starts)

def verify():
 runs=0
 disc=g.pycdlib.PyCdlib()
 disc.open(str(g.dst))
 for name in ['data09.dat','dummy0.dat']:
  folder='/DATA/' if name.startswith('data') else '/'
  r=disc.get_record(iso_path=folder+name.upper()+';1')
  u=disc.get_record(udf_path=folder+name)
  assert u.get_data_length()==r.data_length and u.alloc_descs[0].log_block_num+UDF_BASE==r.extent_location()
  if name.startswith('data'):
   sector=r.extent_location()
   assert sector==PADDING
   sectors=r.data_length//2048
   header=bytearray(rawread(sector*2048,2048,g.dst))
  else:
   assert r.extent_location()==sector+sectors
   assert r.data_length//2048+sectors==PAD_SECTORS
 tables={1:g.read(1,0,0x202000,g.dst),2:g.read(2,0,0x1300000,g.dst),9:header}
 originals={j:g.read(j,0,len(buf)) for j,buf in tables.items()}
 entries=json.loads(Path('docs/dialogue.json').read_text())
 done=set()
 next_sector=1
 for name in sorted({e['member'] for e in entries.values()}):
  path=Path('work/translation/en')/(name+'.en.json')
  key=('dat/'+name+'.dat').encode()
  j=entries[json.loads(path.read_text("utf8"))[0]["id"]]["index_archive"]
  idx=tables[j]
  p=idx.index(key)-8
  count,start=struct.unpack_from('<II',idx,p)
  old=originals[j]
  positions=lambda buf: [m.start()-8 for m in re.finditer(re.escape(key),buf)]
  assert positions(old)==positions(idx),name
  for pos in positions(old):
   assert idx[pos:pos+8]==idx[p:p+8],(name,pos)
   if j==9:header[pos:pos+8]=old[pos:pos+8]
  assert count>>24==9 and start==next_sector
  next_sector+=count%2**24
  assert next_sector<=sectors
  b=rawread((sector+start)*2048,(count%2**24)*2048,g.dst)
  assert (word(b,0)+2047)//2048==count%2**24
  rows=json.loads(path.read_text('utf8'))
  runs+=check_runs(b,[entries[t['id']]['ref'] for t in rows],name)
  for t in rows:
   assert t['id'] not in done
   done.add(t['id'])
   r=entries[t['id']]
   a=word(b,r['ref'])
   assert a==r['offset'] and a%16==0 and r['sector']==start
   expected=''.join(t['en'].split())
   lines=['']
   x=0
   for i in range(a,word(b,0),16):
    if b[i:i+16]==g.end:break
    flag,k,w,h,u,v=g.glyph.unpack_from(b,i)
    assert flag in (0,16) and k%240==0 and v==g.MARK and 0<u<64
    if flag:lines.append('');x=0
    c=next(c for c,n in g.codes.items() if n==k//240)
    lines[-1]+=c
    heights=r.get('heights',[20]*len(r['lines']))
    assert sum(heights)<=60 and heights[len(lines)-1]==h
    assert x+round(shape(c).getbbox()[2]*w/20)<=406
    x+=u
   else:raise ValueError(t['id'])
   assert ''.join(lines)==expected and len(lines)<=3 and lines==[s.replace(' ','') for s in r['lines']]
  print(name,len(done),'verified cumulatively')
 assert header==g.read(9,0,2048)
 attacks=json.loads(Path('docs/attacks.json').read_text())
 tr=json.loads(Path('work/translation/en/attacks.en.json').read_text('utf8'))
 seen=set()
 mission_refs=set()
 for entry in attacks.values():
  count,start=struct.unpack_from('<II',tables[1],entry['descriptor'])
  p=entry['descriptor']
  original=originals[1][p:p+24]
  aliases=[m.start() for m in re.finditer(re.escape(original),originals[2])]
  assert aliases==entry["mission_offsets"]
  for q in aliases:
   assert tables[2][q:q+24]==tables[1][p:p+24]
   mission_refs.add(q)
  j=count>>24
  assert entry['archive']==j and start*2048==entry['start'] and (count&0xffffff)*2048==entry['size']
  if j==9:
   assert start==next_sector
   next_sector+=entry['size']//2048
  b=rawread((sector if j==9 else g.offset(8)//2048)*2048+entry['start'],entry['size'],g.dst)
  assert (word(b,0)+2047)//2048==entry['size']//2048
  runs+=check_runs(b,[row[0] for row in entry['records'].values()],p)
  for key,(ref,pos,sha,h,lines) in entry['records'].items():
   assert key not in seen and word(b,ref)==pos
   seen.add(key)
   msg,expected,w=encode(tr[sha]['en'],tr[sha]['name'],h if h>30 else 20)
   assert lines==expected and pos+len(msg)<=word(b,0)
   for k in range(0,len(msg)-16,16):
    flag,code,width,_,u,y=g.glyph.unpack_from(msg,k)
    assert g.glyph.unpack_from(b,pos+k)==(flag,code,width,h,u,y)
   assert b[pos+len(msg)-16:pos+len(msg)]==g.end
 assert len(seen)==7001 and len(mission_refs)==10
 assert runs==1816,runs
 print(runs,'continuous dialogue and attack pointer tables verified')
 print(len(seen),'attack records and',len(mission_refs),'mission references verified')
 ptr=tables[1].index(b'dat/fselect.dat')-8
 count,start=struct.unpack_from('<II',tables[1],ptr)
 assert count>>24==9 and start==next_sector
 next_sector+=count%2**24
 b=rawread((sector+start)*2048,count%2**24*2048,g.dst)
 assert (word(b,0)+2047)//2048==count%2**24
 for ref,pos,s in json.loads(Path("docs/map.json").read_text()).values():
  assert word(b,ref)==pos
  for i,c in enumerate(s):
   flag,k,w,h,x,y=g.glyph.unpack_from(b,pos+i*16)
   assert not flag and k==(0 if c==" " else g.codes[c]*240)
  assert b[pos+len(s)*16:pos+len(s)*16+16]==g.end
 count,start=struct.unpack_from('<II',tables[1],0x73ad4)
 assert count>>24==9 and start==next_sector
 assert struct.unpack_from('<II',tables[1],0x1faba0)==(count,start)
 next_sector+=count%2**24
 b=rawread((sector+start)*2048,count%2**24*2048,g.dst)
 assert (word(b,0)+2047)//2048==count%2**24
 for ref,pos,s in json.loads(Path("docs/bonus.json").read_text()).values():
  assert word(b,ref)==pos
  for i,c in enumerate(s):
   flag,k,w,h,x,y=g.glyph.unpack_from(b,pos+i*16)
   assert not flag and k==(0 if c==" " else g.codes[c]*240)
  assert b[pos+len(s)*16:pos+len(s)*16+16]==g.end
 assert done==set(entries) and next_sector==sectors
if __name__=='__main__':verify()
