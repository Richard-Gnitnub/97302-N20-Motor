"""Build the Class 97302 R01 free wheelset design study in native FreeCAD."""

import argparse
import math
from pathlib import Path

import FreeCAD as App
import Part


INCH = 25.4
# RP-25 (July 2009), Code 110. Axial dimensions start at the steel back face.
WIDTH = 0.110 * INCH
FLANGE_WIDTH = 0.030 * INCH
FLANGE_DEPTH = 0.025 * INCH
GAGING_HEIGHT = 0.010 * INCH
R1 = 0.014 * INCH
R2 = R3 = 0.018 * INCH

TREAD_RADIUS = 14.3333333333333 / 2
AXLE_DIAMETER = 2.0
AXLE_LENGTH = 22.4
HUB_FACE_SPAN = 13.5
HUB_DIAMETER = 4.0
SEAT_SHOULDER = WIDTH - 0.45
PILOT_STEP = 0.30
PILOT_CLEARANCE = 0.025
FACE_RECESS = 0.15
CORNER_BREAK = 0.08
AXIS = App.Vector(0, 1, 0)
ORIGIN = App.Vector()


def vector(point):
    axial, radius = point
    return App.Vector(0, axial, radius)


def radial_point(point):
    axial, height = point
    return vector((axial, TREAD_RADIUS + height))


def circular_point(centre, radius, axial, sign):
    x, height = centre
    return axial, height + sign * math.sqrt(radius**2 - (axial - x)**2)


def arc(centre, radius, start_x, end_x, sign):
    points = [circular_point(centre, radius, x, sign)
              for x in (start_x, (start_x + end_x) / 2, end_x)]
    return Part.Arc(*(radial_point(point) for point in points)).toShape()


def crown_blend(start, start_slope, end, end_slope):
    """Join the trimmed flange arcs with tangent transitions through the design crest."""
    step = (end[0] - start[0]) / 3
    poles = [start, (start[0] + step, start[1] + step * start_slope),
             (end[0] - step, end[1] - step * end_slope), end]
    curve = Part.BezierCurve()
    curve.setPoles([radial_point(point) for point in poles])
    return curve.toShape()


def tyre_section(seat_diameter):
    seat = seat_diameter / 2
    pilot = seat - PILOT_STEP
    gauge = (FLANGE_WIDTH, GAGING_HEIGHT)
    fillet_axial_offset = math.sqrt(R1**2 - (R1 - GAGING_HEIGHT)**2)
    fillet = (gauge[0] + fillet_axial_offset, R1)
    # Opposite circle centres along the normal give tangency at the gaging point.
    inner = tuple(p + (p - c) * R2 / R1 for p, c in zip(gauge, fillet))
    outer_height = FLANGE_DEPTH - R3
    outer = (math.sqrt(R3**2 - (GAGING_HEIGHT - outer_height)**2), outer_height)
    inner_end = circular_point(inner, R2, FLANGE_WIDTH * 0.70, 1)
    outer_start = circular_point(outer, R3, FLANGE_WIDTH * 0.20, 1)
    inner_slope = -(inner_end[0] - inner[0]) / (inner_end[1] - inner[1])
    outer_slope = -(outer_start[0] - outer[0]) / (outer_start[1] - outer[1])
    crest = (FLANGE_WIDTH / 2, FLANGE_DEPTH)

    leading = [vector((WIDTH, pilot)), radial_point((WIDTH, -CORNER_BREAK)),
               radial_point((WIDTH - CORNER_BREAK, 0)), radial_point((fillet[0], 0))]
    closing = [radial_point((0, GAGING_HEIGHT)), vector((0, seat)),
               vector((SEAT_SHOULDER, seat)), vector((SEAT_SHOULDER, pilot)), leading[0]]
    edges = [Part.makeLine(a, b) for a, b in zip(leading, leading[1:])]
    edges.extend([
        arc(fillet, R1, fillet[0], gauge[0], -1),
        arc(inner, R2, gauge[0], inner_end[0], 1),
        crown_blend(inner_end, inner_slope, crest, 0),
        crown_blend(crest, 0, outer_start, outer_slope),
        arc(outer, R3, outer_start[0], 0, 1),
    ])
    edges.extend(Part.makeLine(a, b) for a, b in zip(closing, closing[1:]))
    return Part.Wire(edges)


