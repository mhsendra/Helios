from pathlib import Path
import json
R=Path(__file__).parents[1]
OUT=R/"schemas"
BASE="https://helios.invalid/schemas/common.schema.json"
def ref(k): return {"$ref":BASE+"#/$defs/"+k}
def obj(props,required,extra=False):
 return {"type":"object","additionalProperties":extra,"properties":props,"required":required}
def arr(items,minItems=0,unique=False):
 return {"type":"array","items":items,"minItems":minItems,**({"uniqueItems":True} if unique else {})}
def string(minLength=1,**kw): return {"type":"string","minLength":minLength,**kw}
ID=ref("id"); VER=ref("schema_version"); CONF=ref("confidence"); GEOM=ref("geometry")
VIS={"enum":["visible","partially_occluded","not_visible","uncertain"]}
STATUS={"enum":["DRAFT","PROVISIONAL","REVIEWED","ADJUDICATED","INCOMPLETE","REJECTED"]}
common={
 "$schema":"https://json-schema.org/draft/2020-12/schema",
 "$id":BASE,"title":"Helios shared contract definitions","type":"object",
 "$defs":{
  "id":string(pattern="^[A-Za-z0-9][A-Za-z0-9._:-]*$"),
  "schema_version":{"type":"string","const":"1.0.0"},
  "sha256":{"type":"string","pattern":"^[0-9a-f]{64}$"},
  "confidence":{"type":"number","minimum":0,"maximum":1},
  "coordinate": {"type":"array","prefixItems":[{"type":"number"},{"type":"number"}],"minItems":2,"maxItems":2},
  "ring":{"type":"array","items":{"$ref":"#/$defs/coordinate"},"minItems":4},
  "polygon_coordinates":{"type":"array","items":{"$ref":"#/$defs/ring"},"minItems":1},
  "multipolygon_coordinates":{"type":"array","items":{"$ref":"#/$defs/polygon_coordinates"},"minItems":1},
  "polygon":{"type":"object","additionalProperties":False,"required":["type","coordinates"],"properties":{"type":{"const":"Polygon"},"coordinates":{"$ref":"#/$defs/polygon_coordinates"}}},
  "multipolygon":{"type":"object","additionalProperties":False,"required":["type","coordinates"],"properties":{"type":{"const":"MultiPolygon"},"coordinates":{"$ref":"#/$defs/multipolygon_coordinates"}}},
  "geometry":{"oneOf":[{"$ref":"#/$defs/polygon"},{"$ref":"#/$defs/multipolygon"}]},
  "line_string":{"type":"object","additionalProperties":False,"required":["type","coordinates"],"properties":{"type":{"const":"LineString"},"coordinates":{"type":"array","items":{"$ref":"#/$defs/coordinate"},"minItems":2}}},
  "boundary":{"type":"object","additionalProperties":False,"required":["boundary_id","geometry","boundary_type","left_entity_id","right_entity_id","confidence"],"properties":{
   "boundary_id":{"$ref":"#/$defs/id"},"geometry":{"$ref":"#/$defs/line_string"},
   "boundary_type":{"enum":["ridge","hip","valley","roof_edge","step","junction","unknown_boundary"]},
   "left_entity_id":{"type":["string","null"]},"right_entity_id":{"type":["string","null"]},"confidence":{"$ref":"#/$defs/confidence"}}},
  "review_status":{"type":"object","additionalProperties":False,"required":["status"],"properties":{
   "status":{"enum":["not_reviewed","reviewed","adjudicated","rejected"]},"author_id":{"type":["string","null"]},"reviewer_id":{"type":["string","null"]},"conflict_id":{"type":["string","null"]},"adjudicator_id":{"type":["string","null"]},"reason":{"type":["string","null"]}}},
  "inspection":{"type":"object","additionalProperties":False,"required":["inspected"],"properties":{"inspected":{"type":"boolean"},"inspector_id":{"type":["string","null"]},"evidence_note":{"type":["string","null"]}}},
  "manifest_case":obj({"scene_id":ID,"source_id":ID,"annotation_file":string(),"image_file":string(),"description":string(),"expected_validation":{"enum":["valid","invalid"]}},["scene_id","source_id","annotation_file","image_file","description","expected_validation"])
 }}
