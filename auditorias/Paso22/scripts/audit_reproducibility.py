from pathlib import Path

import json,hashlib,io,sys,platform

from PIL import Image

import numpy

sys.path.insert(0, str(Path(__file__).parents[1]))
from validator.dataset_validator import validate_dataset

from validator.rasterizer import rasterize

R=Path(__file__).parents[1]

D=R/"synthetic_dataset"

def files():

 return sorted([p for p in (D/"sources").glob("*") if p.is_file()]+[p for p in (D/"annotations").glob("*.json")]+[D/"manifests/dataset_manifest.json"])

before={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files()}

a=validate_dataset(D);b=validate_dataset(D)

mask_hashes={};equal=True

for p in sorted((D/"annotations").glob("*.json")):

 s=json.loads(p.read_text(encoding="utf-8"));src=json.loads((D/"sources"/(s["source_id"]+".json")).read_text(encoding="utf-8"))

 for roof in s["roofs"]:

  raw=[]

  for _ in range(2):

   im=rasterize(roof["geometry"],src["width"],src["height"]);buf=io.BytesIO();im.save(buf,format="PNG",optimize=False);raw.append(hashlib.sha256(buf.getvalue()).hexdigest())

  equal &= raw[0]==raw[1]

  mask_hashes[s["scene_id"]+"_"+roof["roof_id"]]=raw[0]

after={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files()}

report={"validation_identical":a==b,"dataset_validation":a,"mask_rasterization_deterministic":equal,"mask_count":len(mask_hashes),"mask_sha256":mask_hashes,"inputs_unchanged_during_audit":before==after,"python":sys.version.split()[0],"platform":platform.platform(),"pillow":Image.__version__,"numpy":numpy.__version__}

(R/"reports").mkdir(exist_ok=True)

(R/"reports/reproducibility.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")

(R/"reports/reproducibility.md").write_text("# Reproducibility audit\n\n- Repeated validation identical: "+str(report["validation_identical"])+"\n- Rasterization deterministic: "+str(equal)+"\n- Distinct roof masks hashed: "+str(len(mask_hashes))+"\n- Inputs unchanged during audit: "+str(before==after)+"\n- Runtime: Python "+report["python"]+", Pillow "+Image.__version__+", NumPy "+numpy.__version__+"\n",encoding="utf-8")

print(json.dumps({k:v for k,v in report.items() if k!="mask_sha256"},indent=2))

