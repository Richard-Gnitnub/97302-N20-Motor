"""Build or verify the native R02 rotary fixture and export its Studio reference mesh."""

import argparse
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part


SOURCE = Path(__file__).with_name("Wheelset_R02_Manchester_Study.FCStd")
SOURCE_SHA256 = "d7b9faf0c866d198148645471665d30afa8f2b439c12534494f47c6660472136"
MODEL = SOURCE.with_name("R02_Carvera_Rotary_Fixture.FCStd")
STUDIO_AXIAL_SHIFT = 0.984
MESH_DEFLECTION = 0.015
X_AXIS = App.Vector(1, 0, 0)
AXIAL_ROTATION = App.Rotation(App.Vector(0, 1, 0), 90)
TYRE_ROTATION_AXIS = App.Vector(0, 0, 1)
CHECK_TOLERANCE = 1e-6

DIMENSIONS = (
    ("ShankDiameter", 12, "Mandrel shank diameter"),
    ("ShankBack", -32, "Mandrel rear end from flange back B"),
    ("RearLandStart", -4, "Start of rear land from B"),
    ("LandDiameter", 13, "Rear and front land outside diameter"),
    ("RootReliefDiameter", 11.70, "Root relief diameter"),
    ("RootReliefEnd", 0.20, "End of root relief from B"),
    ("RegisterDiameter", 11.98, "Trial register diameter. Fit to the measured steel bore"),
    ("RegisterEnd", 1.40, "Seat register end from B"),
    ("NoseDiameter", 8.00, "Cap-locating nose diameter"),
    ("NoseEnd", 2.75, "End of cap-locating nose from B"),
    ("ThreadBack", -4.30, "Blind M4 × 0.7 envelope start from B"),
    ("ScrewDiameter", 4.00, "M4 × 0.7 nominal thread envelope"),
    ("TyreFront", 2.032, "R02 outboard tyre face from B"),
    ("CapThickness", 2.50, "Cap thickness"),
    ("CapThroughDiameter", 4.50, "Screw clearance bore through cap"),
    ("CapPilotDiameter", 8.03, "Nose-locating counterbore diameter"),
    ("CapPilotDepth", 1.00, "Nose-locating counterbore depth from tyre face"),
    ("CapReliefDiameter", 12.10, "Cap relief leaves an outer annular contact land"),
    ("CapReliefDepth", 0.20, "Cap relief depth from tyre face"),
    ("ScrewLength", 8.00, "M4 screw length below head"),
    ("ScrewHeadDiameter", 7.00, "ISO 4762 M4 maximum head diameter"),
    ("ScrewHeadHeight", 4.00, "ISO 4762 M4 maximum head height"),
)


def source_tyre():
    """Copy the saved tyre revolution and rotate its +Y axis onto the fixture +X axis."""
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Published R02 source hash changed: {SOURCE.name}")
    source = App.openDocument(str(SOURCE))
    try:
        result = source.TyreRevolution.Shape.copy()
    finally:
        App.closeDocument(source.Name)
    result.rotate(App.Vector(), TYRE_ROTATION_AXIS, -90)
    return result


def dimensions(document):
    sheet = document.addObject("Spreadsheet::Sheet", "FixtureDimensions")
    sheet.Label = "Fixture dimensions · mm from flange back B"
    sheet.set("A1", "Dimension")
    sheet.set("B1", "Value")
    for row, (name, value, description) in enumerate(DIMENSIONS, 2):
        sheet.set(f"A{row}", description)
        sheet.set(f"B{row}", f"={value} mm")
        sheet.setAlias(f"B{row}", name)
    sheet.setColumnWidth("A", 430)
    sheet.setColumnWidth("B", 110)
    sheet.setStyle("A1:B1", "bold", "add")
    return sheet


