"""Build saeji_pigeon_kit.zip: runs offline from the unzipped folder (OBS local file -> obs.html)."""
import zipfile, re
from pathlib import Path
ROOT = Path(__file__).parent; NAME = "saeji_pigeon_kit"; out = ROOT / f"{NAME}.zip"
html = (ROOT / "index.html").read_text(encoding="utf-8")
html = re.sub(r'\s*<a href="\./' + NAME + r'\.zip"[^>]*>[^<]*</a>', "", html)          # no dead download link inside the ZIP
assert NAME + ".zip" not in html
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.writestr(f"{NAME}/index.html", html)
    z.write(ROOT / "obs.html", f"{NAME}/obs.html")
    z.write(ROOT / "GUIDE.txt", f"{NAME}/가이드.txt")
    for f in sorted((ROOT / "rig").iterdir()):
        if f.suffix in (".png", ".js"): z.write(f, f"{NAME}/rig/{f.name}")
print(out, out.stat().st_size)
