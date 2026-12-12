"""Check saved R01 CAD against an independently supplied interface contract."""

import argparse
from contextlib import contextmanager
import hashlib
import json
from math import isclose
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import FreeCAD as App
import Part


OBJECT_TYPES = {
    "App::DocumentObjectGroup", "App::Line", "App::Origin", "App::Part",
    "App::Plane", "App::Point", "Part::Feature",
}
PROPERTY_TYPES = {
    "App::PropertyBool", "App::PropertyColor", "App::PropertyEnumeration",
    "App::PropertyExpressionEngine", "App::PropertyLength", "App::PropertyLink",
    "App::PropertyLinkList", "App::PropertyMap", "App::PropertyPlacement",
    "App::PropertyString", "App::PropertyUUID", "Materials::PropertyMaterial",
    "Part::PropertyPartShape",
}
EXTENSION_TYPES = {"App::GeoFeatureGroupExtension", "App::GroupExtension", "App::OriginGroupExtension"}
NATIVE_BUILD = ["1", "1", "4", "45039 (Git)"]
NATIVE_COMMIT = "4fd3bf320d9566a27e60069fc8387448aaa3a094"
MISSING_MODULE = "PickupRouting"
DISPLACED_WHEELSET = "OuterWheelset"
DISPLACEMENT_MM = (0.25, 0, 0)
Z_AXIS = App.Vector(0, 0, 1)


class Mismatch(ValueError):
    """A measurement or interface differs from the contract."""


def need(condition, message):
    if not condition:
        raise Mismatch(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def checked_path(root, name):
    path = root / name
    resolved = path.resolve(strict=True)
    need(resolved.is_relative_to(root) and path == resolved and resolved.is_file(),
         f"Expected regular candidate file below model root: {name}")
    return resolved


def preflight(path):
    """Limit native readback to the static R01 document format."""
    with ZipFile(path) as archive:
        files = archive.infolist()
        names = {item.filename for item in files}
        need(len(files) == len(names) and len(files) <= 250, "Duplicate or excessive CAD archive members")
        need(sum(item.file_size for item in files) <= 40_000_000, "CAD archive exceeds the unpacked size limit")
        data = archive.read("Document.xml").decode("utf-8")
        need("<!DOCTYPE" not in data.upper() and "<!ENTITY" not in data.upper() and "\0" not in data,
             "CAD XML declarations may not define a DTD or entities")
        xml = ET.fromstring(data)
        objects = xml.findall("./Objects/Object")
        need(xml.tag == "Document" and objects, "Missing native object declarations")
        object_names = {obj.get("name", "") for obj in objects}
        need(len(object_names) == len(objects)
             and all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) for name in object_names),
             "Invalid or duplicated native object names")
        need(all(obj.get("type") in OBJECT_TYPES for obj in objects), "Unsupported native object type")
        for node in xml.iter():
            if node.tag in {"Property", "_Property"}:
                need(node.get("type") in PROPERTY_TYPES, "Unsupported native property type")
            elif node.tag == "Extension":
                need(node.get("type") in EXTENSION_TYPES, "Unsupported native extension")
            elif node.tag == "ExpressionEngine":
                need(node.get("count") == "0" and len(node) == 0, "Expected static native objects")
            elif node.tag == "Link":
                need(node.get("value") in object_names | {""}, "Link must resolve inside the CAD document")
        features = {obj.attrib["name"] for obj in objects if obj.attrib["type"] == "Part::Feature"}
        shapes = {f"{name}.Shape.brp" for name in features}
        maps = {f"{name}.Shape.Map.txt" for name in features}
        need(shapes <= names <= shapes | maps | {"Document.xml"},
             "Unsupported native archive member")
        allowed_resources = {"Part": shapes, "ElementMap2": maps}
        need(all(node.attrib["file"] in (allowed_resources.get(node.tag, set()) & names)
                 for node in xml.iter() if "file" in node.attrib),
             "Unsupported native resource reference")


@contextmanager
def read_model(path):
    preflight(path)
    document = App.openDocument(str(path))
    try:
        yield document
    finally:
        App.closeDocument(document.Name)


def record(checks, key, operation, *args):
    try:
        checks[key] = {"status": "PASS", "measured": operation(*args)}
    except Mismatch as error:
        checks[key] = {"status": "FAIL", "error": str(error)}
    except Exception as error:
        checks[key] = {"status": "ERROR", "error": f"{type(error).__name__}: {error}"}


def require_object(doc, name):
    obj = doc.getObject(name)
    need(obj is not None, f"Missing {name}")
    return obj


