import json,shutil
from pathlib import Path
from PIL import Image
from validator.dataset_validator import validate_dataset
R=Path(__file__).parents[1]
def clone(root):
 target=root/"copy"
 shutil.copytree(R/"synthetic_dataset",target)
 shutil.copytree(R/"schemas",root/"schemas")
 return target
def test_detects_hash_and_missing_source(tmp_path):
 d=clone(tmp_path);p=d/"sources/src_01.json";s=json.loads(p.read_text());s["sha256"]="0"*64;p.write_text(json.dumps(s))
 assert any("hash mismatch" in e for e in validate_dataset(d)["errors"])
 p.unlink()
 assert any("missing source record" in e for e in validate_dataset(d)["errors"])
def test_detects_mask_and_dimension_mismatch(tmp_path):
 d=clone(tmp_path);p=d/"masks/scene_01_r1.png"
 im=Image.new("L",(3,3),0);im.save(p)
 assert any("mask dimensions/content mismatch" in e for e in validate_dataset(d)["errors"])
 src=d/"sources/src_01.json";s=json.loads(src.read_text());s["width"]+=1;src.write_text(json.dumps(s))
 errors=validate_dataset(d)["errors"]
 assert any("source dimensions mismatch" in e for e in errors)
def test_detects_broken_entity_reference(tmp_path):
 d=clone(tmp_path);p=d/"annotations/scene_01.json";s=json.loads(p.read_text());s["roofs"][0]["building_ids"]=["absent"];p.write_text(json.dumps(s))
 assert any("building absent missing" in e for e in validate_dataset(d)["errors"])
