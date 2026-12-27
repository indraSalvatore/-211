from data import *
from html import escape
import textwrap

K = "#213b48"
T = "#007c72"
B = "#e4f3f8"
F = "#fae6c6"
G = "#526d77"
R = "#cc5726"
V = "#9250a3"
W = "white"
L = "#c2d7d4"
U = "#2167ae"
N = "none"
Y = "#e1f4ee"
s = []


def add(a):
    s.append(a)


def txt(x, y, t, z=24, c=K, b=0, a="middle", rot=0, halo=0):
    add(
        f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{z}" fill="{c}" font-weight="{700 if b else 400}" transform="rotate({rot} {x} {y})" paint-order="stroke" stroke="{W if halo else N}" stroke-width="7">{escape(str(t))}</text>'
    )


def rect(x, y, w, h, f=W, c=N, r=0, d=0, l=2):
    add(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{c}" stroke-width="{l}" stroke-dasharray="{"9 6" if d else "none"}"/>'
    )


def line(p, c=K, l=2, d=0, f=N):
    add(
        f'<polyline points="{" ".join(f"{x},{y}" for x, y in p)}" fill="{f}" stroke="{c}" stroke-width="{l}" stroke-dasharray="{"9 6" if d else "none"}"/>'
    )


def ell(x, y, w, h, c=K, f=W, d=0, rot=0):
    add(
        f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" transform="rotate({rot} {x} {y})" fill="{f}" stroke="{c}" stroke-width="2.5" stroke-dasharray="{"8 5" if d else "none"}"/>'
    )


def dim(x, y, X, Y, t, z=23):
    line([(x, y), (X, Y)], T, 1.8)
    for i, j in [(x, y), (X, Y)]:
        line([(i - 6, j + 6), (i + 6, j - 6)], T)
    angle = math.degrees(math.atan2(Y - y, X - x))
    if angle > 90:
        angle -= 180
    if angle < -90:
        angle += 180
    if angle == 90:
        angle = -90
    txt(
        (x + X) / 2 + (7 if angle == -90 else 0),
        (y + Y) / 2 + (0 if angle == -90 else 7),
        t,
        z,
        T,
        1,
        rot=angle,
        halo=1,
    )


titles = [
    "Санузел 211   /   Колонна у входа и шкаф до потолка",
    "Планировка и контрольные размеры",
    "Контур, уступ и дверной проём",
    "Привязки мебели и оборудования",
    "Проходы и зоны открывания",
    "Развёртки стен по внутреннему контуру",
    "Ванна и душевой узел",
    "Колонна у входа",
    "Инсталляция и гигиенический душ",
    "Встроенный шкаф над инсталляцией",
    "Бельевой шкаф с двумя корзинами",
    "Тумба, раковина и зеркало",
    "Холодное и горячее водоснабжение",
    "Самотечная канализация",
    "Электропитание и защита",
    "Гидроизоляция и воздухообмен",
    "Спецификация и объёмы",
    "Контрольный лист прораба",
]


def start(i, scale="1:15", wide=False):
    s.clear()
    add(
        '<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 2100 1485" font-family="Liberation Sans,Arial,sans-serif" stroke-linejoin="round" stroke-linecap="round">'
    )
    rect(0, 0, 2100, 1485, "#edf4f2")
    txt(
        54,
        58,
        "КВАРТИРА 211    /    СОВМЕЩЁННЫЙ САНУЗЕЛ    /    4,59 м²     •     01D",
        25,
        T,
        1,
        "start",
    )
    txt(54, 133, titles[i], 53, K, 1, "start")
    txt(1860, 60, "А3   •   " + scale + "   •   мм", 24, G, 1, "end")
    rect(1900, 32, 144, 106, K, N, 20)
    txt(1972, 105, f"{i:02}", 58, W, 1)
    rect(40, 175, 2020 if wide else 1150, 1210, W, N, 26)
    if not wide:
        rect(1210, 175, 850, 1210, W, N, 26)
    txt(
        55,
        1445,
        "211    /    01D     •     Чистый пол ±0     •     Потолок +2570     •     Печать 100 %",
        23,
        G,
        1,
        "start",
    )
    txt(
        2040,
        1445,
        "ДЛЯ СОГЛАСОВАНИЯ    /    До монтажа проверить по месту",
        23,
        T,
        1,
        "end",
    )


