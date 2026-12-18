import json
import shutil
import sys
from pathlib import Path

import pytest

P25 = Path(__file__).resolve().parents[1]
P23 = P25.parent / "Paso23"
sys.path.insert(0, str(P25))

from validator.dataset_validator import validate_dataset
from validator.reference_validator import validate_references
from validator.state_validator import validate_version_chain


def _codes(items):
    return {item["code"] for item in items}


def _event(event_id, version, previous, stamp, old, new, **extra):
    return {
        "event_id": event_id,
        "entity_type": "RoofRegion",
        "entity_id": "roof-1",
        "new_version_id": version,
        "previous_version_id": previous,
        "timestamp_utc": stamp,
        "from_status": old,
        "to_status": new,
        "author_id": "author",
        "reviewer_id": "reviewer" if new == "REVIEWED" else None,
        **extra,
    }


def _scene():
    return {
        "scene_id": "scene-x",
        "source_id": "src-1",
        "buildings": [{
            "building_id": "building-1",
            "source_ids": ["src-1"],
        }],
        "roofs": [{
            "roof_id": "roof-1",
            "building_ids": ["building-1"],
            "source_id": "src-1",
            "annotation_status": "REVIEWED",
            "review_status": {"status": "reviewed"},
            "annotation_event_ids": ["event-1", "event-2"],
        }],
        "facets": [],
        "elements": [],
        "uncertainties": [],
        "events": [
            _event("event-1", "v1", None, "2026-01-01T10:00:00Z", "DRAFT", "PROVISIONAL"),
            _event("event-2", "v2", "v1", "2026-01-01T11:00:00Z", "PROVISIONAL", "REVIEWED"),
        ],
    }


def _copy_dataset(tmp_path):
    dataset = tmp_path / "dataset"
    shutil.copytree(P23 / "synthetic_dataset", dataset)
    return dataset


def test_event_timestamp_must_follow_previous_version_even_if_array_is_reversed():
    older = _event("old", "v1", None, "2026-01-01T10:00:00Z", "DRAFT", "PROVISIONAL")
    newer_but_backdated = _event("new", "v2", "v1", "2026-01-01T09:00:00Z", "PROVISIONAL", "REVIEWED")
    errors = validate_version_chain([newer_but_backdated, older])
    assert "event_timestamp_not_after_previous" in _codes(errors)


def test_event_array_order_does_not_override_timestamp_order_for_current_state():
    scene = _scene()
    scene["events"].reverse()
    scene["roofs"][0]["annotation_event_ids"] = ["event-1", "event-2"]
    assert "state_history_inconsistent" not in _codes(validate_references(scene, {"src-1"}))


def test_duplicate_source_ids_are_rejected_without_overwriting_first_record(tmp_path):
    dataset = _copy_dataset(tmp_path)
    source_path = dataset / "sources" / "src_02.json"
    source = json.loads(source_path.read_text(encoding="utf-8"))
    source["source_id"] = "src_01"
    source_path.write_text(json.dumps(source), encoding="utf-8")
    result = validate_dataset(dataset, schema_dir=P23 / "schemas", compare_masks=False)
    assert result["status"] == "FAIL"
    assert "source_id_duplicate" in _codes(result["errors"])


@pytest.mark.parametrize("bad_path", [
    "../../outside/forged.json",
    "/tmp/forged.json",
    "annotations\\..\\outside.json",
    "sources/src_01.png",
])
def test_manifest_annotation_path_must_be_safe_and_under_annotations(tmp_path, bad_path):
    dataset = _copy_dataset(tmp_path)
    manifest_path = dataset / "manifests" / "dataset_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["cases"][0]["annotation_file"] = bad_path
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    result = validate_dataset(dataset, schema_dir=P23 / "schemas", compare_masks=False)
    assert "manifest_annotation_path_invalid" in _codes(result["errors"])


def test_manifest_image_path_must_resolve_to_existing_source_file(tmp_path):
    dataset = _copy_dataset(tmp_path)
    manifest_path = dataset / "manifests" / "dataset_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["cases"][0]["image_file"] = "sources/does-not-exist.png"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    result = validate_dataset(dataset, schema_dir=P23 / "schemas", compare_masks=False)
    assert "manifest_image_path_invalid" in _codes(result["errors"])


