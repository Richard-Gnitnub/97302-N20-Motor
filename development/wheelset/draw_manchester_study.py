"""Draw the wheelset study from its saved FreeCAD sections on an A4 PDF."""

import argparse
import hashlib
import math
from pathlib import Path

import FreeCAD as App
import Part
import TechDraw
from matplotlib.backends.backend_pdf import FigureCanvasPdf
from matplotlib.figure import Figure
from matplotlib.patches import Circle, Polygon, Rectangle

from build_manchester_study import CANDIDATE, SOURCE, section_dimensions


INK = "#17212a"
THIN = "#465460"
GUIDE = "#6d7b85"
STEEL = "#edf1f4"
DISC = "#fbfbfb"
RULE = "#94a0a9"


def edge_points(edge):
    points = edge.discretize(Number=97) if isinstance(edge.Curve, Part.Circle) else [
        edge.valueAt(edge.FirstParameter), edge.valueAt(edge.LastParameter),
    ]
    return points


def section_points(shape):
    points = []
    for edge in shape.Wires[0].OrderedEdges:
        segment = edge_points(edge)
        if points and (points[-1] - segment[-1]).Length < 1e-7:
            segment.reverse()
        if points and (points[-1] - segment[0]).Length > 1e-7:
            raise ValueError("FreeCAD section has disconnected edges")
        points.extend(segment if not points else segment[1:])
    if (points[0] - points[-1]).Length > 1e-7:
        raise ValueError("FreeCAD section is open")
    return points


class Drawing:
    def __init__(self):
        self.figure = Figure(figsize=(297 / 25.4, 210 / 25.4), facecolor="white")
        self.axes = self.figure.add_axes((0, 0, 1, 1), xlim=(0, 297), ylim=(0, 210))
        self.axes.set_axis_off()

    def line(self, *points, colour=THIN, weight=0.55, style="-"):
        self.axes.plot(*zip(*points), color=colour, linewidth=weight, linestyle=style,
                       solid_capstyle="butt", zorder=4)

    def text(self, x, y, label, size=8, *, align="left", colour=INK, bold=False, url=None):
        self.axes.text(x, y, label, fontsize=size, color=colour, ha=align, va="center",
                       fontweight="bold" if bold else "normal", family="DejaVu Sans", zorder=8, url=url)

    def title(self, x, y, name, scale):
        self.text(x, y, name, 9, bold=True)
        self.text(x, y - 5, scale, 7, colour=THIN)

    def rect(self, x, y, width, height, *, fill="none", edge=RULE, weight=0.55):
        self.axes.add_patch(Rectangle((x, y), width, height, facecolor=fill, edgecolor=edge,
                                      linewidth=weight, zorder=1))

    def polygon(self, points, *, fill, hatch=None):
        self.axes.add_patch(Polygon(points, facecolor=fill, edgecolor=INK, linewidth=0.85, hatch=hatch, zorder=3))

    def arrow(self, tip, tail, length=2.5, width=0.85):
        direction = math.atan2(tip[1] - tail[1], tip[0] - tail[0])
        cx = tip[0] - length * math.cos(direction)
        cy = tip[1] - length * math.sin(direction)
        dx = width * math.sin(direction) / 2
        dy = width * math.cos(direction) / 2
        self.axes.add_patch(Polygon([tip, (cx + dx, cy - dy), (cx - dx, cy + dy)], facecolor=THIN, zorder=5))

    def width(self, left, right, y, value):
        x0, x1 = left[0], right[0]
        for x, start in (left, right):
            sign = 1 if y > start else -1
            self.line((x, start + sign), (x, y + 2 * sign), colour=GUIDE)
        self.line((x0, y), (x1, y))
        self.arrow((x0, y), (x1, y))
        self.arrow((x1, y), (x0, y))
        self.text((x0 + x1) / 2, y + 3.1, value, align="center")

    def leader(self, tip, elbow, text_x, label, *, align="left"):
        stop = (text_x - 1.4 if align == "left" else text_x + 1.4, elbow[1])
        self.line(tip, elbow, stop)
        self.arrow(tip, elbow, 2.1, 0.75)
        self.text(text_x, elbow[1], label, align=align, size=7.5)

    def centreline(self, *points):
        self.line(*points, colour=GUIDE, weight=0.55, style=(0, (7, 2, 1, 2)))

    def frame(self, digest):
        self.rect(9, 9, 279, 192, edge=INK, weight=0.85)
        self.text(14, 193, "CLASS 37  /  97302 N20 MOTOR BOGIE", 8, bold=True)
        self.text(14, 185, "Insulated wheelset · Manchester tyre profile", 16, bold=True)
        self.text(282, 185, "DESIGN STUDY", 10, bold=True, align="right")
        self.line((9, 179), (288, 179), colour=RULE)
        self.line((151, 27), (151, 179), colour=RULE)
        self.line((9, 27), (288, 27), colour=RULE)
        self.text(14, 20.3, "CAD SOURCE", 6.5, bold=True)
        self.text(39, 20.3, CANDIDATE.name, 7)
        self.text(39, 14.9, f"SHA-256 {digest[:16]}…", 6.8, colour=THIN)
        for x in (151, 213, 243, 266):
            self.line((x, 9), (x, 27), colour=RULE)
        for x, field, value in (
            (155, "DRAWING", "97302-W01"),
            (217, "REVISION", "R02"),
            (247, "UNITS", "mm"),
            (270, "SHEET", "1 / 1"),
        ):
            self.text(x, 21, field, 6.5, bold=True)
            self.text(x, 14.7, value, 8.5, bold=True)


