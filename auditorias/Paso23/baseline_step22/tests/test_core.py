
import json
from pathlib import Path
from validator.schema_validator import validate_file,validate_schema_directory,check
from validator.geometry_validator import validate_geometry
from validator.reference_validator import validate_references
from validator.state_validator import validate_transition,validate_version_chain
from validator.rasterizer import rasterize
from validator.dataset_validator import validate_dataset
R=Path(__file__).parents[1]
def test_schemas():
 assert len(list((R/"schemas").glob("*.schema.json")))==9
 assert validate_schema_directory(R/"schemas")==[]
 for p in (R/"synthetic_dataset"/"annotations").glob("*.json"):assert validate_file(p,R/"schemas"/"scene.schema.json")==[]
 for p in (R/"schemas").glob("*.schema.json"):assert check({},json.loads(p.read_text()))
def test_geometry():
 g={"type":"Polygon","coordinates":[[[1,1],[9,1],[9,9],[1,9],[1,1]]]}
 assert not validate_geometry(g,10,10)
 assert validate_geometry({"type":"Polygon","coordinates":[[[1,1],[9,9],[9,1],[1,9],[1,1]]]},10,10)
 assert validate_geometry({"type":"Polygon","coordinates":[[[0,0],[2,0],[2,2],[0,0]]]},10,10)==[]
 assert validate_geometry({"type":"Polygon","coordinates":[]},10,10)
def test_hole_and_multi():
 g={"type":"Polygon","coordinates":[[[0,0],[10,0],[10,10],[0,10],[0,0]],[[2,2],[2,4],[4,4],[4,2],[2,2]]]}
 assert not validate_geometry(g,10,10)
 m={"type":"MultiPolygon","coordinates":[[[[0,0],[2,0],[2,2],[0,2],[0,0]]]]}
 assert not validate_geometry(m,10,10)
def test_refs_states():
 s={"source_id":"s","scene_status":"NO_TARGET_VISIBLE","inspection":{},"buildings":[],"roofs":[]}
 assert validate_references(s)
 assert not validate_transition("DRAFT","PROVISIONAL",{"actor_id":"a"})
 assert validate_transition("PROVISIONAL","REVIEWED",{"author_id":"a"})
 assert validate_transition("REVIEWED","ADJUDICATED",{"author_id":"a","adjudicator_id":"a","conflict_id":"c","compared_version_ids":["v1","v2"]})
 assert validate_transition("DRAFT","PROVISIONAL",None)
 assert validate_version_chain([{"new_version_id":"v","previous_version_id":"missing"}])
 assert validate_version_chain([{"new_version_id":"a","previous_version_id":"b"},{"new_version_id":"b","previous_version_id":"a"}])
def test_raster_determinism_hole():
 g={"type":"Polygon","coordinates":[[[0,0],[4,0],[4,4],[0,4],[0,0]],[[1,1],[1,3],[3,3],[3,1],[1,1]]]}
 a=rasterize(g,4,4);b=rasterize(g,4,4)
 assert a.tobytes()==b.tobytes() and a.getpixel((0,0))==255 and a.getpixel((1,1))==0
def test_dataset_all_cases():
 x=validate_dataset(R/"synthetic_dataset");assert x["scene_count"]==20 and x["status"]=="PASS",x
def test_positive_negative_reference_examples():
 s=json.loads(next((R/"synthetic_dataset"/"annotations").glob("*.json")).read_text())
 assert not validate_references(s)
 s["roofs"][0]["building_ids"]=["missing"]
 assert validate_references(s)
