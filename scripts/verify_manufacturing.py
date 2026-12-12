"""Check P03 STL files, printable 3MF build items and historical slice identities."""

from collections import Counter
import json
from pathlib import Path
import struct
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from verify_source import sha256


MODEL = "3D/3dmodel.model"
SETTINGS = "Metadata/model_settings.config"
NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
COMPONENT_PATH = "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path"


def metadata(element, key):
    record = element.find(f"metadata[@key='{key}']")
    return record.get("value") if record is not None else None


def inspect_stl(path):
    with path.open("rb") as handle:
        header = handle.read(84)
    if len(header) != 84:
        raise ValueError(f"Truncated binary STL: {path.name}")
    triangles = struct.unpack_from("<I", header, 80)[0]
    if triangles == 0 or path.stat().st_size != 84 + 50 * triangles:
        raise ValueError(f"Invalid binary STL triangle count: {path.name}")
    return {"triangles": triangles, "sha256": sha256(path)}


def inspect_plate(path, contract, stls):
    expected_parts = Counter(Path(name).name for name in contract["parts"])
    errors = []
    parts = []
    with ZipFile(path) as package:
        if bad := package.testzip():
            raise ValueError(f"{path.name}: corrupt member {bad}")
        model = ET.fromstring(package.read(MODEL))
        settings = ET.fromstring(package.read(SETTINGS))
        resource_objects = {obj.attrib["id"]: obj for obj in model.findall("m:resources/m:object", NS)}
        settings_objects = {obj.attrib["id"]: obj for obj in settings.findall("object")}
        plates = settings.findall("plate")
        if len(plates) != 1 or metadata(plates[0], "plater_id") != contract["plate_id"]:
            raise ValueError(f"{path.name}: expected a single plate {contract['plate_id']}")
        plate = plates[0]
        gcode = metadata(plate, "gcode_file")
        if not gcode or package.getinfo(gcode).file_size == 0:
            errors.append("Plate has no embedded sliced G-code")
        assigned = Counter(metadata(model, "object_id") for model in plate.findall("model_instance"))
        seen = Counter()
        for item in model.findall("m:build/m:item", NS):
            if item.get("printable", "1") != "1":
                continue
            object_id = item.attrib["objectid"]
            seen[object_id] += 1
            obj = settings_objects[object_id]
            name = metadata(obj, "name")
            if not name:
                raise ValueError(f"{path.name}: printable object {object_id} has no source name")
            components = resource_objects[object_id].findall("m:components/m:component", NS)
            if len(components) != 1:
                raise ValueError(f"{path.name}: expected one mesh component for {name}")
            component = components[0]
            mesh_id = component.attrib["objectid"]
            part = obj.find(f"part[@id='{mesh_id}']")
            if part is None or metadata(part, "source_file") != name:
                errors.append(f"Object {object_id} source mesh does not match {name}")
            mesh_model = ET.fromstring(package.read(component.attrib[COMPONENT_PATH].lstrip("/")))
            mesh = mesh_model.find(f"m:resources/m:object[@id='{mesh_id}']/m:mesh", NS)
            if mesh is None or not mesh.findall("m:vertices/m:vertex", NS):
                raise ValueError(f"{path.name}: missing mesh vertices for {name}")
            triangles = len(mesh.findall("m:triangles/m:triangle", NS))
            if not triangles or stls.get(name, {}).get("triangles") != triangles:
                errors.append(f"{name}: 3MF mesh triangle count does not match the STL export")
            parts.append({"object_id": object_id, "source_stl": name, "triangles": triangles})
        if assigned != seen:
            errors.append("Plate model assignments differ from the printable 3MF build items")

    observed = Counter(part["source_stl"] for part in parts)
    missing = sorted((expected_parts - observed).elements())
    unexpected = sorted((observed - expected_parts).elements())
    if missing or unexpected:
        errors.append("Printable build inventory differs from the P03 print plan")
    return {
        "status": "FAIL" if errors else "PASS",
        "printable_build_items": parts,
        "missing_build_parts": missing,
        "unexpected_build_parts": unexpected,
        "errors": errors,
    }


def verify_slice_record(source, path, contract, exports):
    record_file = source / contract["slice_record"]
    record = json.loads(record_file.read_text())
    project_sha = sha256(path)
    stl_hashes = {Path(name).name: exports[name]["sha256"] for name in contract["parts"]}
    valid = (record["project"] == path.name and record["project_sha256"] == project_sha
             and record["input_stl_sha256"] == stl_hashes
             and Counter(record["models"]) == Counter(stl_hashes.keys()))
    return {
        "status": "PASS" if valid else "FAIL",
        "record": contract["slice_record"],
        "record_sha256": sha256(record_file),
        "historical_slicer": record["slicer_version"],
        "project_sha256": project_sha,
        "input_stl_sha256": stl_hashes,
    }


def omission_test(path, contract, stls, part_name):
    with tempfile.TemporaryDirectory(prefix="p03-omission-") as directory:
        changed = Path(directory) / path.name
        with ZipFile(path) as original, ZipFile(changed, "w") as mutant:
            settings = ET.fromstring(original.read(SETTINGS))
            object_id, = [obj.attrib["id"] for obj in settings.findall("object")
                          if metadata(obj, "name") == part_name]
            model = ET.fromstring(original.read(MODEL))
            build = model.find("m:build", NS)
            item, = [item for item in build if item.get("objectid") == object_id]
            build.remove(item)
            for info in original.infolist():
                data = ET.tostring(model) if info.filename == MODEL else original.read(info)
                mutant.writestr(info, data)

        result = inspect_plate(changed, contract, stls)
    detected = result["status"] == "FAIL" and result["missing_build_parts"] == [part_name]
    return {
        "status": "PASS" if detected else "FAIL",
        "omitted_build_item": part_name,
        "damaged_plate_result": result,
    }


def verify_manufacturing(source, contract):
    plates = contract["plates"]
    declared = dict(contract["loose_reused_exports"])
    for plate in plates.values():
        declared.update(plate["parts"])
    actual = {path.relative_to(source).as_posix() for path in (source / "STL").rglob("*.stl")}
    missing = sorted(declared.keys() - actual)
    unexpected = sorted(actual - declared.keys())
    errors = [f"Missing STL export {name}" for name in missing]
    errors.extend(f"Unexpected STL export {name}" for name in unexpected)
    exports = {name: {"native_object": declared[name], **inspect_stl(source / name)}
               for name in sorted(declared.keys() & actual)}
    if missing:
        return {"status": "FAIL", "errors": errors, "stl_exports": exports}
    by_filename = {Path(name).name: info for name, info in exports.items()}
    results = {}
    for name, plate in plates.items():
        project = source / name
        result = inspect_plate(project, plate, by_filename)
        result["historical_slice"] = verify_slice_record(source, project, plate, exports)
        if result["status"] != "PASS":
            errors.append(f"Build inventory failed: {name}")
        if result["historical_slice"]["status"] != "PASS":
            errors.append(f"Historical slice identity failed: {name}")
        results[name] = result

    omission_plate, = [name for name, plate in plates.items() if "STL/P03_A_Yoke_Seat.stl" in plate["parts"]]
    omission = omission_test(source / omission_plate, plates[omission_plate], by_filename, "P03_A_Yoke_Seat.stl")
    if omission["status"] != "PASS":
        errors.append("Manufacturing check did not detect the omitted 3MF build item")
    return {
        "status": "FAIL" if errors else "PASS",
        "stl_exports": exports,
        "loose_reused_exports": list(contract["loose_reused_exports"]),
        "plates": results,
        "deliberate_omission": omission,
        "errors": errors,
    }
