from pathlib import Path
import zipfile, os

os.chdir(Path(__file__).resolve().parents[1])
files = [
    f
    for f in Path(".").rglob("*")
    if f.is_file()
    and not any(p.startswith(".") or p == "__pycache__" for p in f.parts)
    and f.suffix not in [".pyc", ".zip"]
]
with zipfile.ZipFile("bathroom_211_final.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(files):
        z.write(f, "bathroom_2D/" + str(f))
with zipfile.ZipFile("bathroom_211_final.zip") as z:
    assert z.testzip() is None
    assert all(
        z.read("bathroom_2D/" + str(f)) == f.read_bytes() and f.stat().st_size > 0
        for f in files
    )
    print("ZIP", len(files))
