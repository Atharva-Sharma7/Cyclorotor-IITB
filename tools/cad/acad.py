"""Thin CLI over the project's AutoCAD MCP server functions (autocad_mcp/server.py),
so the same COM tools can be used from a shell before the MCP server is loaded.
Usage: python tools/cad/acad.py status | lisp "<expr>" | cmd "<command>" | load <file> [CMD]
       | shot <out.png> | save <path.dwg> | new | ents | cancel | start
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "autocad_mcp"))
import server as S  # noqa: E402

a = sys.argv[1:]
op = a[0]
if op == "status":
    print(S.autocad_status())
elif op == "lisp":
    print(S.autocad_eval_lisp(a[1], float(a[2]) if len(a) > 2 else 300))
elif op == "cmd":
    print(S.autocad_command(a[1], float(a[2]) if len(a) > 2 else 600))
elif op == "load":
    print(S.autocad_load_lisp(a[1], a[2] if len(a) > 2 else "", 900))
elif op == "shot":
    img = S.autocad_screenshot()
    shutil.copy(S.WORK_DIR / "screenshot.png", a[1]); print("saved", a[1])
elif op == "save":
    print(S.autocad_save(a[1]))
elif op == "new":
    print(S.autocad_new_drawing())
elif op == "ents":
    r = S.autocad_list_entities(5); print(r["total"], r["by_type"])
elif op == "cancel":
    print(S.autocad_cancel())
elif op == "start":
    print(S.autocad_start())