def centre_section(seat_diameter, back_to_back):
    seat = seat_diameter / 2
    pilot = seat - PILOT_STEP - PILOT_CLEARANCE
    bore = AXLE_DIAMETER / 2
    boss_end = (HUB_FACE_SPAN - back_to_back) / 2
    outline = [
        (boss_end, bore), (boss_end, HUB_DIAMETER / 2), (0, HUB_DIAMETER / 2),
        (0, seat), (SEAT_SHOULDER, seat), (SEAT_SHOULDER, pilot),
        (WIDTH - FACE_RECESS, pilot), (WIDTH - FACE_RECESS, bore), (boss_end, bore),
    ]
    return Part.makePolygon([vector(point) for point in outline])


def revolve(section):
    solid = Part.Face(section).revolve(ORIGIN, AXIS, 360)
    if not solid.isValid() or len(solid.Solids) != 1 or solid.Volume <= 0:
        raise ValueError("Expected a single valid revolved solid")
    return solid


def add_feature(document, group, name, label, shape):
    feature = document.addObject("Part::Feature", name)
    feature.Label = label
    feature.Shape = shape
    group.addObject(feature)
    return feature


def build(output, back_to_back, seat_diameter):
    axle_end = AXLE_LENGTH / 2 - back_to_back / 2 - WIDTH
    if not (HUB_FACE_SPAN < back_to_back < AXLE_LENGTH and axle_end > 0):
        raise ValueError("Back-to-back must leave room for the hub boss and axle ends")
    if not (HUB_DIAMETER / 2 + PILOT_STEP + PILOT_CLEARANCE < seat_diameter / 2
            < TREAD_RADIUS - CORNER_BREAK):
        raise ValueError("Tyre seat must fit between the centre hub and tread")

    tyre_profile = tyre_section(seat_diameter)
    centre_profile = centre_section(seat_diameter, back_to_back)
    tyre, centre = revolve(tyre_profile), revolve(centre_profile)
    axle = Part.makeCylinder(AXLE_DIAMETER / 2, AXLE_LENGTH, -AXIS * (AXLE_LENGTH / 2), AXIS)

    document = App.newDocument("Wheelset_R01_Concept")
    document.Label = "97302 wheelset R01 · design study"
    wheelset = document.addObject("App::Part", "Wheelset")
    wheelset.Label = "Free outer wheelset · nominal section"
    for name, value in [("BackToBack", back_to_back), ("NominalCheckGauge", back_to_back + FLANGE_WIDTH),
                        ("TyreSeatDiameter", seat_diameter), ("AxleEndProjection", axle_end)]:
        wheelset.addProperty("App::PropertyLength", name, "Design study")
        setattr(wheelset, name, value)
        wheelset.setEditorMode(name, 1)
    wheelset.addProperty("App::PropertyString", "DesignStatus", "Design study")
    wheelset.DesignStatus = "Candidate. Verify contour, fits, insulation and track compatibility before manufacture."
    wheelset.setEditorMode("DesignStatus", 1)

    add_feature(document, wheelset, "BrassAxle", "Plain brass axle · Ø2 × 22.40", axle)
    for name, sign in (("Right", 1), ("Left", -1)):
        wheel = document.addObject("App::Part", f"{name}Wheel")
        wheelset.addObject(wheel)
        add_feature(document, wheel, f"{name}Tyre", "Steel tyre · Code 110 design study", tyre)
        add_feature(document, wheel, f"{name}Centre", "Printed insulating centre · nominal fit", centre)
        rotation = App.Rotation(App.Vector(0, 0, 1), 0 if sign == 1 else 180)
        wheel.Placement = App.Placement(AXIS * (sign * back_to_back / 2), rotation)

    sections = document.addObject("App::DocumentObjectGroup", "Sections")
    sections.Label = "Nominal axial sections · origin at tyre back"
    for name, label, profile in (("TyreSection", "Tyre cutting-profile study", tyre_profile),
                                 ("CentreSection", "Insulating centre section", centre_profile)):
        feature = add_feature(document, sections, name, label, profile)
        feature.Visibility = False

    document.recompute()
    document.saveAs(str(output.resolve()))
    App.closeDocument(document.Name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--back-to-back", type=float, default=14.50)
    parser.add_argument("--seat-diameter", type=float, default=12.0)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.suffix.lower() != ".fcstd" or output.exists():
        parser.error("Choose a new FCStd path")
    if output.is_relative_to(Path(__file__).resolve().parents[2] / "sources"):
        parser.error("Use a path outside the preserved source tree")
    build(output, args.back_to_back, args.seat_diameter)