put=lambda name,data:(OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
schemas={}
def root(name,title,props,required,**extra):
 return {"$schema":"https://json-schema.org/draft/2020-12/schema","$id":f"https://helios.invalid/schemas/{name}.schema.json","title":title,"type":"object","additionalProperties":False,"required":required,"properties":props,**extra}
schemas["source_image"]=root("source_image","SourceImage",{
 "schema_version":VER,"source_id":ID,"file_name":{"type":"string","minLength":1,"pattern":"^[^/\\\\]+$"},"sha256":ref("sha256"),
 "width":{"type":"integer","minimum":1},"height":{"type":"integer","minimum":1},"coordinate_space":{"const":"pixel_edge_xy_v1"},
 "acquisition_date":{"type":["string","null"],"format":"date"},"source_provider":string(),
 "license_status":{"enum":["synthetic","known","unknown","restricted"]},"georeferencing_status":{"enum":["not_georeferenced","georeferenced","unknown"]},
 "annotation_protocol_version":string(),"metadata":obj({"spatial_resolution":{"type":["number","null"],"exclusiveMinimum":0},"crs_horizontal":{"type":["string","null"]},"vertical_reference":{"type":["string","null"]},"image_to_ground":{"type":["object","null"]},"georeferencing_method":{"type":["string","null"]},"provenance":{"type":["string","null"]},"precision":{"type":["number","null"],"minimum":0},"quality_notes":{"type":"array","items":{"type":"string"}}},[])},
 ["schema_version","source_id","file_name","sha256","width","height","coordinate_space","acquisition_date","source_provider","license_status","georeferencing_status","annotation_protocol_version"])
schemas["building"]=root("building","Building",{
 "schema_version":VER,"building_id":ID,"building_type":string(),"source_ids":arr(ID,1,True),"geographic_group_id":{"type":["string","null"]},
 "footprint_reference":{"type":["object","null"]},"verification_status":{"enum":["synthetic","unverified","verified","unknown"]}},
 ["schema_version","building_id","building_type","source_ids","geographic_group_id","footprint_reference","verification_status"])
schemas["roof_region"]=root("roof_region","RoofRegion",{
 "schema_version":VER,"roof_id":ID,"building_ids":arr(ID,0,True),"source_id":ID,"geometry":GEOM,
 "roof_type":{"enum":["pitched_roof","flat_roof","mixed_roof","unknown_roof"]},"visibility":VIS,"confidence":CONF,"annotation_status":STATUS,
 "review_status":ref("review_status"),"annotation_event_ids":arr(ID),"boundaries":arr(ref("boundary")),"metadata":{"type":"object"}},
 ["schema_version","roof_id","building_ids","source_id","geometry","roof_type","visibility","confidence","annotation_status","review_status","annotation_event_ids"])
schemas["roof_facet"]=root("roof_facet","RoofFacet",{
 "schema_version":VER,"facet_id":ID,"roof_id":ID,"geometry":GEOM,"visual_class":{"enum":["apparent_slope","flat_surface","uncertain_surface"]},
 "boundary_ids":arr(ID),"confidence":CONF,"visibility":VIS,"review_status":ref("review_status")},
 ["schema_version","facet_id","roof_id","geometry","visual_class","boundary_ids","confidence","visibility","review_status"])
schemas["roof_element"]=root("roof_element","RoofElement",{
 "schema_version":VER,"element_id":ID,"roof_id":ID,"source_id":ID,"geometry":GEOM,
 "element_class":{"enum":["chimney","skylight","dormer","hvac","antenna","solar_panel","other_obstacle","unknown_element"]},
 "confidence":CONF,"review_status":ref("review_status")},
 ["schema_version","element_id","roof_id","source_id","geometry","element_class","confidence","review_status"])
schemas["uncertainty_region"]=root("uncertainty_region","UncertaintyRegion",{
 "schema_version":VER,"uncertainty_id":ID,"source_id":ID,"roof_id":{"type":["string","null"]},"geometry":GEOM,
 "reason":{"enum":["occlusion","shadow","low_resolution","boundary_ambiguous","construction_ambiguous","image_artifact","insufficient_evidence","other"]},
 "confidence":CONF,"review_status":ref("review_status")},
 ["schema_version","uncertainty_id","source_id","roof_id","geometry","reason","confidence","review_status"])
schemas["annotation_event"]=root("annotation_event","AnnotationEvent",{
 "schema_version":VER,"event_id":ID,"entity_type":{"enum":["Building","RoofRegion","RoofFacet","RoofElement","UncertaintyRegion","Scene"]},
 "entity_id":ID,"event_type":string(),"actor_id":ID,"author_id":ID,"timestamp_utc":{"type":"string","format":"date-time"},
 "protocol_version":string(),"previous_version_id":{"type":["string","null"]},"new_version_id":ID,"reason":{"type":"string"},
 "from_status":{"type":["string","null"]},"to_status":{"type":["string","null"]},"reviewer_id":{"type":["string","null"]},
 "adjudicator_id":{"type":["string","null"]},"conflict_id":{"type":["string","null"]},"compared_version_ids":arr(ID),
 "evidence_viewed":obj({"cadastre":{"type":"boolean"},"predictions":{"type":"boolean"},"previous_annotations":{"type":"boolean"},"external_elevation":{"type":"boolean"},"field_evidence":{"type":"boolean"}},[]),
 "model_id":{"type":["string","null"]},"notes":{"type":"string"}},
 ["schema_version","event_id","entity_type","entity_id","event_type","actor_id","author_id","timestamp_utc","protocol_version","previous_version_id","new_version_id","reason","evidence_viewed","model_id","notes"])
schemas["scene"]=root("scene","Scene",{
 "schema_version":VER,"scene_id":ID,"source_id":ID,"scene_status":{"enum":["TARGET_PRESENT","NO_TARGET_VISIBLE","BUILDINGS_NO_ROOF_VISIBLE","UNUSABLE_IMAGE","PARTIALLY_ANNOTATED"]},
 "inspection":ref("inspection"),"buildings":arr({"$ref":"building.schema.json"}),"roofs":arr({"$ref":"roof_region.schema.json"}),
 "facets":arr({"$ref":"roof_facet.schema.json"}),"elements":arr({"$ref":"roof_element.schema.json"}),
 "uncertainties":arr({"$ref":"uncertainty_region.schema.json"}),"events":arr({"$ref":"annotation_event.schema.json"}),
 "case_description":string(),"expected_validation":{"enum":["valid","invalid"]}},
 ["schema_version","scene_id","source_id","scene_status","inspection","buildings","roofs","facets","elements","uncertainties","events","case_description","expected_validation"],
 **{"allOf":[
  {"if":{"properties":{"scene_status":{"enum":["NO_TARGET_VISIBLE","BUILDINGS_NO_ROOF_VISIBLE"]}},"required":["scene_status"]},
   "then":{"properties":{"inspection":{"properties":{"inspected":{"const":True},"inspector_id":{"type":"string","minLength":1}},"required":["inspected","inspector_id"]}}}},
  {"if":{"properties":{"scene_status":{"const":"NO_TARGET_VISIBLE"}},"required":["scene_status"]},
   "then":{"properties":{"buildings":{"maxItems":0},"roofs":{"maxItems":0}}}},
  {"if":{"properties":{"scene_status":{"const":"BUILDINGS_NO_ROOF_VISIBLE"}},"required":["scene_status"]},
   "then":{"properties":{"buildings":{"minItems":1},"roofs":{"maxItems":0}}}},
  {"if":{"properties":{"scene_status":{"const":"TARGET_PRESENT"}},"required":["scene_status"]},
   "then":{"properties":{"roofs":{"minItems":1}}}}
 ]})
schemas["dataset_manifest"]=root("dataset_manifest","DatasetManifest",{
 "schema_version":VER,"dataset_id":ID,"created_utc":{"type":"string","format":"date-time"},"synthetic":{"const":True},
 "coordinate_space":{"const":"pixel_edge_xy_v1"},"scene_files":arr(string(),1,True),
 "cases":arr(ref("manifest_case"),1),"limitations":arr(string(),1)},
 ["schema_version","dataset_id","created_utc","synthetic","coordinate_space","scene_files","cases","limitations"])
OUT.mkdir(parents=True,exist_ok=True)
put("common.schema.json",common)
for name,data in schemas.items():put(name+".schema.json",data)
print(f"wrote {len(schemas)} entity schemas plus common definitions")
