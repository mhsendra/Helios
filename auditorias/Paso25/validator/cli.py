from __future__ import annotations
import argparse,json,subprocess,sys
from pathlib import Path
from .schema_validator import SchemaCatalog
from .dataset_validator import validate_dataset
from .geometry_validator import propose_repair
def _write_report(result,out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 (out/"validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 lines=["# Validation report","",f"Status: **{result.get('status','UNKNOWN')}**","",f"Scenes: {result.get('summary',{}).get('scenes',0)}","",f"Schema errors: {len(result.get('schema_errors',[]))}","",f"Errors: {len(result.get('errors',[]))}","",f"Warnings: {len(result.get('warnings',[]))}",""]
 for title,key in (("Schema diagnostics","schema_errors"),("Errors","errors"),("Warnings","warnings")):
  lines.extend([f"## {title}",""])
  values=result.get(key,[])
  lines.extend([f"- {x.get('file','')}: {x.get('code')}: {x.get('message')}" for x in values] or ["- None"])
  lines.append("")
 (out/"validation.md").write_text("\n".join(lines),encoding="utf-8")
def main(argv=None):
 p=argparse.ArgumentParser(prog="helios-validator")
 sub=p.add_subparsers(dest="command",required=True)
 q=sub.add_parser("validate-schema",aliases=["validate-schemas"]);q.add_argument("--schemas",default="schemas")
 q=sub.add_parser("validate-document");q.add_argument("--document",required=True);q.add_argument("--schema",required=True);q.add_argument("--schemas",default="schemas")
 q=sub.add_parser("validate");q.add_argument("--dataset",default="synthetic_dataset")
 q=sub.add_parser("validate-geometry");q.add_argument("--dataset",default="synthetic_dataset")
 q=sub.add_parser("rasterize");q.add_argument("--dataset",default="synthetic_dataset");q.add_argument("--output",required=True)
 q=sub.add_parser("report");q.add_argument("--dataset",default="synthetic_dataset");q.add_argument("--output",default="reports")
 q=sub.add_parser("propose-repair");q.add_argument("--geometry-file",required=True);q.add_argument("--output",required=True)
 q=sub.add_parser("test");q.add_argument("--tests-path",default="tests")
 args=p.parse_args(argv);root=Path(__file__).resolve().parents[1]
 if args.command in ("validate-schema","validate-schemas"):
  result=SchemaCatalog(args.schemas).validate_all_schemas();result["status"]="PASS" if not result["errors"] else "FAIL"
 elif args.command=="validate-document":
  catalog=SchemaCatalog(args.schemas);errors,value=catalog.validate_file(args.document,args.schema)
  result={"status":"PASS" if not errors else "FAIL","schema_errors":errors,"document":str(args.document)}
 elif args.command in ("validate","validate-geometry","report"):
  result=validate_dataset(args.dataset)
  if args.command=="report":_write_report(result,args.output)
 elif args.command=="rasterize":
  from .rasterizer import rasterize
  dataset=Path(args.dataset);out=Path(args.output);out.mkdir(parents=True,exist_ok=True);written=[]
  for file in sorted((dataset/"annotations").glob("*.json")):
   scene=json.loads(file.read_text(encoding="utf-8"));source=json.loads((dataset/"sources"/(scene["source_id"]+".json")).read_text(encoding="utf-8"))
   for roof in scene.get("roofs",[]):
    target=out/(scene["scene_id"]+"_"+roof["roof_id"]+".png")
    rasterize(roof["geometry"],source["width"],source["height"]).save(target,format="PNG",optimize=False);written.append(str(target))
  result={"status":"PASS","mask_count":len(written),"output":str(out),"files":written}
 elif args.command=="propose-repair":
  try:geometry=json.loads(Path(args.geometry_file).read_text(encoding="utf-8"))
  except Exception as exc:
   print(json.dumps({"status":"FAIL","error":str(exc)},indent=2));return 2
  proposal=propose_repair(geometry);Path(args.output).parent.mkdir(parents=True,exist_ok=True)
  Path(args.output).write_text(json.dumps(proposal,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
  result={"status":"PASS" if proposal["proposal_valid"] else "FAIL","proposal_file":args.output,"changed":proposal["changed"]}
 elif args.command=="test":
  completed=subprocess.run([sys.executable,"-m","pytest","-v",args.tests_path],cwd=root)
  return int(completed.returncode)
 print(json.dumps(result,ensure_ascii=False,indent=2))
 return 0 if result["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
