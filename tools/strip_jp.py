"""Export English-only files. Refuse Japanese text inside the translation fields."""
from pathlib import Path
import re,json
def export(value):
    if isinstance(value,list):return [export(v) for v in value]
    if isinstance(value,dict):return {k:export(v) for k,v in value.items() if k not in ('jp','ja','source','original','draft')}
    return value
for p in Path('work/translation/en').glob('*.json'):
    target=p if p.name.endswith('.en.json') else p.with_suffix('.en.json')
    data=json.dumps(export(json.loads(p.read_text('utf8'))),ensure_ascii=False,indent=2)
    if re.search('[ぁ-ヿ一-鿿]',data):raise ValueError(p)
    if target!=p:target.write_text(data+'\n','utf8')
    print(target)