def draw_wheelset(sheet, model, tyre, centre):
    sheet.title(14, 172, "WHEELSET · AXIAL SECTION A–A", "4:1")
    scale, mid, axis = 4, 79, 127
    axle = model.BrassAxle.Shape.BoundBox
    axle_min, axle_max = mid + scale * axle.YMin, mid + scale * axle.YMax
    radial = axle.ZMax * scale
    sheet.polygon([(axle_min, axis - radial), (axle_max, axis - radial),
                   (axle_max, axis + radial), (axle_min, axis + radial)], fill="#dce3e7")
    for side, sign in (("Left", -1), ("Right", 1)):
        wheel = model.getObject(f"{side}Wheel")
        offset = wheel.getGlobalPlacement().Base.y
        for half in (-1, 1):
            for wire, fill, hatch in ((tyre, STEEL, "////"), (centre, DISC, "\\\\")):
                sheet.polygon([(mid + scale * (offset + sign * p.y), axis + half * scale * p.z)
                               for p in wire], fill=fill, hatch=hatch)
    sheet.centreline((axle_min - 5, axis), (axle_max + 6, axis))
    left = model.LeftWheel.Placement.Base.y
    right = model.RightWheel.Placement.Base.y
    back = max(p.z for p in tyre if abs(p.y) < 1e-7)
    sheet.width((mid + scale * left, axis + scale * back), (mid + scale * right, axis + scale * back),
                160.5, f"{right - left:.2f} back-to-back")
    sheet.width((axle_min, axis - radial), (axle_max, axis - radial), 89,
                f"{axle.YLength:.2f} axle length")
    sheet.leader((axle_max - 1, axis + radial), (130, 140), 132, f"Ø{axle.ZLength:.2f}")
    wheel_x = mid + scale * right
    sheet.rect(wheel_x - 1.5, 149, 11.5, 11.5, edge=RULE, weight=0.5)
    sheet.line((wheel_x + 10, 152), (132, 151), colour=GUIDE, style="--")
    sheet.text(134, 151, "B", 8, bold=True)

    sheet.title(14, 79, "RIGHT WHEEL · OUTBOARD", "3:1")
    front_x, front_y, front_scale = 45, 51.5, 3
    # HLR returns curves in projection coordinates. Use only visible sharp edges.
    wheel_shape = Part.makeCompound([model.RightTyre.Shape, model.RightCentre.Shape])
    visible = TechDraw.project(wheel_shape, App.Vector(0, 1, 0))[0]
    for edge in visible.Edges:
        if isinstance(edge.Curve, Part.Circle) and abs(edge.Length / edge.Curve.Radius - math.tau) < 1e-5:
            sheet.axes.add_patch(Circle((front_x, front_y), front_scale * edge.Curve.Radius,
                                        fill=False, edgecolor=INK, linewidth=0.7))
        else:
            sheet.line(*[(front_x + front_scale * p.x, front_y + front_scale * p.y)
                         for p in edge_points(edge)], colour=INK, weight=0.7)
    sheet.centreline((front_x, 27.8), (front_x, 75.2))
    sheet.centreline((19, front_y), (71, front_y))
    for x in (19, 71):
        sheet.line((x, front_y), (x, front_y + 5), colour=INK, weight=0.8)
        sheet.arrow((x, front_y), (x, front_y + 5))
        sheet.text(x, front_y + 8.2, "A", align="center", bold=True)

    sheet.text(82, 73, "PARTS", 8, bold=True)
    for y, sample_fill, hatch, name in (
        (65, STEEL, "////", "2 × turned steel tyre"),
        (57, DISC, "\\\\", "2 × printed insulating disc"),
        (49, "#dce3e7", None, "1 × plain brass axle"),
    ):
        sheet.polygon([(82, y - 2.1), (92, y - 2.1), (92, y + 2.1), (82, y + 2.1)],
                      fill=sample_fill, hatch=hatch)
        sheet.text(96, y, name, 7.5)
    sheet.text(82, 39, "Back-to-back shown at", 7.2, colour=THIN)
    sheet.text(82, 34, "nominal CAD setting.", 7.2, colour=THIN)


