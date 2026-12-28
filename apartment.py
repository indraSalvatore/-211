"""Rebuild apartment 211 from editable Z-up prisms, in metres."""

import base64
import json
import re
import struct
import subprocess

import mapbox_earcut
import numpy as np

import export_ifc
from recover import BASE, ROOT, SRC, extract, gltf

BUILD = ROOT / "build"
LAYERS = (
    "Walls_Exterior",
    "Walls_Interior",
    "Doors",
    "Windows",
    "Balcony",
    "Floor",
    "Ceiling",
    "Rooms",
    "Furniture",
)


def area(xy):
    return sum(x * v - u * y for (x, y), (u, v) in zip(xy, xy[1:] + xy[:1])) / 2


def triangulate(xy):
    if area(xy) <= 0:
        raise ValueError("Expected counterclockwise polygon")
    n = len(xy)
    cap = mapbox_earcut.triangulate_float64(
        np.array(xy, float), np.array([n], "uint32")
    ).reshape(-1, 3)
    if len(cap) != n - 2:
        raise ValueError(f"Check outline {xy}")
    faces = cap[:, ::-1].tolist() + (cap + n).tolist()
    for i in range(n):
        j = (i + 1) % n
        faces.extend([[i, j, j + n], [i, j + n, i + n]])
    return faces


def make_meshes(data, original, topology):
    for layer in LAYERS:
        for key, groups in data[layer].items():
            for mat, parts in groups.items():
                name = "__".join([layer, key, mat])
                if (
                    not re.fullmatch(r"[A-Za-z0-9_]+", name)
                    or mat not in data["materials"]
                ):
                    raise ValueError(name)
                old = original[layer].get(key, {}).get(mat, [])
                vertices, faces = [], []
                for i, part in enumerate(parts):
                    xy, z = part["xy"], part["z"]
                    if not (
                        z[0] < z[1] and np.isfinite(xy).all() and np.isfinite(z).all()
                    ):
                        raise ValueError(name)
                    if i < len(old) and xy == old[i]["xy"]:
                        triangles = topology[name][i]
                    else:
                        triangles = triangulate(xy)
                    faces.extend([[len(vertices) + v for v in f] for f in triangles])
                    vertices.extend([x, y, h] for h in z for x, y in xy)
                extras = (
                    data["room_info"][key] if layer == "Rooms" else dict(category=layer)
                )
                yield (
                    name,
                    mat,
                    extras,
                    np.array(vertices, float),
                    np.array(faces, int),
                    parts,
                )


def color(m):
    r, g, b, a = m["pbrMetallicRoughness"]["baseColorFactor"]
    return [
        1.055 * x ** (1 / 2.4) - 0.055 if x > 0.0031308 else 12.92 * x
        for x in (r, g, b)
    ], a


def export_obj(meshes, materials):
    with (BUILD / "model.mtl").open("w") as out:
        for name, m in materials.items():
            rgb, alpha = color(m)
            print("newmtl", name, file=out)
            print("Kd", *rgb, file=out)
            print("d", alpha, file=out)
            print("Ns 25\nillum 2\n", file=out)
    with (BUILD / "model.obj").open("w") as out:
        print("mtllib model.mtl\ns off", file=out)
        offset = 1
        for name, mat, info, vertices, faces, parts in meshes:
            print("o", name, file=out)
            print("g", info["category"], file=out)
            print("usemtl", mat, file=out)
            for p in vertices:
                print("v", *p, file=out)
            for f in faces:
                print("f", *(f + offset), file=out)
            offset += len(vertices)


def reference_positions():
    # OBJ rounds decimal coordinates. Keep the original float32 sample at
    # matching vertices so even values on a rounding boundary survive.
    g, buf = gltf((BASE / "base_211" / "model.glb").read_bytes())
    for mesh in g["meshes"]:
        attr = mesh["primitives"][0]["attributes"]["POSITION"]
        acc = g["accessors"][attr]
        offset = g["bufferViews"][acc["bufferView"]]["byteOffset"]
        yield (
            mesh["name"],
            np.frombuffer(buf, "<f4", 3 * acc["count"], offset).reshape(-1, 3),
        )


