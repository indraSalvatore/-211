"""Regression checks for the unedited reconstruction."""

import base64
import json
import shutil
import subprocess
from collections import Counter

import ifcopenshell as ifc
import ifcopenshell.geom as geom
import numpy as np

from recover import BASE, ROOT, gltf

dest = ROOT / "build"


def triangles(folder):
    g, buf = gltf((folder / "model.glb").read_bytes())

    def read(index):
        a = g["accessors"][index]
        view = g["bufferViews"][a["bufferView"]]
        fmt = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
        n = 3 if a["type"] == "VEC3" else 1
        return np.frombuffer(
            buf, fmt, n * a["count"], view.get("byteOffset", 0) + a.get("byteOffset", 0)
        )

    result = {}
    for mesh in g["meshes"]:
        (p,) = mesh["primitives"]
        v = read(p["attributes"]["POSITION"]).reshape(-1, 3)
        if "indices" in p:
            v = v[read(p["indices"])]
        result[mesh["name"]] = Counter(
            min(tuple(map(tuple, np.roll(t, k, axis=0))) for k in range(3))
            for t in v.reshape(-1, 3, 3)
        )
    return result


def shapes(folder):
    model = ifc.open(str(folder / "model.ifc"))
    settings = geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    result = {}
    for obj in model.by_type("IfcProduct"):
        if obj.Representation:
            shape = geom.create_shape(settings, obj)
            result[obj.GlobalId] = (shape.geometry.verts, shape.geometry.faces)
    return result


def check_html():
    from playwright.sync_api import sync_playwright

    html = (dest / "viewer.html").read_text()
    payload, _ = json.JSONDecoder().raw_decode(html.split("window.apartment=")[1])
    assert base64.b64decode(payload["glb"]) == (dest / "model.glb").read_bytes()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=shutil.which("chromium"),
            args=["--enable-unsafe-swiftshader"],
        )
        page = browser.new_page()
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on(
            "console", lambda m: errors.append(m.text) if m.type == "error" else None
        )
        page.route(
            "**/*",
            lambda r: (
                r.fulfill(body=html, content_type="text/html")
                if r.request.url == "http://localhost/viewer.html"
                else r.abort()
            ),
        )
        page.goto("http://localhost/viewer.html")
        page.locator("button.row").nth(6).wait_for(state="attached")
        for mode in ("walk", "orbit"):
            page.click("#" + mode)
            page.wait_for_selector("#" + mode + ".on")
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    a, b = triangles(BASE / "base_211"), triangles(dest)
    print("GLB differences", [k for k in a if a[k] != b.get(k)])
    assert a == b
    a, b = shapes(BASE), shapes(dest)
    assert a == b and len(a) == 53
    print("IFC OK", len(a))
    check_html()
    print("Viewer OK")
    subprocess.run(
        [
            "blender",
            "-b",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "-P",
            str(ROOT / "check_blender.py"),
        ],
        check=True,
    )
