"""Reopen and measure the saved P03 assembly in the pinned native runtime."""

import argparse
import json
from math import isclose
from pathlib import Path
import sys

import FreeCAD as App
import Part

from verify_source import sha256


SAVED_BUILD = "45039 (Git)"
FREECAD_COMMIT = "4fd3bf320d9566a27e60069fc8387448aaa3a094"
AXLE_X = 47.3333333333333
AXLE_Z = 7.16666666666667
PIVOT_X = 74.3333333333335
DIMENSION_TOLERANCE_MM = 1e-5
GROUPS = {
    "Carrier": ("OpenCarrier", "AxleKeeper", "YokeSeatA"),
    "Drive": ("UprightMount", "ExactMotor", "BevelParameters", "MotorBevel", "AxleBevel"),
    "Wheels": (
        "DrivenDAxle", "DriveABearing1L", "DriveABearing1R", "DriveABearing2L",
        "DriveABearing2R", "DriveABearing3L", "DriveABearing3R",
        "R02DriveACentreSliderL", "R02DriveACentreSliderR", "R02APivotSleeve",
        "R02ADatumCrownLeft", "R02ADatumCrownRight", "DriveAPivotScrew", "DriveAPivotNut",
    ),
    "BodyWitness": (
        "R03BodyShellGearRelief", "LocalTankPlate", "LocalCabPlateA", "PickupRelocated",
        "PickupFlex", "PickupDCCLead", "R02APivotBridge", "R02ADatumLandLeft", "R02ADatumLandRight",
    ),
}
CUTS = ("OpenCarrier", "AxleKeeper", "YokeSeatA", "UprightMount")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def dimension(actual, expected, name):
    require(isclose(actual, expected, rel_tol=0, abs_tol=DIMENSION_TOLERANCE_MM),
            f"{name}: expected {expected}, measured {actual}")
    return round(actual, 6)


def cylinder_diameter(shape, radius, through, axis):
    for face in shape.Faces:
        surface = face.Surface
        if (isinstance(surface, Part.Cylinder)
                and isclose(surface.Radius, radius, rel_tol=0, abs_tol=DIMENSION_TOLERANCE_MM)
                and surface.Axis.cross(axis).Length < DIMENSION_TOLERANCE_MM
                and (surface.Center - through).cross(axis).Length < DIMENSION_TOLERANCE_MM):
            return round(2 * surface.Radius, 6)
    raise ValueError(f"Missing cylinder Ø{2 * radius} through {through} along {axis}")


def inspect_objects(doc):
    doc.recompute()
    invalid = [obj.Name for obj in doc.Objects if "Invalid" in obj.State]
    require(not invalid, f"Invalid native objects: {invalid}")
    groups = {}
    for name, required in GROUPS.items():
        group = doc.getObject(name)
        require(group is not None, f"Missing installed assembly group {name}")
        present = {obj.Name for obj in group.Group}
        require(set(required) <= present, f"{name} is missing {sorted(set(required) - present)}")
        groups[name] = sorted(present - {"BevelParameters"})
    solids = {}
    for name in sorted({item for group in groups.values() for item in group}):
        shape = doc.getObject(name).Shape
        require(not shape.isNull() and shape.isValid(), f"Missing or invalid native shape {name}")
        solids[name] = len(shape.Solids)
    for name in CUTS:
        obj = doc.getObject(name)
        require(obj.TypeId == "Part::Cut" and obj.Base.Name == f"{name}Stock"
                and obj.Tool.Name == f"{name}Tools" and solids[name] == 1,
                f"{name} lost its editable stock/tool links or single-solid result")
    return {"object_count": len(doc.Objects), "groups": groups, "solid_counts": solids}


