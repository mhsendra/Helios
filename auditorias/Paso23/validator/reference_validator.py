from .state_validator import validate_version_chain,validate_transition
def diag(code,message,**details):
 return {"layer":"semantic","severity":"error","code":code,"message":message,"details":details or None}
def _items(scene,key):
 value=scene.get(key,[])
 return value if isinstance(value,list) else []
def validate_references(scene,source_ids=None):
 if not isinstance(scene,dict):return [diag("scene_type_invalid","Scene must be a JSON object")]
 errors=[];source_ids=set(source_ids or [scene.get("source_id")])
 scene_source=scene.get("source_id")
 if not isinstance(scene_source,str) or scene_source not in source_ids:errors.append(diag("scene_source_missing","Scene source_id does not resolve",source_id=scene_source))
 specs={"buildings":("building_id",{}),"roofs":("roof_id",{}),"facets":("facet_id",{}),"elements":("element_id",{}),"uncertainties":("uncertainty_id",{}),"events":("event_id",{})}
 for name,(key,lookup) in specs.items():
  for obj in _items(scene,name):
   if not isinstance(obj,dict):continue
   ident=obj.get(key)
   if not isinstance(ident,str) or not ident:continue
   if ident in lookup:errors.append(diag("entity_id_duplicate",f"Duplicate {key} {ident}",group=name))
   lookup[ident]=obj
 buildings=specs["buildings"][1];roofs=specs["roofs"][1];facets=specs["facets"][1];elements=specs["elements"][1];uncertainties=specs["uncertainties"][1];events=specs["events"][1]
 for b in buildings.values():
  sources=b.get("source_ids",[])
  for source in sources if isinstance(sources,list) else []:
   if not isinstance(source,str) or source not in source_ids:errors.append(diag("source_reference_missing",f"Building source {source!r} does not exist"))
 for roof in roofs.values():
  source=roof.get("source_id")
  if not isinstance(source,str) or source not in source_ids:errors.append(diag("source_reference_missing",f"Roof source {source!r} does not exist"))
  building_ids=roof.get("building_ids",[])
  for bid in building_ids if isinstance(building_ids,list) else []:
   if not isinstance(bid,str) or bid not in buildings:errors.append(diag("building_reference_missing",f"Building {bid!r} does not exist",roof_id=roof.get("roof_id")))
 for group in (facets,elements,uncertainties):
  for obj in group.values():
   rid=obj.get("roof_id")
   if rid is not None and (not isinstance(rid,str) or rid not in roofs):errors.append(diag("roof_reference_missing",f"Roof {rid!r} does not exist",entity_id=obj.get("facet_id",obj.get("element_id",obj.get("uncertainty_id")))))
   source=obj.get("source_id")
   if source is not None and (not isinstance(source,str) or source not in source_ids):errors.append(diag("source_reference_missing",f"Source {source!r} does not exist"))
 event_list=list(events.values());errors.extend(validate_version_chain(event_list))
 version_map={x.get("new_version_id"):x for x in event_list if isinstance(x.get("new_version_id"),str)}
 for event in event_list:
  if event.get("to_status")=="ADJUDICATED":
   versions=event.get("compared_version_ids",[])
   for version in versions if isinstance(versions,list) else []:
    prior=version_map.get(version) if isinstance(version,str) else None
    if prior is None:errors.append(diag("adjudication_version_missing",f"Compared version {version!r} does not exist",event_id=event.get("event_id")))
    elif prior.get("entity_id")!=event.get("entity_id"):errors.append(diag("adjudication_version_mismatch","Compared version belongs to a different entity",event_id=event.get("event_id"),version_id=version))
 scene_id=scene.get("scene_id");scene_entities={scene_id:scene} if isinstance(scene_id,str) else {};entity_lookup={"Building":buildings,"RoofRegion":roofs,"RoofFacet":facets,"RoofElement":elements,"UncertaintyRegion":uncertainties,"Scene":scene_entities}
 for event in event_list:
  target=event.get("entity_id");targets=entity_lookup.get(event.get("entity_type"),{})
  if not isinstance(target,str) or target not in targets:errors.append(diag("event_entity_missing","Annotation event references a missing entity",event_id=event.get("event_id")))
  old,new=event.get("from_status"),event.get("to_status")
  if new is not None:errors.extend(validate_transition(old,new,event))
 review_map={"PROVISIONAL":"not_reviewed","REVIEWED":"reviewed","ADJUDICATED":"adjudicated","REJECTED":"rejected"}
 for roof in roofs.values():
  status=roof.get("annotation_status");review=roof.get("review_status",{})
  if isinstance(status,str) and status in review_map and isinstance(review,dict) and review.get("status")!=review_map[status]:
   errors.append(diag("review_status_mismatch","review_status disagrees with annotation_status",roof_id=roof.get("roof_id")))
  if isinstance(status,str) and status!="DRAFT":
   matching=[x for x in event_list if x.get("entity_type")=="RoofRegion" and x.get("entity_id")==roof.get("roof_id") and x.get("to_status")]
   if not matching or matching[-1].get("to_status")!=status:
    errors.append(diag("state_history_inconsistent","Current roof state does not match its event history",roof_id=roof.get("roof_id"),state=status))
  linked=roof.get("annotation_event_ids",[])
  if isinstance(linked,list) and any(not isinstance(eid,str) or eid not in events for eid in linked):errors.append(diag("annotation_event_missing","Roof references a missing event",roof_id=roof.get("roof_id")))
 state=scene.get("scene_status")
 if state in ("NO_TARGET_VISIBLE","BUILDINGS_NO_ROOF_VISIBLE"):
  ins=scene.get("inspection",{})
  if not isinstance(ins,dict) or ins.get("inspected") is not True or not isinstance(ins.get("inspector_id"),str) or not ins.get("inspector_id"):errors.append(diag("negative_scene_not_inspected","Negative scene requires a named inspection"))
  if state=="NO_TARGET_VISIBLE" and (buildings or roofs):errors.append(diag("negative_scene_has_targets","NO_TARGET_VISIBLE scene contains target annotations"))
  if state=="BUILDINGS_NO_ROOF_VISIBLE" and (not buildings or roofs):errors.append(diag("negative_scene_inconsistent","BUILDINGS_NO_ROOF_VISIBLE requires buildings and no roof labels"))
 return errors