def world_shape(doc, name):
    obj = require_object(doc, name)
    need(obj.TypeId == "Part::Feature", f"{name} is outside the static Part feature contract")
    shape = obj.Shape.copy()
    need(not shape.isNull(), f"{name} has no saved shape")
    shape.Placement = obj.getGlobalPlacement().multiply(obj.Placement.inverse()).multiply(shape.Placement)
    return shape


def root_names(doc, required):
    observed = sorted(obj.Name for obj in doc.RootObjects)
    need(observed == sorted(required), f"Expected root modules {sorted(required)}, observed {observed}")
    return observed


def source_provenance(doc, expected):
    identity = {"P03AssemblyPath": expected["p03_assembly_path"],
                "P03AssemblySHA256": expected["p03_assembly_sha256"]}
    need(all(doc.Meta.get(key) == value for key, value in identity.items()), "Wrong P03 reference metadata")
    return identity


def module(doc, name, rule):
    obj = require_object(doc, name)
    members = rule["members"] if isinstance(rule, dict) else rule
    visible = rule.get("visible") if isinstance(rule, dict) else None
    need(obj.TypeId in {"App::Part", "App::DocumentObjectGroup"}, f"{name} is outside the native group contract")
    if visible is not None:
        need(obj.Visibility == visible, f"{name} has the wrong initial visibility")
    observed = sorted(member.Name for member in obj.Group)
    need(observed == sorted(members), f"{name}: expected members {sorted(members)}, observed {observed}")
    return observed


def validate_solids(doc, names):
    for name in names:
        shape = world_shape(doc, name)
        need(shape.isValid() and len(shape.Solids) > 0 and shape.Volume > 0, f"Invalid solid in {name}")
    return len(names)


