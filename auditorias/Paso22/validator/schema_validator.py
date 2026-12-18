
import json,re
from pathlib import Path
def check(v,s,p="$"):
 e=[];ts=s.get("type");ts=ts if isinstance(ts,list) else [ts] if ts else []
 def ok(t):return {"object":lambda:isinstance(v,dict),"array":lambda:isinstance(v,list),"string":lambda:isinstance(v,str),"integer":lambda:isinstance(v,int) and not isinstance(v,bool),"number":lambda:isinstance(v,(float,int)) and not isinstance(v,bool),"boolean":lambda:isinstance(v,bool),"null":lambda:v is None}.get(t,lambda:True)()
 if ts and not any(ok(t) for t in ts):return [f"{p}: wrong type"]
 if "const" in s and v!=s["const"]:e.append(f"{p}: const mismatch")
 if "enum" in s and v not in s["enum"]:e.append(f"{p}: enum mismatch")
 if isinstance(v,dict):
  for k in s.get("required",[]):
   if k not in v:e.append(f"{p}.{k}: required")
  for k,x in v.items():
   if k not in s.get("properties",{}) and s.get("additionalProperties") is False:e.append(f"{p}.{k}: additional property")
   elif k in s.get("properties",{}):e+=check(x,s["properties"][k],p+"."+k)
 if isinstance(v,list):
  if len(v)<s.get("minItems",0):e.append(f"{p}: minItems")
  if "items" in s:
   for i,x in enumerate(v):e+=check(x,s["items"],f"{p}[{i}]")
 if isinstance(v,(int,float)) and not isinstance(v,bool) and (v<s.get("minimum",v) or v>s.get("maximum",v)):e.append(f"{p}: bounds")
 if isinstance(v,str) and s.get("pattern") and not re.search(s["pattern"],v):e.append(f"{p}: pattern")
 return e
def validate_file(path,schema):
 try:
  sc=json.loads(Path(schema).read_text(encoding="utf-8"));d=json.loads(Path(path).read_text(encoding="utf-8"))
  if sc.get("$schema")!="https://json-schema.org/draft/2020-12/schema":return ["wrong JSON Schema draft"]
  return check(d,sc)
 except Exception as x:return [str(x)]
def validate_schema_directory(path):
 e=[]
 for p in Path(path).glob("*.schema.json"):
  try:
   d=json.loads(p.read_text(encoding="utf-8"))
   if d.get("$schema")!="https://json-schema.org/draft/2020-12/schema":e.append(f"{p}: bad draft")
  except Exception as x:e.append(f"{p}: {x}")
 return e
