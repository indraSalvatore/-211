"""Check the frozen bathroom scene and the new standalone export."""
import base64
import json
import struct
from pathlib import Path

root = Path(__file__).resolve().parent / "output"

def load(folder):
    data = (folder / "model.glb").read_bytes()
    html = (folder / "viewer.html").read_text()
    model, _ = json.JSONDecoder().raw_decode(html.split("window.apartment=", 1)[1])
    assert base64.b64decode(model["glb"]) == data
    size = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20+size]), data[28+size:]

before, raw = load(root / "bathroom_3D")
after, combined = load(root)
assert combined.startswith(raw)
for key in ("meshes", "materials", "accessors", "bufferViews"):
    assert after[key][:len(before[key])] == before[key]
assert after["nodes"][1:len(before["nodes"])] == before["nodes"][1:]
assert after["nodes"][0]["children"][:-1] == before["nodes"][0]["children"]
items = {n.get("extras", {}).get("item") for n in after["nodes"][len(before["nodes"]):]}
assert {"FoldA", "FoldB", "Filter", "Fridge", "Dining", "Boiler", "Sink", "Oven", "Microwave", "Hood", "Divider"} <= items
print(len(before["meshes"]), "preserved,", len(after["meshes"])-len(before["meshes"]), "added")