def end(i):
    add("</svg>")
    Path("00_overview.svg" if not i else f"drawings/{i:02}.svg").write_text("".join(s))


def head(x, t):
    txt(x, 235, t, 32, K, 1, "start")


def notes(items, y=255, x=1255, width=57, step=34, size=25):
    for title, body in items:
        txt(x, y, title, 29, T, 1, "start")
        y += 43
        for p in body.split("|"):
            for row in textwrap.wrap(p, width, break_long_words=False):
                txt(x, y, row, size, K, 0, "start")
                y += step
        y += 25
        line([(x, y - 28), (2010, y - 28)], L, 1.4)
        y += 18
    if y > 1465:
        print("notes", items[0][0], y)


def xy(x, y):
    return 292 + x / 3, 1150 - y / 3


def path(p, *args):
    line([xy(*q) for q in p], *args)


def rr(x, y, w, h, *args):
    rect(*xy(x, y + h), w / 3, h / 3, *args)


def label(x, y, t, z=22, c=K, r=0):
    txt(*xy(x, y), t, z, c, 1, rot=r)


def md(x, y, X, Y, t, z=23):
    dim(*xy(x, y), *xy(X, Y), t, z)


def badge(x, y, t, c=T):
    a, b = xy(x, y)
    ell(a, b, 21, 21, c, W)
    txt(a, b + 7, t, 20, c, 1)


def arrow(a, b, c=T):
    path([a, b], c, 3)
    theta = math.atan2(b[1] - a[1], b[0] - a[0])
    path(
        [
            (b[0] - 36 * math.cos(theta - 0.44), b[1] - 36 * math.sin(theta - 0.44)),
            b,
            (b[0] - 36 * math.cos(theta + 0.44), b[1] - 36 * math.sin(theta + 0.44)),
        ],
        c,
        3,
    )


def outline():
    # Symbolic outer stroke with exact inner boundary
    outer = list(Polygon(C).buffer(72, join_style=2).exterior.coords)
    path(outer, K, 1, 0, K)
    path(C + C[:1], K, 2, 0, W)
    a, b = door
    path([a, b, (b[0] - 80, b[1] + 62), (a[0] - 80, a[1] + 62), a], W, 4, 0, W)
    p = arc(sweeps["Вход"])
    path(p, R, 2, 1)
    path([b, p[-1]], K, 7)
    label(-293, 1810, "Наружу", 22, G)


def dims(i):
    for x in [590, 2340]:
        path([(x, 2370), (x, 2500)], L)
    md(590, 2460, 2340, 2460, 1750)
    for y in [0, 2290]:
        path([(2420, y), (2550, y)], L)
    md(2500, 0, 2500, 2290, 2290)
    md(0, -360, 2340, -360, 2340)
    for x in [0, 2340]:
        path([(x, -80), (x, -400)], L)
    md(-170, 0, -170, 600, 600)
    md(365, 1510, 365, 2290, 780)
    md(0, 715, 427, 1270, 700, 21)
    if i == 2:
        md(760, 1190, 150, 398, 1000)
        path([(606, 1450), (1000, 1450)], G)
        label(1210, 1428, "119,37")
        for l, (x, y) in zip("АБВГДЕЖ", C):
            badge(
                x + (100 if x < 1500 else -100),
                y
                + (100 if y == 0 or l == "Д" else -100 if y == 2290 or l == "Е" else 0),
                l,
            )
    else:
        md(50, -180, 690, -180, 640)
        md(740, -180, 2340, -180, 1600)
        for x in [50, 690, 740]:
            path([(x, -85), (x, -226)], G, 1.4)


