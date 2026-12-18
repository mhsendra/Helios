ALLOWED={"DRAFT":{"PROVISIONAL","INCOMPLETE","REJECTED"},"PROVISIONAL":{"REVIEWED","INCOMPLETE","REJECTED"},"REVIEWED":{"ADJUDICATED","INCOMPLETE","REJECTED"},"ADJUDICATED":{"INCOMPLETE","REJECTED"},"INCOMPLETE":{"DRAFT","PROVISIONAL","REJECTED"},"REJECTED":set()}
def _diag(code,message,**details):
 return {"layer":"semantic","severity":"error","code":code,"message":message,"details":details or None}
def validate_transition(old,new,event):
 e=[]
 if not isinstance(old,str) or not isinstance(new,str) or new not in ALLOWED.get(old,set()):
  e.append(_diag("state_transition_invalid",f"Transition {old!r} -> {new!r} is not permitted"))
 if not isinstance(event,dict):return e+[_diag("state_event_required","A state change requires an immutable audit event")]
 if new=="REVIEWED" and (not isinstance(event.get("reviewer_id"),str) or not event.get("reviewer_id") or event.get("reviewer_id")==event.get("author_id")):
  e.append(_diag("reviewer_invalid","REVIEWED requires a reviewer distinct from the author"))
 if new=="ADJUDICATED" and (not isinstance(event.get("conflict_id"),str) or not event.get("conflict_id") or not isinstance(event.get("compared_version_ids"),list) or len(event["compared_version_ids"])<2 or not isinstance(event.get("adjudicator_id"),str) or event.get("adjudicator_id")==event.get("author_id")):
  e.append(_diag("adjudication_evidence_missing","ADJUDICATED requires a conflict, two versions and a distinct adjudicator"))
 if new=="REJECTED" and (not isinstance(event.get("reason"),str) or not event.get("reason")):
  e.append(_diag("rejection_reason_missing","REJECTED requires a documented reason"))
 return e
def validate_version_chain(events):
 out=[];by={}
 for event in events:
  if not isinstance(event,dict):out.append(_diag("event_type_invalid","Version event must be an object"));continue
  version=event.get("new_version_id")
  if not isinstance(version,str) or not version:out.append(_diag("version_id_invalid","new_version_id must be a non-empty string"));continue
  if version in by:out.append(_diag("version_duplicate",f"Duplicate new version id {version}"))
  by[version]=event
 for event in events:
  if not isinstance(event,dict):continue
  previous=event.get("previous_version_id")
  if previous is None:continue
  if not isinstance(previous,str):out.append(_diag("version_id_invalid","previous_version_id must be a string or null",event_id=event.get("event_id")));continue
  if previous not in by:out.append(_diag("version_missing",f"Previous version {previous} is missing",event_id=event.get("event_id")))
  elif by[previous].get("entity_id")!=event.get("entity_id"):out.append(_diag("version_entity_mismatch","Version chain crosses entities",event_id=event.get("event_id")))
 for start in by:
  seen=set();cur=start
  while cur in by:
   if cur in seen:out.append(_diag("version_cycle",f"Version chain cycles at {cur}"));break
   seen.add(cur);cur=by[cur].get("previous_version_id")
   if cur is None or not isinstance(cur,str):break
 return out