class Measurements:
    def __init__(self, contract):
        self.linear = contract["tolerances"]["linear_mm"]
        self.direction = contract["tolerances"]["axis_direction"]
        self.axis = App.Vector(*contract["bogie"]["axle"]["direction"])

    def value(self, value, expected, label):
        need(isclose(value, expected, rel_tol=0, abs_tol=self.linear),
             f"{label}: expected {expected:.9g}, measured {value:.9g}, tolerance {self.linear:.9g}")
        return round(value, 9)

    def cylinder(self, shape, centre, direction, diameter, label):
        candidates = [face.Surface for face in shape.Faces if isinstance(face.Surface, Part.Cylinder)]
        cylinders = [surface for surface in candidates
                     if abs(2 * surface.Radius - diameter) <= self.linear
                     and surface.Axis.cross(direction).Length <= self.direction]
        need(cylinders, f"{label}: missing aligned Ø{diameter:g} cylinder")
        nearest = min(cylinders, key=lambda surface: (surface.Center - centre).cross(direction).Length)
        self.value((nearest.Center - centre).cross(direction).Length, 0, f"{label} axis displacement (mm)")
        return round(2 * nearest.Radius, 9)

    def ends(self, shape):
        planes = [face.CenterOfMass.dot(self.axis) for face in shape.Faces
                  if isinstance(face.Surface, Part.Plane)
                  and face.Surface.Axis.cross(self.axis).Length <= self.direction]
        need(len(planes) >= 2, "Shape has fewer than two axial end faces")
        return min(planes), max(planes)

    def axle(self, doc, name, centre, expected):
        shape = world_shape(doc, name)
        diameter = self.cylinder(shape, centre, self.axis, expected["diameter_mm"], name)
        start, end = self.ends(shape)
        length = self.value(end - start, expected["length_mm"], f"{name} length (mm)")
        midpoint = self.value((end + start) / 2, centre.dot(self.axis), f"{name} axial centre (mm)")
        return {"diameter_mm": diameter, "length_mm": length, "axial_centre_mm": midpoint}

    def bearing(self, doc, name, centre, expected):
        shape = world_shape(doc, name)
        bore = self.cylinder(shape, centre, self.axis, expected["bore_mm"], f"{name} bore")
        outer = self.cylinder(shape, centre, self.axis, expected["outer_mm"], f"{name} outer")
        start, end = self.ends(shape)
        width = self.value(end - start, expected["width_mm"], f"{name} width (mm)")
        midpoint = self.value((end + start) / 2, centre.dot(self.axis), f"{name} axial centre (mm)")
        return {"bore_mm": bore, "outer_mm": outer, "width_mm": width, "axial_centre_mm": midpoint}

    def line_section(self, shape, point, span):
        line = Part.makeLine(point - self.axis * span, point + self.axis * span)
        section = shape.common(line)
        need(len(section.Edges) == 1, "Unexpected wheel section at probe radius")
        ends = sorted(vertex.Point.dot(self.axis) for vertex in section.Edges[0].Vertexes)
        need(len(ends) == 2, "Expected two gaging points at probe radius")
        return ends

    def witness_pair(self, doc, wheels, centre, rule):
        left, right = (world_shape(doc, name) for name in wheels)
        for name, shape in zip(wheels, (left, right), strict=True):
            self.cylinder(shape, centre, self.axis, rule["tread_diameter_mm"], name)
        result = {}
        for label, radius in (("back_to_back_mm", rule["back_face_probe_radius_mm"]),
                              ("hub_face_span_mm", rule["hub_face_probe_radius_mm"])):
            point = centre + Z_AXIS * radius
            left_back = self.line_section(left, point, 25)[1]
            right_back = self.line_section(right, point, 25)[0]
            result[label] = self.value(right_back - left_back, rule[label], label)
            self.value((right_back + left_back) / 2, centre.dot(self.axis), f"{label} axial midpoint")
        return result

    def drive(self, doc, rule):
        mount = world_shape(doc, rule["mount"])
        motor = world_shape(doc, rule["motor"])
        pinion = world_shape(doc, rule["pinion"])
        gear = world_shape(doc, rule["axle_gear"])
        bearing = world_shape(doc, rule["adjacent_bearing"])
        driven = world_shape(doc, rule["driven_axle"])
        shaft_point = App.Vector(*rule["shaft_axis_point_mm"])
        shaft = self.cylinder(motor, shaft_point, Z_AXIS, rule["shaft_diameter_mm"], "Motor shaft")
        _, gear_back = self.ends(gear)
        flats = [face for face in driven.Faces if isinstance(face.Surface, Part.Plane)
                 and abs(face.Surface.Axis.dot(self.axis)) <= self.direction]
        need(len(flats) == 1, "Expected one driven axle flat")
        flat = flats[0]
        journal = next(face.Surface.Center for face in driven.Faces if isinstance(face.Surface, Part.Cylinder))
        values = {
            "flange_z_mm": mount.BoundBox.ZMax,
            "pinion_hub_depth_mm": mount.BoundBox.ZMax - pinion.BoundBox.ZMax,
            "gear_back_y_mm": gear_back,
            "gear_to_bearing_mm": gear.distToShape(bearing)[0],
            "d_flat_start_y_mm": flat.BoundBox.YMin,
            "d_flat_end_y_mm": flat.BoundBox.YMax,
            "d_flat_offset_mm": abs((flat.CenterOfMass - journal).dot(flat.Surface.Axis)),
        }
        shifted_gaps = {}
        for movement in (-rule["max_total_float_mm"] / 2, rule["max_total_float_mm"] / 2):
            shifted = gear.copy()
            shifted.translate(self.axis * movement)
            shifted_gaps[str(movement)] = self.value(shifted.distToShape(bearing)[0],
                                                     rule["gear_to_bearing_mm"] - movement,
                                                     f"Gear to bearing gap at {movement:+g} mm")
        return {"shaft_diameter_mm": shaft, "sideplay_gaps_mm": shifted_gaps,
                **{key: self.value(value, rule[key], key) for key, value in values.items()}}

    def prototype(self, doc, rule):
        centres = {}
        tyres = {}
        gaging = {}
        results = {}
        for side, name in ((-1, "LeftWheel"), (1, "RightWheel")):
            wheel = rule["wheels"][name]
            tyre = world_shape(doc, wheel["tyre"])
            hub = world_shape(doc, wheel["centre"])
            start, end = self.ends(tyre)
            tyres[side] = start if side == 1 else end
            hub_start, hub_end = self.ends(hub)
            centres[side] = hub_start if side == 1 else hub_end
            self.value(tyres[side], side * rule["back_to_back_mm"] / 2, f"{name} back axial location")
            measurements = {"tyre_width_mm": self.value(end - start, rule["tyre_width_mm"], f"{name} width")}
            for key, shape, expected in (
                ("tread_diameter_mm", tyre, rule["tread_diameter_mm"]),
                ("tyre_seat_mm", tyre, rule["seat_diameter_mm"]),
                ("centre_seat_mm", hub, rule["seat_diameter_mm"]),
                ("centre_bore_mm", hub, rule["diameter_mm"]),
            ):
                measurements[key] = self.cylinder(shape, App.Vector(), self.axis, expected, f"{name} {key}")
            height = rule["tread_diameter_mm"] / 2 + rule["gauging_height_mm"]
            gauge_start, gauge_end = self.line_section(tyre, Z_AXIS * height, rule["length_mm"])
            gaging[side] = gauge_end if side == 1 else gauge_start
            measurements["gauge_flange_width_mm"] = self.value(gauge_end - gauge_start,
                                                             rule["gauge_flange_width_mm"],
                                                             f"{name} flange width at gaging plane")
            max_radius = tyre.optimalBoundingBox().ZMax
            measurements["flange_depth_mm"] = self.value(max_radius - rule["tread_diameter_mm"] / 2,
                                                        rule["flange_depth_mm"], f"{name} flange depth")
            results[name] = measurements
        return {
            "back_to_back_mm": self.value(tyres[1] - tyres[-1], rule["back_to_back_mm"], "Wheel back-to-back"),
            "hub_face_span_mm": self.value(centres[1] - centres[-1], rule["hub_face_span_mm"], "Inner hub face span"),
            "check_gauges_mm": {str(side): self.value(abs(gaging[side] - tyres[-side]),
                                                      rule["check_gauge_mm"], f"Check gauge on side {side}")
                                for side in (-1, 1)},
            "axle": self.axle(doc, rule["axle"], App.Vector(), rule),
            "wheels": results,
        }