def furniture(i):
    quiet = i >= 12
    for key in [
        "bath",
        "niche",
        "screen",
        "filler",
        "ward",
        "wc",
        "box",
        "basin",
        "washer",
    ]:
        o = O[key]
        x, y = o["xy"]
        w, d, _ = o["size"]
        rr(
            x,
            y,
            w,
            d,
            (
                "#f4f8f8"
                if quiet
                else F
                if key in ["ward", "box"]
                else K
                if key == "screen"
                else B
                if key in ["wc", "bath", "basin"]
                else Y
            ),
            G if quiet else K,
            55 if key == "wc" else 5,
        )
    if quiet:
        return
    rr(805, 55, 1470, 590, "#f5fbfc", "#87afba", 62)
    for x, y, r in [(2170, 350, 18), (2270, 350, 7), (2150, 1070, 7)]:
        ell(*xy(x, y), r, r, K, W)
    path([(2330, 280), (2330, 440)], K, 7)
    path([(2330, 350), (2090, 270)], K, 6)
    path([(1640, 695), (2330, 695)], T, 5)
    rr(2005, 838, 290, 464, W, G, 21)
    path([(2330, 1070), (2220, 1070)], K, 6)
    rr(1620, 1760, 378, 260, W, G, 45)
    rr(2150, 1640, 190, 500, "#d4e2e4", G)
    badge(*S, "С", R)
    path([(1660, 2280), (1920, 2280)], T, 8)
    path([(1660, 2280), (1660, 2190), (1800, 2150), (1920, 2220), (1920, 2280)], T, 4)
    if i == 4:
        rr(*zones[4], N, T, 0, 1)
        rr(*zones[5], N, T, 0, 1)
        path([(1850, 700), (2250, 700)], R, 6)
    for r in [69, 53]:
        ell(*xy(370, 337), r, r, T, W)
    path([(150, 595), (590, 595)], T, 5)
    if i == 3:
        for j, p in enumerate(
            [
                (1450, 350),
                (370, 340),
                (780, 1910),
                (1830, 1900),
                (2200, 1880),
                (2150, 1070),
                (1480, 2160),
                (715, 780),
            ]
        ):
            badge(*p, f"{j + 1:02}")
        return
    label(1500, 318, "1600 × 700", 27)
    label(370, 316, "СМ + СШ", 19, T)
    label(788, 1900, "740 × 350", 22, K, -90)
    label(2246, 1890, "Geberit", 19, K, -90)
    label(1923, 1065, "550 × 370", 19, K, -90)
    if i == 1:
        label(1810, 1870, "520 × 352", 20)
    if i in (0, 4):
        for k, e in list(sweeps.items())[1:]:
            q = arc(e)
            path(q, R, 2, 1)
            path([e[:2], q[-1]], R, 2, 1)
        rr(*zones[0], N, R, 0, 1)
        label(442, 860, "R 440", 18, R)
        if i == 4:
            rr(*zones[3], N, G, 3, 1)
            ell(*xy(79, 691), 13, 13, R, N)
            path([(45, 685), (-180, 920), (-470, 920)], R, 2)
            label(-350, 960, "Косяк", 20, R)
            rr(*zones[1], N, R, 3, 1)
            rr(*zones[2], N, R, 3, 1)
        for y in [1760, 2020]:
            ell(*xy(1565, y), 72, 21, V, "#9650ae17", 1, 12 if y > 1900 else -12)
            ell(*xy(1320, y), 38, 14, V, "#9650ae17", 1)
        ell(*xy(1840, 1890), 72, 58, V, "#9650ae1c", 1)
        ell(*xy(1790, 1890), 40, 38, V, N, 1)
    md(940, 1610, 1570, 1610, 630)
    md(860, 700, 860, 1530, 830)
    md(1070, 2290, 1070, 1890, 400)
    if i == 0:
        md(1570, 1540, 2090, 1540, 520, 20)
        md(50, 90, 690, 90, 640, 18)
    if i == 1:
        md(590, 1430, 940, 1430, 350)
        md(1570, 1600, 2090, 1600, 520)
        md(50, 735, 690, 735, 640)
        md(1050, 1100, 1970, 1100, 920)


def plan(i):
    head(
        83,
        "План сверху     /     1:15"
        if i < 12
        else "Принципиальный план     /     1:15",
    )
    outline()
    if i != 2:
        furniture(i)
    if i < 12:
        dims(i)
    txt(
        80,
        1346,
        (
            "А → Б → В → Г → Д → Е → Ж     /     По внутренней грани"
            if i == 2
            else "50   +   640   +   50   +   1600   =   2340 мм"
            if i < 12
            else "Точки подключения условны. Проверить на объекте."
        ),
        24,
        K,
        1,
        "start",
    )