def draw_tyre_detail(sheet, model, tyre):
    sheet.title(157, 172, "DETAIL B · BARE TYRE SECTION", "25:1  /  axle centreline below view")
    sketch = model.TyreSection.Shape
    measured = section_dimensions(sketch)
    edges = sketch.Wires[0].OrderedEdges
    tread_radius = measured["tread_diameter_mm"] / 2
    station = measured["root_face_station_mm"]
    crest = measured["crest_above_tread_datum_mm"]
    width = measured["width_mm"]

    def point(x, radius):
        return 186 + 25 * x, 133 + 25 * (radius - tread_radius)

    sheet.polygon([point(p.y, p.z) for p in tyre], fill=STEEL, hatch="////")
    # Highlight the inferred geometry on the actual saved crown.
    for edge in edges[4:7]:
        sheet.line(*[point(p.y, p.z) for p in edge_points(edge)], colour="#8f4b21", weight=1.35)
    sheet.width(point(0, 6), point(width, 5.7), 84.0, f"{width:.3f} width")
    station_x, station_y = point(station, tread_radius)
    sheet.centreline((station_x, station_y - 5), (station_x, station_y + 8))
    sheet.centreline((180, station_y), (241, station_y))
    sheet.axes.add_patch(Circle((station_x, station_y), 0.9, edgecolor=INK, facecolor="white",
                                linewidth=0.55, zorder=6))
    sheet.leader((station_x, station_y), (174, 142), 172, "T", align="right")
    sheet.leader(point(0, 6.75), (176, 120), 174, "A", align="right")
    root_arc = edges[2]
    root = root_arc.valueAt((root_arc.FirstParameter + root_arc.LastParameter) / 2)
    sheet.leader(point(root.y, root.z), (221, 153), 224, f"R{measured['root_radius_mm']:.3f} root")
    flank = edges[3].CenterOfMass
    angle = measured["flange_face_from_radial_degrees"]
    sheet.leader(point(flank.y, flank.z), (213, 162), 216, f"{angle:.0f}° from radial")
    tread = edges[1].CenterOfMass
    taper = 1 / measured["tread_radial_per_axial"]
    sheet.leader(point(tread.y, tread.z), (244, 145), 247, f"1:{taper:.0f} tread")
    chamfer = edges[0].CenterOfMass
    chamfer_label = f'{measured["outside_chamfer_mm"]:.4f} × {measured["outside_chamfer_degrees"]:.0f}°'
    sheet.leader(point(chamfer.y, chamfer.z), (243, 128), 246, chamfer_label)
    seat = edges[8].CenterOfMass
    pilot = edges[10].CenterOfMass
    sheet.leader(point(seat.y, seat.z), (177, 96), 175, f"Ø{2 * seat.z:.2f} seat", align="right")
    sheet.leader(point(pilot.y, pilot.z), (243, 100), 246, f"Ø{2 * pilot.z:.2f} pilot")

    sheet.line((157, 78), (282, 78), colour=RULE)
    sheet.text(157, 73, "PROFILE DATUMS AND FIT", 8, bold=True)
    shoulder = edges[9].CenterOfMass
    rows = (
        ("A", "Tyre back face. Axial zero."),
        ("T", f"Extended tread at {station:.4f} from A. Diameter Ø{2 * tread_radius:.3f} at T."),
        ("Crest", f"{crest:.4f} above T. Brown segment is the provisional reconstruction."),
        ("Shoulder", f"{shoulder.y:.3f} from A. Seat and pilot diameters are nominal."),
    )
    for y, (label, note) in zip((67, 61.5, 56, 50.5), rows):
        sheet.text(157, y, label, 7.5, bold=True)
        sheet.text(179, y, note, 7.3)
    sheet.line((157, 46), (282, 46), colour=RULE)
    sheet.text(157, 40.5, "MMRS Figure 3A", 7.5, bold=True, url=SOURCE)
    sheet.text(184, 40.5, "Crest master and fit tolerances pending.", 7.3, colour=THIN)
    sheet.text(157, 34.5, "Manufacture and turnout trials pending. Use figured dimensions.", 7.3, colour=THIN)


def export(output):
    digest = hashlib.sha256(CANDIDATE.read_bytes()).hexdigest()
    model = App.openDocument(str(CANDIDATE))
    try:
        tyre = section_points(model.TyreSection.Shape)
        centre = section_points(model.CentreSection.Shape)
        sheet = Drawing()
        sheet.frame(digest)
        draw_wheelset(sheet, model, tyre, centre)
        draw_tyre_detail(sheet, model, tyre)
        FigureCanvasPdf(sheet.figure).print_pdf(
            output,
            metadata={"Title": "97302-W01 R02 · Manchester wheelset",
                      "Subject": f"CAD SHA-256 {digest}", "CreationDate": None},
        )
    finally:
        App.closeDocument(model.Name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Path for the A4 landscape PDF")
    args = parser.parse_args()
    export(args.output)
