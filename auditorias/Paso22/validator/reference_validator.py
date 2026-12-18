
def validate_references(s):
 e=[];bs=s.get("buildings",[]);rs=s.get("roofs",[]);b={x.get("building_id") for x in bs};r={x.get("roof_id") for x in rs}
 if len(b)!=len(bs):e.append("duplicate building id")
 if len(r)!=len(rs):e.append("duplicate roof id")
 for x in bs:
  if s.get("source_id") not in x.get("source_ids",[]):e.append("building source missing")
 for x in rs:
  if x.get("source_id")!=s.get("source_id"):e.append("roof source missing")
  for i in x.get("building_ids",[]):
   if i not in b:e.append(f"building {i} missing")
 for k in ("facets","elements","uncertainties"):
  for x in s.get(k,[]):
   q=x.get("roof_id")
   if q is not None and q not in r:e.append(f"roof {q} missing")
 if s.get("scene_status") in ("NO_TARGET_VISIBLE","BUILDINGS_NO_ROOF_VISIBLE"):
  if not s.get("inspection",{}).get("inspector_id"):e.append("negative scene requires inspector")
  if s.get("scene_status")=="NO_TARGET_VISIBLE" and (bs or rs):e.append("negative scene has target annotations")
  if s.get("scene_status")=="BUILDINGS_NO_ROOF_VISIBLE" and rs:e.append("negative scene has roof")
 return e