def front(kind, x, y, k, closed=False, detail=False):
    # local axes along elevation, Z up
    o = O[kind]
    w = o["size"][1 if kind in ("ward", "box", "basin") else 0]

    def r(a, z, b, h, f=F, c=K, rad=0, d=0):
        rect(x + a * k, y - (z + h) * k, b * k, h * k, f, c, rad, d)

    def l(p, c=K, n=2, d=0):
        line([(x + a * k, y - z * k) for a, z in p], c, n, d)

    def e(a, z, b, h, c=G, f=W, d=0):
        ell(x + a * k, y - z * k, b * k, h * k, c, f, d)

    def t(a, z, m, size=19):
        txt(x + a * k, y - z * k, m, size, K, 1)

    if kind in ["ward", "box", "niche", "basin", "bath"] and detail:
        dim(x, y - H * k - 35, x + w * k, y - H * k - 35, w)
        dim(x - 47, y, x - 47, y - H * k, H)
        line([(x - 15, y), (x + w * k + 15, y)], K, 4)
        line([(x, y - H * k), (x + w * k, y - H * k)], G, 2)
    if kind in ("ward", "box"):
        r(0, 0, w, H)
        levels = D["shelves"]["ward" if kind == "ward" else "upper"]
        if detail and not closed:
            for a, b in zip(levels, levels[1:]):
                dim(x + w * k + 44, y - a * k, x + w * k + 44, y - b * k, b - a, 21)
        if kind == "ward":
            if closed:
                for j in [0, 370]:
                    r(j, 65, 370, 2470)
                    l([(370, 65), (j * 2, 1300), (370, 2535)], G, 1, 1)
                    l([(340 + j * 60 / 370, 1030), (340 + j * 60 / 370, 1250)], K, 5)
            else:
                for j in [0, 370]:
                    r(j + 28, 85, 314, 855, Y, T, 7)
                    l([(j + 125, 875), (j + 235, 875)], T, 5)
                    if detail:
                        t(
                            j + 185,
                            445,
                            ("Взрослые" if not j else "Дети")
                            if k > 0.25
                            else ("Взр." if not j else "Дети"),
                            17,
                        )
                for n, (a, b) in enumerate(zip(levels[1:], levels[2:])):
                    r(18, a, 704, b - a - 18, "#fffaf1", G)
                    for j in range(2):
                        r(
                            68,
                            a + 30 + j * 105,
                            604,
                            90,
                            [B, Y, "#e1dded", "#edd6bd"][n],
                            G,
                            7,
                        )
            r(0, 2535, 740, 35, K)
        else:
            r(650, 0, 220, H, Y, G)
            r(0, 0, 650, 1200, "#edf2f2")
            if not closed:
                r(150, 0, 500, 1120, "#c3d7dc", K)
                r(190, 540, 420, 520, B, G, 8)
                for j in [0, 1]:
                    l([(715 + j * 80, 50), (715 + j * 80, 1750)], U if not j else R, 4)
                    e(715 + j * 80, 800 + j * 200, 30, 30)
            else:
                r(670, 270, 180, 1600, F, G, 0, 1)
            for a, b in [(1200, 1900), (1900, H)]:
                r(0, a, 650, b - a, F if closed else "#fffaf1")
                if closed:
                    l([(60, a + 270), (60, a + 370)], K, 4)
                else:
                    r(18, (a + b) / 2, 614, 18, G)
                    for j in range(3):
                        r(50 + j * 180, a + 15, 120, 190, Y, T, 6)
                    for j in range(2):
                        r(55 + j * 282, (a + b) / 2 + 34, 250, 156, B, G, 6)
            r(277, 870, 246, 150, W, G, 5)
            e(358, 945, 40, 40)
            e(458, 945, 26, 26)
            r(224, 180, 352, 255, B, K, 16)
            r(224, 410, 352, 25, W)
            if detail:
                dim(x, y + 47, x + 650 * k, y + 47, 650)
                dim(x + 650 * k, y + 47, x + 870 * k, y + 47, 220, 18)
    if kind == "niche":
        r(0, 0, 640, H, "#f5f9f8", G)
        for id in ("washer", "dryer"):
            z = O[id]["z"]
            r(20, z, 600, 850, W, K, 8)
            e(320, z + 400, 220, 220, T, Y)
            e(320, z + 400, 175, 175, G, B)
            r(60, z + 718, 200, 75, Y, G)
            e(525, z + 759, 45, 45)
            if detail:
                dim(x + w * k + 46, y - z * k, x + w * k + 46, y - (z + 850) * k, 850)
        r(0, 850, 640, 40, K)
        if detail:
            t(320, 2140, "Вентиляция")
    if kind == "basin":
        r(0, 300, 550, 500)
        for h in [510, 740]:
            l([(185, h), (365, h)], G, 4)
        l([(0, 550), (550, 550)])
        r(0, 800, 550, 75, B, K, 6)
        r(0, 1010, 550, 900, B, T, 10)
        l([(275, 875), (275, 978), (345, 978)], K, 5)
        l([(45, 1870), (505, 1870)], T, 6)
        if detail:
            for a, b in [(0, 875), (1010, 1910)]:
                dim(x + 550 * k + 42, y - a * k, x + 550 * k + 42, y - b * k, b - a)
    if kind == "bath":
        r(0, 0, w, 600, B)
        r(0, 550, w, 50, W)
        r(1110, 60, 400, 400, W, T, 3, 1)
        r(900, 600, 700, 1500, "#e9f8f980", T)
        l([(1600, 800), (1300, 800)], K, 6)
        l([(1560, 800), (1560, 2150), (1260, 2150)], K, 5)
        l([(1160, 2130), (1360, 2130)], T, 9)
        l([(1490, 1150), (1530, 1250)], T, 8)
        l([(1490, 1150), (1380, 790), (1440, 690), (1530, 800)], G, 3)
        if detail:
            for a, b in [(0, 600), (600, 2100)]:
                dim(x + w * k + 45, y - a * k, x + w * k + 45, y - b * k, b - a)
            t(1310, 220, "Ревизия")


