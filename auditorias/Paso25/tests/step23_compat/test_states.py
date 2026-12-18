from validator.state_validator import validate_transition,validate_version_chain

def event(**extra):return {"author_id":"author","reviewer_id":"reviewer","adjudicator_id":"adjudicator","conflict_id":"conflict","compared_version_ids":["v1","v2"],"reason":"documented" ,**extra}
def test_permitted_transition_and_review_require_distinct_people():
 assert validate_transition("DRAFT","PROVISIONAL",event())==[]
 assert validate_transition("PROVISIONAL","REVIEWED",event())==[]
 assert any(x["code"]=="reviewer_invalid" for x in validate_transition("PROVISIONAL","REVIEWED",event(reviewer_id="author")))
 assert any(x["code"]=="state_event_required" for x in validate_transition("DRAFT","PROVISIONAL",None))
def test_adjudication_and_rejection_require_audit_evidence():
 assert validate_transition("REVIEWED","ADJUDICATED",event())==[]
 assert any(x["code"]=="adjudication_evidence_missing" for x in validate_transition("REVIEWED","ADJUDICATED",event(conflict_id=None)))
 assert any(x["code"]=="adjudication_evidence_missing" for x in validate_transition("REVIEWED","ADJUDICATED",event(adjudicator_id="author")))
 assert any(x["code"]=="rejection_reason_missing" for x in validate_transition("DRAFT","REJECTED",event(reason="")))
 assert any(x["code"]=="state_transition_invalid" for x in validate_transition("DRAFT","ADJUDICATED",event()))
def test_version_history_detects_missing_duplicate_and_cycles():
 assert not validate_version_chain([{"new_version_id":"v1","previous_version_id":None,"entity_id":"x","timestamp_utc":"2026-01-01T10:00:00Z"},{"new_version_id":"v2","previous_version_id":"v1","entity_id":"x","timestamp_utc":"2026-01-01T11:00:00Z"}])
 assert any(x["code"]=="version_missing" for x in validate_version_chain([{"new_version_id":"v2","previous_version_id":"missing"}]))
 assert any(x["code"]=="version_duplicate" for x in validate_version_chain([{"new_version_id":"v1"},{"new_version_id":"v1"}]))
 assert any(x["code"]=="version_cycle" for x in validate_version_chain([{"new_version_id":"v1","previous_version_id":"v2"},{"new_version_id":"v2","previous_version_id":"v1"}]))

