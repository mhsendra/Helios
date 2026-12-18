from __future__ import annotations

from datetime import datetime, timezone

ALLOWED = {
    "DRAFT": {"PROVISIONAL", "INCOMPLETE", "REJECTED"},
    "PROVISIONAL": {"REVIEWED", "INCOMPLETE", "REJECTED"},
    "REVIEWED": {"ADJUDICATED", "INCOMPLETE", "REJECTED"},
    "ADJUDICATED": {"INCOMPLETE", "REJECTED"},
    "INCOMPLETE": {"DRAFT", "PROVISIONAL", "REJECTED"},
    "REJECTED": set(),
}


def _diag(code, message, **details):
    return {
        "layer": "semantic",
        "severity": "error",
        "code": code,
        "message": message,
        "details": details or None,
    }


def parse_event_timestamp(value):
    """Return an aware UTC datetime, or None for invalid/missing timestamps."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        normalized = value[:-1] + "+00:00" if value.endswith(("Z", "z")) else value
        parsed = datetime.fromisoformat(normalized)
        if parsed.tzinfo is None or parsed.utcoffset() is None or parsed.utcoffset().total_seconds() != 0:
            return None
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        return None


def validate_transition(old, new, event):
    errors = []
    if not isinstance(old, str) or not isinstance(new, str) or new not in ALLOWED.get(old, set()):
        errors.append(_diag("state_transition_invalid", f"Transition {old!r} -> {new!r} is not permitted"))
    if not isinstance(event, dict):
        return errors + [_diag("state_event_required", "A state change requires an immutable audit event")]
    if new == "REVIEWED" and (
        not isinstance(event.get("reviewer_id"), str)
        or not event.get("reviewer_id")
        or event.get("reviewer_id") == event.get("author_id")
    ):
        errors.append(_diag("reviewer_invalid", "REVIEWED requires a reviewer distinct from the author"))
    if new == "ADJUDICATED":
        compared = event.get("compared_version_ids")
        if (
            not isinstance(event.get("conflict_id"), str)
            or not event.get("conflict_id")
            or not isinstance(compared, list)
            or len(compared) < 2
            or len(set(x for x in compared if isinstance(x, str))) < 2
            or not isinstance(event.get("adjudicator_id"), str)
            or not event.get("adjudicator_id")
            or event.get("adjudicator_id") == event.get("author_id")
        ):
            errors.append(_diag(
                "adjudication_evidence_missing",
                "ADJUDICATED requires a conflict, two distinct versions and a distinct adjudicator",
            ))
    if new == "REJECTED" and (not isinstance(event.get("reason"), str) or not event.get("reason").strip()):
        errors.append(_diag("rejection_reason_missing", "REJECTED requires a documented reason"))
    return errors


def validate_version_chain(events):
    """Validate version links and temporal/status continuity independent of array order."""
    errors = []
    by_version = {}

    for event in events:
        if not isinstance(event, dict):
            errors.append(_diag("event_type_invalid", "Version event must be an object"))
            continue
        version = event.get("new_version_id")
        if not isinstance(version, str) or not version:
            errors.append(_diag("version_id_invalid", "new_version_id must be a non-empty string"))
            continue
        if version in by_version:
            errors.append(_diag("version_duplicate", f"Duplicate new version id {version}"))
            continue
        by_version[version] = event

        if parse_event_timestamp(event.get("timestamp_utc")) is None:
            errors.append(_diag(
                "event_timestamp_invalid",
                "timestamp_utc must be an ISO-8601 timestamp with an explicit timezone",
                event_id=event.get("event_id"),
            ))

    for event in events:
        if not isinstance(event, dict):
            continue
        previous = event.get("previous_version_id")
        if previous is None:
            continue
        if not isinstance(previous, str):
            errors.append(_diag(
                "version_id_invalid",
                "previous_version_id must be a string or null",
                event_id=event.get("event_id"),
            ))
            continue
        prior = by_version.get(previous)
        if prior is None:
            errors.append(_diag(
                "version_missing",
                f"Previous version {previous} is missing",
                event_id=event.get("event_id"),
            ))
            continue
        if prior.get("entity_id") != event.get("entity_id"):
            errors.append(_diag(
                "version_entity_mismatch",
                "Version chain crosses entities",
                event_id=event.get("event_id"),
            ))
            continue

        prior_time = parse_event_timestamp(prior.get("timestamp_utc"))
        current_time = parse_event_timestamp(event.get("timestamp_utc"))
        if prior_time is not None and current_time is not None and current_time <= prior_time:
            errors.append(_diag(
                "event_timestamp_not_after_previous",
                "An event must be strictly later than its previous version event",
                event_id=event.get("event_id"),
                previous_event_id=prior.get("event_id"),
                previous_timestamp=prior.get("timestamp_utc"),
                timestamp=event.get("timestamp_utc"),
            ))

        prior_status = prior.get("to_status")
        current_status = event.get("from_status")
        if prior_status is not None and current_status is not None and prior_status != current_status:
            errors.append(_diag(
                "event_status_chain_mismatch",
                "from_status must equal the previous version event's to_status",
                event_id=event.get("event_id"),
                previous_event_id=prior.get("event_id"),
                previous_status=prior_status,
                from_status=current_status,
            ))

    for start in by_version:
        seen = set()
        current = start
        while current in by_version:
            if current in seen:
                errors.append(_diag("version_cycle", f"Version chain cycles at {current}"))
                break
            seen.add(current)
            current = by_version[current].get("previous_version_id")
            if current is None or not isinstance(current, str):
                break

    return errors