def overview():
    head(1250, "Хранение до потолка")
    txt(2010, 235, "1:25", 24, T, 1, "end")
    for typ, x, title in [
        ("ward", 1385, "Бельевой шкаф"),
        ("box", 1740, "Над инсталляцией"),
    ]:
        front(typ, x, 840, 0.2, False, True)
        txt(x + 80, 947, title, 24, K, 1)
        txt(
            x + 80,
            982,
            "740 × 350 × 2570" if typ == "ward" else "870 × 250 × 2570",
            23,
            T,
            1,
        )
    line([(1260, 1010), (2000, 1010)], L)
    notes(
        [
            (
                "Колонна  /  600 × 550 × 850 каждая",
                "Ниша 640 × 610. Сзади 60 на подключения.|Защитный экран 50 × 700 на всю высоту.",
            ),
            (
                "Стояк справа  /  положение уточнить",
                "До заказа проверить врезку, электрозоны и вынос|обоих люков. Корзины выдвигать по одной.",
            ),
        ],
        1059,
        1255,
        62,
        31,
        24,
    )


def facepage(i):
    k = 1 / 3
    y = 1230
    kind = {6: "bath", 7: "niche", 8: "box", 9: "box", 10: "ward", 11: "basin"}[i]
    if i in (9, 10):
        head(95, "Без фасадов")
        head(670, "Закрытые фасады")
        front(kind, 193, y, k, False, True)
        front(kind, 735, y, k, True, True)
    elif i == 8:
        head(90, "Разрез по оси чаши   /   вид к верхней стене")
        x = 200
        rect(x, y - H * k, 1750 * k, H * k, "#fbfcfc", L)
        rect(x, y - H * k, 350 * k, H * k, F, K)
        rect(x + 1500 * k, y - H * k, 250 * k, H * k, F, K)
        rect(x + 980 * k, y - 435 * k, 520 * k, 255 * k, B, K, 25)
        rect(x + 980 * k, y - 450 * k, 520 * k, 30 * k, W, K)
        dim(x + 350 * k, y + 45, x + 980 * k, y + 45, 630)
        dim(x + 980 * k, y + 45, x + 1500 * k, y + 45, 520)
        dim(x - 48, y, x - 48, y - H * k, H)
        dim(x + 1790 * k, y, x + 1790 * k, y - 435 * k, 435)
        ell(x + 1210 * k, y - 1210 * k, 33, 40, V, "#f8effa", 1)
        pts = [
            (1170, 1100),
            (1060, 730),
            (795, 600),
            (720, 120),
            (540, 55),
            (535, 5),
            (842, 5),
            (935, 440),
            (1320, 450),
            (1390, 570),
            (1370, 960),
            (1290, 1100),
            (1170, 1100),
        ]
        line([(x + a * k, y - b * k) for a, b in pts], V, 3, 1, "#9952ac1a")
        line(
            [
                (x + 1215 * k, y - 989 * k),
                (x + 1110 * k, y - 700 * k),
                (x + 850 * k, y - 610 * k),
            ],
            V,
            3,
            1,
        )
        rect(x + 1090 * k, y - 810 * k, 90 * k, 110 * k, Y, T)
        front("box", 900, y, 0.2)
        txt(980, 680, "Вид 1:25", 20, G)
        txt(953, 415, "Гиг. душ", 24, T, 1)
        txt(953, 454, "+750", 23, K, 1)
        line([(925, 479), (925, 573), (858, 573), (858, 522)], T, 4)
        ell(925, 479, 9, 9, T, Y)
        line([(858, 522), (845, 500)], T, 9)
    else:
        head(
            85,
            {
                6: "Продольный разрез   /   X вправо, слив справа",
                7: "Фронт техники и боковой разрез",
                11: "Правая стена и разрез тумбы",
            }[i],
        )
        front(kind, 220, y, k, False, True)
        if i == 6:
            rect(250, 475, 334, 172, Y, N, 12)
            txt(263, 520, "Узел подключения", 24, T, 1, "start")
            txt(263, 565, "Душ +2150   •   Лейка +1150", 22, K, 0, "start")
            txt(263, 607, "Ось смесителя +800", 22, K, 0, "start")
            dim(900, y, 900, y - 800 * k, 800)
            dim(980, y, 980, y - 2150 * k, 2150)
        if i == 7:
            rect(760, y - H * k, 610 * k, H * k, W, G)
            for z in [0, 890]:
                rect(760, y - (z + 850) * k, 550 * k, 850 * k, B, K, 5)
            rect(760, y - 890 * k, 610 * k, 40 * k, K)
            dim(760, y + 47, 760 + 610 * k, y + 47, 610)
            dim(760, y - 1830 * k, 760 + 550 * k, y - 1830 * k, 550)
            txt(865, 490, "Сзади 60", 24, T, 1)
        if i == 11:
            rect(830, y - 875 * k, 370 * k, 575 * k, F, K)
            rect(830, y - 875 * k, 370 * k, 90 * k, B, K, 6)
            line([(886, 970), (886, 1015), (931, 1015), (931, 1046), (954, 1046)], U, 5)
            rect(730, 1060, 100, 60, N, R, 0, 1)
            dim(730, 1190, 830, 1190, 300)
            dim(830, 1260, 953, 1260, 370)
            txt(883, 906, "Компактный сифон", 24, T, 1)
    txt(
        82,
        1340,
        "Высоты от чистого пола   /   установочные отметки уточнить по паспортам",
        22,
        G,
        1,
        "start",
    )


