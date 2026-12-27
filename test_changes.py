"""Exercise edits only inside a temporary working copy."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import ifcopenshell as ifc
import ifcopenshell.geom

from recover import ROOT, gltf

with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    for folder in ("output", "source"):
        shutil.copytree(ROOT / folder, work / folder)
    for script in ROOT.glob("*.py"):
        shutil.copy(script, work)

    def edit(name, fn):
        path = work / "source" / (name + ".json")
        source = json.loads(path.read_text())
        fn(source)
        path.write_text(json.dumps(source))

    def move(groups):
        for parts in groups.values():
            for part in parts:
                for point in part["xy"]:
                    point[0] += 0.01

    edit(
        "Furniture",
        lambda d: d.update(
            Test={"Oak": [dict(xy=[[1, 1], [2, 1], [2, 2], [1, 2]], z=[0, 1])]}
        ),
    )
    edit("Walls_Interior", lambda d: move(d["01_02"]))
    edit("Doors", lambda d: move(d["01_02"]))
    edit("Rooms", lambda d: move(d["Space_02"]))
    edit(
        "materials",
        lambda d: d["Oak"]["pbrMetallicRoughness"].update(baseColorFactor=[1, 0, 0, 1]),
    )
    subprocess.run([sys.executable, "apartment.py"], check=True, cwd=work)
    subprocess.run(
        [sys.executable, "-c", "from verify import check_html; check_html()"],
        check=True,
        cwd=work,
    )
    model = ifc.open(str(work / "build/model.ifc"))
    for obj in model.by_type("IfcProduct"):
        if obj.Name in (
            "Furniture__Test",
            "Doors__01_02",
            "Rooms__Space_02",
            "Walls_Interior__01_02",
        ):
            shape = ifcopenshell.geom.create_shape(ifcopenshell.geom.settings(), obj)
            assert shape.geometry.faces
    assert len(model.by_type("IfcFurniture")) == 1
    scene, _ = gltf((work / "build/model.glb").read_bytes())
    assert len(scene["meshes"]) == 85
    print("Test copy OK")
