"""Reproduce the report's checks from the extracted submission package.

Copied to the package root as `reproduce.py` by tools/package_submission.py. Run it from the folder it sits in:

    python reproduce.py            # rebuild the project layout in ./_project, run the test suite and evidence_repro.py
    python reproduce.py --setup    # only rebuild ./_project (then run any script from there, see 00_README.md)

The package is laid out by report section (01_report/, 02_cad/, ...). The scripts were written in the project
layout (docs/, tools/, cad/, cfd/). `path_map.csv` lists, for every packaged file, the path it has in the project.
This script copies each file to that path under ./_project, so every script runs unchanged with ./_project as the
working directory. Nothing outside this folder is touched. Needs Python 3.11+ with numpy, matplotlib and pytest.
"""
from __future__ import annotations

import csv
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE / "_project"


def setup() -> int:
    n = 0
    for row in csv.DictReader(open(HERE / "path_map.csv", encoding="utf-8")):
        src, dst = HERE / row["package_path"], WORK / row["project_path"]
        if not src.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() or dst.stat().st_size != src.stat().st_size:
            shutil.copy2(src, dst)
        n += 1
    print(f"_project/ ready: {n} files in the project layout")
    return n


def run(title: str, cmd: list[str], timeout: int = 900) -> int:
    print(f"\n=== {title}\n$ (cd _project && {' '.join(cmd)})", flush=True)
    t = time.time()
    p = subprocess.run([sys.executable if c == "python" else c for c in cmd], cwd=WORK, timeout=timeout)
    print(f"--- exit {p.returncode}, {time.time() - t:.0f} s")
    return p.returncode


def main() -> None:
    setup()
    if "--setup" in sys.argv:
        return
    rc = [run("Model verification tests (44 tests)", ["python", "-m", "pytest", "tools/tests", "-q"]),
          run("Report evidence re-run (Appendix C)", ["python", "docs/report/evidence_repro.py"])]
    print("\nSUMMARY:", "all passed" if not any(rc) else f"failures, exit codes {rc}")
    sys.exit(1 if any(rc) else 0)


if __name__ == "__main__":
    main()