def export_glb(meshes, materials, original):
    reference = dict(reference_positions())
    root = dict(name="Apartment_211", rotation=[-(2**-0.5), 0, 0, 2**-0.5], children=[])
    g = dict(
        asset=dict(version="2.0"),
        scene=0,
        scenes=[dict(nodes=[0])],
        nodes=[root],
        meshes=[],
        materials=list(materials.values()),
        accessors=[],
        bufferViews=[],
    )
    buf = bytearray()
    parents = {}

    def add(arr):
        a = np.asarray(arr, dtype="<f4")
        index = len(g["accessors"])
        g["bufferViews"].append(
            dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=34962)
        )
        g["accessors"].append(
            dict(
                bufferView=index,
                componentType=5126,
                count=len(a),
                type="VEC3",
                min=a.min(0).tolist(),
                max=a.max(0).tolist(),
            )
        )
        buf.extend(a.tobytes())
        return index

    for name, mat, info, vertices, faces, parts in meshes:
        layer = info["category"]
        if layer not in parents:
            root["children"].append(len(g["nodes"]))
            parents[layer] = dict(name=layer, children=[])
            g["nodes"].append(parents[layer])
        parents[layer]["children"].append(len(g["nodes"]))
        g["nodes"].append(dict(name=name, mesh=len(g["meshes"]), extras=info))
        category, key, _ = name.split("__")
        if original[category].get(key, {}).get(mat) == parts:
            points = reference[name]
            vertices = vertices.copy()
            for j, v in enumerate(vertices):
                dist = np.abs(points - v).max(axis=1)
                if dist.min() > 1e-6:
                    raise ValueError(name)
                vertices[j] = points[dist.argmin()]
        t = vertices[faces]
        normal = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        lengths = np.linalg.norm(normal, axis=1)
        if not np.all(lengths > 0):
            raise ValueError(f"Degenerate face in {name}")
        attrs = dict(
            POSITION=add(t.reshape(-1, 3)),
            NORMAL=add(np.repeat(normal / lengths[:, None], 3, 0)),
        )
        g["meshes"].append(
            dict(
                name=name,
                primitives=[
                    dict(attributes=attrs, material=list(materials).index(mat))
                ],
            )
        )
    g["buffers"] = [dict(byteLength=len(buf))]
    header = json.dumps(g, allow_nan=False).encode()
    header += b" " * (-len(header) % 4)
    result = struct.pack(
        "<4sIII4s", b"glTF", 2, 28 + len(header) + len(buf), len(header), b"JSON"
    )
    result += header + struct.pack("<I4s", len(buf), b"BIN\0") + buf
    (BUILD / "model.glb").write_bytes(result)
    return result


def viewer(glb, meshes):
    html = (BASE / "base_211" / "viewer.html").read_text()
    sections = [
        [name, *p["z"], p["xy"]]
        for name, _, info, _, _, parts in meshes
        if info["category"] in LAYERS[:5]
        for p in parts
    ]
    for key in ("apartment", "sections"):
        pos = html.index("window." + key + "=") + len(key) + 8
        value, end = json.JSONDecoder().raw_decode(html, pos)
        if key == "apartment":
            value["glb"] = base64.b64encode(glb).decode()
        else:
            value = sections
        html = html[:pos] + json.dumps(value).replace("</", "<\\/") + html[end:]
    if any(m[2]["category"] == "Furniture" for m in meshes):
        anchor = ',"Balcony"]],rc={}'
        assert html.count(anchor) == 1
        html = html.replace(anchor, ',"Balcony"],["Мебель","Furniture"]],rc={}')
    (BUILD / "viewer.html").write_text(html)


def build():
    original, topology = extract()
    data = {key: json.loads((SRC / (key + ".json")).read_text()) for key in original}
    BUILD.mkdir(exist_ok=True)
    for key, groups in data["Rooms"].items():
        if groups != original["Rooms"][key]:
            data["room_info"][key]["net_m2"] = sum(
                area(p["xy"]) for parts in groups.values() for p in parts
            )
    meshes = list(make_meshes(data, original, topology))
    export_obj(meshes, data["materials"])
    viewer(export_glb(meshes, data["materials"], original), meshes)
    export_ifc.export(
        BASE / "model.ifc", BUILD / "model.ifc", data, original, LAYERS, color
    )
    subprocess.run(
        [
            "blender",
            "-b",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "-P",
            str(ROOT / "blender_export.py"),
        ],
        check=True,
    )
    return data, original


if __name__ == "__main__":
    build()
