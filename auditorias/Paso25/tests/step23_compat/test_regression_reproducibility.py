import hashlib,io,json
from pathlib import Path
from validator.dataset_validator import validate_dataset
from validator.rasterizer import rasterize
R=Path(__file__).resolve().parents[3]/"Paso23"
def test_all_20_step22_scenes_are_compatible_under_hardened_validation():
 report=validate_dataset(R/"synthetic_dataset")
 assert report["status"]=="PASS",report
 assert report["summary"]["scenes"]==20
 assert report["summary"]["roofs"]==20
 assert report["summary"]["events"]==20
 assert not report["errors"] and not report["warnings"]
 manifest=json.loads((R/"synthetic_dataset/manifests/dataset_manifest.json").read_text())
 assert len(manifest["scene_files"])==20 and all(c["expected_validation"]=="valid" for c in manifest["cases"])
def test_repeat_validation_and_rasterization_are_identical():
 first=validate_dataset(R/"synthetic_dataset");second=validate_dataset(R/"synthetic_dataset")
 assert first==second
 hashes=[]
 for _ in range(2):
  current={}
  for p in sorted((R/"synthetic_dataset/annotations").glob("*.json")):
   s=json.loads(p.read_text());src=json.loads((R/"synthetic_dataset/sources"/(s["source_id"]+".json")).read_text())
   for roof in s["roofs"]:
    stream=io.BytesIO();rasterize(roof["geometry"],src["width"],src["height"]).save(stream,format="PNG",optimize=False)
    current[s["scene_id"]+"_"+roof["roof_id"]]=hashlib.sha256(stream.getvalue()).hexdigest()
  hashes.append(current)
 assert hashes[0]==hashes[1] and len(hashes[0])==20
