from __future__ import annotations
from shapely.geometry import shape
from shapely.ops import unary_union
from .geometry_validator import validate_geometry,diagnostic
def _safe_shape(g):
 try:return shape(g)
 except Exception:return None
def _items(scene,key):
 value=scene.get(key,[]) if isinstance(scene,dict) else []
 return value if isinstance(value,list) else []
def validate_scene_topology(scene,width,height,area_tolerance=1e-8,length_tolerance=1e-7):
 errors=[];warnings=[]
 def add(target,d):(warnings if d["severity"]=="warning" else errors).append({**d,"entity":target})
 valid_shapes={}
 for group,key in (("roofs","roof_id"),("facets","facet_id"),("elements","element_id"),("uncertainties","uncertainty_id")):
  for obj in _items(scene,group):
   if not isinstance(obj,dict):continue
   ident=obj.get(key,"?")
   for d in validate_geometry(obj.get("geometry"),width,height):add(ident,d)
   geom=_safe_shape(obj.get("geometry"))
   if geom is not None and geom.is_valid and not geom.is_empty and isinstance(ident,str):valid_shapes[ident]=geom
 roofs=[x for x in _items(scene,"roofs") if isinstance(x,dict)]
 roof_by_id={x.get("roof_id"):x for x in roofs if isinstance(x.get("roof_id"),str)}
 boundary_maps={}
 for roof in roofs:
  rid=roof.get("roof_id");boundary_map={}
  for boundary in _items(roof,"boundaries"):
   if not isinstance(boundary,dict):continue
   bid=boundary.get("boundary_id")
   if not isinstance(bid,str):continue
   if bid in boundary_map:add(rid,diagnostic("boundary_id_duplicate",f"Duplicate boundary_id {bid}",boundary_id=bid))
   boundary_map[bid]=boundary
   left=boundary.get("left_entity_id");right=boundary.get("right_entity_id")
   if left is not None and right is not None and left==right:add(rid,diagnostic("shared_boundary_sides_identical","Shared boundary sides must refer to distinct entities",boundary_id=bid))
  boundary_maps[rid]=boundary_map
 for i,left in enumerate(roofs):
  a=valid_shapes.get(left.get("roof_id"))
  if a is None:continue
  for right in roofs[i+1:]:
   b=valid_shapes.get(right.get("roof_id"))
   if b is not None:
    overlap=a.intersection(b).area
    if overlap>area_tolerance:add(left.get("roof_id"),diagnostic("roof_region_overlap","Distinct RoofRegion geometries overlap in area",other_roof_id=right.get("roof_id"),intersection_area=overlap))
 facets_by_roof={}
 for facet in _items(scene,"facets"):
  if not isinstance(facet,dict):continue
  fid=facet.get("facet_id");rid=facet.get("roof_id");geom=valid_shapes.get(fid);roof_geom=valid_shapes.get(rid)
  if geom is None or roof_geom is None:continue
  if not roof_geom.covers(geom):add(fid,diagnostic("facet_outside_roof","RoofFacet must be contained in its visual RoofRegion",roof_id=rid,outside_area=geom.difference(roof_geom).area))
  parent=roof_by_id.get(rid)
  if parent and parent.get("roof_type")=="flat_roof" and facet.get("visual_class")=="apparent_slope":add(fid,diagnostic("flat_roof_has_slope_facet","Flat RoofRegion cannot contain a facet labeled apparent_slope",roof_id=rid))
  known=boundary_maps.get(rid,{})
  for bid in facet.get("boundary_ids",[]) if isinstance(facet.get("boundary_ids",[]),list) else []:
   if bid not in known:add(fid,diagnostic("facet_boundary_missing",f"RoofFacet boundary_id {bid!r} does not exist on parent roof",roof_id=rid))
  facets_by_roof.setdefault(rid,[]).append((facet,geom))
 for rid,items in facets_by_roof.items():
  roof_geom=valid_shapes.get(rid)
  for i,(fa,a) in enumerate(items):
   for fb,b in items[i+1:]:
    overlap=a.intersection(b).area
    if overlap>area_tolerance:add(fa.get("facet_id"),diagnostic("facet_overlap","RoofFacet interiors overlap; shared boundary contact is allowed",other_facet_id=fb.get("facet_id"),overlap_area=overlap))
  if roof_geom:
   covered=unary_union([g for _,g in items]);gaps=roof_geom.difference(covered)
   uncertainty_shapes=[valid_shapes[u.get("uncertainty_id")] for u in _items(scene,"uncertainties") if isinstance(u,dict) and u.get("roof_id")==rid and u.get("uncertainty_id") in valid_shapes]
   if uncertainty_shapes:gaps=gaps.difference(unary_union(uncertainty_shapes))
   if gaps.area>area_tolerance:add(rid,diagnostic("facet_coverage_gap","RoofRegion area is not represented by facets or explicit uncertainty",gap_area=gaps.area))
 for element in _items(scene,"elements"):
  if not isinstance(element,dict):continue
  eid=element.get("element_id");rid=element.get("roof_id");e=valid_shapes.get(eid);r=valid_shapes.get(rid)
  if e is not None and r is not None and not r.covers(e):add(eid,diagnostic("element_partially_outside_roof","Auxiliary element is not fully covered by its roof; overlap is permitted but should be reviewed","warning",outside_area=e.difference(r).area))
 for rid,boundary_map in boundary_maps.items():
  for bid,boundary in boundary_map.items():
   line=_safe_shape(boundary.get("geometry"))
   if line is None or line.is_empty or line.geom_type!="LineString" or line.length==0:
    add(rid,diagnostic("shared_boundary_invalid","Shared boundary must be a non-empty LineString",boundary_id=bid));continue
   if line.bounds[0]<0 or line.bounds[1]<0 or line.bounds[2]>width or line.bounds[3]>height:
    add(rid,diagnostic("shared_boundary_outside_image","Shared boundary extends outside image domain",boundary_id=bid))
   for side in ("left_entity_id","right_entity_id"):
    entity_id=boundary.get(side)
    if entity_id is None:continue
    target=valid_shapes.get(entity_id)
    if target is None:
     add(rid,diagnostic("shared_boundary_entity_missing",f"Boundary {side} does not resolve to a roof/facet geometry",boundary_id=bid,entity_id=entity_id));continue
    common=line.intersection(target.boundary).length
    if common+length_tolerance<line.length:add(rid,diagnostic("shared_boundary_not_coincident","Declared shared boundary is not coincident with referenced entity boundary",boundary_id=bid,entity_id=entity_id,coincident_length=common,line_length=line.length))
 return {"errors":errors,"warnings":warnings}