def inspect_bevels(doc, proxy_type):
    params = doc.BevelParameters
    for slot, gear in enumerate((doc.MotorBevel, doc.AxleBevel)):
        require(gear.Parameters.Name == params.Name and isinstance(gear.Proxy, proxy_type)
                and gear.Proxy.which == slot, f"{gear.Name} lost its editable bevel parameter link")
    measured = {}
    for name, expected in {
        "PinionTeeth": 15, "AxleTeeth": 18, "Module": 0.5,
        "PressureAngle": 20, "FaceWidth": 1.75, "AddendumFactor": 0.75,
        "PinionBore": 3.12, "AxleBore": 2.08, "PinionFlat": 1.08, "AxleFlat": 0.79,
    }.items():
        value = getattr(params, name)
        measured[name] = dimension(getattr(value, "Value", value), expected, name)
    for name in ("MotorBevel", "AxleBevel"):
        gear = doc.getObject(name)
        require((gear.Placement.Base - App.Vector(AXLE_X, 0, AXLE_Z)).Length < DIMENSION_TOLERANCE_MM,
                f"{name} lost its nominal centre")
    measured["ratio"] = measured["AxleTeeth"] / measured["PinionTeeth"]
    return measured


def inspect_mounts(doc):
    z_axis = App.Vector(0, 0, 1)
    bracket = doc.UprightMount.Shape
    flange_z = bracket.BoundBox.ZMax
    shaft = cylinder_diameter(doc.ExactMotor.Shape, 1.5, App.Vector(AXLE_X, 0, flange_z), z_axis)
    require(doc.ExactMotor.Shape.BoundBox.ZMin < flange_z < doc.ExactMotor.Shape.BoundBox.ZMax,
            "The motor witness does not straddle the upright flange")
    screw_holes = [cylinder_diameter(bracket, 1.03, App.Vector(AXLE_X + offset, 0, flange_z), z_axis)
                   for offset in (-4.5, 4.5)]
    carrier_screws = [
        cylinder_diameter(bracket, 1.12, App.Vector(57.5, y, flange_z), z_axis)
        for y in (-4.95, 4.95)
    ]
    pivot_centres = App.Vector(PIVOT_X, 0, 0)
    pivot = {
        "yoke_retainer_diameter_mm": cylinder_diameter(doc.YokeSeatA.Shape, 1.65, pivot_centres, z_axis),
        "sleeve_bore_diameter_mm": cylinder_diameter(doc.R02APivotSleeve.Shape, 1.6, pivot_centres, z_axis),
        "bridge_sleeve_diameter_mm": cylinder_diameter(doc.R02APivotBridge.Shape, 2.08, pivot_centres, z_axis),
    }
    return {
        "upright_mount": {
            "flange_z_mm": dimension(flange_z, 20.6666666666667, "N20 flange elevation"),
            "output_shaft_diameter_mm": shaft,
            "motor_screw_holes_mm": screw_holes,
            "carrier_screw_holes_mm": carrier_screws,
            "motor_pinion_hub_below_flange_mm": dimension(
                flange_z - doc.MotorBevel.Shape.BoundBox.ZMax, 5.65, "Motor pinion hub below flange"),
        },
        "bogie_to_body": pivot,
    }


def inspect_axles(doc):
    y_axis = App.Vector(0, 1, 0)
    bearings = {}
    for axle, x in enumerate((AXLE_X, PIVOT_X, 101.3333333333335), 1):
        axis_point = App.Vector(x, 0, AXLE_Z)
        for side in ("L", "R"):
            name = f"DriveABearing{axle}{side}"
            bearing = doc.getObject(name).Shape
            bearings[name] = {
                "bore_diameter_mm": cylinder_diameter(bearing, 1.0, axis_point, y_axis),
                "outer_diameter_mm": cylinder_diameter(bearing, 2.5, axis_point, y_axis),
                "width_mm": dimension(bearing.BoundBox.YLength, 2.0, f"{name} width"),
            }
        if axle != 2:
            for name in ("OpenCarrier", "AxleKeeper"):
                cylinder_diameter(doc.getObject(name).Shape, 2.56, axis_point, y_axis)
    axle = doc.DrivenDAxle.Shape
    axis_point = App.Vector(AXLE_X, 0, AXLE_Z)
    flats = [face for face in axle.Faces if isinstance(face.Surface, Part.Plane)
             and abs(face.Surface.Axis.y) < DIMENSION_TOLERANCE_MM]
    require(len(flats) == 1, "Expected one driven-axle D flat")
    flat = flats[0]
    offset = abs((flat.CenterOfMass - axis_point).dot(flat.Surface.Axis))
    return {
        "mr52_bearings": bearings,
        "outer_carrier_and_keeper_pocket_diameter_mm": 5.12,
        "driven_axle": {
            "diameter_mm": cylinder_diameter(axle, 1.0, axis_point, y_axis),
            "length_mm": dimension(axle.BoundBox.YLength, 22.4, "Driven axle length"),
            "d_flat_start_y_mm": dimension(flat.BoundBox.YMin, 1.5, "D flat start"),
            "d_flat_end_y_mm": dimension(flat.BoundBox.YMax, 4.0, "D flat end"),
            "d_flat_offset_mm": dimension(offset, 0.75, "D flat offset from axis"),
        },
    }


