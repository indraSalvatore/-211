from data import *
from PIL import Image
import zipfile, hashlib
from itertools import combinations
import fitz
from xml.etree import ElementTree as ET


def footprints():
    for key, o in O.items():
        x, y = o["xy"]
        w, d, h = o["size"]
        assert 0 <= o["z"] < o["z"] + h <= H
        yield key, box(x, y, x + w, y + d)


rects = dict(footprints())
room = Polygon(C)
assert room.is_valid and round(room.area / 1e6, 2) == 4.59
src = Path("sources/reference.json")
if Path("../../source/Rooms.json").exists():

    def read(name):
        return json.loads(Path("../../source/" + name + ".json").read_text())

    rooms = read("Rooms")
    polygons = [rooms["Space_0" + k]["Zone"][0]["xy"] for k in ["5", "6"]] + [
        read("Floor")["Bathroom_Infill"]["Cool"][0]["xy"]
    ]
    save(
        src,
        {
            "polygons_model_m": polygons,
            "door_ifc": read("ifc_openings")["Opening_01_06"],
            "wall": read("Walls_Interior")["01_06"],
            "trim": read("Doors")["01_06"]["Trim"],
            "source_commit": "d295b2c",
        },
    )
ref = json.loads(src.read_text())
actual = unary_union(
    [
        Polygon([(x * 1000 - 7500, y * 1000 - 640) for x, y in a])
        for a in ref["polygons_model_m"]
    ]
)
diff = actual.symmetric_difference(room).area
assert diff < 0.001
assert (
    abs(length(ref["door_ifc"]["xy"][:1] + ref["door_ifc"]["xy"][-1:]) * 1000 - 700)
    < 0.001
)
assert all(room.covers(v) for v in rects.values())
nested = {
    "niche": ["washer", "dryer", "tray"],
    "box": ["frame", "upper"],
    "bath": ["glass"],
}


def clash(a, b):
    if b in nested.get(a, []) or a in nested.get(b, []):
        return False
    lo = max(O[a]["z"], O[b]["z"])
    hi = min(O[x]["z"] + O[x]["size"][2] for x in (a, b))
    return hi > lo and rects[a].intersection(rects[b]).area > 0.001


assert not [(a, b) for a, b in combinations(rects, 2) if clash(a, b)]
assert sum(O[k]["size"][0] for k in ["filler", "niche", "screen", "bath"]) == 2340
assert rects["ward"].distance(rects["wc"]) == 630
assert rects["washer"].distance(rects["bath"]) == 70
assert (
    O["screen"]["size"][2] == O["ward"]["size"][2] == O["box"]["size"][2] == H == 2570
)
checks = {}


def test(name, shape, exempt):
    hits = [
        k
        for k, p in rects.items()
        if k not in exempt and p.intersection(shape).area > 0.001
    ]
    checks[name] = hits
    assert not hits, (name, hits)


for n, e in {**sweeps, **D["cabinet_swing"]}.items():
    sector = Polygon([e[:2]] + arc(e))
    test(n, sector, ["wc"] if n == "front_above_frame" else [])
    if n != "Вход":
        assert room.buffer(0.01).covers(sector)
for n, (x, y, w, d) in D["access_xywh"].items():
    z = box(x, y, x + w, y + d)
    if n == "выкат машины":
        trim = [
            Polygon([(x * 1000 - 7500, y * 1000 - 640) for x, y in a["xy"]])
            for a in ref["trim"][:2]
        ]
        assert z.intersection(trim[0]).area > 0
        checks["Косяк при прямом выкате"] = {
            "заход_мм": round(trim[0].bounds[2] - 70, 3),
            "суммарный_остаток_мм": round(690 - trim[0].bounds[2] - 600, 3),
        }
        assert all(
            not z.intersects(
                Polygon([(x * 1000 - 7500, y * 1000 - 640) for x, y in a["xy"]])
            )
            for a in ref["wall"]["Plaster"][:2]
        )
        assert not Polygon(
            [sweeps["СМ и сушка"][:2]] + arc(sweeps["СМ и сушка"])
        ).intersects(trim[0])
    else:
        assert room.covers(z)
    test(n, z, [])
direct = box(1850, 700, 2250, 1100)
assert direct.intersects(rects["basin"])
checks["зона перед люком"] = ["тумба через 95 мм, требуется доступ сбоку"]
for p in pipes:
    assert abs(p["drop"] - length(p["xy"]) * p["slope"] / 1000) < 0.01
assert [
    round(sum(pipes[t]["drop"] for t in j), 2)
    for j in [[0, 2, 4], [1, 2, 4], [3, 4], [5]]
] == [93, 39.9, 19.5, 9.8]
assert json.loads(Path("bathroom_parameters.json").read_text())["height"] == H
with Image.open("00_overview.png") as im:
    assert im.width >= 4000
    size = im.size
    im.verify()
pdf = fitz.open("bathroom_project.pdf")
assert len(pdf) == 18 and all(
    abs(p.rect.width * 25.4 / 72 - 420) < 0.5
    and abs(p.rect.height * 25.4 / 72 - 297) < 0.5
    for p in pdf
)
for i in [5, 6, 7, 8, 9, 10, 11]:
    assert "2570" in pdf[i].get_text()
for i in [0, 1, 2, 3, 4, 12, 13, 14, 15]:
    f = Path("00_overview.svg" if i == 0 else f"drawings/{i:02}.svg")
    root = ET.parse(f).getroot()
    expected = [(292 + x / 3, 1150 - y / 3) for x, y in C + C[:1]]
    assert any(
        e.get("points") == " ".join(f"{x},{y}" for x, y in expected)
        for e in root.iter()
    )
save(
    "sources/checks.json",
    dict(
        area_m2=D["area"],
        symmetric_difference_mm2=diff,
        collision_list_by_motion=checks,
        stationary_collisions=0,
        wall_height=H,
        png=size,
        pdf_pages=len(pdf),
        limits="Только идеальные габариты, проверка проекций. Зона над чашей по Z свободна без человека. Место в коридоре, доступ к узлам внутри короба, фурнитура, коммуникации и электрозоны требуют проверки на месте.",
    ),
)
print("OK", size, checks)
