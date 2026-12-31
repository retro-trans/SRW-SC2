from story import *
def quotes(verify=False):
 a=json.loads(Path('work/translation/en/battle07.en.json').read_text('utf8'))
 assert len(a)==610
 data=bytearray(g.read(7,0,len(a)*2048))
 built=g.read(7,0,len(data),g.dst) if verify else None
 widths=[]
 for n,t in enumerate(a):
  x=n*2048
  assert t['id']==f'07:{x+48:08x}'
  assert data[x+4:x+48]==bytes.fromhex('0e038200 0b008000 28000000 00128100 1f090082 80000000 1f090182 81000000 20000000 30000000 00000000')
  start=word(data,x)
  assert hashlib.sha256(data[x+48:x+start]).hexdigest()==t['sha256']
  assert not any(data[x+start:x+2048])
  msg,lines,width=encode(t['en'])
  widths.append(width)
  stop=start+len(msg)
  assert stop<=2048 and len(lines)<=2,(t['id'],lines)
  put(data,x+40,start)
  put(data,x,stop)
  data[x+start:x+stop]=msg
  if n in (0,50,576,609):print(t['id'],hex(start),hex(stop),lines)
  if verify:
   assert word(built,x+40)==start and word(built,x)==stop
   assert built[x+start:x+stop]==msg
 print('battle',len(a),'minimum width',min(widths))
 if verify:assert data==built
 return 7,0,data
if __name__=='__main__':quotes()