def axial_cylinder(body, name, label, start, end, diameter, *, subtract=False):
    """Place a native solid or cut from its axial span and spreadsheet diameter."""
    previous = body.Tip
    kind = "SubtractiveCylinder" if subtract else "AdditiveCylinder"
    feature = body.newObject("PartDesign::" + kind, name)
    feature.Label = label
    feature.Placement = App.Placement(App.Vector(), AXIAL_ROTATION)
    feature.setExpression("Placement.Base.x", start)
    feature.setExpression("Height", f"({end}) - ({start})")
    feature.setExpression("Radius", f"{diameter} / 2")
    feature.Refine = True
    if previous:
        previous.Visibility = False
    return feature


def add_string(object_, key, value, group):
    object_.addProperty("App::PropertyString", key, group)
    setattr(object_, key, value)
    object_.setEditorMode(key, 1)


def build(path):
    tyre_shape = source_tyre()
    document = App.newDocument("R02CarveraRotaryFixture")
    document.Label = "R02 Carvera rotary fixture · editable trial concept"
    try:
        sheet = dimensions(document)
        d = sheet.Name + "."
        cap_front = f"({d}TyreFront + {d}CapThickness)"

        mandrel = document.addObject("PartDesign::Body", "Mandrel")
        mandrel.Label = "Mandrel · seat register and back shoulder"
        axial_cylinder(mandrel, "ChuckShank", "Chuck shank", d + "ShankBack", d + "RearLandStart",
                       d + "ShankDiameter")
        axial_cylinder(mandrel, "RearLand", "Rear clamping land", d + "RearLandStart", "0 mm",
                       d + "LandDiameter")
        axial_cylinder(mandrel, "RegisterRelief", "Root relief at flange back B", "0 mm",
                       d + "RootReliefEnd", d + "RootReliefDiameter")
        axial_cylinder(mandrel, "SeatRegister", "Close-sliding Ø12 seat register", d + "RootReliefEnd",
                       d + "RegisterEnd", d + "RegisterDiameter")
        axial_cylinder(mandrel, "CapNose", "Independent cap-locating nose", d + "RegisterEnd",
                       d + "NoseEnd", d + "NoseDiameter")
        thread = axial_cylinder(mandrel, "BlindThreadEnvelope", "Blind thread envelope · M4 × 0.7",
                                d + "ThreadBack", d + "NoseEnd", d + "ScrewDiameter", subtract=True)
        add_string(thread, "ThreadCallout", "M4 × 0.7 blind; envelope for clearance only",
                   "Manufacturing notes")

        cap = document.addObject("PartDesign::Body", "ClampCap")
        cap.Label = "Clamp cap · relieved annular land"
        axial_cylinder(cap, "CapBlank", "Cap blank", d + "TyreFront", cap_front, d + "LandDiameter")
        axial_cylinder(cap, "ScrewClearance", "Through screw clearance", d + "TyreFront", cap_front,
                       d + "CapThroughDiameter", subtract=True)
        axial_cylinder(cap, "CapCounterbore", "Cap locating counterbore", d + "TyreFront",
                       f"{d}TyreFront + {d}CapPilotDepth", d + "CapPilotDiameter", subtract=True)
        axial_cylinder(cap, "FaceRelief", "Tyre-side face relief", d + "TyreFront",
                       f"{d}TyreFront + {d}CapReliefDepth", d + "CapReliefDiameter", subtract=True)

        screw = document.addObject("PartDesign::Body", "ClampScrew")
        screw.Label = "M4 × 8 clamp screw · clearance envelope"
        axial_cylinder(screw, "ScrewShank", "Screw thread envelope", f"{cap_front} - {d}ScrewLength",
                       cap_front, d + "ScrewDiameter")
        screw_head = axial_cylinder(screw, "ScrewHead", "ISO 4762 screw head envelope",
                                    cap_front, f"{cap_front} + {d}ScrewHeadHeight",
                                    d + "ScrewHeadDiameter")
        add_string(screw_head, "FastenerReference",
                   "ISO 4762 M4 × 8 socket head screw, simplified envelope", "Manufacturing notes")

        tyre = document.addObject("Part::Feature", "R02Tyre")
        tyre.Label = "R02 Manchester tyre · fixed source reference"
        tyre.Shape = tyre_shape
        add_string(tyre, "SourceFile", SOURCE.name, "R02 source")
        add_string(tyre, "SourceSHA256", SOURCE_SHA256, "R02 source")
        add_string(tyre, "Datum", "X=0 at flange back B. +X towards outboard face.", "R02 source")
        tyre.setEditorMode("Placement", 1)
        document.recompute()
        for body in (mandrel, cap, screw):
            for feature in body.Group:
                feature.Visibility = feature == body.Tip
            body.Visibility = True
        tyre.Visibility = True
        document.recompute()
        checked_shapes(document, tyre_shape)
        path.parent.mkdir(parents=True, exist_ok=True)
        document.saveAs(str(path))
    finally:
        App.closeDocument(document.Name)


