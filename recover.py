"""One-time extraction of editable prisms from the frozen 211 package."""

import json
import struct
from pathlib import Path

import ifcopenshell

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "output"
SRC = ROOT / "source"


def gltf(data):
    size = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20 : 20 + size]), data[28 + size :]


def meshes(path):
    vertices = []
    objects = {}
    for line in path.read_text().splitlines():
        key, *args = line.split() or [""]
        if key == "o":
            name = args[0]
            faces = objects[name] = []
        elif key == "v":
            vertices.append(list(map(float, args)))
        elif key == "f":
            faces.append([int(i) - 1 for i in args])
    return vertices, objects


def prisms(vertices, faces):
    # OBJ uses independent indices even where neighbouring solids touch.
    groups = {}
    for face in faces:
        group = set(face)
        for i in face:
            group.update(groups.get(i, ()))
        for i in group:
            groups[i] = group
    for ids in sorted({tuple(sorted(g)) for g in groups.values()}):
        points = [vertices[i] for i in ids]
        n = len(points) // 2
        xy = [p[:2] for p in points[:n]]
        z = [points[0][2], points[n][2]]
        assert points == [q + [h] for h in z for q in xy]
        yield (
            dict(xy=xy, z=z),
            [[ids.index(i) for i in f] for f in faces if f[0] in ids],
        )


def extract():
    g, _ = gltf((BASE / "base_211" / "model.glb").read_bytes())
    extras = {n["name"]: n["extras"] for n in g["nodes"] if "mesh" in n}
    vertices, objects = meshes(BASE / "model.obj")
    layers = {}
    topology = {}
    for name, faces in objects.items():
        category, key, material = name.split("__")
        parts, topology[name] = zip(*prisms(vertices, faces))
        obj = layers.setdefault(category, {}).setdefault(key, {})
        obj[material] = list(parts)
    layers["Furniture"] = {}
    rooms = {k.split("__")[1]: v for k, v in extras.items() if v["category"] == "Rooms"}
    model = ifcopenshell.open(str(BASE / "model.ifc"))
    openings = {}
    for o in model.by_type("IfcOpeningElement"):
        (item,) = o.Representation.Representations[0].Items
        z = item.Position.Location.Coordinates[2]
        openings[o.Name] = dict(
            xy=[list(p.Coordinates) for p in item.SweptArea.OuterCurve.Points[:-1]],
            z=[z, z + item.Depth],
        )
    return dict(
        **layers,
        materials={m["name"]: m for m in g["materials"]},
        room_info=rooms,
        ifc_openings=openings,
    ), topology


if __name__ == "__main__":
    data, _ = extract()
    SRC.mkdir(exist_ok=True)
    for name, content in data.items():
        with (SRC / (name + ".json")).open("x") as out:
            json.dump(content, out, ensure_ascii=False, indent=2)
            out.write("\n")