def inspect_bogie(doc, contract, checks, *, topology_only=False, displaced_only=False):
    rule = contract["bogie"]
    measurements = Measurements(contract)
    if not displaced_only:
        record(checks, "bogie.source_provenance", source_provenance, doc, contract["provenance"])
        record(checks, "bogie.roots", root_names, doc, rule["roots"])
        for name, spec in rule["roots"].items():
            record(checks, f"bogie.module.{name}", module, doc, name, spec)
    for name, wheel in rule["wheelsets"].items():
        if not displaced_only:
            record(checks, f"bogie.module.{name}", module, doc, name, wheel)
        if not topology_only and (not displaced_only or name == DISPLACED_WHEELSET):
            centre = App.Vector(*wheel["axis_centre_mm"])
            record(checks, f"bogie.wheelsets.{name}.axis", measurements.axle, doc, wheel["axle"],
                   centre, rule["axle"])
        if not topology_only and not displaced_only:
            record(checks, f"bogie.wheelsets.{name}.gauges", measurements.witness_pair, doc, wheel["wheels"],
                   centre, rule["wheel_witness"])
            for bearing_name, location in wheel["bearings"].items():
                record(checks, f"bogie.bearing.{bearing_name}", measurements.bearing, doc, bearing_name,
                       App.Vector(*location), rule["bearing"])
    if not topology_only and not displaced_only:
        groups = rule["roots"] | rule["wheelsets"]
        features = sorted({member for spec in groups.values() for member in spec["members"] if member not in groups})
        record(checks, "bogie.solids", validate_solids, doc, features)
        record(checks, "bogie.drive", measurements.drive, doc, rule["drive"])


def inspect_wheelset(doc, contract, checks):
    rule = contract["wheelset"]
    record(checks, "prototype.roots", root_names, doc, rule["roots"])
    for name, spec in (rule["roots"] | rule["wheels"]).items():
        record(checks, f"prototype.module.{name}", module, doc, name, spec)
    names = [rule["axle"]] + [name for wheel in rule["wheels"].values() for name in wheel["members"]]
    record(checks, "prototype.solids", validate_solids, doc, names)
    record(checks, "prototype.wheel_gauges", Measurements(contract).prototype, doc, rule)


def clearance_samples(bogie, wheelset, contract):
    rule = contract["clearance"]
    placement = App.Vector(*contract["bogie"]["wheelsets"][rule["wheelset"]]["axis_centre_mm"])
    axis = App.Vector(*contract["bogie"]["axle"]["direction"])
    pivot = App.Vector(*rule["pivot_mm"])
    rotating = {name: world_shape(bogie, name) for name in rule["rotating_obstacles"]}
    fixed = {name: world_shape(bogie, name) for name in rule["fixed_obstacles"]}
    samples = []
    for wheel in contract["wheelset"]["wheels"].values():
        name = wheel["tyre"]
        tyre = world_shape(wheelset, name)
        for sideplay in rule["sideplay_mm"]:
            displaced = tyre.copy()
            displaced.translate(placement + axis * sideplay)
            samples.extend((displaced.distToShape(shape)[0], name, obstacle, sideplay, 0)
                           for obstacle, shape in rotating.items())
            for yaw in rule["yaw_deg"]:
                posed = displaced.copy()
                posed.rotate(pivot, Z_AXIS, yaw)
                samples.extend((posed.distToShape(shape)[0], name, obstacle, sideplay, yaw)
                               for obstacle, shape in fixed.items())
    minimum, tyre, obstacle, offset, yaw = min(samples, key=lambda sample: sample[0])
    need(minimum >= rule["minimum_mm"],
         f"{tyre} to {obstacle}: measured {minimum:.9g} mm at offset {offset:g} mm and yaw {yaw:g}°, "
         f"required {rule['minimum_mm']:g} mm")
    return {"sample_count": len(samples), "minimum_mm": round(minimum, 9),
            "required_mm": rule["minimum_mm"], "tyre": tyre, "obstacle": obstacle,
            "sideplay_mm": offset, "yaw_deg": yaw}


