import json
from pathlib import Path
from validator.schema_validator import check
R=Path(__file__).parents[1]
def test_positive_records_for_nine_contracts():
 schemas=R/"schemas"
 scene=json.loads((R/"synthetic_dataset/annotations/scene_08.json").read_text())
 source=json.loads((R/"synthetic_dataset/sources/src_08.json").read_text())
 manifest=json.loads((R/"synthetic_dataset/manifests/dataset_manifest.json").read_text())
 event={"schema_version":"1.0.0","event_id":"e1","entity_type":"RoofRegion","entity_id":"r1","event_type":"created","actor_id":"synthetic","timestamp_utc":"2026-12-17T13:30:00Z","protocol_version":"1.0.0","previous_version_id":None,"new_version_id":"v1","reason":"synthetic fixture","evidence_viewed":{},"model_id":None,"notes":""}
 facet={"schema_version":"1.0.0","facet_id":"f1","roof_id":"r1","geometry":{"type":"Polygon","coordinates":[[[1,1],[4,1],[4,4],[1,4],[1,1]]]},"visual_class":"apparent_slope","boundary_ids":[],"confidence":0.8,"visibility":"visible","review_status":{}}
 samples={"source_image":source,"building":scene["buildings"][0],"roof_region":scene["roofs"][0],"roof_facet":facet,"roof_element":scene["elements"][0],"uncertainty_region":json.loads((R/"synthetic_dataset/annotations/scene_11.json").read_text())["uncertainties"][0],"scene":scene,"annotation_event":event,"dataset_manifest":manifest}
 for name,value in samples.items():
  spec=json.loads((schemas/f"{name}.schema.json").read_text())
  assert check(value,spec)==[],(name,check(value,spec))
def test_all_nine_schemas_reject_empty_records():
 for p in (R/"schemas").glob("*.schema.json"):
  assert check({},json.loads(p.read_text())),p.name
def test_additional_properties_and_enums_rejected():
 spec=json.loads((R/"schemas/building.schema.json").read_text())
 assert check({"schema_version":"1.0.0","building_id":"b","building_type":"x","source_ids":[],"geographic_group_id":None,"footprint_reference":None,"verification_status":"invented"},spec)
