
TRANSITIONS={"DRAFT":{"PROVISIONAL","INCOMPLETE","REJECTED"},"PROVISIONAL":{"REVIEWED","INCOMPLETE","REJECTED"},"REVIEWED":{"ADJUDICATED","INCOMPLETE","REJECTED"},"ADJUDICATED":{"INCOMPLETE","REJECTED"},"INCOMPLETE":{"DRAFT","PROVISIONAL","REJECTED"},"REJECTED":set()}
def validate_transition(old,new,event):
 e=[]
 if new not in TRANSITIONS.get(old,set()):e.append(f"invalid transition {old}->{new}")
 if not event:return e+["audit event required"]
 if new=="REVIEWED" and (not event.get("reviewer_id") or event.get("reviewer_id")==event.get("author_id")):e.append("distinct reviewer required")
 if new=="ADJUDICATED" and (not event.get("conflict_id") or not event.get("compared_version_ids") or not event.get("adjudicator_id") or event.get("adjudicator_id")==event.get("author_id")):e.append("conflict, compared versions, distinct adjudicator required")
 if new=="REJECTED" and not event.get("reason"):e.append("rejection reason required")
 return e
def validate_version_chain(events):
 d={x.get("new_version_id"):x for x in events};e=[]
 if len(d)!=len(events):e.append("duplicate version")
 for x in events:
  p=x.get("previous_version_id")
  if p and p not in d:e.append(f"missing version {p}")
 for start in d:
  seen=set();cur=start
  while cur in d:
   if cur in seen:e.append("version cycle");break
   seen.add(cur);cur=d[cur].get("previous_version_id")
   if cur is None:break
 return sorted(set(e))
