from texts import *
import ezdxf, openpyxl
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter

book = openpyxl.Workbook()
book.remove(book.active)


def sheet(title, rows, widths):
    ws = book.create_sheet(title)
    for i, w in enumerate(widths):
        ws.column_dimensions[get_column_letter(i + 1)].width = w
    for j, row in enumerate(rows, 1):
        ws.append(row)
        ws.row_dimensions[j].height = 36
        for c in ws[j]:
            c.fill = PatternFill(
                "solid",
                fgColor="213B48" if j == 1 else ("E4F3F0" if j % 2 == 0 else "F7FBFA"),
            )
            c.font = Font(
                name="Calibri",
                size=11,
                color="FFFFFF" if j == 1 else "213B48",
                bold=j == 1,
            )
            c.alignment = Alignment(wrap_text=True, vertical="center", indent=1)
    ws.auto_filter.ref = ws.dimensions
    ws.freeze_panes = "B2"
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1


for title, rows in [("Комплектация", spec), ("Материалы", materials)]:
    sheet(
        title,
        [
            [
                "Наименование",
                "Размеры, мм / состав",
                "Кол-во",
                "Ед.",
                "Проверить до заказа",
            ]
        ]
        + rows,
        [30, 46, 13, 14, 44],
    )
sheet(
    "Стоки",
    [["Участок", "DN", "Длина, мм", "Уклон, мм/м", "Падение, мм"]]
    + [[q[k] for k in ("name", "dn", "L", "slope", "drop")] for q in pipes],
    [30, 12, 20, 20, 20],
)
sheet(
    "Вода",
    [["Узел", "ХВС, мм", "ГВС, мм", "Вывод X", "Y", "Z", "Ø наружный"]]
    + [
        [
            q["name"],
            q["L_with_rise"],
            q["L_with_rise"] if q["hot"] else 0,
            *q["xy"][-1],
            q["z"],
            16,
        ]
        for q in water
    ],
    [27, 16, 16, 16, 14, 14, 18],
)
sheet(
    "Обмер",
    [["Узел", "Проверить", "Факт", "Дата / подпись"]]
    + [[a, b, "", ""] for a, b in checks],
    [28, 94, 22, 22],
)
book.save("specifications.xlsx")
assert len(openpyxl.load_workbook("specifications.xlsx").worksheets) == 5
Path("measurement_checklist.md").write_text(
    "# 211 · Карта обмера 01D\n\nДата ______  Исполнитель ______  Уровень чистого пола ______\n\n"
    + "\n\n".join(f"- [ ] **{a}** — {b} Факт ______" for a, b in checks)
)
md = "# 211 · 01D · Координация до ремонта\n\nПроектные ориентиры. Допуск к монтажу после обмера, подбора моделей и проверки специалистами по местным требованиям. Все размеры в мм.\n"
for i, items in NTS.items():
    md += f"\n## Лист {i:02}\n"
    for a, b in items:
        md += "\n### " + a + "\n\n" + b.replace("|", "  \n") + "\n"
md += """
## Условия допуска
- Геометрия проёма даёт запас всего около 10 мм между шириной машины и длиной полотна. Полотно не определяет свет. Проверить шаблоном, в том числе поворот и снятие наличников.
- За экраном только 60 мм сверх глубины рамы. Сервисная полоса 220 × 250 не доказывает размещение и извлечение стояка, водомерных узлов и коллекторов. До деталировки сделать раскладку арматуры в масштабе по паспортам. Если места мало, согласовать увеличение доступа или вынос узла.
- У верхнего шкафа открывать только при свободном унитазе. Условные сектора открывания не учитывают выступающие ручки. Подъём сушилки требует двух монтажников или подъёмника по паспорту.
- Уровни лотков врезок DN50 и DN110 измерить отдельно от чистого пола. Для каждой ветви сравнить Z выхода минус Z входа с суммарным падением, учесть фасонные части, раструбы и пересечения. Падение DN110 9,8. Не штробить несущие элементы без согласования.
- Проверить кабельные нагрузки, селективность, IP, вентиляцию, паспортную возможность подключения СШ к канализации. Не сверлить по скрытым трассам. До решения по электробезопасности технику не подключать.
"""
Path("engineering_notes.md").write_text(md)
cad = ezdxf.new("R2010", setup=True)
cad.units = 4
ms = cad.modelspace()
for name, col in [
    ("ROOM", 7),
    ("OBJECTS", 4),
    ("SWING", 30),
    ("DRAIN", 3),
    ("HOT", 1),
    ("COLD", 5),
    ("TEXT211", 7),
    ("OPENING", 6),
    ("DIM211", 2),
]:
    cad.layers.add(name, color=col)


def poly(p, lay, closed=False):
    ms.add_lwpolyline(p, close=closed, dxfattribs={"layer": lay})


poly(C, "ROOM", True)
poly(door, "OPENING")
for k, o in O.items():
    x, y = o["xy"]
    w, d, _ = o["size"]
    cad.layers.add("ITEM_" + k, color=4)
    poly([(x, y), (x + w, y), (x + w, y + d), (x, y + d)], "ITEM_" + k, True)
    if k in ["bath", "basin", "wc", "ward", "niche", "box"]:
        ms.add_text(
            o["name"],
            height=30,
            dxfattribs={"layer": "TEXT211", "rotation": 90 if d > w else 0},
        ).set_placement((x + 35, y + 60))
for e in list(sweeps.values()) + list(D["cabinet_swing"].values()):
    poly([e[:2]] + arc(e) + [e[:2]], "SWING")
for x, y, w, d in zones:
    poly([(x, y), (x + w, y), (x + w, y + d), (x, y + d)], "SWING", True)
for q in pipes:
    poly(q["xy"], "DRAIN")
for q in water:
    poly(q["xy"], "COLD")
    if q["hot"]:
        poly([(x - 26, y + 26) for x, y in q["xy"]], "HOT")
for p, q, dist in [
    (C[0], C[1], -320),
    (C[1], C[2], -220),
    (C[2], C[3], -180),
    (C[3], C[4], -180),
    (C[6], C[0], -180),
    (C[6], C[5], 220),
]:
    ms.add_aligned_dim(
        p,
        q,
        distance=dist,
        override={"dimtxt": 42, "dimasz": 32, "dimdec": 0, "dimgap": 10},
        dxfattribs={"layer": "DIM211"},
    ).render()
cad.saveas("bathroom_plan.dxf")
assert not ezdxf.readfile("bathroom_plan.dxf").audit().errors
