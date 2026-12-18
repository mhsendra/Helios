from pathlib import Path
import json
R=Path(__file__).parents[1];D=R/"synthetic_dataset/adversarial_cases"
base=json.loads((D/"element_inside.json").read_text(encoding="utf-8"));overlap=json.loads(json.dumps(base));overlap["case_id"]="roof_region_overlap";overlap["expected_validation"]="invalid";overlap["expected_codes"]=["roof_region_overlap"];overlap["description"]="Two distinct RoofRegion polygons overlap in positive area; represent a shared roof as one N:M region instead.";second=json.loads(json.dumps(overlap["scene"]["roofs"][0]));second["roof_id"]="r2";overlap["scene"]["roofs"].append(second)
(D/"roof_region_overlap.json").write_text(json.dumps(overlap,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
flat=json.loads((D/"flat_roof_no_facets.json").read_text(encoding="utf-8"));flat["case_id"]="flat_roof_apparent_slope";flat["expected_validation"]="invalid";flat["expected_codes"]=["flat_roof_has_slope_facet"];flat["description"]="A flat roof is incorrectly split into an apparent sloping facet.";f=json.loads(json.dumps(flat["scene"]["roofs"][0]["geometry"]));flat["scene"]["facets"]=[{"schema_version":"1.0.0","facet_id":"f1","roof_id":"r1","geometry":f,"visual_class":"apparent_slope","boundary_ids":[],"confidence":0.9,"visibility":"visible","review_status":{"status":"not_reviewed"}}]
(D/"flat_roof_apparent_slope.json").write_text(json.dumps(flat,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("adversarial cases:",len(list(D.glob("*.json"))))