def walls():
    # Looking from room centre; bottom wall reads right to left
    k = 1 / 5
    for j, (x, y, title, w) in enumerate(
        [
            (141, 805, "А–Б   /   низ", 2340),
            (761, 805, "Б–В   /   справа", 2290),
            (1388, 805, "В–Г   /   верх", 1750),
            (126, 1340, "Г–Д", 780),
            (490, 1340, "Д–Е", 119.37),
            (814, 1340, "Е–Ж   /   вход", 1000),
            (1254, 1340, "Ж–А", 600),
        ]
    ):
        if j >= 3:
            k = 1 / 6
        rect(x, y - H * k, w * k, H * k, "#f7faf9", G)
        dim(x - 40, y, x - 40, y - H * k, H, 18)
        txt(
            x,
            y - H * k - 40,
            title + "   ·   " + str(w).replace(".", ","),
            23,
            T,
            1,
            "start",
        )

        def block(a, z, b, h, f):
            rect(x + a * k, y - (z + h) * k, b * k, h * k, f, K)

        if j == 0:
            block(0, 0, 1600, 600, B)
            block(1600, 0, 50, H, K)
            front("niche", x + 1650 * k, y, k)
            block(0, 600, 700, 1500, "#d7eff2")
        if j == 1:
            front("box", x, y, k)
            front("basin", x + 945 * k, y, k)
            block(1590, 0, 700, 600, B)
            line([(x + 1940 * k, y - 800 * k), (x + 1940 * k, y - 2150 * k)], T, 4)
        if j == 2:
            block(0, 0, 350, H, F)
            block(1500, 0, 250, H, F)
            block(980, 180, 520, 255, B)
            block(1140, 700, 120, 100, Y)
        if j == 3:
            front("ward", x + 20 * k, y, k)
        if j == 5:
            block(213, 0, 700, 2050, F)
            txt(x + 95, y - 155, "700", 21, T, 1)
        if j == 6:
            for z in [0, 890]:
                block(0, z, 550, 850, B)
    txt(1510, 988, "Вид из помещения", 29, T, 1, "start")
    for j, l in enumerate(
        [
            "Верхний ряд   1:25",
            "Нижний ряд   1:30",
            "Уступ Д–Е показан отдельно.",
            "Проём 700 × 2050.",
            "Марки углов см. лист 02.",
        ]
    ):
        txt(1510, 1050 + 50 * j, l, 23, K, 0, "start")


