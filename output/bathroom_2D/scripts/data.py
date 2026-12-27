from pathlib import Path
import math, json, os
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union

os.chdir(Path(__file__).resolve().parents[1])


def save(name, v):
    Path(name).write_text(json.dumps(v, ensure_ascii=False, indent=2))


C = [
    [0, 0],
    [2340, 0],
    [2340, 2290],
    [590, 2290],
    [590, 1510],
    [610.090222, 1392.331951],
    [0, 600],
]
H = 2570
A = "задано"
P = "предварительно"
M = "модель"
O = {}


def obj(key, name, x, y, w, d, z, h, r=0, st=A, sz=P):
    O[key] = dict(
        name=name,
        xy=[x, y],
        size=[w, d, h],
        z=z,
        angle=r,
        status=dict(xy=P, size_xy=st, z=P, height=sz, angle=A),
    )


obj("bath", "Ванна", 740, 0, 1600, 700, 0, 600)
obj("niche", "Ниша", 50, 0, 640, 610, 0, H, sz=A)
obj("washer", "Стиральная машина", 70, 60, 600, 550, 0, 850, sz=A)
obj("dryer", "Сушильная машина", 70, 60, 600, 550, 890, 850, sz=A)
obj("screen", "Защитная перегородка", 690, 0, 50, 700, 0, H, sz=A)
obj("filler", "Добор", 0, 0, 50, 600, 0, H, sz=P)
obj("ward", "Бельевой шкаф", 590, 1530, 350, 740, 0, H, -90, sz=A)
obj("wc", "Унитаз", 1570, 1714, 520, 352, 180, 255, 90)
obj("box", "Технический короб", 2090, 1420, 250, 870, 0, H, 90, sz=A)
obj("frame", "Рама", 2150, 1640, 190, 500, 0, 1120, 90)
obj("basin", "Тумба и раковина", 1970, 795, 370, 550, 300, 575, 90)
obj("mirror", "Зеркало с подсветкой", 2310, 795, 30, 550, 1010, 900, 90, P)
obj("upper", "Хранение над рамой", 2090, 1640, 250, 650, 1200, 1370, 90, P)
obj("glass", "Экран брызгозащиты", 1640, 688, 700, 12, 600, 1500, 0, P)
obj("tray", "Полка сушилки", 50, 0, 640, 610, 850, 40, 0, P)
door = [[53.018704, 668.856066], [480.402481, 1223.904828]]
sweeps = {
    "Вход": [*door[1], 700, -127.6, -217.6],
    "СМ и сушка": [590, 610, 440, 180, 90],
    "Шкаф низ": [940, 1530, 370, 90, 0],
    "Шкаф верх": [940, 2270, 370, -90, 0],
}


def arc(e):
    x, y, r, a, b = e
    return [
        (
            x + r * math.cos(math.radians(a + (b - a) * t / 90)),
            y + r * math.sin(math.radians(a + (b - a) * t / 90)),
        )
        for t in range(91)
    ]


length = lambda a: sum(math.dist(x, y) for x, y in zip(a, a[1:]))
pipes = []


def pipe(name, dn, pts):
    l = length(pts)
    i = 20 if dn == 110 else 30
    pipes.append(
        dict(
            name=name,
            dn=dn,
            xy=pts,
            L=round(l, 2),
            slope=i,
            drop=round(l * i / 1000, 2),
        )
    )


S = (2215, 1525)
J = (2270, 350)
pipe("СМ + СШ → А", 50, [(640, 110), (2270, 110), J])
pipe("Ванна → А", 50, [(2170, 350), J])
pipe("А → Б", 50, [J, (2270, 1070)])
pipe("Раковина → Б", 50, [(2130, 1070), (2270, 1070)])
pipe("Б → стояк", 50, [(2270, 1070), (2270, 1525), S])
pipe("Унитаз → стояк", 110, [(2090, 1890), (2215, 1890), S])
water = []
for name, pt, z, hot in [
    ("Ванна", (2340, 350), 800, 1),
    ("Раковина", (2340, 1070), 550, 1),
    ("Бачок", (2220, 1890), 1050, 0),
    ("Гиг. душ", (1800, 2290), 750, 1),
    ("СМ", (650, 160), 650, 0),
]:
    route = (
        [(2150, 1530), (2150, pt[1]), pt]
        if name != "СМ"
        else [(2150, 1530), (2150, 160), pt]
    )
    water.append(
        dict(
            name=name,
            xy=route,
            z=z,
            hot=bool(hot),
            outside_mm=16,
            L_plan=round(length(route)),
            L_with_rise=round(length(route) + abs(1000 - z)),
        )
    )
