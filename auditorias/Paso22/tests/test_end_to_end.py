
import json
from pathlib import Path
from validator.rasterizer import rasterize
R=Path(__file__).parents[1]
def test_all_20_cases_rasterize(tmp_path):
 fs=list((R/"synthetic_dataset"/"annotations").glob("*.json"));assert len(fs)==20
 for p in fs:
  s=json.loads(p.read_text());src=json.loads((R/"synthetic_dataset"/"sources"/(s["source_id"]+".json")).read_text())
  for r in s["roofs"]:rasterize(r["geometry"],src["width"],src["height"]).save(tmp_path/(r["roof_id"]+".png"))
