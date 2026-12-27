from data import *
import fitz, shutil
from playwright.sync_api import sync_playwright
from xml.etree import ElementTree as ET

files = [Path("00_overview.svg")] + sorted(Path("drawings").glob("*.svg"))
assert len(files) == 18
for f in files:
    ET.parse(f)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=shutil.which("chromium"))
    p = b.new_page()
    p.set_content(
        "<style>@page{size:420mm 297mm;margin:0}body{margin:0}svg{display:block;break-after:page;width:420mm;height:296.9mm}</style>"
        + "".join(f.read_text() for f in files)
    )
    for i, svg in enumerate(p.locator("svg").all()):
        bounds = svg.evaluate(
            """s=>[...s.querySelectorAll("text")].map(e=>{let b=e.getBoundingClientRect(),a=s.getBoundingClientRect();return [e.textContent,...[b.left-a.left,b.top-a.top,b.right-a.left,b.bottom-a.top].map(n=>n*2100/a.width)]})"""
        )
        for j, (t, x, y, X, Y) in enumerate(bounds):
            if x < 35 or X > 2060 or y < 8 or Y > 1475 or (j > 4 and 1386 < Y < 1420):
                raise ValueError("bounds", i, t, round(X), round(Y))
            for q, a1, a2, a3, a4 in bounds[:j]:
                if min(X, a3) - max(x, a1) > 1 and min(Y, a4) - max(y, a2) > 1:
                    raise ValueError("overlap", i, q, t)
    p.pdf(path="bathroom_project.pdf", prefer_css_page_size=True, print_background=True)
    b.close()
pdf = fitz.open("bathroom_project.pdf")
assert len(pdf) == 18
for pg in pdf:
    assert "211" in pg.get_text() and "САНУЗЕЛ" in pg.get_text() and pg.get_drawings()
pdf[0].get_pixmap(matrix=fitz.Matrix(4, 4)).save("00_overview.png")
print(pdf[0].rect)