def engineering(i):
    if i == 12:
        for w in water:
            p = w["xy"]
            path(p, U, 5)
            if w["hot"]:
                path([(x - 26, y + 26) for x, y in p], R, 4)
            ell(*xy(*p[-1]), 8, 8, U)
            if w["hot"]:
                ell(*xy(p[-1][0] - 26, p[-1][1] + 26), 7, 7, R)
        for n, a in enumerate(
            [
                (2150, 1530),
                (2210, 350),
                (2160, 1070),
                (2060, 1890),
                (1800, 2150),
                (650, 280),
            ]
        ):
            badge(*a, n)
        path([(650, 160), (420, 40), (325, 130)], U, 3, 1)
        path([(1800, 2290), (1640, 2210), (1650, 2100), (1730, 2120)], R, 3, 1)
        for j, name in enumerate(["Кран", "Отсечка", "Фильтр", "Счётчик", "Коллектор"]):
            x = 118 + j * 201
            rect(x, 1220, 170, 59, Y, T, 7)
            txt(x + 85, 1258, name, 22, K, 1)
            if j < 4:
                line([(x + 170, 1250), (x + 201, 1250)], T, 3)
        label(1010, 1310, "ХВС", 26, U)
        label(1010, 1150, "ГВС", 26, R)
        path([(1190, 1340), (1500, 1340)], U, 5)
        path([(1190, 1180), (1500, 1180)], R, 5)
    elif i == 13:
        for w in pipes:
            p = w["xy"]
            c = U if w["dn"] == 50 else R
            path(p, c, 6)
            for a, b in zip(p, p[1:]):
                if math.dist(a, b) > 130:
                    arrow(a, tuple(0.35 * x + 0.65 * y for x, y in zip(a, b)), c)
            ell(*xy(*p[0]), 8, 8, c)
        badge(*S, "С", R)
        for x, y, t in [
            (2060, 230, "А"),
            (2100, 930, "Б"),
            (1450, 270, "DN50"),
            (1870, 1850, "DN110"),
            (373, 335, "СМ + СШ"),
            (1450, 1080, "Ревизия Б"),
        ]:
            label(x, y, t, 24, T if t != "DN110" else R)
        path([(1650, 1100), (2050, 1100), (2270, 1070)], G, 2, 1)
        path([(2170, 350), (2330, 350)], G, 3, 1)
        path([(380, 530), (480, 120), (640, 110)], U, 3, 1)
        txt(
            95,
            1240,
            "СМ → А → Б → С     /     3100 мм     /     падение 93 мм",
            26,
            T,
            1,
            "start",
        )
        txt(
            95,
            1285,
            "Ванна → А → Б → С     /     1330 мм     /     падение 39,9 мм",
            26,
            T,
            1,
            "start",
        )
    elif i == 14:
        rr(740, 0, 1600, 700, "#fbdfd3", R)
        path(
            [(140, 0), (140, 700)]
            + [
                (
                    740 + 600 * math.cos(math.radians(a)),
                    700 + 600 * math.sin(math.radians(a)),
                )
                for a in range(180, 89, -3)
            ]
            + [(2340, 1300)],
            R,
            4,
            1,
        )
        label(1430, 380, "Контур ванны", 27, R)
        label(1690, 1110, "Проверка 600 мм", 23, R)
        label(385, 314, "СМ / СШ", 23, R)
        label(385, 211, "Стоп", 21, R)
        for name, (x, y, z) in list(E.items())[:3]:
            ell(*xy(x, y), 21, 21, T, Y)
            path([(x - 41, y - 41), (x + 41, y + 41)], T, 3)
            path([(x - 41, y + 41), (x + 41, y - 41)], T, 3)
        for x, y, z in E["Датчики"]:
            badge(x, y, "Д", U)
        path([(850, 1350), (1320, 1450), (1970, 1450), (2310, 1070)], T, 3, 1)
        label(1390, 1700, "Свет по потолку", 23, T)
        txt(
            90,
            1250,
            "×   Светильник         Д   Датчик воды         – –   Проверочная граница",
            24,
            K,
            1,
            "start",
        )
    else:
        path(C + C[:1], T, 6, 0, "#1baa9621")
        path([(690, 700), (690, 0), (2340, 0), (2340, 1360)], U, 13)
        for p in [(640, 110), (2170, 350), (2215, 1525), (2250, 1070)]:
            ell(*xy(*p), 14, 14, U, Y)
        for j in [0, 140, 280]:
            arrow((70 + j, 990 + j), (610 + j, 740 + j))
        label(1240, 1260, "Приток из коридора", 24, T)
        label(1410, 400, "Мокрые стены", 23, U)
        label(1130, 1760, "Канал найти обмером", 22, G)
        txt(
            80,
            1245,
            "Пол целиком   •   Углы с лентой   •   Манжеты вокруг проходок",
            24,
            T,
            1,
            "start",
        )


