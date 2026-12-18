from pathlib import Path
import json
R=Path(__file__).parents[1]
OUT=R/"synthetic_dataset/adversarial_cases";OUT.mkdir(parents=True,exist_ok=True)
def poly(x1=0,y1=0,x2=10,y2=10,holes=None):
 rings=[[[x1,y1],[x2,y1],[x2,y2],[x1,y2],[x1,y1]]]
 for h in holes or []:rings.append(h)
 return {"type":"Polygon","coordinates":rings}
def facet(fid,geom,rid="r1"):
 return {"schema_version":"1.0.0","facet_id":fid,"roof_id":rid,"geometry":geom,"visual_class":"apparent_slope","boundary_ids":[],"confidence":0.9,"visibility":"visible","review_status":{"status":"not_reviewed"}}
def element(geom):
 return {"schema_version":"1.0.0","element_id":"el1","roof_id":"r1","source_id":"src_fixture","geometry":geom,"element_class":"chimney","confidence":0.9,"review_status":{"status":"not_reviewed"}}
def scene(case_id,geometry=None,status="TARGET_PRESENT"):
 if geometry is None:geometry=poly()
 present=status not in ("NO_TARGET_VISIBLE","UNUSABLE_IMAGE")
 buildings=[] if not present else [{"schema_version":"1.0.0","building_id":"b1","building_type":"synthetic","source_ids":["src_fixture"],"geographic_group_id":None,"footprint_reference":None,"verification_status":"synthetic"}]
 roofs=[] if not present or status=="BUILDINGS_NO_ROOF_VISIBLE" else [{"schema_version":"1.0.0","roof_id":"r1","building_ids":["b1"],"source_id":"src_fixture","geometry":geometry,"roof_type":"pitched_roof","visibility":"visible","confidence":0.9,"annotation_status":"DRAFT","review_status":{"status":"not_reviewed"},"annotation_event_ids":[],"boundaries":[]}]
 return {"schema_version":"1.0.0","scene_id":case_id,"source_id":"src_fixture","scene_status":status,"inspection":{"inspected":True,"inspector_id":"fixture_author","evidence_note":"synthetic test fixture"},"buildings":buildings,"roofs":roofs,"facets":[],"elements":[],"uncertainties":[],"events":[],"case_description":case_id,"expected_validation":"valid"}
cases=[]
def add(cid,valid,code,description,geometry=None,scene_value=None,warning=None):
 cases.append({"case_id":cid,"expected_validation":"valid" if valid else "invalid","expected_codes":[code] if code else [],"expected_warnings":[warning] if warning else [],"description":description,"image_size":[32,32],"geometry":geometry,"scene":scene_value})
