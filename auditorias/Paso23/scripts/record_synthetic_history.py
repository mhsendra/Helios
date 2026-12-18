from pathlib import Path
from datetime import datetime,timezone
import json
R=Path(__file__).parents[1]
stamp=datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
for p in sorted((R/"synthetic_dataset/annotations").glob("*.json")):
 s=json.loads(p.read_text(encoding="utf-8"));events=[]
 for roof in s.get("roofs",[]):
  old=roof.get("annotation_status","DRAFT")
  if old=="DRAFT":continue
  ev_id="ev_"+roof["roof_id"]
  event={"schema_version":"1.0.0","event_id":ev_id,"entity_type":"RoofRegion","entity_id":roof["roof_id"],"event_type":"status_transition","actor_id":"synthetic_generator","author_id":"synthetic_generator","timestamp_utc":stamp,"protocol_version":"1.0.0","previous_version_id":None,"new_version_id":roof["roof_id"]+".v1","reason":"Paso 22 synthetic fixture state recorded during Paso 23 hardening","from_status":"DRAFT","to_status":old,"reviewer_id":None,"adjudicator_id":None,"conflict_id":None,"compared_version_ids":[],"evidence_viewed":{"cadastre":False,"predictions":False,"previous_annotations":False,"external_elevation":False,"field_evidence":False},"model_id":None,"notes":"Synthetic provenance only"}
  events.append(event);roof["annotation_event_ids"]=[ev_id]
 s["events"]=events
 p.write_text(json.dumps(s,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
