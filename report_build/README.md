# report_build: the Stage 2 report build (OpenFOAM version)

This folder rebuilds the Stage 2 report from its sources. It is the build that was kept outside the repository on the OpenFOAM laptop (`C:\CycloProp\report_stage2_fresh`, 25-26 Nov 2026), copied here on 27 Nov 2026 so that anyone with the repository can rebuild the report and trace its numbers.

| What | Where |
|---|---|
| Every quoted number, with its source file | `facts.py` (the report checker blocks any T/W, g, N or W value that is not here) |
| Where each figure comes from | `SOURCES.md` |
| Report text and layout | `report/content.py`, `report/model.py`, `report/ooxml.py` |
| Build, checker, HTML twin, supplementary ZIP | `report/build_report.py`, `report/check_report.py`, `report/html_twin.py`, `report/supplementary.py` |
| Figure scripts | `figs/` (outputs in `figures/`) |
| CFD force histories used by the figures | `data/forces/` |
| Tests | `tests/` (`python -m pytest -q tests`: 48 pass on 27 Nov 2026) |
| Design, notes, plan, ledger of decisions | `DESIGN.md`, `NOTES.md`, `PLAN.md`, `progress.md` |

**Paths.** The scripts now take the repository root as the parent of this folder; set `CYCLOPROP_REPO` to use another checkout. The Markdown notes still name the old folders (`C:\CycloProp\Cyclorotor-IITB-main` = this repository, `C:\CycloProp\report_stage2_fresh` = this folder).

**Not included:**
- `out/`: the built report, previews and old builds. Rebuild with `python report/build_report.py`, then `tools/word_update_toc.ps1`.
- `data/npz/`: the 124 MB of flow-field slices behind the contour figures. They are made by `wsl/export_slices.sh` from the archived CFD cases. Ask the OpenFOAM laptop for them.

**State.** This is the 26 Nov build: v21.2 basis (534.0 g, low-edge T/W 2.510). The v21.3 update is task A4 of `TASKS_OPENFOAM_FRIEND.md` (30 Nov - 1 Dec), using `docs/report/v21_3_report_updates.md`.
