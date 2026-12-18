import json,math
from pathlib import Path
from validator.schema_validator import SchemaCatalog
from validator.geometry_validator import validate_geometry,propose_repair
from validator.reference_validator import validate_references
from validator.topology_validator import validate_scene_topology
R=Path(__file__).resolve().parents[3]/"Paso23"
def fixture():
 return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((R/"synthetic_dataset/adversarial_cases").glob("*.json"))]
def all_scene_diags(c):
 if c.get("scene") is None:return [],[],[]
 s=c["scene"];schema=SchemaCatalog(R/"schemas").validate(s,"scene.schema.json")
 sem=validate_references(s,{"src_fixture"})
 topo=validate_scene_topology(s,*c["image_size"])
 return schema,sem,topo["errors"],topo["warnings"]
def test_expected_validity_and_diagnostics_for_adversarial_cases():
 cases=fixture();assert len(cases)>=20
 for c in cases:
  codes=set()
  if c["geometry"] is not None:
   codes.update(x["code"] for x in validate_geometry(c["geometry"],*c["image_size"]))
  if c.get("scene") is not None:
   schema,sem,topo,warnings=all_scene_diags(c)
   codes.update(x["code"] for x in schema+sem+topo)
   warning_codes={x["code"] for x in warnings}
   assert set(c["expected_warnings"])<=warning_codes,(c["case_id"],warning_codes)
  assert set(c["expected_codes"])<=codes,(c["case_id"],c["expected_codes"],codes)
  if c["expected_validation"]=="valid":
   assert not c["expected_codes"],c["case_id"]
   if c.get("scene") is not None:
    schema,sem,topo,_=all_scene_diags(c)
    assert not schema and not sem and not topo,(c["case_id"],schema,sem,topo)
  else:assert c["expected_codes"],c["case_id"]
def test_nan_and_infinity_are_rejected_without_coercion():
 for value in (float("nan"),float("inf"),float("-inf")):
  g={"type":"Polygon","coordinates":[[[0,0],[4,0],[4,value],[0,0]]]}
  assert any(x["code"]=="coordinate_non_finite" for x in validate_geometry(g,8,8))
def test_make_valid_is_an_independent_proposal():
 source={"type":"Polygon","coordinates":[[[1,1],[9,9],[9,1],[1,9],[1,1]]]}
 before=json.loads(json.dumps(source));proposal=propose_repair(source)
 assert source==before
 assert proposal["method"]=="shapely.make_valid"
 assert proposal["original_valid"] is False
 assert proposal["proposal_valid"] is True
 assert proposal["changed"] is True
 assert proposal["original"]==before
def test_flat_roof_does_not_require_slope_facets():
 c=next(x for x in fixture() if x["case_id"]=="flat_roof_no_facets")
 assert c["scene"]["roofs"][0]["roof_type"]=="flat_roof"
 assert c["scene"]["facets"]==[]
 assert not all_scene_diags(c)[2]
def test_scene_references_include_missing_source_and_building():
 by={x["case_id"]:x for x in fixture()}
 for name,expected in (("missing_building_reference","building_reference_missing"),("missing_image_reference","source_reference_missing")):
  assert expected in {x["code"] for x in validate_references(by[name]["scene"],{"src_fixture"})}

def test_adjudication_versions_must_exist_for_same_entity():
 c=next(x for x in fixture() if x["case_id"]=="element_inside");scene=c["scene"];roof=scene["roofs"][0]
 roof["annotation_status"]="ADJUDICATED";roof["review_status"]={"status":"adjudicated"}
 common={"schema_version":"1.0.0","entity_type":"RoofRegion","entity_id":"r1","protocol_version":"1.0.0","evidence_viewed":{"cadastre":False,"predictions":False,"previous_annotations":False,"external_elevation":False,"field_evidence":False},"model_id":None,"notes":""}
 first={**common,"event_id":"e1","event_type":"status_transition","actor_id":"author","author_id":"author","timestamp_utc":"2026-12-17T12:00:00Z","previous_version_id":None,"new_version_id":"v1","reason":"draft","from_status":"DRAFT","to_status":"PROVISIONAL","reviewer_id":None,"adjudicator_id":None,"conflict_id":None,"compared_version_ids":[]}
 second={**common,"event_id":"e2","event_type":"status_transition","actor_id":"reviewer","author_id":"author","timestamp_utc":"2026-12-17T12:01:00Z","previous_version_id":"v1","new_version_id":"v2","reason":"review","from_status":"PROVISIONAL","to_status":"REVIEWED","reviewer_id":"reviewer","adjudicator_id":None,"conflict_id":None,"compared_version_ids":[]}
 third={**common,"event_id":"e3","event_type":"status_transition","actor_id":"adjudicator","author_id":"author","timestamp_utc":"2026-12-17T12:02:00Z","previous_version_id":"v2","new_version_id":"v3","reason":"resolve conflict","from_status":"REVIEWED","to_status":"ADJUDICATED","reviewer_id":None,"adjudicator_id":"adjudicator","conflict_id":"c1","compared_version_ids":["v1","missing"]}
 scene["events"]=[first,second,third];roof["annotation_event_ids"]=["e1","e2","e3"]
 codes={x["code"] for x in validate_references(scene,{"src_fixture"})}
 assert "adjudication_version_missing" in codes
