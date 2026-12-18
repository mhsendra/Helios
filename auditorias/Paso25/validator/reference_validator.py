from .state_validator import parse_event_timestamp, validate_version_chain, validate_transition


def diag(code, message, **details):
    return {
        "layer": "semantic",
        "severity": "error",
        "code": code,
        "message": message,
        "details": details or None,
    }


def _items(scene, key):
    value = scene.get(key, [])
    return value if isinstance(value, list) else []


def _index_entities(scene, errors):
    specs = {
        "buildings": ("building_id", {}),
        "roofs": ("roof_id", {}),
        "facets": ("facet_id", {}),
        "elements": ("element_id", {}),
        "uncertainties": ("uncertainty_id", {}),
        "events": ("event_id", {}),
    }
    for group, (key, lookup) in specs.items():
        for obj in _items(scene, group):
            if not isinstance(obj, dict):
                continue
            ident = obj.get(key)
            if not isinstance(ident, str) or not ident:
                continue
            if ident in lookup:
                errors.append(diag("entity_id_duplicate", f"Duplicate {key} {ident}", group=group))
                continue
            lookup[ident] = obj
    return {name: pair[1] for name, pair in specs.items()}


def validate_references(scene, source_ids=None):
    if not isinstance(scene, dict):
        return [diag("scene_type_invalid", "Scene must be a JSON object")]

    errors = []
    if source_ids is None:
        errors.append(diag(
            "source_catalog_required",
            "A source ID catalog is required to validate external source references",
        ))
        known_sources = set()
    else:
        if isinstance(source_ids, (str, bytes, dict)):
            known_sources = set()
            errors.append(diag("source_catalog_invalid", "source_ids must be a collection of source ID strings"))
        else:
            try:
                known_sources = set(source_ids)
                if any(not isinstance(source_id, str) or not source_id for source_id in known_sources):
                    errors.append(diag("source_catalog_invalid", "source_ids may contain only non-empty strings"))
            except TypeError:
                known_sources = set()
                errors.append(diag("source_catalog_invalid", "source_ids must be an iterable of source IDs"))

    scene_source = scene.get("source_id")
    if not isinstance(scene_source, str) or scene_source not in known_sources:
        errors.append(diag("scene_source_missing", "Scene source_id does not resolve", source_id=scene_source))

    indexes = _index_entities(scene, errors)
    buildings = indexes["buildings"]
    roofs = indexes["roofs"]
    facets = indexes["facets"]
    elements = indexes["elements"]
    uncertainties = indexes["uncertainties"]
    events = indexes["events"]

    for building in buildings.values():
        sources = building.get("source_ids", [])
        for source in sources if isinstance(sources, list) else []:
            if not isinstance(source, str) or source not in known_sources:
                errors.append(diag("source_reference_missing", f"Building source {source!r} does not exist"))

    for roof in roofs.values():
        source = roof.get("source_id")
        if not isinstance(source, str) or source not in known_sources:
            errors.append(diag("source_reference_missing", f"Roof source {source!r} does not exist"))

        building_ids = roof.get("building_ids", [])
        linked_buildings = []
        for building_id in building_ids if isinstance(building_ids, list) else []:
            if not isinstance(building_id, str) or building_id not in buildings:
                errors.append(diag(
                    "building_reference_missing",
                    f"Building {building_id!r} does not exist",
                    roof_id=roof.get("roof_id"),
                ))
            else:
                linked_buildings.append(buildings[building_id])

        for building in linked_buildings:
            building_sources = building.get("source_ids", [])
            if isinstance(source, str) and isinstance(building_sources, list) and source not in building_sources:
                errors.append(diag(
                    "roof_source_not_in_building_sources",
                    "Roof source_id must be declared by every linked Building",
                    roof_id=roof.get("roof_id"),
                    source_id=source,
                    building_id=building.get("building_id"),
                ))

    for group in (facets, elements, uncertainties):
        for obj in group.values():
            roof_id = obj.get("roof_id")
            if roof_id is not None and (not isinstance(roof_id, str) or roof_id not in roofs):
                errors.append(diag(
                    "roof_reference_missing",
                    f"Roof {roof_id!r} does not exist",
                    entity_id=obj.get("facet_id", obj.get("element_id", obj.get("uncertainty_id"))),
                ))
            source = obj.get("source_id")
            if source is not None and (not isinstance(source, str) or source not in known_sources):
                errors.append(diag("source_reference_missing", f"Source {source!r} does not exist"))

    event_list = list(events.values())
    errors.extend(validate_version_chain(event_list))

    version_map = {}
    for event in event_list:
        version = event.get("new_version_id")
        if isinstance(version, str) and version not in version_map:
            version_map[version] = event

    for event in event_list:
        if event.get("to_status") != "ADJUDICATED":
            continue
        compared = event.get("compared_version_ids", [])
        distinct = list(dict.fromkeys(x for x in compared if isinstance(x, str))) if isinstance(compared, list) else []
        if len(distinct) < 2:
            errors.append(diag(
                "adjudication_versions_not_distinct",
                "Adjudication must compare at least two distinct version IDs",
                event_id=event.get("event_id"),
                compared_version_ids=compared,
            ))
        for version in distinct:
            prior = version_map.get(version)
            if prior is None:
                errors.append(diag(
                    "adjudication_version_missing",
                    f"Compared version {version!r} does not exist",
                    event_id=event.get("event_id"),
                ))
            elif prior.get("entity_id") != event.get("entity_id"):
                errors.append(diag(
                    "adjudication_version_mismatch",
                    "Compared version belongs to a different entity",
                    event_id=event.get("event_id"),
                    version_id=version,
                ))
            elif version == event.get("new_version_id") or (
                parse_event_timestamp(prior.get("timestamp_utc")) is not None
                and parse_event_timestamp(event.get("timestamp_utc")) is not None
                and parse_event_timestamp(prior.get("timestamp_utc")) >= parse_event_timestamp(event.get("timestamp_utc"))
            ):
                errors.append(diag(
                    "adjudication_version_not_prior",
                    "Compared versions must predate the adjudication event",
                    event_id=event.get("event_id"),
                    version_id=version,
                ))

    scene_id = scene.get("scene_id")
    scene_entities = {scene_id: scene} if isinstance(scene_id, str) else {}
    entity_lookup = {
        "Building": buildings,
        "RoofRegion": roofs,
        "RoofFacet": facets,
        "RoofElement": elements,
        "UncertaintyRegion": uncertainties,
        "Scene": scene_entities,
    }
    for event in event_list:
        target = event.get("entity_id")
        targets = entity_lookup.get(event.get("entity_type"), {})
        if not isinstance(target, str) or target not in targets:
            errors.append(diag(
                "event_entity_missing",
                "Annotation event references a missing entity",
                event_id=event.get("event_id"),
            ))
        if event.get("to_status") is not None:
            errors.extend(validate_transition(event.get("from_status"), event.get("to_status"), event))

    review_map = {
        "PROVISIONAL": "not_reviewed",
        "REVIEWED": "reviewed",
        "ADJUDICATED": "adjudicated",
        "REJECTED": "rejected",
    }
    for roof in roofs.values():
        status = roof.get("annotation_status")
        review = roof.get("review_status", {})
        if isinstance(status, str) and status in review_map and isinstance(review, dict):
            if review.get("status") != review_map[status]:
                errors.append(diag(
                    "review_status_mismatch",
                    "review_status disagrees with annotation_status",
                    roof_id=roof.get("roof_id"),
                ))

        matching = [
            event for event in event_list
            if event.get("entity_type") == "RoofRegion"
            and event.get("entity_id") == roof.get("roof_id")
            and event.get("to_status") is not None
        ]
        if matching:
            timed = [(parse_event_timestamp(event.get("timestamp_utc")), event) for event in matching]
            valid_timed = [(stamp, event) for stamp, event in timed if stamp is not None]
            if valid_timed:
                latest = max(valid_timed, key=lambda item: item[0])[1]
                if latest.get("to_status") != status:
                    errors.append(diag(
                        "state_history_inconsistent",
                        "Current roof state does not match the latest timestamped event",
                        roof_id=roof.get("roof_id"),
                        state=status,
                        latest_event_status=latest.get("to_status"),
                    ))
            elif matching:
                errors.append(diag(
                    "state_history_timestamp_unusable",
                    "Cannot establish current state because event timestamps are invalid",
                    roof_id=roof.get("roof_id"),
                ))
        elif status != "DRAFT":
            errors.append(diag(
                "state_history_inconsistent",
                "A non-DRAFT roof must have a status event",
                roof_id=roof.get("roof_id"),
                state=status,
            ))

        linked = roof.get("annotation_event_ids", [])
        if isinstance(linked, list):
            missing = [event_id for event_id in linked if not isinstance(event_id, str) or event_id not in events]
            if missing:
                errors.append(diag(
                    "annotation_event_missing",
                    "Roof references a missing event",
                    roof_id=roof.get("roof_id"),
                    event_ids=missing,
                ))

    state = scene.get("scene_status")
    if state in ("NO_TARGET_VISIBLE", "BUILDINGS_NO_ROOF_VISIBLE"):
        inspection = scene.get("inspection", {})
        if (
            not isinstance(inspection, dict)
            or inspection.get("inspected") is not True
            or not isinstance(inspection.get("inspector_id"), str)
            or not inspection.get("inspector_id")
        ):
            errors.append(diag("negative_scene_not_inspected", "Negative scene requires a named inspection"))
        if state == "NO_TARGET_VISIBLE" and (buildings or roofs):
            errors.append(diag("negative_scene_has_targets", "NO_TARGET_VISIBLE scene contains target annotations"))
        if state == "BUILDINGS_NO_ROOF_VISIBLE" and (not buildings or roofs):
            errors.append(diag(
                "negative_scene_inconsistent",
                "BUILDINGS_NO_ROOF_VISIBLE requires buildings and no roof labels",
            ))

    return errors