E = {
    "Основной свет": [1320, 1160, H],
    "Подсветка": [2310, 1070, 1910],
    "Свет у входа": [790, 930, H],
    "Датчики": [[390, 45, 0], [2120, 620, 0], [2190, 1460, 0], [2170, 980, 0]],
    "Розетки": None,
    "Вытяжка": None,
}
zones = [
    [1670, 795, 300, 550],
    [940, 1550, 300, 330],
    [940, 1920, 300, 330],
    [70, 610, 600, 550],
    [1550, 700, 400, 400],
    [1640, 1420, 450, 220],
]
D = dict(
    units="мм, градусы",
    origin_model_m=[7.5, 0.64, 0],
    axes="X вправо, Y вверх по плану, Z от чистого пола. xy — минимум габарита, size — по XYZ в мире. angle — поворот фронта от +Y против часовой стрелки, повторно не вращать габарит.",
    contour=C,
    area=Polygon(C).area / 1e6,
    height=H,
    edges=[math.dist(a, b) for a, b in zip(C, C[1:] + C[:1])],
    objects=O,
    door=dict(
        jambs=door, nominal=[700, 2050], leaf_model=610, opening="наружу", hinge=door[1]
    ),
    sweeps_xy_radius_angles=sweeps,
    access_xywh=dict(
        zip(
            [
                "ящики",
                "корзина 1",
                "корзина 2",
                "выкат машины",
                "сифон",
                "ревизия стояка",
            ],
            zones,
        )
    ),
    shelves={"ward": [0, 1000, 1400, 1800, 2200, H], "upper": [0, 1200, 1900, H]},
    water=water,
    water_manifold_z=1000,
    drain=pipes,
    riser=S,
    riser_invert=None,
    electrical=E,
    status={
        "контур, рёбра, косяки, полотно": M,
        "высота, номинал проёма, зоны полок, ось чаши 400": A,
        "все остальные значения без индивидуального статуса, привязки, углы открывания, инженерия": P,
        "натурное подтверждение": False,
    },
    seating_z=435,
    shower_z=[800, 1150, 2150],
    shelf_depth=190,
)

D["cabinet_swing"] = {
    "front_above_frame": [2090, 2290, 650, -90, -180],
    "service": [2090, 1420, 220, 90, 180],
}
D["access_z"] = {
    "корзины": [65, 1000],
    "ящики": [300, 800],
    "стояк": [270, 1870],
    "сифон": [60, 460],
    "шкаф над рамой": [1200, 2570],
}
D["cabinet_details"] = {
    "plinth": 65,
    "top_filler": 35,
    "panel": 18,
    "back": 8,
    "basket_xy": [300, 310],
    "hinges": "по краям, без выступания в свет",
    "upper_shelf_z": [1550, 2235],
    "service_width": 220,
}
D["drain_z"] = {"лотки": None, "раковина_ось": 500, "СМ_шланг": "по паспорту"}
D["door"]["leaf_model_xy"] = [
    [431.915951, 1203.142528],
    [397.670625, 1227.458318],
    [44.51273, 730.08572],
    [78.758056, 705.76993],
]
D["door"]["leaf_z"] = [12, 2005]
D["status"]["листовая геометрия двери и z полотна"] = M
D["status"]["радиусы, изготовление мебели и подключения"] = P
D["objects"]["box"]["axis_from_top"] = 400

D["access_notes"] = {
    "сифон": "рабочее место сбоку. Зона непосредственно напротив люка перекрыта тумбой",
    "выкат машины": "пересечение с косяком 17,727, требуется проверка шаблоном",
}
D["bath_hatch"] = {"x": [1850, 2250], "y": 700, "z": [60, 460], "status": P}
D["electrical"]["prohibited_until_review"] = ["СМ", "СШ", "розетка у раковины"]
D["electrical"]["screening_distance"] = 600
D["water_entry"] = {"status": P, "wall": "правая", "xyz": None}
D["fixtures"] = {
    "гигиенический душ": [1800, 2290, 750],
    "смеситель ванны": [2340, 350, 800],
    "ручной душ": [2340, 350, 1150],
    "верхний душ": [2000, 350, 2150],
    "слив": [2170, 350, None],
    "перелив": [2340, 350, None],
    "клавиша": [2090, 1890, 945],
    "сифон тумбы": [2130, 1070, 500],
}
save("bathroom_parameters.json", D)