from texts import *


def table(i):
    if i == 16:
        widths = [380, 655, 240, 600]
        rows = [["Позиция", "Габарит или состав", "Количество", "Условие"]] + [
            [a, b, f"{c} {d}", e] for a, b, c, d, e in spec
        ]
    else:
        widths = [100, 340, 1220, 220]
        rows = [["№", "Узел", "Действие до допуска", "Факт / дата"]] + [
            [f"{j:02}", a, b, "__________"] for j, (a, b) in enumerate(checks, 1)
        ]
    for j, row in enumerate(rows):
        y = 220 + j * (61 if i == 16 else 74)
        x = 95
        rect(
            x,
            y,
            sum(widths),
            60 if i == 16 else 73,
            K if not j else "#eff7f5" if j % 2 else W,
            N,
            6,
        )
        for n, a in enumerate(row):
            txt(
                x + 16,
                y + (39 if i == 16 else 45),
                a,
                24,
                W if not j else T if not n else K,
                n == 0 or not j,
                "start",
            )
            x += widths[n]
    txt(
        110,
        1330,
        "Объёмы труб и изоляции — в ведомости XLSX. Заказ после обмера."
        if i == 16
        else "Обмерил ____________________      Проверил ____________________      Дата _____________",
        25,
        T,
        1,
        "start",
    )


for i in range(18):
    start(
        i,
        "1:15 и 1:25"
        if i in (0, 8)
        else "1:25 и 1:30"
        if i == 5
        else "ведомость"
        if i >= 16
        else "1:15",
        i in (5, 16, 17),
    )
    if i in [0, 1, 2, 3, 4, 12, 13, 14, 15]:
        plan(i)
    if not i:
        overview()
    if i == 5:
        walls()
    if 6 <= i <= 11:
        facepage(i)
    if i in NTS:
        notes(NTS[i], 249, 1250, 58, 32, 24)
    if 12 <= i <= 15:
        engineering(i)
    if i >= 16:
        table(i)
    end(i)
