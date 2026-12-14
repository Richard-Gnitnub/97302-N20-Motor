"""Build or verify the Class 37 Manchester-profile wheelset study in FreeCAD."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import FreeCAD as App
import Part

from build_wheelset import (
    AXIS, AXLE_DIAMETER, AXLE_LENGTH, FACE_RECESS, HUB_DIAMETER, HUB_FACE_SPAN,
    INCH, PILOT_CLEARANCE, PILOT_STEP, TREAD_RADIUS, add_feature, revolve, vector,
)


SOURCE = "https://mmrs.co.uk/wp-content/uploads/2015/01/Wheel-Fig3A.pdf"
FIGURE_SHA256 = "0897277d652e736af666eab357c52849e0383d3c82f6b8823ef86a4469864359"
WIDTH = 0.080 * INCH
CHAMFER = 0.004 * INCH
FLANGE_STATION = 0.018 * INCH
CREST_HEIGHT = 0.022 * INCH
ROOT_RADIUS = 0.010 * INCH
TREAD_SLOPE = 1 / 20
FACE_ANGLE = 20
# Drafting reconstruction from the printed outline. Fig 3A does not size either crest arc.
WORKING_CREST_RADIUS = 0.010 * INCH
BACK_CREST_RADIUS = 0.005 * INCH

BACK_TO_BACK = 14.50  # Packaging witness only. Agree the setting against the intended turnout.
SEAT = 12 / 2
PILOT = SEAT - PILOT_STEP
SHOULDER = WIDTH - 0.45
CANDIDATE = Path(__file__).with_name("Wheelset_R02_Manchester_Study.FCStd")


def profile_point(axial, height):
    return vector((axial, TREAD_RADIUS + height))


def segment(start, end):
    return Part.makeLine(profile_point(*start), profile_point(*end))


def profile_arc(center, radius, start_angle, end_angle):
    points = [
        profile_point(center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle))
        for angle in (start_angle, (start_angle + end_angle) / 2, end_angle)
    ]
    return Part.Arc(*points).toShape()


def tyre_section():
    """Axial origin is the flange back. Radial zero is the tread extension at .018 in."""
    def tread_height(axial):
        return -TREAD_SLOPE * (axial - FLANGE_STATION)

    angle = math.radians(FACE_ANGLE)
    axial_normal, radial_normal = math.cos(angle), math.sin(angle)
    crown_angle = math.pi / 2
    root_x = FLANGE_STATION + ROOT_RADIUS * axial_normal
    root_z = tread_height(root_x) + ROOT_RADIUS * math.hypot(1, TREAD_SLOPE)
    root_face = (FLANGE_STATION, root_z - ROOT_RADIUS * radial_normal)
    crown_z = CREST_HEIGHT - WORKING_CREST_RADIUS
    crown_x = FLANGE_STATION + (
        radial_normal * (root_face[1] - crown_z) - WORKING_CREST_RADIUS
    ) / axial_normal
    crown_face = (
        crown_x + WORKING_CREST_RADIUS * axial_normal,
        crown_z + WORKING_CREST_RADIUS * radial_normal,
    )
    tread_root_x = root_x - ROOT_RADIUS * math.sin(math.atan(TREAD_SLOPE))
    tread_end_x = WIDTH - CHAMFER
    tread_end_z = tread_height(tread_end_x)

    outer = [
        segment((WIDTH, tread_end_z - CHAMFER), (tread_end_x, tread_end_z)),
        segment((tread_end_x, tread_end_z), (tread_root_x, tread_height(tread_root_x))),
        profile_arc((root_x, root_z), ROOT_RADIUS, -crown_angle - math.atan(TREAD_SLOPE),
                    angle - math.pi),
        segment(root_face, crown_face),
        profile_arc((crown_x, crown_z), WORKING_CREST_RADIUS, angle, crown_angle),
        segment((crown_x, CREST_HEIGHT), (BACK_CREST_RADIUS, CREST_HEIGHT)),
        profile_arc((BACK_CREST_RADIUS, CREST_HEIGHT - BACK_CREST_RADIUS),
                    BACK_CREST_RADIUS, crown_angle, math.pi),
        Part.makeLine(profile_point(0, CREST_HEIGHT - BACK_CREST_RADIUS), vector((0, SEAT))),
    ]
    interior = [(0, SEAT), (SHOULDER, SEAT), (SHOULDER, PILOT), (WIDTH, PILOT)]
    edges = outer + [Part.makeLine(vector(a), vector(b)) for a, b in zip(interior, interior[1:])]
    edges.append(Part.makeLine(vector(interior[-1]), outer[0].Vertexes[0].Point))
    return Part.Wire(edges)


def centre_section():
    bore = AXLE_DIAMETER / 2
    boss = HUB_DIAMETER / 2
    hub_back = (HUB_FACE_SPAN - BACK_TO_BACK) / 2
    pilot = PILOT - PILOT_CLEARANCE
    front = WIDTH - FACE_RECESS
    points = [
        (hub_back, bore), (hub_back, boss), (0, boss), (0, SEAT), (SHOULDER, SEAT),
        (SHOULDER, pilot), (front, pilot), (front, bore), (hub_back, bore),
    ]
    return Part.makePolygon([vector(point) for point in points])


def build(output):
    outline = tyre_section()
    centre = centre_section()
    tyre_solid, centre_solid = revolve(outline), revolve(centre)
    axle = Part.makeCylinder(AXLE_DIAMETER / 2, AXLE_LENGTH, -AXIS * (AXLE_LENGTH / 2), AXIS)
    document = App.newDocument("Wheelset_R02_Manchester_Study")
    try:
        document.Label = "Class 37 free wheelset R02 · MMRS Figure 3A study"
        wheelset = document.addObject("App::Part", "Wheelset")
        wheelset.Label = "Manchester contour study · manufacture pending"
        for name, value in (
            ("ProfileSource", SOURCE),
            ("ProfileDrawingSHA256", FIGURE_SHA256),
            ("ProfileStatus", "Published dimensions fixed. Crest reconstruction pending a master."),
        ):
            wheelset.addProperty("App::PropertyString", name, "Profile authority")
            setattr(wheelset, name, value)
            wheelset.setEditorMode(name, 1)

        add_feature(document, wheelset, "BrassAxle", "Plain brass axle · Ø2 × 22.40", axle)
        for side, sign in (("Right", 1), ("Left", -1)):
            wheel = document.addObject("App::Part", f"{side}Wheel")
            wheelset.addObject(wheel)
            add_feature(document, wheel, f"{side}Tyre", "Steel tyre · Fig 3A study", tyre_solid)
            add_feature(document, wheel, f"{side}Centre", "Printed insulating disc", centre_solid)
            rotation = App.Rotation(App.Vector(0, 0, 1), 0 if sign == 1 else 180)
            wheel.Placement = App.Placement(AXIS * (sign * BACK_TO_BACK / 2), rotation)

        sections = document.addObject("App::DocumentObjectGroup", "Sections")
        sections.Label = "Axial sections · origin at tyre back"
        add_feature(document, sections, "TyreSection", "Manchester section · study crown", outline).Visibility = False
        add_feature(document, sections, "CentreSection", "Plain insulating disc section", centre).Visibility = False
        document.recompute()
        document.saveAs(str(output))
    finally:
        App.closeDocument(document.Name)


def section_dimensions(section):
    """Measure named Fig 3A features from the reopened native wire."""
    edges = section.Wires[0].OrderedEdges
    chamfer, tread, root, face = edges[:4]
    if not (
        isinstance(root.Curve, Part.Circle)
        and all(isinstance(edge.Curve, Part.Line) for edge in (chamfer, tread, face))
    ):
        raise ValueError("Expected a circular root and straight chamfer, tread and flange face")
    axial_rise = abs(chamfer.Vertexes[0].Point.y - chamfer.Vertexes[1].Point.y)
    radial_rise = abs(chamfer.Vertexes[0].Point.z - chamfer.Vertexes[1].Point.z)
    tread_start, tread_end = (vertex.Point for vertex in tread.Vertexes)
    root_tangent = min(vertex.Point.y for vertex in root.Vertexes)
    slope = (tread_start.z - tread_end.z) / (tread_end.y - tread_start.y)
    tread_datum = tread_end.z - slope * (root_tangent - tread_end.y)
    face_start, face_end = (vertex.Point for vertex in face.Vertexes)
    return {
        "width_mm": section.BoundBox.YLength,
        "outside_chamfer_mm": axial_rise,
        "outside_chamfer_degrees": math.degrees(math.atan2(radial_rise, axial_rise)),
        "tread_radial_per_axial": slope,
        "root_radius_mm": root.Curve.Radius,
        "root_face_station_mm": root_tangent - section.BoundBox.YMin,
        "flange_face_from_radial_degrees": math.degrees(math.atan2(
            abs(face_start.y - face_end.y), abs(face_start.z - face_end.z)
        )),
        "crest_above_tread_datum_mm": section.BoundBox.ZMax - tread_datum,
    }


def verify(path):
    document = App.openDocument(str(path))
    try:
        if document.Wheelset.ProfileSource != SOURCE or document.Wheelset.ProfileDrawingSHA256 != FIGURE_SHA256:
            raise ValueError("Saved wheelset points to a different profile authority")
        section = document.TyreSection.Shape
        measured = section_dimensions(section)
        # Independent reading of the published imperial callouts, expressed in mm and degrees.
        expected = {
            "width_mm": 2.032,
            "outside_chamfer_mm": 0.1016,
            "outside_chamfer_degrees": 45,
            "tread_radial_per_axial": 0.05,
            "root_radius_mm": 0.254,
            "root_face_station_mm": 0.4572,
            "flange_face_from_radial_degrees": 20,
            "crest_above_tread_datum_mm": 0.5588,
        }
        for name, value in expected.items():
            if not math.isclose(measured[name], value, abs_tol=1e-6, rel_tol=0):
                raise ValueError(f"{name}: measured {measured[name]:.9f}, expected {value}")
        parts = [document.getObject(name) for name in (
            "RightTyre", "LeftTyre", "RightCentre", "LeftCentre", "BrassAxle",
        )]
        solids = [part.Shape.copy() for part in parts]
        if any(not solid.isValid() or len(solid.Solids) != 1 for solid in solids):
            raise ValueError("Expected two valid tyres, two valid discs and a valid axle")
        witness = revolve(section)
        draft_profile = revolve(tyre_section())
        if draft_profile.cut(witness).Volume + witness.cut(draft_profile).Volume > 1e-6:
            raise ValueError("Saved section differs from the documented Figure 3A reconstruction")
        for part, tyre in zip(parts[:2], solids[:2]):
            if tyre.cut(witness).Volume + witness.cut(tyre).Volume > 1e-6:
                raise ValueError(f"{part.Name} differs from the verified section")
        for part, solid in zip(parts, solids):
            solid.Placement = part.getGlobalPlacement()
        for index, solid in enumerate(solids):
            for other in solids[:index]:
                if solid.common(other).Volume > 1e-6:
                    raise ValueError("Nominal wheelset solids interfere")
        return {
            "status": "PASS",
            "model_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "figure_sha256": FIGURE_SHA256,
            "published_dimensions": measured,
            "crest_qualification": "BLOCKED",
            "physical_trials": "NOT RUN",
        }
    finally:
        App.closeDocument(document.Name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", type=Path, metavar="NEW_FCSTD")
    mode.add_argument("--verify", nargs="?", type=Path, const=CANDIDATE, metavar="FCSTD")
    args = parser.parse_args()
    if args.build:
        path = args.build.resolve()
        if path.suffix.lower() != ".fcstd" or path.exists() or path.is_relative_to(CANDIDATE.parents[2] / "sources"):
            parser.error("Choose a fresh FCStd path outside the preserved sources")
        build(path)
    else:
        path = args.verify.resolve()
    print(json.dumps(verify(path), indent=2))
