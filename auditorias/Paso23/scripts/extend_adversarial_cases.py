from pathlib import Path
import json
R=Path(__file__).parents[1];D=R/"synthetic_dataset/adversarial_cases"
p=D/"facets_shared_boundary.json";base=json.loads(p.read_text(encoding="utf-8"))
for facet in base["scene"]["facets"]:facet["boundary_ids"]=["shared"]
p.write_text(json.dumps(base,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
wrong=json.loads(json.dumps(base));wrong["case_id"]="shared_boundary_not_coincident";wrong["expected_validation"]="invalid";wrong["expected_codes"]=["shared_boundary_not_coincident"];wrong["description"]="Declared shared line does not lie on both referenced facet boundaries.";wrong["scene"]["roofs"][0]["boundaries"][0]["geometry"]["coordinates"]=[[4,0],[4,10]]
(D/"shared_boundary_not_coincident.json").write_text(json.dumps(wrong,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
missing=json.loads(json.dumps(base));missing["case_id"]="facet_boundary_missing";missing["expected_validation"]="invalid";missing["expected_codes"]=["facet_boundary_missing"];missing["description"]="A facet boundary_id is not defined by the parent RoofRegion.";missing["scene"]["roofs"][0]["boundaries"]=[]
(D/"facet_boundary_missing.json").write_text(json.dumps(missing,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("adversarial cases:",len(list(D.glob("*.json"))))
