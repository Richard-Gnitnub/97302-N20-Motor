"""Spherical-involute straight bevel pair for the 97302 N20 trial.

Both local shaft axes point in +Z. The common pitch-cone apex is local
origin, and the tooth centred toward +X is the phase datum.
"""

from dataclasses import dataclass
import math

import FreeCAD as App
import Part


V = App.Vector
Z = V(0, 0, 1)
X = V(1, 0, 0)
Y = V(0, 1, 0)
ORIGIN = V()


@dataclass(frozen=True)
class Cone:
    teeth: int
    pitch: float
    base: float
    tip: float
    root: float
    outer: float
    inner: float
    thinning: float

    @property
    def pitch_radius(self):
        return self.outer * math.sin(self.pitch)

    @property
    def pitch_station(self):
        return self.outer * math.cos(self.pitch)


@dataclass(frozen=True)
class BevelPair:
    pinion: object
    wheel: object
    pinion_cone: Cone
    wheel_cone: Cone
    pinion_back_station: float
    wheel_back_station: float

    def place(self, apex, pinion_deg=0.0, wheel_end_float=0.0, pinion_shift=0.0):
        """Place +Z pinion and +Y axle gear at a common origin.

        With the pinion +Y generator under a tooth, index the wheel at a
        gap on its +Z generator and rotate the driven mate at inverse ratio.
        End float moves the wheel along +Y. Positive pinion shift moves the
        pinion towards the motor.
        """
        pinion_phase = 90.0 + pinion_deg
        wheel_phase = -90.0 + 180.0 / self.wheel_cone.teeth
        wheel_phase -= pinion_deg * self.pinion_cone.teeth / self.wheel_cone.teeth
        pinion_rotation = App.Rotation(Z, pinion_phase)
        wheel_rotation = App.Rotation(X, -90).multiply(App.Rotation(Z, wheel_phase))
        out = []
        for gear, offset, rotation in (
            (self.pinion, Z * pinion_shift, pinion_rotation),
            (self.wheel, Y * wheel_end_float, wheel_rotation),
        ):
            placed = gear.copy()
            placed.Placement = App.Placement(apex + offset, rotation).multiply(placed.Placement)
            out.append(placed)
        return tuple(out)


def cone_geometry(teeth, mate, module, alpha, face_width, tooth_thinning, addendum_factor=1.0):
    pitch = math.atan2(teeth, mate)
    outer = module * math.hypot(teeth, mate) / 2
    base = math.asin(math.sin(pitch) * math.cos(alpha))
    tip = pitch + math.atan(addendum_factor * module / outer)
    root = pitch - math.atan(1.25 * module / outer)
    inner = outer - face_width
    return Cone(teeth, pitch, base, tip, root, outer, inner, tooth_thinning)


def roll_parameter(cone, semi_angle):
    """Roll needed to reach a specified polar angle from the base cone."""
    return math.acos(min(1.0, math.cos(semi_angle) / math.cos(cone.base))) / math.sin(cone.base)


def angular_involute(cone, roll):
    """Azimuth traced by a great circle rolling on the spherical base circle."""
    sine = math.sin(cone.base)
    unwrapped = roll * sine
    return roll - math.atan2(math.sin(unwrapped), sine * math.cos(unwrapped))


def spherical_outline(cone, roll):
    polar_angle = math.acos(math.cos(cone.base) * math.cos(roll * math.sin(cone.base)))
    half_pitch = math.pi / (2 * cone.teeth) - cone.thinning / (2 * cone.pitch_radius)
    pitch_involute = angular_involute(cone, roll_parameter(cone, cone.pitch))
    azimuth = half_pitch + pitch_involute - angular_involute(cone, roll)
    return polar_angle, azimuth


def polar(radius, angle, station):
    return V(radius * math.cos(angle), radius * math.sin(angle), station)


def circular_edge(radius, start, end, z):
    points = [polar(radius, p, z) for p in (start, (start + end) / 2, end)]
    return Part.Arc(*points).toShape()


def spline_edge(points):
    curve = Part.BSplineCurve()
    curve.interpolate(points)
    return curve.toShape()


