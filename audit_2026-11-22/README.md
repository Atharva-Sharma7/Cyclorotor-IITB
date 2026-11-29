# 22 Nov 2026 audit: evidence

The full audit of the Stage 2 report and project (10 auditors), copied into the repository on 27 Nov 2026 so that the numbers that cite it can be traced. It lay outside the repository at `C:\CycloProp\audit_2026-11-22` on the OpenFOAM laptop.

| File | What it is |
|---|---|
| `CycloProp_Stage2_Audit.md` | Page-by-page findings, previous → corrected values (revision 2, 22 Nov night) |
| `CycloProp_Stage2_Change_List.xlsx` | 591 changes with a Status column |
| `evidence/auditors/01`-`10` | Each auditor's notes, findings JSON and calculations |
| `evidence/coordinator/` | The coordinator's outputs (for example `outputs_revision2.txt`) |
| `evidence/project_manifest_*.sha256`, `evidence/script_fix.diff` | Hashes of the project before and after the audit, and the diff of the 22 Nov CFD power-script fix |
| `backup_before_fix/` | The CFD power scripts as they were before the 22 Nov pitching-power fix |

**Paths.** `cad/v21_2/checks/verify_v21_2.py` still reads `audit_2026-11-22/evidence/auditors/07/mass_ledger_corrected.csv` from the folder *next to* the repository (`R.parent`). To run it from a clone, put a copy of this folder next to the clone, or point that line at the repository root.

The audit's own rule still holds: values marked PROVISIONAL are screening estimates, and several headline numbers of the 13 Nov report must not be quoted (see the audit's sections 3-4).
