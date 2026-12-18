import json,shutil
from pathlib import Path
from validator.dataset_validator import validate_dataset
from validator.schema_validator import SchemaCatalog
R=Path(__file__).resolve().parents[3]/"Paso23"
def test_malformed_root_values_return_diagnostics_not_exceptions(tmp_path):
 dataset=tmp_path/"dataset";shutil.copytree(R/"synthetic_dataset",dataset);shutil.copytree(R/"schemas",tmp_path/"schemas")
 (dataset/"annotations/scene_01.json").write_text("[]")
 (dataset/"sources/src_01.json").write_text("[]")
 (dataset/"manifests/dataset_manifest.json").write_text("[]")
 result=validate_dataset(dataset)
 assert result["status"]=="FAIL"
 assert any(x["code"]=="type" for x in result["errors"])
def test_nonstandard_json_nan_and_path_traversal_are_rejected(tmp_path):
 p=tmp_path/"bad.json";p.write_text('{"n":NaN}')
 errors,value=SchemaCatalog(R/"schemas").validate_file(p,"source_image.schema.json")
 assert value is None and errors[0]["code"]=="json_parse"
 dataset=tmp_path/"dataset";shutil.copytree(R/"synthetic_dataset",dataset);shutil.copytree(R/"schemas",tmp_path/"schemas")
 src=dataset/"sources/src_01.json";data=json.loads(src.read_text());data["file_name"]="../escape.png";src.write_text(json.dumps(data))
 result=validate_dataset(dataset)
 assert any(x["code"]=="source_filename_invalid" for x in result["errors"])