def measure_clearances(doc):
    axle_gear = doc.AxleBevel.Shape
    nominal_gear_y = axle_gear.BoundBox.YMax
    nearest_bearing = doc.DriveABearing1R.Shape
    gap = axle_gear.distToShape(nearest_bearing)[0]
    axial_samples = {}
    for movement in (-0.03, 0, 0.03):
        shape = axle_gear.copy()
        shape.translate(App.Vector(0, movement, 0))
        axial_samples[str(movement)] = dimension(
            shape.distToShape(nearest_bearing)[0], 0.30 - movement, "Gear clearance at driven axle offset")
    body = {name: doc.getObject(name).Shape for name in
            ("R03BodyShellGearRelief", "LocalTankPlate", "LocalCabPlateA", "PickupRelocated")}
    pivot = App.Vector(PIVOT_X, 0, 0)
    z_axis = App.Vector(0, 0, 1)
    yaw_samples = {}
    for angle in (0, -7.475, 7.475):
        clearances = {}
        for moving in ("ExactMotor", "UprightMount"):
            shape = doc.getObject(moving).Shape.copy()
            shape.rotate(pivot, z_axis, angle)
            for name, fixed in body.items():
                clearance = shape.distToShape(fixed)[0]
                require(clearance > DIMENSION_TOLERANCE_MM, f"{moving} touches {name} at yaw {angle}°")
                clearances[f"{moving}/{name}"] = round(clearance, 6)
        yaw_samples[str(angle)] = clearances
    return {
        "driven_gear_rear_face_y_mm": dimension(nominal_gear_y, 3.85, "Axle gear rear face"),
        "axle_gear_to_rh_mr52_nominal_mm": dimension(gap, 0.30, "Axle gear to right MR52"),
        "gear_to_bearing_mm_by_axial_offset_mm": axial_samples,
        "body_clearance_mm_by_yaw_deg": yaw_samples,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assembly", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    report = {"assembly": args.assembly.name, "status": "FAIL"}
    try:
        version = App.Version()
        report["runtime"] = {"version": version[:4], "commit": version[7],
                             "occt": Part.OCC_VERSION, "python": sys.version.split()[0]}
        require(version[:4] == ["1", "1", "4", SAVED_BUILD] and version[7] == FREECAD_COMMIT
                and Part.OCC_VERSION == "7.8.1" and sys.version_info[:3] == (3, 13, 16),
                "FreeCAD runtime differs from the pinned P03 build")
        report["assembly_sha256"] = sha256(args.assembly)
        sys.path.insert(0, str(args.assembly.resolve().parent))
        from editable_bevel import BevelProxy

        doc = App.openDocument(str(args.assembly.resolve()))
        try:
            report["reopen"] = inspect_objects(doc)
            report["editable_bevel_pair"] = inspect_bevels(doc, BevelProxy)
            report["mounting"] = inspect_mounts(doc)
            report["bearing_and_axle_geometry"] = inspect_axles(doc)
            report["running_clearance_samples"] = measure_clearances(doc)
        finally:
            App.closeDocument(doc.Name)
        report["status"] = "PASS"
    except Exception as error:
        report["error"] = f"{type(error).__name__}: {error}"
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Native P03 assembly {report['status']}")
    if "error" in report:
        print(report["error"], file=sys.stderr)
    return int(report["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
