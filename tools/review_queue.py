"""Offline second readings only. This queue is never imported into the game."""
from inventory import *
import sentencepiece as sp,ctranslate2 as ct
model=root/'source/opus'
cache=root/'source/readings.jsonl'
def lines():
 for j in [3,7,8,1,2]:
  for r in json.loads((root/f'source/Sup{j:02}.json').read_text('utf8')):
   text=''.join(decode(v[1]//240) for v in r['commands'])
   if re.search(r'[ぁ-んァ-ン一-龥]',text) and '{' not in text:
    yield r['sha256'],text
def review(write):
 src=sp.SentencePieceProcessor(model_file=str(model/'source.spm'))
 tgt=sp.SentencePieceProcessor(model_file=str(model/'target.spm'))
 tr=ct.Translator(str(model),device='cpu',compute_type='int8',intra_threads=3)
 seen={}
 if cache.exists():
  for row in cache.read_text('utf8').splitlines():
   a=json.loads(row)
   seen[a['key']]=1
 pending={}
 for sha,text in lines():
  key=hashlib.sha256(text.encode()).hexdigest()
  if key not in seen:pending[key]=text
 batch=list(pending.items())
 print('Unreviewed strings',len(batch),flush=True)
 for i in range(0,len(batch),64):
  group=batch[i:i+64]
  inputs=[src.encode(text,out_type=str)+['</s>'] for key,text in group]
  results=tr.translate_batch(inputs,beam_size=2,max_decoding_length=120,disable_unk=True)
  entries=[]
  for (key,text),r in zip(group,results):
   en=tgt.decode(r.hypotheses[0])
   flags=['needs human review']
   if re.findall(r'\d+',text)!=re.findall(r'\d+',en): flags.append('number mismatch')
   if len(text)>12 and len(en)<len(text):flags.append('possible omission')
   entries.append(dict(key=key,reading=en,flags=flags))
  if not write:
   print(entries[:3])
   return
  with cache.open('a',encoding='utf8') as f:
   for row in entries:f.write(json.dumps(row)+'\n')
  if i%1024==0:print(i,flush=True)
if __name__=='__main__':review('--write' in sys.argv)
