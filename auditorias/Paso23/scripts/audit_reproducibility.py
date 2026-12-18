from pathlib import Path
import hashlib,io,json,sys,platform
from importlib.metadata import version
from PIL import Image
import numpy
import jsonschema,shapely,referencing
from shapely import geos_version_string
sys.path.insert(0,str(Path(__file__).parents[1]))
from validator.dataset_validator import validate_dataset
from validator.schema_validator import SchemaCatalog
from validator.rasterizer import rasterize
R=Path(__file__).resolve().parents[1]
D=R/"synthetic_dataset"
def files():
 paths=[]
 for folder in (D,R/"schemas",R/"validator"):
  paths.extend(p for p in folder.rglob("*") if p.is_file())
 return sorted(set(paths))
before={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files()}
schemas_first=SchemaCatalog(R/"schemas").validate_all_schemas()
schemas_second=SchemaCatalog(R/"schemas").validate_all_schemas()
first=validate_dataset(D);second=validate_dataset(D)
mask_hashes={};deterministic=True
for p in sorted((D/"annotations").glob("*.json")):
 scene=json.loads(p.read_text(encoding="utf-8"))
 source=json.loads((D/"sources"/(scene["source_id"]+".json")).read_text(encoding="utf-8"))
 for roof in scene.get("roofs",[]):
  hashes=[]
  for _ in range(2):
   im=rasterize(roof["geometry"],source["width"],source["height"])
   buffer=io.BytesIO();im.save(buffer,format="PNG",optimize=False)
   hashes.append(hashlib.sha256(buffer.getvalue()).hexdigest())
  deterministic &= hashes[0]==hashes[1]
  mask_hashes[scene["scene_id"]+"_"+roof["roof_id"]]=hashes[0]
after={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files()}
result={
 "schema_validation_identical":schemas_first==schemas_second,
 "schema_validation":schemas_first,
 "dataset_validation_identical":first==second,
 "dataset_validation":first,
 "rasterization_deterministic":bool(deterministic),
 "distinct_roof_masks":len(mask_hashes),
 "mask_sha256":mask_hashes,
 "stored_masks_match_vectors":not any(x.get("code") in {"mask_vector_mismatch","mask_invalid"} for x in first["errors"]),
 "inputs_unchanged_during_audit":before==after,
 "input_file_count":len(before),
 "versions":{"python":sys.version.split()[0],"jsonschema":version("jsonschema"),"referencing":version("referencing"),"shapely":shapely.__version__,"geos":geos_version_string,"pillow":Image.__version__,"numpy":numpy.__version__,"pytest":version("pytest")}
}
(R/"reports").mkdir(exist_ok=True)
(R/"reports/reproducibility.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
(R/"reports/reproducibility.md").write_text("# Reproducibility audit\n\n- Draft schema validation identical: "+str(result["schema_validation_identical"])+"\n- Dataset validation identical: "+str(result["dataset_validation_identical"])+"\n- Rasterization deterministic: "+str(result["rasterization_deterministic"])+"\n- Distinct roof masks hashed twice: "+str(len(mask_hashes))+"\n- Stored masks match vector geometry: "+str(result["stored_masks_match_vectors"])+"\n- Input files unchanged during audit: "+str(result["inputs_unchanged_during_audit"])+" ("+str(len(before))+" files)\n- Python "+result["versions"]["python"]+", jsonschema "+result["versions"]["jsonschema"]+", Shapely "+result["versions"]["shapely"]+", GEOS "+result["versions"]["geos"]+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in result.items() if k!="mask_sha256"},ensure_ascii=False,indent=2))
