from build import *
# Expected changed ranges are half-open. Include one sector-limited member in DATA02.
allowed=[(-1,0x41610,0x41660),(-1,0x41f3c,0x41f40),(-1,0x4201c,0x42020),(-1,0xe6744,0xe6780),(1,0x16b0,0x1af0),
 (2,0x193b0,0x1caf0),(2,0x33a60,0x371a0),(2,0x38000,0x3b800)]
def check():
 from story import compile_scenes
 from weapons import weapons
 from hud import hud
 from tables import tables
 from objectives import objectives
 from chapters import chapters
 from crawl import crawl
 from missions import missions
 from labels import labels
 from battle import quotes
 j,p,b=quotes(True)
 allowed.append((j,p,p+len(b)))
 for j,p,b in chapters(verify=True)+objectives(verify=True)+tables(verify=True)+hud(verify=True)+weapons(verify=True):allowed.append((j,p,p+len(b)))
 for j,p,b in latin()+crawl()+missions()+labels():
  assert read(j,p,len(b),dst)==b
  allowed.append((j,p,p+len(b)))
 members={e['member'] for e in json.loads(Path('docs/dialogue.json').read_text()).values()}
 for j,p,b in compile_scenes(sorted(members),include_attacks=True):
  assert read(j,p,len(b),dst)==b
  allowed.append((j,p,p+len(b)))
 ranges=sorted((offset(j)+a,offset(j)+b) for j,a,b in allowed)
 assert all(a[1]<=b[0] for a,b in zip(ranges,ranges[1:])),[(a,b) for a,b in zip(ranges,ranges[1:]) if a[1]>b[0]][:10]
 if '--full' not in sys.argv:return
 with src.open('rb') as a,dst.open('rb') as b:
  for lo,hi in ranges+[(src.stat().st_size,src.stat().st_size)]:
   while a.tell()<lo:
    n=min(4<<20,lo-a.tell())
    assert a.read(n)==b.read(n)
   a.seek(hi)
   b.seek(hi)
  assert not b.read(1)
 print('All unrelated bytes match')
if __name__=='__main__':check()
