from __future__ import annotations
import hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
from .schema_validator import SchemaCatalog,Diagnostic
from .reference_validator import validate_references
from .topology_validator import validate_scene_topology
from .rasterizer import rasterize
def _diag(layer,code,message,severity="error",file=None,**details):
 return Diagnostic(layer,severity,code,message,file,details=details or None).as_dict()
def _load(path):
 try:return json.loads(Path(path).read_text(encoding="utf-8"),parse_constant=lambda x:(_ for _ in ()).throw(ValueError(f"Non-standard JSON value {x}"))),None
 except Exception as exc:return None,_diag("integrity","json_parse",str(exc),file=str(path))
def _items(value,key):
 x=value.get(key,[]) if isinstance(value,dict) else []
 return x if isinstance(x,list) else []
def _safe_file(root,name):
 if not isinstance(name,str) or not name or Path(name).is_absolute() or Path(name).name!=name or "/" in name or "\\" in name:return None
 return root/name
def validate_dataset(root,schema_dir=None,compare_masks=True):
 root=Path(root);schema_dir=Path(schema_dir) if schema_dir else root.parent/"schemas";catalog=SchemaCatalog(schema_dir)
 schema_definition_errors=[d.as_dict() for d in catalog.schema_diagnostics];errors=list(schema_definition_errors);warnings=[]
 counts={"scenes":0,"sources":0,"buildings":0,"roofs":0,"facets":0,"elements":0,"uncertainties":0,"events":0}
 source_records={}
 source_dir=root/"sources"
 for p in sorted(source_dir.glob("*.json")) if source_dir.exists() else []:
  counts["sources"]+=1;data,parse_error=_load(p)
  if parse_error:errors.append(parse_error);continue
  errors.extend(catalog.validate(data,"source_image.schema.json",str(p)))
  if not isinstance(data,dict):continue
  sid=data.get("source_id")
  if isinstance(sid,str):source_records[sid]=data
  image=_safe_file(source_dir,data.get("file_name"))
  if image is None:
   errors.append(_diag("integrity","source_filename_invalid","Source file_name must be a basename within sources",file=str(p),source_id=sid));continue
  if not image.is_file():
   errors.append(_diag("integrity","source_image_missing","Source image file does not exist",file=str(image),source_id=sid));continue
  if isinstance(data.get("sha256"),str) and hashlib.sha256(image.read_bytes()).hexdigest()!=data["sha256"]:
   errors.append(_diag("integrity","source_hash_mismatch","Source image SHA-256 does not match SourceImage.sha256",file=str(image),source_id=sid))
  try:
   with Image.open(image) as im:
    if im.size!=(data.get("width"),data.get("height")):errors.append(_diag("integrity","source_dimensions_mismatch","Raster dimensions disagree with SourceImage width/height",file=str(image),expected=[data.get("width"),data.get("height")],actual=list(im.size)))
  except Exception as exc:errors.append(_diag("integrity","source_image_unreadable",str(exc),file=str(image)))
 manifest_path=root/"manifests/dataset_manifest.json";manifest=None
 if not manifest_path.is_file():errors.append(_diag("integrity","dataset_manifest_missing","Dataset manifest file does not exist",file=str(manifest_path)))
 else:
  manifest,parse_error=_load(manifest_path)
  if parse_error:errors.append(parse_error);manifest=None
  else:
   errors.extend(catalog.validate(manifest,"dataset_manifest.schema.json",str(manifest_path)))
   if isinstance(manifest,dict):
    actual=sorted(p.relative_to(root).as_posix() for p in (root/"annotations").glob("*.json"))
    declared=manifest.get("scene_files",[])
    if isinstance(declared,list) and actual!=sorted(declared):errors.append(_diag("semantic","manifest_scene_files_mismatch","Manifest scene_files differs from annotation files",file=str(manifest_path),actual=actual,declared=declared))
    if manifest.get("synthetic") is not True:errors.append(_diag("semantic","dataset_not_synthetic","Paso 23 validation target must remain synthetic",file=str(manifest_path)))
 scenes=[]
 annotations=root/"annotations"
 for path in sorted(annotations.glob("*.json")) if annotations.exists() else []:
  counts["scenes"]+=1;scene,parse_error=_load(path)
  if parse_error:errors.append(parse_error);continue
  errors.extend(catalog.validate(scene,"scene.schema.json",str(path)))
  if not isinstance(scene,dict):continue
  scenes.append(scene)
  groups=(("buildings","building.schema.json","buildings"),("roofs","roof_region.schema.json","roofs"),("facets","roof_facet.schema.json","facets"),("elements","roof_element.schema.json","elements"),("uncertainties","uncertainty_region.schema.json","uncertainties"),("events","annotation_event.schema.json","events"))
  for count_key,schema_name,key in groups:
   entities=_items(scene,key);counts[count_key]+=len(entities)
   for entity in entities:
    if isinstance(entity,dict):
     ident=next((entity.get(k) for k in ("building_id","roof_id","facet_id","element_id","uncertainty_id","event_id") if entity.get(k) is not None),"entity")
     errors.extend(catalog.validate(entity,schema_name,f"{path}#{ident}"))
  source_id=scene.get("source_id");source=source_records.get(source_id)
  if source is None:errors.append(_diag("semantic","source_reference_missing",f"Scene source {source_id} does not resolve",file=str(path)))
  errors.extend(validate_references(scene,set(source_records)))
  if source and isinstance(source.get("width"),int) and not isinstance(source.get("width"),bool) and isinstance(source.get("height"),int) and not isinstance(source.get("height"),bool):
   topo=validate_scene_topology(scene,source["width"],source["height"])
   errors.extend({**x,"file":str(path)} for x in topo["errors"])
   warnings.extend({**x,"file":str(path)} for x in topo["warnings"])
   if compare_masks:
    mask_dir=root/"masks_step23"
    if not mask_dir.exists():mask_dir=root/"masks"
    for roof in _items(scene,"roofs"):
     if not isinstance(roof,dict) or not isinstance(roof.get("roof_id"),str):continue
     mask=mask_dir/(str(scene.get("scene_id","unknown"))+"_"+roof["roof_id"]+".png")
     if not mask.exists():warnings.append(_diag("integrity","derived_mask_missing","Derived PNG mask is absent; rasterize explicitly",severity="warning",file=str(mask)))
     else:
      try:
       expected=rasterize(roof["geometry"],source["width"],source["height"])
       with Image.open(mask) as actual:
        if actual.mode!="L" or actual.size!=expected.size or not np.array_equal(np.asarray(actual),np.asarray(expected)):
         errors.append(_diag("integrity","mask_vector_mismatch","Stored mask does not match deterministic rasterization",file=str(mask),roof_id=roof.get("roof_id")))
      except Exception as exc:errors.append(_diag("integrity","mask_invalid",str(exc),file=str(mask)))
 if isinstance(manifest,dict) and isinstance(manifest.get("cases"),list):
  cases={c.get("scene_id"):c for c in manifest["cases"] if isinstance(c,dict)}
  for scene in scenes:
   case=cases.get(scene.get("scene_id"))
   if case is None:errors.append(_diag("semantic","manifest_case_missing","Scene has no manifest case",scene_id=scene.get("scene_id")))
   elif case.get("source_id")!=scene.get("source_id"):errors.append(_diag("semantic","manifest_source_mismatch","Manifest source_id differs from Scene",scene_id=scene.get("scene_id")))
 schema_errors=[x for x in errors if x.get("layer")=="json_schema"];document_schema_errors=[x for x in schema_errors if x not in schema_definition_errors];semantic_errors=[x for x in errors if x.get("layer")=="semantic"];geometry_errors=[x for x in errors if x.get("layer")=="geometry"];integrity_errors=[x for x in errors if x.get("layer")=="integrity"];return {"status":"PASS" if not errors else "FAIL","summary":counts,"schema_definition_errors":schema_definition_errors,"document_schema_errors":document_schema_errors,"schema_errors":schema_errors,"semantic_errors":semantic_errors,"geometry_errors":geometry_errors,"integrity_errors":integrity_errors,"errors":errors,"warnings":warnings}