def checked_shapes(document, source_shape):
    names = ("Mandrel", "ClampCap", "ClampScrew", "R02Tyre")
    shapes = {}
    for name in names:
        shape = document.getObject(name).Shape
        if shape.isNull() or not shape.isValid() or len(shape.Solids) != 1:
            raise ValueError(f"{name} must be one valid solid")
        shapes[name] = shape
    for first, second in combinations(names, 2):
        if shapes[first].common(shapes[second]).Volume > CHECK_TOLERANCE:
            raise ValueError(f"Unintended overlap between {first} and {second}")
    tyre = shapes["R02Tyre"]
    if tyre.cut(source_shape).Volume + source_shape.cut(tyre).Volume > CHECK_TOLERANCE:
        raise ValueError("Fixture tyre differs from the rotated R02 donor")
    return shapes


def coplanar_face_contact(first, second, x):
    def axial_faces(shape):
        return [face for face in shape.Faces
                if math.isclose(face.BoundBox.XMin, x, abs_tol=CHECK_TOLERANCE)
                and face.BoundBox.XLength < CHECK_TOLERANCE]

    return sum(face.common(other).Area for face in axial_faces(first) for other in axial_faces(second))


def validate_saved_fixture(document, source_shape):
    shapes = checked_shapes(document, source_shape)
    mandrel, cap, screw, tyre = shapes.values()
    sheet = document.FixtureDimensions
    readback = {
        "seat_register_diametral_clearance_mm": 12.00 - 2 * document.SeatRegister.Radius.Value,
        "register_to_seat_step_mm": 1.582 - document.CapNose.Placement.Base.x,
        "root_relief_depth_mm": document.RegisterRelief.Height.Value,
        "root_relief_diameter_mm": 2 * document.RegisterRelief.Radius.Value,
        "cap_face_relief_depth_mm": document.FaceRelief.Height.Value,
        "cap_pilot_diametral_clearance_mm": 2 * (document.CapCounterbore.Radius.Value -
                                                document.CapNose.Radius.Value),
        "nose_to_counterbore_floor_mm": (document.CapCounterbore.Placement.Base.x +
                                         document.CapCounterbore.Height.Value - sheet.NoseEnd.Value),
        "screw_blind_bottom_clearance_mm": document.ScrewShank.Placement.Base.x - sheet.ThreadBack.Value,
        "nominal_thread_engagement_mm": sheet.NoseEnd.Value - document.ScrewShank.Placement.Base.x,
        "rear_contact_area_mm2": coplanar_face_contact(tyre, mandrel, 0),
        "front_contact_area_mm2": coplanar_face_contact(tyre, cap, 2.032),
        "cap_axial_thickness_mm": cap.BoundBox.XLength,
        "maximum_front_projection_from_B_mm": screw.BoundBox.XMax,
    }
    nominal = {
        "seat_register_diametral_clearance_mm": 0.02,
        "register_to_seat_step_mm": 0.182,
        "root_relief_depth_mm": 0.20,
        "root_relief_diameter_mm": 11.70,
        "cap_face_relief_depth_mm": 0.20,
        "cap_pilot_diametral_clearance_mm": 0.03,
        "nose_to_counterbore_floor_mm": 0.282,
        "screw_blind_bottom_clearance_mm": 0.832,
        "nominal_thread_engagement_mm": 6.218,
        "rear_contact_area_mm2": math.pi * (6.5**2 - 6**2),
        "front_contact_area_mm2": math.pi * (6.5**2 - 6.05**2),
        "cap_axial_thickness_mm": 2.5,
        "maximum_front_projection_from_B_mm": 8.532,
    }
    for name, target in nominal.items():
        if not math.isclose(readback[name], target, rel_tol=0, abs_tol=CHECK_TOLERANCE):
            raise ValueError(f"{name}: measured {readback[name]:.9f}, expected {target:.9f}")

    fit_row = next(row for row, entry in enumerate(DIMENSIONS, 2) if entry[0] == "RegisterDiameter")
    register_cell = f"B{fit_row}"
    before = sheet.getContents(register_cell)
    original_volume = mandrel.Volume
    sheet.set(register_cell, "=11.96 mm")
    document.recompute()
    if (
        not math.isclose(document.SeatRegister.Radius.Value, 5.98, abs_tol=CHECK_TOLERANCE)
        or document.Mandrel.Shape.Volume >= original_volume
    ):
        raise ValueError("Seat register edit did not recompute the mandrel")
    checked_shapes(document, source_shape)
    sheet.set(register_cell, before)
    document.recompute()
    shapes = checked_shapes(document, source_shape)
    if not math.isclose(shapes["Mandrel"].Volume, original_volume, abs_tol=CHECK_TOLERANCE):
        raise ValueError("Restoring the trial register did not restore the mandrel")

    bounds = {name: shape.optimalBoundingBox(False) for name, shape in shapes.items()}
    return shapes, {
        "status": "PASS",
        "r02_source_sha256": SOURCE_SHA256,
        "reference_matches_rotated_saved_tyre": True,
        "fixture_solids_disjoint_in_volume": True,
        "register_parameter_edit_and_restore": "PASS",
        "nominal_fit_readback": readback,
        "fixture_axial_extents_from_B_mm": {
            name: [box.XMin, box.XMax] for name, box in bounds.items()
        },
        "studio_fixture_x_shift_mm": STUDIO_AXIAL_SHIFT,
        "studio_fixture_mesh_deflection_mm": MESH_DEFLECTION,
    }


