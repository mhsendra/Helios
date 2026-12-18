
import argparse,json
from pathlib import Path
from .schema_validator import validate_schema_directory
from .dataset_validator import validate_dataset
def main():
 p=argparse.ArgumentParser();q=p.add_subparsers(dest="cmd",required=True)
 a=q.add_parser("validate-schema");a.add_argument("--schemas",required=True)
 for name in ("validate","validate-geometry","report"):
  a=q.add_parser(name);a.add_argument("--dataset",required=True)
  if name=="report":a.add_argument("--output",required=True)
 a=q.add_parser("rasterize");a.add_argument("--dataset",required=True);a.add_argument("--output",required=True)
 x=p.parse_args()
 if x.cmd=="validate-schema":
  e=validate_schema_directory(x.schemas);r={"status":"FAIL" if e else "PASS","errors":e}
 elif x.cmd=="rasterize":
  from .rasterizer import rasterize
  d=Path(x.dataset);o=Path(x.output);o.mkdir(parents=True,exist_ok=True)
  for f in (d/"annotations").glob("*.json"):
   s=json.loads(f.read_text());src=json.loads((d/"sources"/(s["source_id"]+".json")).read_text())
   for z in s["roofs"]:rasterize(z["geometry"],src["width"],src["height"]).save(o/(s["scene_id"]+"_"+z["roof_id"]+".png"),format="PNG",optimize=False)
  print(f"Generated masks in {o}");return 0
 else:r=validate_dataset(x.dataset)
 print(json.dumps(r,ensure_ascii=False,indent=2))
 if x.cmd=="report":
  o=Path(x.output);o.mkdir(parents=True,exist_ok=True);(o/"validation.json").write_text(json.dumps(r,indent=2)+"\n",encoding="utf-8");(o/"validation.md").write_text("# Validation\n\n"+r["status"]+"\n\n"+("\n".join(r["errors"]) or "No errors")+"\n",encoding="utf-8")
 return 0 if r["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
