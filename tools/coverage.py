"""Track original source occurrences, including those pooled in the English build."""
from build import *
from collections import Counter
def report():
 items={}
 for name in ('inserted','dialogue','hud','tables','objectives','map','bonus','chapters','weapons'):
  for k in json.loads(Path('docs/'+name+'.json').read_text()):
   assert k not in items
   items[k]=name
 for group in json.loads(Path('docs/attacks.json').read_text()).values():
  for k in group['records']:
   assert k not in items
   items[k]='attacks'
 for t in json.loads(Path('work/translation/en/battle07.en.json').read_text('utf8')):
  items[t['id']]='battle07'
 keep={}
 for j in (1,2):
  for r in json.loads(Path(f'work/source/Sup{j:02}.json').read_text('utf8')):
   if r['id'] in items:continue
   assert all(c in '★0123456789◎○△×■％－' for c in r['text']),r['id']
   keep[r['id']]=dict(reason='Unchanged numeric value, icon or placeholder',sha256=r['sha256'])
   items[r['id']]='preserved'
 Path('docs/preserved.json').write_text(json.dumps(keep,indent=1))
 totals={}
 extra=json.loads(Path('work/translation/en/unindexed.en.json').read_text('utf8'))
 detached={r['id']:r for r in extra}
 assert len(detached)==len(extra)==697
 assert not set(detached).intersection(items)
 for j in (1,2,3,7,8):
  rows=json.loads(Path(f'work/source/Sup{j:02}.json').read_text('utf8'))
  missing=[r['id'] for r in rows if r['id'] not in items]
  for r in rows:
   if r['id'] in detached:
    record=detached[r['id']]
    assert record['en'].strip() and record['sha256']==r['sha256'] and record['status']=='unindexed'
  totals[j]={'count':len(rows),'accounted':len(rows)-len(missing),'pending':missing,'unindexed_english':len(set(missing)&set(detached))}
  print(j,len(rows),len(rows)-len(missing),len(missing),missing[:2])
 assert sum(t['accounted'] for t in totals.values())==len(items)
 assert sum(t['unindexed_english'] for t in totals.values())==len(detached)
 print('Accounted',len(items),'of',sum(t['count'] for t in totals.values()))
 Path('docs/pending.json').write_text(json.dumps({'build':dst.stem,'archives':totals},indent=1))
if __name__=='__main__':report()