def remove_module(doc):
    target = require_object(doc, MISSING_MODULE)
    for part in list(target.Group):
        doc.removeObject(part.Name)
    doc.removeObject(target.Name)


def displace_wheelset(doc):
    target = require_object(doc, DISPLACED_WHEELSET)
    placement = target.Placement
    placement.move(App.Vector(*DISPLACEMENT_MM))
    target.Placement = placement


def negative_fixtures(bogie_file, contract, report):
    cases = (
        ("missing_module", remove_module, {"topology_only": True}, f"bogie.module.{MISSING_MODULE}"),
        ("displaced_wheelset", displace_wheelset, {"displaced_only": True},
         f"bogie.wheelsets.{DISPLACED_WHEELSET}.axis"),
    )
    with TemporaryDirectory(prefix="r01-fixtures-") as scratch:
        for name, mutate, options, expected in cases:
            result = {"status": "FAIL", "expected_check": expected, "checks": {}}
            report[name] = result
            try:
                fixture = Path(scratch) / f"{name}.FCStd"
                shutil.copyfile(bogie_file, fixture)
                with read_model(fixture) as doc:
                    mutate(doc)
                    doc.recompute()
                    doc.save()
                result["mutated_model_sha256"] = digest(fixture)
                with read_model(fixture) as doc:
                    inspect_bogie(doc, contract, result["checks"], **options)
                observed = result["checks"].get(expected, {}).get("status")
                if observed == "FAIL" and all(item["status"] != "ERROR" for item in result["checks"].values()):
                    result["status"] = "PASS"
                else:
                    result["error"] = f"Expected {expected} to reject fixture, observed {observed}"
            except Exception as error:
                result["error"] = f"{type(error).__name__}: {error}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_root", type=Path)
    parser.add_argument("contract", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    if args.report.suffix != ".json" or args.report.resolve() == args.contract.resolve():
        parser.error("Choose a separate .json output for the report")
    checks = {}
    fixtures = {}
    report = {"status": "FAIL", "checks": checks, "negative_fixtures": fixtures}
    try:
        runtime = App.Version()
        report["runtime"] = {"version": runtime[:4], "commit": runtime[7],
                             "occt": Part.OCC_VERSION, "python": sys.version.split()[0]}
        need(runtime[:4] == NATIVE_BUILD and runtime[7] == NATIVE_COMMIT
             and Part.OCC_VERSION == "7.8.1" and sys.version_info[:3] == (3, 13, 16),
             "R01 verification requires the pinned native runtime")
        contract = json.loads(args.contract.read_text(encoding="utf-8"))
        need(contract["schema_version"] == 1 and contract["revision"] == "R01", "Unsupported R01 contract")
        report["revision"] = contract["revision"]
        report["contract_sha256"] = digest(args.contract)
        root = args.model_root.resolve(strict=True)
        bogie_file = checked_path(root, contract["bogie"]["file"])
        wheelset_file = checked_path(root, contract["wheelset"]["file"])
        report["model_sha256"] = {path.relative_to(root).as_posix(): digest(path)
                                  for path in (bogie_file, wheelset_file)}
        with read_model(bogie_file) as bogie, read_model(wheelset_file) as wheelset:
            inspect_bogie(bogie, contract, checks)
            inspect_wheelset(wheelset, contract, checks)
            record(checks, "installed.free_outer_tyre_clearance", clearance_samples, bogie, wheelset, contract)
        if checks and all(check["status"] == "PASS" for check in checks.values()):
            negative_fixtures(bogie_file, contract, fixtures)
            if len(fixtures) == 2 and all(case["status"] == "PASS" for case in fixtures.values()):
                report["status"] = "PASS"
    except Exception as error:
        report["error"] = f"{type(error).__name__}: {error}"
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Native R01 regression {report['status']}")
    for key, details in (checks | fixtures).items():
        if details["status"] != "PASS":
            print(f"{key}: {details.get('error', details['status'])}", file=sys.stderr)
    if "error" in report:
        print(report["error"], file=sys.stderr)
    return int(report["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
