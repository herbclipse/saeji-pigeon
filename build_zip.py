"""Build saeji_pigeon_kit.zip: everything needed to run offline from the unzipped folder (live.html ships as index.html)."""
import zipfile, re
from pathlib import Path
ROOT = Path(__file__).parent; NAME = "saeji_pigeon_kit"; out = ROOT / f"{NAME}.zip"
html = (ROOT / "live.html").read_text(encoding="utf-8")
html = re.sub(r'\s*<a href="\./' + NAME + r'\.zip"[^>]*id="dlBtn"[^>]*></a>', "", html)          # no dead download link inside the ZIP
assert NAME + ".zip" not in html
obs = (ROOT / "obs.html").read_text(encoding="utf-8").replace('"live.html?', '"index.html?'); assert "index.html?obs=1" in obs
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.writestr(f"{NAME}/index.html", html)
    z.writestr(f"{NAME}/obs.html", obs)
    z.write(ROOT / "config.js", f"{NAME}/config.js")
    z.write(ROOT / "GUIDE.txt", f"{NAME}/가이드.txt")
    for f in sorted((ROOT / "rig").rglob("*")):
        if f.is_file() and f.suffix in (".png", ".js"): z.write(f, f"{NAME}/rig/{f.relative_to(ROOT / 'rig')}")
    for d in ("psd", "reference"):
        for f in sorted((ROOT / d).iterdir()): z.write(f, f"{NAME}/{d}/{f.name}")
print(out, out.stat().st_size)
