"""Build a clean Windows x64 package in a new staging directory."""
import hashlib
import importlib.metadata
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

root = Path(__file__).resolve().parent
out = root / "dist"
out.mkdir(exist_ok=True)
stage = Path(tempfile.mkdtemp(dir=out))
name = "SingleClickStream"
subprocess.run([
    sys.executable, "-m", "PyInstaller", "--windowed", "--onedir",
    "--name", name, "--icon", str(root / "golive.ico"), "--distpath", str(stage),
    "--workpath", str(stage / "work"), "--specpath", str(stage),
    "--collect-data", "googleapiclient", "--copy-metadata", "google-api-python-client",
    "streamer.py",
], cwd=root, check=True)
app = stage / name
for item in ["panel.html", "helpers/AppLoopback.cs", "golive.ico", "panel.ico",
             "create_shortcuts.ps1", "SETUP.md", "LICENSE"]:
    target = app / item
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(root / item, target)

for pkg in importlib.metadata.distributions():
    for item in pkg.files or []:
        if ".dist-info" in item.parts[0] and item.name.upper().startswith(("LICENSE", "NOTICE", "COPYING")):
            target = app / "licenses" / item
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(pkg.locate_file(item), target)
shutil.copyfile(Path(sys.base_prefix) / "LICENSE.txt", app / "licenses" / "Python.txt")
subprocess.run([str(app / (name + ".exe")), "--check"], cwd=app, timeout=45, check=True)
archive = out / "SingleClickStream-Windows-x64.zip"
with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
    for path in sorted(app.rglob("*")):
        if path.is_file():
            if path.name in {"token.json", "settings.json"} or path.name.startswith("client_secret"):
                raise ValueError("Unexpected private file in package")
            bundle.write(path, path.relative_to(stage))
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
print(archive, digest)
