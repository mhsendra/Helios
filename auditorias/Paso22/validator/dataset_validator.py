import json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from .schema_validator import validate_file, check
from .geometry_validator import validate_geometry
from .reference_validator import validate_references
from .state_validator import validate_version_chain
from .rasterizer import rasterize

def validate_dataset(root):
    root=Path(root); errors=[]; warnings=[]; count=0; schemas=root.parent/"schemas"
    mp=root/"manifests/dataset_manifest.json"
    if not mp.exists():
        errors.append("missing dataset manifest")
        manifest={}
    else:
        errors += [f"dataset_manifest.json: {x}" for x in validate_file(mp,schemas/"dataset_manifest.schema.json")]
        manifest=json.loads(mp.read_text(encoding="utf-8"))
    actual=sorted(str(p.relative_to(root)).replace("\\","/") for p in (root/"annotations").glob("*.json"))
    declared=sorted(manifest.get("scene_files",[]))
    if actual!=declared: errors.append("manifest scene_files do not match annotation files")
    for p in sorted((root/"annotations").glob("*.json")):
        count += 1
        scene=json.loads(p.read_text(encoding="utf-8"))
        errors += [f"{p.name}: {x}" for x in validate_file(p,schemas/"scene.schema.json")]
        errors += [f"{p.name}: {x}" for x in validate_references(scene)]
        srcp=root/"sources"/(scene["source_id"]+".json")
        if not srcp.exists():
            errors.append(f"{p.name}: missing source record")
            continue
        errors += [f"{srcp.name}: {x}" for x in validate_file(srcp,schemas/"source_image.schema.json")]
        src=json.loads(srcp.read_text(encoding="utf-8"))
        image_path=root/"sources"/src["file_name"]
        if not image_path.exists():
            errors.append(f"{p.name}: missing image")
        else:
            if hashlib.sha256(image_path.read_bytes()).hexdigest()!=src["sha256"]: errors.append(f"{p.name}: source hash mismatch")
            try:
                with Image.open(image_path) as image:
                    if image.size!=(src["width"],src["height"]): errors.append(f"{p.name}: source dimensions mismatch")
            except Exception as exc: errors.append(f"{p.name}: unreadable image: {exc}")
        groups=(("buildings","building_id","building.schema.json"),("roofs","roof_id","roof_region.schema.json"),
                ("facets","facet_id","roof_facet.schema.json"),("elements","element_id","roof_element.schema.json"),
                ("uncertainties","uncertainty_id","uncertainty_region.schema.json"),("events","event_id","annotation_event.schema.json"))
        for group,key,schema_name in groups:
            for entity in scene.get(group,[]):
                eid=entity.get(key,"?")
                errors += [f"{p.name}/{eid}: {x}" for x in check(entity,json.loads((schemas/schema_name).read_text(encoding="utf-8")))]
        all_events=scene.get("events",[])
        event_ids={x.get("event_id") for x in all_events}
        if len(event_ids)!=len(all_events): errors.append(f"{p.name}: duplicate event_id")
        errors += [f"{p.name}: {x}" for x in validate_version_chain(all_events)]
        entity_ids={x.get("building_id") for x in scene.get("buildings",[])}|{x.get("roof_id") for x in scene.get("roofs",[])}|{x.get("facet_id") for x in scene.get("facets",[])}|{x.get("element_id") for x in scene.get("elements",[])}|{x.get("uncertainty_id") for x in scene.get("uncertainties",[])}
        for event in all_events:
            if event.get("entity_id") not in entity_ids: errors.append(f"{p.name}: event target {event.get('entity_id')} missing")
        for roof in scene.get("roofs",[]):
            errors += [f"{p.name}/{roof.get('roof_id')}: {x}" for x in validate_geometry(roof.get("geometry"),src["width"],src["height"])]
            for eid in roof.get("annotation_event_ids",[]):
                if eid not in event_ids: errors.append(f"{p.name}/{roof.get('roof_id')}: event {eid} missing")
            mask=root/"masks"/(scene["scene_id"]+"_"+roof["roof_id"]+".png")
            if mask.exists():
                try:
                    with Image.open(mask) as actual_mask:
                        expected=rasterize(roof["geometry"],src["width"],src["height"])
                        if actual_mask.size!=(src["width"],src["height"]) or actual_mask.mode!="L" or not np.array_equal(np.asarray(actual_mask),np.asarray(expected)):
                            errors.append(f"{p.name}/{roof['roof_id']}: mask dimensions/content mismatch")
                except Exception as exc: errors.append(f"{p.name}/{roof['roof_id']}: invalid mask: {exc}")
            else: warnings.append(f"{p.name}/{roof['roof_id']}: derived mask not present")
        for group,key in (("facets","facet_id"),("elements","element_id"),("uncertainties","uncertainty_id")):
            for entity in scene.get(group,[]):
                errors += [f"{p.name}/{entity.get(key)}: {x}" for x in validate_geometry(entity.get("geometry"),src["width"],src["height"])]
    return {"status":"PASS" if not errors else "FAIL","scene_count":count,"errors":errors,"warnings":warnings}