# Shapely topology and ring rules
add("self_intersection",False,"geometry_invalid_topology","Bow-tie exterior ring.",{"type":"Polygon","coordinates":[[[1,1],[9,9],[9,1],[1,9],[1,1]]]})
add("open_ring",False,"ring_not_closed","Exterior ring has no repeated closing coordinate.",{"type":"Polygon","coordinates":[[[1,1],[9,1],[9,9],[1,9]]]})
add("contained_hole",True,None,"Valid courtyard hole.",poly(0,0,12,12,[[[3,3],[3,8],[8,8],[8,3],[3,3]]]))
add("hole_outside",False,"geometry_invalid_topology","Interior ring is outside the exterior shell.",poly(0,0,10,10,[[[12,12],[12,14],[14,14],[14,12],[12,12]]]))
add("valid_multipolygon",True,None,"Disconnected components with no overlap.",{"type":"MultiPolygon","coordinates":[poly(0,0,4,4)["coordinates"],poly(8,8,12,12)["coordinates"]]})
add("overlapping_multipolygon",False,"geometry_invalid_topology","MultiPolygon components overlap in area.",{"type":"MultiPolygon","coordinates":[poly(0,0,8,8)["coordinates"],poly(5,5,12,12)["coordinates"]]})
# Topological roof/facet relations
s=scene("facets_shared_boundary");s["roofs"][0]["geometry"]=poly(0,0,10,10)
s["facets"]=[facet("f1",poly(0,0,5,10)),facet("f2",poly(5,0,10,10))]
s["roofs"][0]["boundaries"]=[{"boundary_id":"shared","geometry":{"type":"LineString","coordinates":[[5,0],[5,10]]},"boundary_type":"ridge","left_entity_id":"f1","right_entity_id":"f2","confidence":0.9}]
add("facets_shared_boundary",True,None,"Two facets meet exactly on one shared line; no overlap.",scene_value=s)
s=scene("facet_overlap");s["roofs"][0]["geometry"]=poly(0,0,10,10);s["facets"]=[facet("f1",poly(0,0,7,10)),facet("f2",poly(5,0,10,10))]
add("facet_overlap",False,"facet_overlap","Two candidate facets overlap in positive area.",scene_value=s)
s=scene("element_inside");s["elements"]=[element(poly(4,4,6,6))]
add("element_inside",True,None,"Auxiliary element is fully contained by its roof.",scene_value=s)
s=scene("element_partial");s["elements"]=[element(poly(8,8,12,12))]
add("element_partial",True,None,"Auxiliary element partly protrudes; overlap remains permitted.",scene_value=s,warning="element_partially_outside_roof")
add("roof_outside_image",False,"geometry_outside_image","Roof extends outside the image domain.",poly(-2,0,10,10))
add("degenerate_ring",False,"ring_degenerate","Ring has fewer than three distinct vertices.",{"type":"Polygon","coordinates":[[[1,1],[2,2],[1,1],[1,1]]]})
add("non_finite_coordinate",False,"coordinate_invalid","JSON representation uses a string token rather than a numeric coordinate; direct NaN/Inf are also tested.",{"type":"Polygon","coordinates":[[[1,1],[9,1],[9,"NaN"],[1,9],[1,1]]]})
s=scene("missing_building");s["roofs"][0]["building_ids"]=["absent"]
add("missing_building_reference",False,"building_reference_missing","Roof references an absent Building.",scene_value=s)
s=scene("missing_image_reference");s["source_id"]="missing_source";s["roofs"][0]["source_id"]="missing_source";s["buildings"][0]["source_ids"]=["missing_source"]
add("missing_image_reference",False,"source_reference_missing","Scene refers to an image not present in the source catalog.",scene_value=s)
s=scene("same_reviewer");r=s["roofs"][0];r["annotation_status"]="REVIEWED";r["review_status"]={"status":"reviewed","author_id":"same","reviewer_id":"same"}
event={"schema_version":"1.0.0","event_id":"ev1","entity_type":"RoofRegion","entity_id":"r1","event_type":"status_transition","actor_id":"same","author_id":"same","timestamp_utc":"2026-12-17T12:00:00Z","protocol_version":"1.0.0","previous_version_id":None,"new_version_id":"v1","reason":"test","from_status":"DRAFT","to_status":"REVIEWED","reviewer_id":"same","adjudicator_id":None,"conflict_id":None,"compared_version_ids":[],"evidence_viewed":{"cadastre":False,"predictions":False,"previous_annotations":False,"external_elevation":False,"field_evidence":False},"model_id":None,"notes":""}
s["events"]=[event];r["annotation_event_ids"]=["ev1"]
add("same_author_reviewer",False,"reviewer_invalid","Author and reviewer are the same person.",scene_value=s)
s=scene("history_inconsistent");r=s["roofs"][0];r["annotation_status"]="REVIEWED";r["review_status"]={"status":"reviewed"}
event={**event,"event_id":"ev1","entity_id":"r1","actor_id":"author","author_id":"author","new_version_id":"v1","from_status":"DRAFT","to_status":"PROVISIONAL","reviewer_id":None}
s["events"]=[event];r["annotation_event_ids"]=["ev1"]
add("state_history_inconsistent",False,"state_history_inconsistent","Current annotation state differs from the last immutable event.",scene_value=s)
add("negative_scene_valid",True,None,"Inspected scene with no buildings or target roof.",scene_value=scene("negative_scene_valid",status="NO_TARGET_VISIBLE"))
s=scene("empty_scene_status");s.pop("scene_status")
add("empty_scene_without_status",False,"required","No annotations without an explicit scene status.",scene_value=s)
s=scene("flat_no_facets");s["roofs"][0]["roof_type"]="flat_roof"
add("flat_roof_no_facets",True,None,"Flat RoofRegion does not require artificial slope facets.",scene_value=s)
s=scene("facet_coverage_gap");s["roofs"][0]["geometry"]=poly(0,0,10,10);s["facets"]=[facet("f1",poly(0,0,4,10))]
add("facet_coverage_gap",False,"facet_coverage_gap","Unlabeled roof area has no explicit uncertainty region.",scene_value=s)
# One additional allowed uncertainty case: gap is explicitly annotated.
s=scene("facet_gap_uncertain");s["roofs"][0]["geometry"]=poly(0,0,10,10);s["facets"]=[facet("f1",poly(0,0,4,10))]
s["uncertainties"]=[{"schema_version":"1.0.0","uncertainty_id":"u1","source_id":"src_fixture","roof_id":"r1","geometry":poly(4,0,10,10),"reason":"insufficient_evidence","confidence":0.5,"review_status":{"status":"not_reviewed"}}]
add("facet_gap_explicit_uncertainty",True,None,"Uncovered roof area has an explicit uncertainty region.",scene_value=s)
for c in cases:
 p=OUT/(c["case_id"]+".json")
 p.write_text(json.dumps(c,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print("adversarial cases:",len(cases))
