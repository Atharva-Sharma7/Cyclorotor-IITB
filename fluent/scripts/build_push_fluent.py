"""Copy (never move) the Fluent work into the git clone: D:\\CYCLOROTOR_CLAUDE\\Cyclorotor-IITB\\fluent (27-11-2026).
Leaves out .cas.h5 / .dat.h5 (3+ GB), transcripts (.trn/.log), compiled libraries and lock/done flags.
Meshes are copied gzip-compressed. Re-running only adds or refreshes files; it never deletes anything."""
import gzip
import shutil
import sys
from pathlib import Path

SRC = Path(r"D:\CYCLOROTOR_CLAUDE\fluent")
TMP = Path(r"D:\CYCLOROTOR_CLAUDE\tools\tmp")
DST = Path(r"D:\CYCLOROTOR_CLAUDE\Cyclorotor-IITB\fluent")
SKIP_EXT = {".h5", ".trn", ".log", ".err", ".done", ".lock", ".status", ".flprj", ".zip", ".bat"}
SKIP_DIR = {"libudf", "libudf2"}
n = [0, 0]


def put(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix == ".msh":
        dst = dst.with_name(dst.name + ".gz")
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
            return
        with open(src, "rb") as fi, gzip.open(dst, "wb", compresslevel=9) as fo:
            shutil.copyfileobj(fi, fo)
    else:
        shutil.copy2(src, dst)
    n[0] += 1
    n[1] += dst.stat().st_size


def tree(sub, keep=None, skip_msh=False):
    for p in (SRC / sub).rglob("*"):
        if not p.is_file() or SKIP_DIR & set(p.relative_to(SRC).parts):
            continue
        if p.suffix.lower() in SKIP_EXT or (skip_msh and p.suffix == ".msh"):
            continue
        if keep and p.suffix.lower() not in keep:
            continue
        put(p, DST / p.relative_to(SRC))


tree("journal", keep={".jou", ".py", ".ps1", ".cmd"})
tree("udf", keep={".c", ".h"})
tree("mesh", keep={".msh", ".json", ".py"})
tree("results")
tree("parts", skip_msh=True)          # each run's mesh is a copy of one in mesh/
tree("runs", skip_msh=True)
tree("case", keep={".out", ".csv", ".c"})
tree("wind", skip_msh=True)           # each wind case keeps its mesh as .msh.gz (made by make_wind_case.py)
for p in SRC.glob("*.md"):
    put(p, DST / p.name)
for name in ["make_report_figs.py", "make_report_figs2.py", "make_report_figs2_v21_3.py", "fill_stage2.py",
             "fill_stage2_v21_3.py", "docx_helpers.py", "build_cfd_comparison.py", "power_chain.py", "f2ext.py",
             "cmp_f2ext.py", "summ_cmp.py", "make_cad_comparison.py", "cad_diff_v21_3.py", "build_push_fluent.py"]:
    if (TMP / name).exists():
        put(TMP / name, DST / "scripts" / name)
(DST / ".gitignore").write_text("*.cas.h5\n*.dat.h5\n*.trn\n*.log\nlibudf/\nlibudf2/\n*.done\n*.lock\n", encoding="ascii")
big = [(p, p.stat().st_size) for p in DST.rglob("*") if p.is_file() and p.stat().st_size > 50 * 2 ** 20]
print("copied/refreshed %d files, %.1f MB this pass" % (n[0], n[1] / 2 ** 20))
print("total in fluent/: %.1f MB, files over 50 MB: %s" % (
    sum(p.stat().st_size for p in DST.rglob("*") if p.is_file()) / 2 ** 20, big or "none"))
sys.exit(1 if big else 0)