def tooth_sector(cone, z):
    low_roll = roll_parameter(cone, max(cone.root, cone.base))
    high_roll = roll_parameter(cone, cone.tip)
    samples = [spherical_outline(cone, low_roll + (high_roll - low_roll) * i / 32)
               for i in range(33)]
    angle_root, flank_root = samples[0]
    angle_tip, flank_tip = samples[-1]
    if flank_tip <= 0:
        raise ValueError("Tooth tips disappear at this pressure angle and thinning.")
    pitch_span = 2 * math.pi / cone.teeth
    if flank_root >= pitch_span / 2:
        raise ValueError("Adjacent bevel teeth overlap at the root.")
    radius_root = z * math.tan(cone.root)
    radius_tip = z * math.tan(angle_tip)
    lower = [polar(z * math.tan(angle), -azimuth, z) for angle, azimuth in samples]
    upper = [polar(z * math.tan(angle), azimuth, z) for angle, azimuth in samples]
    radial_extension = angle_root - cone.root > 1e-7
    edges = []
    if radial_extension:
        edges.append(Part.makeLine(polar(radius_root, -flank_root, z), lower[0]))
    edges += [spline_edge(lower), circular_edge(radius_tip, -flank_tip, flank_tip, z),
              spline_edge(upper[::-1])]
    if radial_extension:
        edges.append(Part.makeLine(upper[0], polar(radius_root, flank_root, z)))
    edges.append(circular_edge(radius_root, flank_root, pitch_span - flank_root, z))
    return edges


def outline_wire(cone, station):
    first_tooth = tooth_sector(cone, station)
    all_teeth = []
    for i in range(cone.teeth):
        for edge in first_tooth:
            e = edge.copy()
            if i:
                e.rotate(ORIGIN, Z, 360.0 * i / cone.teeth)
            all_teeth.append(e)
    wire = Part.Wire(all_teeth)
    if not wire.isClosed():
        raise ValueError("Open bevel outline.")
    return wire


def bore_tool(diameter, flat_offset, length):
    radius = diameter / 2
    bore = Part.makeCylinder(radius, length, V(0, 0, -0.10))
    if 0 < flat_offset < radius:
        keep = Part.makeBox(2 * radius + 0.2, 2 * radius + 0.2, length + 0.2,
                            V(-flat_offset, -radius - 0.1, -0.2))
        bore = bore.common(keep)
    return bore


def solid_gear(cone, bore_diameter, flat, back_plane=None, pinion_hub=None, core_depth=1.35):
    """Generate ruled flank faces and trim them at common cone distances."""
    z_first = cone.inner * math.cos(cone.tip) - 0.09
    z_natural = cone.outer * math.cos(cone.root)
    z_back = min(z_natural - 0.015, back_plane) if back_plane is not None else z_natural - 0.015
    if not cone.pitch_station < z_back < cone.outer:
        raise ValueError("Back plane must leave the entire outside pitch point intact.")
    profile = Part.makeLoft([outline_wire(cone, z_first), outline_wire(cone, z_back)],
                            True, True, False)
    bounded = profile.common(Part.makeSphere(cone.outer))
    bounded = bounded.cut(Part.makeSphere(cone.inner))
    core_start = max(z_first + 0.10, z_back - core_depth)
    root_slope = math.tan(cone.root)
    # The spherical clip defines the working teeth. An inner conical web
    # gives the gear a continuous drillable core beneath its root envelope.
    web = Part.makeCone(core_start * root_slope - 0.015,
                        z_back * root_slope - 0.015, z_back - core_start,
                        V(0, 0, core_start))
    bounded = bounded.fuse(web)
    if pinion_hub is not None:
        hub_end, hub_radius = pinion_hub
        transition_start = z_back - 0.10
        floor_radius = transition_start * math.tan(cone.root) - 0.015
        transition_end = transition_start + max(0.65, floor_radius - hub_radius + 0.20)
        if transition_end >= hub_end or not bore_diameter / 2 < hub_radius < floor_radius:
            raise ValueError("Pinion hub is too small or short for its bore and transition.")
        transition = Part.makeCone(floor_radius, hub_radius, transition_end - transition_start,
                                   V(0, 0, transition_start))
        backing = Part.makeCylinder(hub_radius, hub_end - transition_end + 0.05,
                                    V(0, 0, transition_end - 0.05))
        bounded = bounded.fuse(transition).fuse(backing)
    gear = bounded.cut(bore_tool(bore_diameter, flat, max(bounded.BoundBox.ZMax, z_back) + 0.25))
    gear = gear.removeSplitter()
    if not gear.isValid() or len(gear.Solids) != 1 or gear.Volume <= 0:
        raise ValueError("Bevel cuts failed to produce one valid gear solid.")
    return gear.Solids[0], z_back