def test_adjudication_cannot_compare_a_version_with_itself():
    scene = _scene()
    scene["events"].append(_event(
        "event-3", "v3", "v2", "2026-01-01T12:00:00Z", "REVIEWED", "ADJUDICATED",
        conflict_id="conflict-1",
        compared_version_ids=["v2", "v2"],
        adjudicator_id="adjudicator",
    ))
    scene["roofs"][0]["annotation_status"] = "ADJUDICATED"
    scene["roofs"][0]["review_status"] = {"status": "adjudicated"}
    scene["roofs"][0]["annotation_event_ids"].append("event-3")
    errors = validate_references(scene, {"src-1"})
    assert "adjudication_versions_not_distinct" in _codes(errors)


def test_adjudication_requires_two_existing_versions_of_same_entity():
    scene = _scene()
    scene["events"].append(_event(
        "event-3", "v3", "v2", "2026-01-01T12:00:00Z", "REVIEWED", "ADJUDICATED",
        conflict_id="conflict-1",
        compared_version_ids=["v1", "missing-version"],
        adjudicator_id="adjudicator",
    ))
    scene["roofs"][0]["annotation_status"] = "ADJUDICATED"
    scene["roofs"][0]["review_status"] = {"status": "adjudicated"}
    scene["roofs"][0]["annotation_event_ids"].append("event-3")
    errors = validate_references(scene, {"src-1"})
    assert "adjudication_version_missing" in _codes(errors)


def test_roof_source_must_belong_to_every_linked_building_source_set():
    scene = _scene()
    scene["buildings"][0]["source_ids"] = ["src-2"]
    errors = validate_references(scene, {"src-1", "src-2"})
    assert "roof_source_not_in_building_sources" in _codes(errors)


def test_direct_reference_api_requires_explicit_source_catalog():
    scene = _scene()
    errors = validate_references(scene)
    assert "source_catalog_required" in _codes(errors)
    assert "scene_source_missing" in _codes(errors)


def test_direct_reference_api_accepts_a_resolving_source_catalog():
    scene = _scene()
    assert validate_references(scene, {"src-1"}) == []


def test_original_synthetic_dataset_remains_valid_without_mask_comparison():
    result = validate_dataset(P23 / "synthetic_dataset", schema_dir=P23 / "schemas", compare_masks=False)
    assert result["status"] == "PASS", result["errors"][:20]


def test_timestamp_without_timezone_is_rejected():
    event = _event("naive", "v1", None, "2026-01-01T10:00:00", "DRAFT", "PROVISIONAL")
    assert "event_timestamp_invalid" in _codes(validate_version_chain([event]))


def test_draft_state_cannot_disagree_with_existing_event_history():
    scene = _scene()
    scene["roofs"][0]["annotation_status"] = "DRAFT"
    scene["roofs"][0]["review_status"] = {"status": "not_reviewed"}
    errors = validate_references(scene, {"src-1"})
    assert "state_history_inconsistent" in _codes(errors)


def test_adjudication_versions_from_another_entity_are_rejected():
    scene = _scene()
    foreign = _event("foreign-event", "foreign-v1", None, "2026-01-01T09:00:00Z", "DRAFT", "PROVISIONAL")
    foreign["entity_id"] = "another-roof"
    adjudication = _event(
        "event-3", "v3", "v2", "2026-01-01T12:00:00Z", "REVIEWED", "ADJUDICATED",
        conflict_id="conflict-1",
        compared_version_ids=["v1", "foreign-v1"],
        adjudicator_id="adjudicator",
    )
    scene["events"].extend([foreign, adjudication])
    scene["roofs"][0]["annotation_status"] = "ADJUDICATED"
    scene["roofs"][0]["review_status"] = {"status": "adjudicated"}
    scene["roofs"][0]["annotation_event_ids"].append("event-3")
    errors = validate_references(scene, {"src-1"})
    assert "adjudication_version_mismatch" in _codes(errors)
