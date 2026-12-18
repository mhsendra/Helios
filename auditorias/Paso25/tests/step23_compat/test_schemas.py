import json,shutil
from pathlib import Path
from jsonschema import Draft202012Validator
from validator.schema_validator import SchemaCatalog
R=Path(__file__).resolve().parents[3]/"Paso23"
def test_all_nine_entity_schemas_and_shared_schema_check():
 c=SchemaCatalog(R/"schemas");result=c.validate_all_schemas()
 assert result["schema_count"]==10
 assert result["errors"]==[]
 assert len([p for p in (R/"schemas").glob("*.schema.json") if p.name!="common.schema.json"])==9
 for schema in c.schemas.values():Draft202012Validator.check_schema(schema)
def test_all_external_and_local_refs_resolve():
 c=SchemaCatalog(R/"schemas")
 assert not c.schema_diagnostics
 assert sum(1 for s in c.schemas.values() for _ in _walk(s))>=25
def _walk(x):
 if isinstance(x,dict):
  if "$ref" in x:yield x["$ref"]
  for y in x.values():yield from _walk(y)
 elif isinstance(x,list):
  for y in x:yield from _walk(y)
def test_broken_ref_is_reported_without_network_lookup(tmp_path):
 shutil.copytree(R/"schemas",tmp_path/"schemas")
 p=tmp_path/"schemas"/"building.schema.json";d=json.loads(p.read_text());d["properties"]["building_type"]={"$ref":"https://helios.invalid/schemas/absent.schema.json#/$defs/id"};p.write_text(json.dumps(d))
 errors=SchemaCatalog(tmp_path/"schemas").validate_all_schemas()["errors"]
 assert any(x["code"]=="ref_unresolved" for x in errors)
def test_document_errors_are_structured_and_format_checked():
 c=SchemaCatalog(R/"schemas")
 source=json.loads((R/"synthetic_dataset/sources/src_01.json").read_text())
 assert c.validate(source,"source_image.schema.json")==[]
 source["acquisition_date"]="not-a-date"
 errors=c.validate(source,"source_image.schema.json")
 assert any(e["code"]=="format" and e["instance_path"]=="/acquisition_date" and e["layer"]=="json_schema" for e in errors)
 source.pop("source_id")
 assert any(e["code"]=="required" and "source_id" in e["details"] for e in c.validate(source,"source_image.schema.json"))
def test_scene_nested_entity_refs_are_real_schema_validation():
 c=SchemaCatalog(R/"schemas")
 scene=json.loads((R/"synthetic_dataset/annotations/scene_08.json").read_text())
 assert c.validate(scene,"scene.schema.json")==[]
 scene["elements"][0]["element_class"]="made_up"
 errors=c.validate(scene,"scene.schema.json")
 assert any(x["instance_path"]=="/elements/0/element_class" and x["code"]=="enum" for x in errors)

