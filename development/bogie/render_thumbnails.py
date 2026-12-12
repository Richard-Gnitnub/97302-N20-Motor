"""Render README thumbnails from the saved R01 solids in the pinned FreeCAD runtime."""

import hashlib
from pathlib import Path

import FreeCAD as App
import numpy as np
from PIL import Image, ImageFilter, PngImagePlugin


DIRECTORY = Path(__file__).resolve().parent
MODEL = DIRECTORY / "Bogie_Assembly_R01.FCStd"
WIDTH, HEIGHT = 480, 248
BACKGROUND = (245, 246, 246)
FRONT = np.array([0.43, -0.75, 0.60])
LIGHT = np.array([0.06, -0.41, 0.91])
FRONT /= np.linalg.norm(FRONT)
LIGHT /= np.linalg.norm(LIGHT)
RIGHT = np.cross([0.0, 0.0, 1.0], FRONT)
RIGHT /= np.linalg.norm(RIGHT)
UP = np.cross(FRONT, RIGHT)
PROJECTION = np.column_stack((RIGHT, -UP, FRONT))

MODULES = (
    ("subframe", "BogieSubframe", (68, 129, 143)),
    ("bolster", "BogieBolster", (68, 129, 143)),
    ("wheelsets", "CompleteWheelsets", (109, 126, 135)),
    ("drive", "DriveUnit", (68, 129, 143)),
    ("pickups", "PickupRouting", (190, 99, 41)),
)
COLOURS = {
    "AxleKeeper": (106, 145, 150),
    "ExactMotor": (123, 133, 140),
    "MotorBevel": (178, 127, 57),
    "AxleBevel": (196, 147, 70),
    "PickupRelocated": (178, 106, 41),
    "PickupFlex": (178, 78, 52),
    "PickupDCCLead": (131, 84, 143),
}


def solids(group):
    for member in group.Group:
        if member.TypeId == "App::Part":
            yield from solids(member)
        else:
            yield member


def mesh(part, base_colour):
    vertices, faces = part.Shape.tessellate(0.055)
    global_transform = part.getGlobalPlacement().multiply(part.Placement.inverse())
    points = np.array([tuple(global_transform.multVec(vertex)) for vertex in vertices])
    colour = COLOURS.get(part.Name, base_colour)
    if part.Name.startswith(("R02DriveACentreSlider", "DriveABearing")):
        colour = (171, 130, 70)
    triangles = points[np.array(faces)]
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    normals /= np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1e-12)
    shade = 0.66 + 0.36 * np.maximum(normals @ LIGHT, 0)
    colours = np.minimum(np.asarray(colour) * shade[:, None], 255).astype(np.uint8)
    return points @ PROJECTION, np.array(faces), colours


def draw_triangle(image, depth, triangle, colour):
    first, second, third = triangle
    x0 = max(0, int(np.floor(triangle[:, 0].min())))
    x1 = min(WIDTH, int(np.ceil(triangle[:, 0].max())) + 1)
    y0 = max(0, int(np.floor(triangle[:, 1].min())))
    y1 = min(HEIGHT, int(np.ceil(triangle[:, 1].max())) + 1)
    ab, ac = second - first, third - first
    area = ab[0] * ac[1] - ab[1] * ac[0]
    if abs(area) < 1e-8 or x0 >= x1 or y0 >= y1:
        return

    x = np.arange(x0, x1)[None, :] + 0.5 - first[0]
    y = np.arange(y0, y1)[:, None] + 0.5 - first[1]
    u = (x * ac[1] - y * ac[0]) / area
    v = (y * ab[0] - x * ab[1]) / area
    z = first[2] + u * ab[2] + v * ac[2]
    region = depth[y0:y1, x0:x1]
    visible = (u >= -1e-8) & (v >= -1e-8) & (u + v <= 1 + 1e-8) & (z > region)
    region[visible] = z[visible]
    image[y0:y1, x0:x1][visible] = colour


def draw_meshes(meshes, centre, scale):
    canvas = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    depth = np.full((HEIGHT, WIDTH), -np.inf)
    for points, triangles, colours in meshes:
        vertices = points.copy()
        vertices[:, :2] = (points[:, :2] - centre) * scale + (WIDTH / 2, HEIGHT / 2 - 3)
        for triangle, colour in zip(vertices[triangles], colours, strict=True):
            draw_triangle(canvas, depth, triangle, colour)
    mask = Image.fromarray(np.isfinite(depth).astype(np.uint8) * 255)
    return Image.fromarray(canvas), mask


def render(document, source_sha, filename, module_name, colour):
    parts = [mesh(part, colour) for part in solids(document.getObject(module_name))]
    context = []
    if module_name == "PickupRouting":
        context = [mesh(document.OpenCarrier, (133, 147, 152))]

    bounds = np.concatenate([points[:, :2] for points, _, _ in parts + context])
    minimum, maximum = bounds.min(axis=0), bounds.max(axis=0)
    centre = (minimum + maximum) / 2
    scale = min((WIDTH - 56) / (maximum[0] - minimum[0]), (HEIGHT - 40) / (maximum[1] - minimum[1]))
    base = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)

    if context:
        ghost, mask = draw_meshes(context, centre, scale)
        base.paste(ghost, mask=mask.point(lambda value: value // 5))

    foreground, mask = draw_meshes(parts, centre, scale)
    shadow = Image.new("L", mask.size)
    shadow.paste(mask, (1, 5))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6)).point(lambda value: value // 9)
    base.paste((44, 55, 58), mask=shadow)
    base.paste(foreground, mask=mask)
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("SourceModel", MODEL.name)
    metadata.add_text("SourceSHA256", source_sha)
    metadata.add_text("SourceModule", module_name)
    base.save(DIRECTORY / "views" / f"{filename}.png", optimize=True, pnginfo=metadata)
    thumbnail = base.resize((WIDTH // 2, HEIGHT // 2), Image.Resampling.LANCZOS)
    thumbnail.save(DIRECTORY / "thumbnails" / f"{filename}.png", optimize=True, pnginfo=metadata)


def main():
    (DIRECTORY / "thumbnails").mkdir(exist_ok=True)
    (DIRECTORY / "views").mkdir(exist_ok=True)
    with MODEL.open("rb") as stream:
        source_sha = hashlib.file_digest(stream, "sha256").hexdigest()
    document = App.openDocument(str(MODEL))
    try:
        for module in MODULES:
            render(document, source_sha, *module)
    finally:
        App.closeDocument(document.Name)


if __name__ == "__main__":
    main()
