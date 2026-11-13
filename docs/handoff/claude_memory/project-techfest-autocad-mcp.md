---
name: project-techfest-autocad-mcp
description: "How the Techfest AutoCAD MCP server must behave (unattended, no Load Once prompts) and why trusted locations are the user's job; one AutoCAD is shared by parallel sessions."
metadata:
  node_type: memory
  type: project
  originSessionId: daa5e3b9-5158-46f4-9bcf-025df2baa1bc
  modified: 2026-11-12T14:33:53.704Z
---

The user wants AutoCAD driven fully by Claude without clicking anything (2026-11-12: "it should be under full control of claude"). AutoCAD's SECURELOAD=1 shows "Security - Unsigned Executable File: Load Once / Do Not Load" for every .lsp loaded from an untrusted folder; the v1 server loaded a new temp .lsp for every eval, so the user clicked "Load Once" for each call.

**Why:** v2 of `autocad_mcp/server.py` (2026-11-12) evaluates expressions as text via `(eval (read ...))` from a command-line form, so evals never prompt; real `.lsp` loads still prompt until the user adds `<Techfest>\...` under OPTIONS > Files > Trusted Locations. Changing SECURELOAD/TRUSTEDPATHS is a security-setting change, which Claude must leave to the user (ask, give the steps).

**How to apply:** check `autocad_status` → `project_folder_trusted`, `dialogs_open`, `cmdactive` before long runs; if a dialog is open, tell the user its title instead of waiting. Several Claude sessions (e.g. cad-v19, showcase) share the one AutoCAD instance and its active document: never switch the active drawing, cancel a command or run long jobs while another session is mid-task. Related: [[feedback-no-keyboard-takeover]].
