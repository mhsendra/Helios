import json, math
from pathlib import Path
from validator.geometry_validator import validate_geometry
from validator.reference_validator import validate_references
from validator.state_validator import validate_transition
from validator.schema_validator import check
R=Path(__file__).parents[1]
def test_geometry_open_nonfinite_oob_and_zero_area():
 assert any("open" in x for x in validate_geometry({"type":"Polygon","coordinates":[[[0,0],[4,0],[4,4],[0,4]]]},8,8))
 assert any("non-finite" in x for x in validate_geometry({"type":"Polygon","coordinates":[[[0,0],[math.inf,0],[4,4],[0,0]]]},8,8))
 assert any("outside" in x for x in validate_geometry({"type":"Polygon","coordinates":[[[-1,0],[4,0],[4,4],[-1,0]]]},8,8))
 assert any("zero area" in x for x in validate_geometry({"type":"Polygon","coordinates":[[[1,1],[2,2],[3,3],[1,1]]]},8,8))
def test_valid_adjacency_and_shared_boundary_contract():
 a={"type":"Polygon","coordinates":[[[0,0],[5,0],[5,5],[0,5],[0,0]]]}
 b={"type":"Polygon","coordinates":[[[5,0],[10,0],[10,5],[5,5],[5,0]]]}
 assert not validate_geometry(a,10,5) and not validate_geometry(b,10,5)
 roof=json.loads((R/"schemas/roof_region.schema.json").read_text())
 boundary={"boundary_id":"shared_1","geometry":{"type":"LineString","coordinates":[[60,22],[60,72]]},"boundary_type":"roof_edge","left_entity_id":"r1","right_entity_id":"r2","confidence":.95}
 scene=json.loads((R/"synthetic_dataset/annotations/scene_20.json").read_text())
 assert check(scene["roofs"][0],roof)==[]
 assert scene["roofs"][0]["boundaries"][0]==boundary
def test_semantic_missing_facet_roof_and_adjudication_rules():
 s={"source_id":"s","scene_status":"TARGET_PRESENT","inspection":{},"buildings":[],"roofs":[],"facets":[{"facet_id":"f","roof_id":"missing"}]}
 assert any("missing" in x for x in validate_references(s))
 assert not validate_transition("REVIEWED","ADJUDICATED",{"author_id":"a","adjudicator_id":"b","conflict_id":"c","compared_version_ids":["v1","v2"]})
 assert validate_transition("REVIEWED","ADJUDICATED",{"author_id":"a","adjudicator_id":"a","conflict_id":"c","compared_version_ids":["v1","v2"]})
 assert not validate_transition("DRAFT","REJECTED",{"reason":"duplicate"})
