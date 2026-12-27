"""Assemble from a verified CPython embeddable runtime with packages installed."""
import shutil
import sys
import zipfile
from pathlib import Path

dest = Path(sys.argv[1]).resolve()
runtime = dest / "runtime"
if not (runtime / "python.exe").exists():
    raise SystemExit("Missing Windows runtime")
(runtime / "python312._pth").write_text("python312.zip\n.\npackages\n..\n", encoding="ascii")
for name in ["desktop.py", "Start Registry.cmd", "README.md", "requirements.txt", "LICENSE-MIT"]:
    shutil.copy2(name, dest)
for folder in ["registry", "portal", "staticfiles", "docs"]:
    shutil.copytree(folder, dest / folder, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "legacy"))
with zipfile.ZipFile(dest.with_suffix(".zip"), "w", zipfile.ZIP_DEFLATED) as archive:
    for file in dest.rglob("*"):
        if file.is_file() and "__pycache__" not in file.parts and "bin" not in file.relative_to(dest).parts:
            if file.name == ".demo-keys.json" or file.suffix in {".db", ".sqlite3", ".nid"}:
                raise SystemExit("Unexpected data file")
            archive.write(file, file.relative_to(dest.parent))
