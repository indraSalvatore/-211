"""Compare triangles in world space, independently of vertex and triangle order."""

from pathlib import Path

import bpy
import numpy as np

root = Path(__file__).resolve().parent


def read(folder, ext):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = str(root / folder / ("model." + ext))
    if ext == "obj":
        bpy.ops.wm.obj_import(filepath=path, forward_axis="Y", up_axis="Z")
    elif ext == "glb":
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == "blend":
        bpy.ops.wm.open_mainfile(filepath=str(root / folder / "apartment.blend"))
    else:
        bpy.ops.import_scene.fbx(filepath=path)
    result = {}
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        verts = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        result[o.name] = verts[[tuple(t.vertices) for t in o.data.loop_triangles]]
    return result


def compare(ref, other):
    assert ref.keys() == other.keys(), ref.keys() ^ other.keys()
    worst = 0.0
    for key, a in ref.items():
        b = other[key]
        assert a.shape == b.shape, key
        unused = np.ones(len(b), bool)
        centers = b.mean(axis=1)
        for t in a:
            ids = np.where(unused & (abs(centers - t.mean(axis=0)).max(axis=1) < 1e-5))[
                0
            ]
            assert len(ids), (key, t)
            distances = np.stack(
                [
                    np.linalg.norm(np.roll(b[ids], k, axis=1) - t, axis=2).max(axis=1)
                    for k in range(3)
                ]
            ).min(axis=0)
            unused[ids[distances.argmin()]] = False
            worst = max(worst, distances.min())
    assert worst < 1e-5, worst
    return worst


ref = read("output", "obj")
for directory, formats in [
    ("output", ["glb", "fbx"]),
    ("build", ["obj", "glb", "fbx", "blend"]),
]:
    for fmt in formats:
        other = read(directory, fmt)
        print(
            "CHECK",
            directory,
            fmt,
            len(other),
            sum(map(len, other.values())),
            compare(ref, other),
        )
