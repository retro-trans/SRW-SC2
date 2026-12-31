"""Check speaker labels against the local scenario export, independent of dialogue prose."""
import json,sys
from pathlib import Path

def read(path):
 return json.loads(path.read_text("utf8"))

def collect():
 original=read(Path("work/source/story-all.json"))
 result={}
 for scene in sorted(Path("work/translation/en").glob("sd*.en.json")):
  member=scene.name.split('.')[0]
  for source,row in zip(original[member],read(scene),strict=True):
   if not row["name"]:continue
   assert source["id"]==row["id"] and source["sha256"]==row["sha256"]
   name=source["text"]
   entry=result.setdefault(name,dict(en=row["en"],first=member,count=0))
   assert entry["en"]==row["en"],(member,row["id"],entry,row["en"])
   entry["count"]+=1
 # Check additional speaker IDs independently of the English story wording.
 from inventory import decode
 attack=read(Path("work/translation/en/attacks.en.json"))
 checked=set()
 for row in read(Path("work/source/Sup08.json")):
  item=attack.get(row["sha256"])
  if not item or not item["name"]:continue
  name="".join(decode(c[1]//240) for c in row["commands"])
  if name in result:
   assert result[name]["en"]==item["en"],(row["id"],result[name],item)
   checked.add(name)
 print(len(checked),"distinct shared attack labels")
 return result

if __name__=="__main__":
 result=collect()
 path=Path("work/glossary/speakers.en.json")
 if "--write" in sys.argv:path.write_text(json.dumps(result,ensure_ascii=False,indent=1)+"\n","utf8")
 assert read(path)==result
 print(len(result),"distinct labels,",sum(row["count"] for row in result.values()),"occurrences")