def make_bevel_pair(teeth_a=15, teeth_b=18, module=0.5, pressure_angle_deg=25.0,
                    face_width=1.75, bore_a=3.12, bore_b=2.08, backlash=0.035,
                    wheel_back=3.85, pinion_hub=(7.85, 2.35),
                    flats=(1.08, 0.79), addendum_factor=1.0):
    """Build trial bevel solids with a common apex and +Z construction axes.

    Module and tooth thinning refer to each gear's large end. Face width
    is measured along the pitch cone. Flanks are interpolated on spherical
    involute points and ruled along rays from the apex. Short roots join
    the active flank below the base cone with radial extensions. The
    addendum factor allows blunt tooth tips while retaining the pitch cones.
    """
    if min(teeth_a, teeth_b) < 10 or not 0 < pressure_angle_deg < 40:
        raise ValueError("Use 10 or more teeth and a pressure angle between 0° and 40°.")
    if min(module, face_width, bore_a, bore_b) <= 0 or backlash < 0:
        raise ValueError("Gear dimensions must be positive and thinning nonnegative.")
    if not 0.5 <= addendum_factor <= 1.0:
        raise ValueError("Use an addendum factor between 0.5 and 1.0.")
    alpha = math.radians(pressure_angle_deg)
    a = cone_geometry(teeth_a, teeth_b, module, alpha, face_width, backlash, addendum_factor)
    b = cone_geometry(teeth_b, teeth_a, module, alpha, face_width, backlash, addendum_factor)
    if a.inner <= 0 or face_width > a.outer / 2:
        raise ValueError("Face width must fit within half the outside cone radius.")
    pinion, back_a = solid_gear(a, bore_a, flats[0], pinion_hub=pinion_hub, core_depth=1.60)
    wheel, back_b = solid_gear(b, bore_b, flats[1], back_plane=wheel_back)
    return BevelPair(pinion, wheel, a, b, back_a, back_b)


def tip_width(cone, cone_distance):
    """Tip chord along the selected sphere before any heel relief."""
    angle, azimuth = spherical_outline(cone, roll_parameter(cone, cone.tip))
    return 2.0 * cone_distance * math.sin(angle) * math.sin(azimuth)


def theoretical_contact_ratio(pair):
    """Spherical line-of-action estimate before heel trimming and end-float."""
    pinion, wheel = pair.pinion_cone, pair.wheel_cone
    working_arc = sum(
        (roll_parameter(c, c.tip) - roll_parameter(c, c.pitch)) * math.sin(c.base)
        for c in (pinion, wheel)
    )
    base_pitch_arc = math.tau * math.sin(pinion.base) / pinion.teeth
    return working_arc / base_pitch_arc


class BevelGearProxy:
    """Editable FreeCAD feature for a single member of the bevel pair."""

    def execute(self, obj):
        cone = cone_geometry(obj.Teeth, obj.MatingTeeth, obj.Module.Value,
                             math.radians(obj.PressureAngle.Value), obj.FaceWidth.Value,
                             obj.ToothThinning.Value, obj.AddendumFactor)
        hub = (obj.HubEnd.Value, obj.HubRadius.Value) if obj.HubRadius.Value else None
        placement = obj.Placement
        obj.Shape, _ = solid_gear(
            cone, obj.BoreDiameter.Value, obj.FlatOffset.Value,
            obj.BackPlane.Value or None, hub, obj.CoreDepth.Value,
        )
        obj.Placement = placement

    def dumps(self):
        return None

    def loads(self, _state):
        return None


def create_bevel_feature(document, name, *, teeth, mating_teeth, module=0.5,
                         pressure_angle_deg=20.0, face_width=1.75,
                         tooth_thinning=0.035, addendum_factor=0.75,
                         bore_diameter=2.08, flat_offset=0.79, back_plane=3.85,
                         hub_end=0.0, hub_radius=0.0, core_depth=1.35,
                         placement=None):
    """Create a retained-shape, editable individual gear in a FreeCAD document."""
    obj = document.addObject("Part::FeaturePython", name)
    for kind, prop, value in (
        ("Integer", "Teeth", teeth),
        ("Integer", "MatingTeeth", mating_teeth),
        ("Length", "Module", module),
        ("Angle", "PressureAngle", pressure_angle_deg),
        ("Length", "FaceWidth", face_width),
        ("Length", "ToothThinning", tooth_thinning),
        ("Float", "AddendumFactor", addendum_factor),
        ("Length", "BoreDiameter", bore_diameter),
        ("Length", "FlatOffset", flat_offset),
        ("Length", "BackPlane", back_plane),
        ("Length", "HubEnd", hub_end),
        ("Length", "HubRadius", hub_radius),
        ("Length", "CoreDepth", core_depth),
    ):
        obj.addProperty("App::Property" + kind, prop, "Bevel gear")
        setattr(obj, prop, value)
    obj.Proxy = BevelGearProxy()
    obj.Proxy.execute(obj)
    if placement is not None:
        obj.Placement = placement
    return obj


def on_print_bed(shape):
    """Lay the back face down. Preserve the +Z construction master."""
    upright = shape.copy()
    upright.rotate(ORIGIN, X, 180)
    bounds = upright.BoundBox
    upright.translate(V(-bounds.XMin + 0.5, -bounds.YMin + 0.5, -bounds.ZMin))
    return upright