def export_studio(shapes, output):
    fixture = Part.makeCompound(
        [shapes[name].copy() for name in ("Mandrel", "ClampCap", "ClampScrew")]
    )
    fixture.translate(X_AXIS * STUDIO_AXIAL_SHIFT)
    mesh = MeshPart.meshFromShape(
        Shape=fixture, LinearDeflection=MESH_DEFLECTION, AngularDeflection=0.15, Relative=False
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    mesh.write(str(output))


def verify(path, studio_stl, report_path):
    original = source_tyre()
    document = App.openDocument(str(path))
    try:
        document.recompute()
        shapes, report = validate_saved_fixture(document, original)
        report["fixture_model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        if studio_stl:
            export_studio(shapes, studio_stl)
            report["studio_fixture_stl_sha256"] = hashlib.sha256(studio_stl.read_bytes()).hexdigest()
        text = json.dumps(report, indent=2) + "\n"
        if report_path:
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(text)
        print(text, end="")
    finally:
        App.closeDocument(document.Name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", nargs="?", const=MODEL, type=Path, metavar="FCSTD")
    mode.add_argument("--verify", nargs="?", const=MODEL, type=Path, metavar="FCSTD")
    parser.add_argument("--studio-stl", type=Path, help="Export fixture-only mesh aligned to Studio")
    parser.add_argument("--report", type=Path, help="Write saved-model verification JSON")
    args = parser.parse_args()
    if args.build:
        build(args.build.resolve())
    verify((args.build or args.verify).resolve(), args.studio_stl, args.report)


if __name__ == "__main__":
    main()
