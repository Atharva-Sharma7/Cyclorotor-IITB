"""Supplementary package: the files Appendix A names, junk and secrets excluded, indexed with checksums."""
import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from report.supplementary import SPEC, build_zip, collect, manifest, scan  # noqa: E402


def _tree(base: Path, files: dict[str, str]) -> Path:
    for rel, text in files.items():
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return base


def test_collect_keeps_named_files_and_drops_junk(tmp_path):
    base = _tree(tmp_path / "repo", {
        "a.py": "x = 1", "keep/b.md": "# notes", "__pycache__/a.cpython-312.pyc": "", ".git/config": "",
        "sub/.env": "TOKEN=1", "out/x.pdf": "", "keep/~$draft.docx": "", "keep/key.pem": "",
        "tools/fea/runs/r1/deck.inp": "*NODE", "tools/fea/runs/r1/deck.dat": "stress dump",
        "cfd/results/c1/postProcessing/forces/0/force.dat": "0 1 2"})
    got = {dest for _src, dest in collect([(base, ["**/*"], "pkg/")])}
    assert got == {"pkg/a.py", "pkg/keep/b.md", "pkg/tools/fea/runs/r1/deck.inp",
                   "pkg/cfd/results/c1/postProcessing/forces/0/force.dat"}


def test_manifest_lists_every_file_with_sha256(tmp_path):
    base = _tree(tmp_path / "repo", {"a.py": "x = 1", "b/c.md": "hello"})
    files = collect([(base, ["**/*"], "")])
    lines = manifest(files).splitlines()
    want = hashlib.sha256(b"hello").hexdigest()
    assert any(line.startswith(want) and line.endswith("b/c.md") for line in lines)
    assert sum(1 for line in lines if len(line.split()) >= 3 and len(line.split()[0]) == 64) == 2


def test_scan_flags_secrets_and_the_background_thesis(tmp_path):
    base = _tree(tmp_path / "repo", {"cfg.py": "api_key = 'abcd1234efgh5678'", "notes.md": "as in Kareer (2024)",
                                     "clean.md": "thrust 14.58 N"})
    found = scan(collect([(base, ["**/*"], "")]))
    assert any("cfg.py" in f and "secret" in f for f in found)
    assert any("notes.md" in f and "thesis" in f for f in found)
    assert not any("clean.md" in f for f in found)


def test_zip_has_index_manifest_and_files(tmp_path):
    base = _tree(tmp_path / "repo", {"a.py": "x = 1", "b/c.md": "hello"})
    out = tmp_path / "pkg.zip"
    build_zip(collect([(base, ["**/*"], "")]), out, top="PKG", readme="# Index\n")
    z = zipfile.ZipFile(out)
    names = set(z.namelist())
    assert {"PKG/README.md", "PKG/MANIFEST.txt", "PKG/a.py", "PKG/b/c.md"} <= names
    assert z.testzip() is None and not any(n.endswith("/") for n in names)


def test_spec_covers_appendix_a():
    dests = {dest for _src, dest in collect(SPEC)}
    for must in ("cad/cyclorotor_v21_1.stp", "cad/v21_2/CHANGES.md", "cad/v21_2/cyclorotor_v21_2.stp",
                 "docs/report/figures/drawings/CycloDrone-M2_RevV21.1_01_general_arrangement.png",
                 "cfd/results/cyclo2d_og_prod/summary_v18.json", "cfd/og_checks/compare_runs.py",
                 "tools/cyclo/vectoring.py", "tools/fea/template_fea.py", "docs/research/FEA_template_tables.md",
                 "docs/research/CFD_results_v18.md", "docs/research/design_margin_study.md",
                 "docs/research/BOM_v21_1.csv", "docs/research/risk_register.md", "docs/research/build_test_plan.md",
                 "report_build/facts.py", "report_build/SOURCES.md", "report_build/report/content.py",
                 "report_build/figs/fig_forces.py"):
        assert must in dests, must
    assert not any(d.endswith(".dat") and d.startswith("tools/fea/runs/") for d in dests)
    assert not any(d.startswith("report_build/tests/") or d.startswith("report_build/out/") for d in dests)
