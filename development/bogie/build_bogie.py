"""Build or verify the modular Bogie A review assembly from the P03 candidate."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import FreeCAD as App
import Part


ROOT = Path(__file__).resolve().parents[2]
P03 = ROOT / "sources/P03/97302_N20_Bogie_A_P03.FCStd"
MANIFEST = ROOT / "sources/P03-manifest.json"
MODEL = Path(__file__).with_name("Bogie_Assembly_R01.FCStd")

SUBFRAME = (
    ("OpenCarrier", "Open ladder subframe"),
    ("AxleKeeper", "Removable axle keeper"),
)
BOLSTER = (
    ("YokeSeatA", "A yoke locating seat"),
    ("R02ADatumCrownLeft", "Left datum crown"),
    ("R02ADatumCrownRight", "Right datum crown"),
    ("R02APivotSleeve", "Pivot sleeve"),
    ("DriveAPivotScrew", "M3 pivot retainer"),
    ("DriveAPivotNut", "M3 pivot nut"),
)
DRIVE = (
    ("UprightMount", "Upright N20 mount"),
    ("ExactMotor", "N20 motor witness"),
    ("MotorBevel", "15T motor bevel pinion"),
    ("AxleBevel", "18T axle bevel gear"),
)
PICKUPS = (
    ("PickupRelocated", "Relocated connector witness"),
    ("PickupFlex", "Moving flex route at nominal position"),
    ("PickupDCCLead", "Fixed DCC lead route witness"),
)
BODY_CONTEXT = (
    ("R03BodyShellGearRelief", "Body shell relief witness"),
    ("R07RetainedRoofComplete", "Retained roof witness"),
    ("R13RetainedCabA", "Cab A witness"),
    ("R13BonnetA", "Bonnet A witness"),
    ("R02APivotBridge", "Body-side pivot bridge"),
    ("R02ADatumLandLeft", "Left body-side datum land"),
    ("R02ADatumLandRight", "Right body-side datum land"),
    ("LocalTankPlate", "Short tank plate witness"),
    ("LocalCabPlateA", "Short cab plate witness"),
)
MODULES = (
    ("BogieSubframe", "Subframe", SUBFRAME, True),
    ("BogieBolster", "Bogie bolster and pivot hardware", BOLSTER, True),
    ("CompleteWheelsets", "Complete wheelsets", (), True),
    ("DriveUnit", "Drive unit", DRIVE, True),
    ("PickupRouting", "Pickups and wiring (routing witnesses)", PICKUPS, False),
    ("BodyContext", "Installed body references", BODY_CONTEXT, False),
)


def wheelset_parts(index, axle, sprung=False):
    parts = (
        (f"DriveAWheel{index}__1", "Left wheel witness"),
        (f"DriveAWheel{index}_1", "Right wheel witness"),
        (axle, "Axle"),
        (f"DriveABearing{index + 1}L", "Left MR52 bearing"),
        (f"DriveABearing{index + 1}R", "Right MR52 bearing"),
        (f"DriveAAxleShim{index}L", "Left axle shim"),
        (f"DriveAAxleShim{index}R", "Right axle shim"),
    )
    if sprung:
        parts += (
            ("R02DriveACentreSliderL", "Left centre slider"),
            ("R02DriveACentreSliderR", "Right centre slider"),
        )
    return parts


WHEELSETS = (
    ("InboardWheelset", "Inboard driven wheelset", wheelset_parts(0, "DrivenDAxle")),
    ("CentreWheelset", "Centre sprung wheelset", wheelset_parts(1, "DriveAAxle1", sprung=True)),
    ("OuterWheelset", "Outer free wheelset", wheelset_parts(2, "DriveAAxle2")),
)


def validated_source_sha():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    expected = next(entry["sha256"] for entry in manifest["files"] if entry["path"] == P03.name)
    with P03.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError("P03 assembly SHA-256 differs from the candidate baseline manifest")
    return actual


def make_module(document, source, name, label, parts):
    module = document.addObject("App::Part", name)
    module.Label = label
    for source_name, part_label in parts:
        reference = source.getObject(source_name)
        part = document.addObject("Part::Feature", source_name)
        part.Label = part_label
        part.addProperty("App::PropertyString", "P03SourceObject", "Provenance")
        part.P03SourceObject = source_name
        part.setEditorMode("P03SourceObject", 1)
        part.Shape = reference.Shape.copy()
        module.addObject(part)
    return module


def build(source, output, source_sha):
    document = App.newDocument("BogieAssemblyR01")
    try:
        document.Label = "Class 97302 · Bogie A modular review assembly R01"
        document.Meta = {
            "P03AssemblySHA256": source_sha,
            "P03AssemblyPath": str(P03.relative_to(ROOT)),
            "Status": "Development review assembly with P03 geometry witnesses",
        }
        for name, label, parts, visible in MODULES:
            module = make_module(document, source, name, label, parts)
            module.Visibility = visible
        for name, label, parts in WHEELSETS:
            module = make_module(document, source, name, label, parts)
            document.CompleteWheelsets.addObject(module)
        document.recompute()
        document.saveAs(str(output))
    finally:
        App.closeDocument(document.Name)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def geometry_signature(shape):
    bounds = shape.BoundBox
    return (
        len(shape.Solids), len(shape.Faces), len(shape.Edges), shape.Volume,
        bounds.XMin, bounds.XMax, bounds.YMin, bounds.YMax, bounds.ZMin, bounds.ZMax,
    )


def verify_module(module, source, parts, submodules=()):
    expected = tuple(name for name, _ in parts) + submodules
    require([part.Name for part in module.Group] == list(expected),
            f"{module.Name} membership differs from {expected}")
    for name, _ in parts:
        part = module.Document.getObject(name)
        reference = source.getObject(name)
        require(part.P03SourceObject == reference.Name, f"{name} lost its P03 source identity")
        require(not part.Shape.isNull() and part.Shape.isValid(), f"{name} has invalid geometry")
        actual_geometry = geometry_signature(part.Shape)
        source_geometry = geometry_signature(reference.Shape)
        require(all(math.isclose(actual, before, rel_tol=1e-10, abs_tol=1e-7)
                    for actual, before in zip(actual_geometry, source_geometry, strict=True)),
                f"{name} no longer matches its P03 geometry witness")
    if submodules:
        print(f"{module.Label}: {len(submodules)} wheelset groups", flush=True)
    else:
        print(f"{module.Label}: {len(parts)} verified witnesses", flush=True)


def verify(source, output, source_sha):
    document = App.openDocument(str(output))
    try:
        require(document.Meta.get("P03AssemblySHA256") == source_sha, "Missing P03 baseline identity")
        expected_modules = {name for name, _, _, _ in MODULES}
        require({obj.Name for obj in document.RootObjects} == expected_modules,
                "Unexpected top-level assembly structure")
        wheel_names = tuple(name for name, _, _ in WHEELSETS)
        for name, _, parts, visible in MODULES:
            module = document.getObject(name)
            require(module.TypeId == "App::Part" and module.Visibility == visible,
                    f"Wrong module type or initial visibility for {name}")
            verify_module(module, source, parts, wheel_names if name == "CompleteWheelsets" else ())
        for name, _, parts in WHEELSETS:
            verify_module(document.getObject(name), source, parts)
    finally:
        App.closeDocument(document.Name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=MODEL)
    parser.add_argument("--verify", action="store_true", help="Reopen and verify an already built model")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.suffix.lower() != ".fcstd":
        parser.error("Output must be an FCStd path")
    if not args.verify and output.exists():
        parser.error("Choose a new output path to preserve the existing model")
    if output.is_relative_to(ROOT / "sources"):
        parser.error("Use a path outside the preserved source tree")

    source_sha = validated_source_sha()
    sys.path.insert(0, str(P03.parent))
    source = App.openDocument(str(P03))
    try:
        if not args.verify:
            build(source, output, source_sha)
        verify(source, output, source_sha)
    finally:
        App.closeDocument(source.Name)
    print(f"Verified modular Bogie A R01 assembly: {output}")


if __name__ == "__main__":
    main()
