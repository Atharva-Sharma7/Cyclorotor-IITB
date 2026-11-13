"""AutoCAD MCP server (Windows, COM automation).

Drives a running AutoCAD (any 2010+ release, incl. Mechanical) through its
ActiveX/COM interface so an MCP client such as Claude Code can send commands,
evaluate AutoLISP, load LISP files, inspect entities and take screenshots.

Version 2 (2026-11-12): built for unattended use.
* autocad_eval_lisp no longer writes and (load)s a temporary .lsp file. Every such
  file raised AutoCAD's "Security - Unsigned Executable File" prompt (Load Once /
  Do Not Load), which blocked the call until somebody clicked. The expression now
  goes into a plain-text payload that a short command-line form reads and runs
  with (eval (read ...)): the same as typing it at the command line, which AutoCAD
  never prompts for.
* autocad_load_lisp keeps AutoCAD's own (load ...), so AutoCAD's file security
  still applies to .lsp files on disk (also to (load ...) calls inside them).
  Trust the project folder once in AutoCAD (OPTIONS > Files > Trusted Locations,
  entry "<folder>\\..." to include subfolders) and loads stop prompting.
  autocad_status reports SECURELOAD, the trusted locations and whether the
  project folder is trusted; autocad_load_lisp warns when a folder is not.
* Blocked states are reported instead of hanging: a command waiting for input
  (CMDACTIVE and its prompt) or a dialog box open in AutoCAD (its title, found
  from the window list without COM).
* New tools: autocad_cancel (cancels the waiting command through COM; no
  keystrokes are sent to any window) and autocad_start (starts AutoCAD through
  COM when it is not running).
* autocad_screenshot captures only AutoCAD's own window (PrintWindow) and no longer
  brings it to the front, so other applications on the desktop are never captured.
Tool names and parameters are unchanged, so existing scripts keep working.

Run:  python server.py        (stdio transport; launched by the MCP client)
Needs: pip install mcp pywin32 pillow
"""
import ctypes
import os
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

import pythoncom
import pywintypes
import win32com.client
import win32gui
import win32process
try:  # MCP Python SDK 2.x
    from mcp.server.mcpserver import MCPServer as _Server, Image
except ImportError:  # SDK 1.x
    from mcp.server.fastmcp import FastMCP as _Server, Image

mcp = _Server("autocad")

try:  # real pixel coordinates for screenshots on scaled (high-DPI) displays
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

PROG_ID = "AutoCAD.Application"
WORK_DIR = Path(tempfile.gettempdir()) / "autocad_mcp"
WORK_DIR.mkdir(parents=True, exist_ok=True)
PROJECT_ROOT = Path(__file__).resolve().parents[1]   # folder that holds .mcp.json
RPC_REJECTED = (-2147418111, -2147417846)  # call rejected / server busy
CREATE_NO_WINDOW = 0x08000000


class AcadBusy(RuntimeError):
    """AutoCAD rejected automation calls for too long (busy, or a dialog box is open)."""


# ------------------------------------------------------------------ helpers
def _acad_pids():
    try:
        out = subprocess.check_output('tasklist /FI "IMAGENAME eq acad.exe" /FO CSV /NH', text=True,
                                      creationflags=CREATE_NO_WINDOW)
        return {int(l.split('","')[1]) for l in out.splitlines() if l.lower().startswith('"acad.exe"')}
    except Exception:
        return set()


def _dialogs():
    """(main window enabled?, titles of dialog windows) for AutoCAD, read from the window
    list only (no COM call, so it works while AutoCAD is blocked)."""
    pids, wins = _acad_pids(), []

    def cb(h, _):
        if win32gui.IsWindowVisible(h) and win32process.GetWindowThreadProcessId(h)[1] in pids:
            wins.append(h)
    win32gui.EnumWindows(cb, None)
    main = [h for h in wins if win32gui.GetWindowText(h).startswith("AutoCAD")]
    enabled = all(win32gui.IsWindowEnabled(h) for h in main) if main else True
    titles = [win32gui.GetWindowText(h) for h in wins
              if h not in main and win32gui.GetWindowText(h)
              and (win32gui.GetClassName(h) == "#32770" or (not enabled and win32gui.IsWindowEnabled(h)))]
    return enabled, titles


def _dialog_hint():
    try:
        enabled, titles = _dialogs()
    except Exception:
        return "AutoCAD may be busy or showing a dialog box."
    if titles:
        hint = "A dialog box is open in AutoCAD: %s. It must be answered in AutoCAD." % ", ".join(repr(t) for t in titles)
        if any("Executable" in t or "Security" in t for t in titles):
            hint += (" This is AutoCAD's SECURELOAD prompt for a .lsp outside the trusted locations; add the folder "
                     "under OPTIONS > Files > Trusted Locations (e.g. '%s\\...') to stop it." % PROJECT_ROOT)
        return hint
    if not enabled:
        return "The AutoCAD window is disabled, so a modal dialog box is open; look at the AutoCAD window."
    return "AutoCAD is busy (probably still running a previous command or LISP evaluation)."


def _retry(fn, attempts=40, delay=0.25):
    """AutoCAD rejects COM calls while it is busy or a dialog box is open; retry briefly."""
    last = None
    for _ in range(attempts):
        try:
            return fn()
        except pywintypes.com_error as exc:
            if exc.hresult in RPC_REJECTED:
                last = exc
                time.sleep(delay)
                continue
            raise
        except AttributeError as exc:
            # Late-bound dispatch fails transiently while AutoCAD regenerates or a dialog is open.
            last = exc
            time.sleep(delay)
    raise AcadBusy("AutoCAD is not accepting automation calls. %s (%s)" % (_dialog_hint(), last))


def _ready_doc(deadline):
    """(app, doc, CMDACTIVE, prompt) once AutoCAD accepts calls. While AutoCAD is merely busy
    (e.g. another session's long LISP run) keep waiting until `deadline`; return at once when a
    dialog box blocks it, since only a person can answer that. Raises AcadBusy on failure."""
    while True:
        try:
            app = _acad()
            doc = _doc()
            ca, lp = _cmd_state(doc)
            return app, doc, ca, lp
        except AcadBusy:
            enabled, titles = _dialogs()
            if titles or not enabled or time.time() >= deadline:
                raise
            time.sleep(1.0)


def _acad():
    pythoncom.CoInitialize()
    try:
        return _retry(lambda: win32com.client.GetActiveObject(PROG_ID))
    except pywintypes.com_error:
        raise RuntimeError("AutoCAD is not running. Call autocad_start, or start AutoCAD and retry.")


def _doc():
    app = _acad()
    if _retry(lambda: app.Documents.Count) == 0:
        _retry(lambda: app.Documents.Add())
    return _retry(lambda: app.ActiveDocument)


def _wait_idle(app, timeout):
    """Wait until AutoCAD has finished processing queued commands."""
    end = time.time() + timeout
    while time.time() < end:
        try:
            state = app.GetAcadState()
            if state.IsQuiescent:
                return True
        except (pywintypes.com_error, AttributeError):
            pass
        time.sleep(0.2)
    return False


def _lisp_path(p):
    return str(p).replace("\\", "/")


def _var(doc, name):
    return _retry(lambda: doc.GetVariable(name))


def _cmd_state(doc):
    """(CMDACTIVE, last prompt). CMDACTIVE bits: 1 command, 2 transparent, 4 script, 8 dialog."""
    ca = int(_var(doc, "CMDACTIVE"))
    try:
        lp = str(_var(doc, "LASTPROMPT"))
    except pywintypes.com_error:
        lp = ""
    return ca, lp.strip()


def _norm(p):
    return os.path.normcase(os.path.normpath(os.path.expandvars(str(p).strip().strip('"'))))


def _trust_info(doc, folder):
    """SECURELOAD level, trusted locations and whether `folder` is trusted."""
    try:
        sl = int(_var(doc, "SECURELOAD"))
        tp = str(_var(doc, "TRUSTEDPATHS") or "")
    except (pywintypes.com_error, AcadBusy):
        return {"secureload": None, "trustedpaths": None, "trusted": None}
    f = _norm(folder)
    trusted = sl == 0
    for entry in tp.split(";"):
        e = entry.strip()
        if not e:
            continue
        sub = e.endswith("...")
        base = _norm(e[:-3] if sub else e)
        if f == base or (sub and f.startswith(base.rstrip("\\") + "\\")):
            trusted = True
    if f.startswith(_norm(os.environ.get("ProgramFiles", r"C:\Program Files")) + "\\autodesk"):
        trusted = True   # AutoCAD always trusts its own install folders
    return {"secureload": sl, "trustedpaths": tp, "trusted": trusted}


def _payload(src, width=160):
    """AutoLISP source -> text for (read): comments removed outside strings ("; ..." and
    ";| ... |;") and long lines wrapped at whitespace outside strings, because the reader
    form below collects the text with read-line."""
    out, line, i, n, in_str = [], 0, 0, len(src), False
    while i < n:
        c = src[i]
        if in_str:
            out.append(c)
            line += 1
            if c == "\\" and i + 1 < n:
                out.append(src[i + 1])
                line += 1
                i += 2
                continue
            if c == '"':
                in_str = False
            elif c == "\n":
                line = 0
            i += 1
            continue
        if c == '"':
            in_str = True
        elif c == ";":
            if src.startswith(";|", i):
                j = src.find("|;", i + 2)
                i = n if j < 0 else j + 2
                out.append(" ")
                line += 1
            else:
                j = src.find("\n", i)
                i = n if j < 0 else j
            continue
        elif c in "\r\n":
            out.append("\n")
            line = 0
            i += 1
            continue
        elif c in " \t" and line >= width:
            out.append("\n")
            line = 0
            i += 1
            continue
        out.append(c)
        line += 1
        i += 1
    return "".join(out)


# Command-line form that reads the payload as TEXT and evaluates it. No executable file is
# loaded, so AutoCAD's SECURELOAD check does not apply (exactly as when typing at the
# command line). The result or error message is written to the result file.
_READER = ('(progn (vl-load-com)'
           '(setq *mcp-in* (open "%s" "r") *mcp-src* "")'
           '(while (setq *mcp-ln* (read-line *mcp-in*)) (setq *mcp-src* (strcat *mcp-src* *mcp-ln* "\\n")))'
           '(close *mcp-in*)'
           '(setq *mcp-res* (vl-catch-all-apply (function (lambda () (eval (read *mcp-src*)))) nil) *mcp-src* nil)'
           '(setq *mcp-f* (open "%s" "w"))'
           '(write-line (if (vl-catch-all-error-p *mcp-res*) (strcat "ERROR: " (vl-catch-all-error-message *mcp-res*))'
           ' (vl-prin1-to-string *mcp-res*)) *mcp-f*)'
           '(close *mcp-f*)(princ))\n')


def _read_text(p):
    data = p.read_bytes()
    for enc in ("utf-8", "mbcs"):
        try:
            return data.decode(enc).strip()
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("latin-1").strip()


def _timeout_report(doc, timeout):
    try:
        ca, lp = _cmd_state(doc)
    except AcadBusy as exc:
        return "TIMEOUT after %.0fs: %s" % (timeout, exc)
    if ca & 3:
        return ("TIMEOUT after %.0fs: AutoCAD is waiting inside a command (CMDACTIVE=%d, prompt: %r). "
                "Answer it with autocad_command or clear it with autocad_cancel." % (timeout, ca, lp[-200:]))
    return "TIMEOUT: no result after %.0fs (AutoCAD may still be computing; CMDACTIVE=%d)." % (timeout, ca)


# ------------------------------------------------------------------ tools
@mcp.tool()
def autocad_status() -> dict:
    """Report AutoCAD version, open drawings, the active drawing, whether a command or a
    dialog box is pending, and the LISP file security settings: SECURELOAD, the trusted
    locations and whether the project folder is trusted (untrusted .lsp loads make AutoCAD
    ask 'Load Once')."""
    enabled, titles = _dialogs()
    try:
        app, doc, ca, lp = _ready_doc(time.time() + 5.0)
    except AcadBusy as exc:
        return {"busy": str(exc), "dialogs_open": titles, "main_window_enabled": enabled,
                "project_folder": str(PROJECT_ROOT)}
    ti = _trust_info(doc, PROJECT_ROOT)
    return {
        "application": _retry(lambda: app.Name),
        "version": _retry(lambda: app.Version),
        "open_documents": [_retry(lambda i=i: app.Documents.Item(i).Name)
                           for i in range(_retry(lambda: app.Documents.Count))],
        "active_document": _retry(lambda: doc.FullName) or _retry(lambda: doc.Name),
        "modelspace_entities": _retry(lambda: doc.ModelSpace.Count),
        "idle": _wait_idle(app, 0.5),
        "cmdactive": ca,
        "last_prompt": lp[-200:],
        "dialogs_open": titles,
        "secureload": ti["secureload"],
        "trusted_locations": ti["trustedpaths"],
        "project_folder": str(PROJECT_ROOT),
        "project_folder_trusted": ti["trusted"],
    }


@mcp.tool()
def autocad_command(command: str, wait_seconds: float = 60.0) -> str:
    """Send a command line to AutoCAD exactly as typed (e.g. "_ZOOM _E", "LINE 0,0 10,10 ").

    A trailing Enter is added. Waits until AutoCAD is idle (or wait_seconds) and reports
    a command left waiting for input. Prefer autocad_eval_lisp with (command ...) for
    interactive commands; clear a leftover prompt with autocad_cancel.
    """
    try:
        app, doc, _, _ = _ready_doc(time.time() + wait_seconds)
    except AcadBusy as exc:
        return "BLOCKED: %s" % exc
    text = command if command.endswith(("\n", "\r")) else command + "\n"
    _retry(lambda: doc.SendCommand(text))
    idle = _wait_idle(app, wait_seconds)
    try:
        ca, lp = _cmd_state(doc)
    except AcadBusy as exc:
        return "sent; %s" % exc
    if ca & 3:
        return ("sent; AutoCAD is waiting inside a command (CMDACTIVE=%d, prompt: %r). "
                "Answer it with autocad_command or clear it with autocad_cancel." % (ca, lp[-200:]))
    return "sent" + ("" if idle else " (AutoCAD still busy after %.0fs)" % wait_seconds)


@mcp.tool()
def autocad_eval_lisp(expression: str, timeout_seconds: float = 120.0) -> str:
    """Evaluate AutoLISP in the active drawing and return the printed value of the last form.

    Runs like code typed at the command line: no .lsp file is loaded, so AutoCAD never asks
    'Load Once'. Several forms and ; comments are allowed. Errors are caught and returned as
    "ERROR: ...". If AutoCAD is waiting inside a command the call returns "BLOCKED: ..." without
    sending anything; clear it with autocad_cancel. While AutoCAD is busy with earlier work the
    call waits (up to timeout_seconds); a dialog box open in AutoCAD returns "BLOCKED: ..." at once
    with its title. Example: "(getvar \\"ACADVER\\")".
    Note: an AutoLISP error raised after a (command ...) call can come back as a plain nil, so
    have long scripts return a tagged list, e.g. (list "ok" ...).
    """
    deadline = time.time() + timeout_seconds
    try:
        app, doc, ca, lp = _ready_doc(deadline)
    except AcadBusy as exc:
        return "BLOCKED: %s" % exc
    if ca & 3:
        return ("BLOCKED: AutoCAD is waiting inside a command (CMDACTIVE=%d, prompt: %r). "
                "Answer it with autocad_command or clear it with autocad_cancel." % (ca, lp[-200:]))
    tag = uuid.uuid4().hex
    src = WORK_DIR / ("expr_%s.txt" % tag)
    out = WORK_DIR / ("result_%s.txt" % tag)
    src.write_text("(progn\n%s\n)\n" % _payload(expression), encoding="utf-8")
    try:
        _retry(lambda: doc.SendCommand(_READER % (_lisp_path(src), _lisp_path(out))))
        end = max(deadline, time.time() + 5.0)
        while time.time() < end:
            if out.exists():
                time.sleep(0.05)
                try:
                    return _read_text(out)
                except PermissionError:
                    pass
            time.sleep(0.1)
        return _timeout_report(doc, timeout_seconds)
    finally:
        for p in (src, out):
            try:
                p.unlink()
            except OSError:
                pass


@mcp.tool()
def autocad_load_lisp(path: str, then_run: str = "", wait_seconds: float = 600.0) -> str:
    """Load an AutoLISP (.lsp) file into the active drawing with AutoCAD's own (load),
    optionally then run a command (e.g. then_run="CY18").

    AutoCAD's file security applies: with SECURELOAD=1 a file outside the trusted locations
    makes AutoCAD ask 'Load Once' (also for every (load ...) inside the file) and the call waits
    for that click. The result says when the folder is not trusted. To load without prompts the
    user adds the folder once under OPTIONS > Files > Trusted Locations ("<folder>\\..." includes
    subfolders). Claude must not change SECURELOAD or the trusted locations itself.
    """
    p = Path(path).expanduser().resolve()
    if not p.exists():
        return "File not found: %s" % p
    try:
        _, doc, _, _ = _ready_doc(time.time() + wait_seconds)
    except AcadBusy as exc:
        return "BLOCKED: %s" % exc
    ti = _trust_info(doc, p.parent)
    note = ""
    if ti["secureload"] == 2 and not ti["trusted"]:
        return ("NOT LOADED: SECURELOAD=2 loads only from trusted locations and %s is not one. "
                "Ask the user to add it under OPTIONS > Files > Trusted Locations." % p.parent)
    if ti["secureload"] == 1 and not ti["trusted"]:
        note = (" [note: %s is not a trusted location, so AutoCAD asked or will ask 'Load Once' for this file; "
                "the user can add '%s\\...' under OPTIONS > Files > Trusted Locations to stop the prompts]"
                % (p.parent, PROJECT_ROOT))
    result = autocad_eval_lisp('(load "%s")' % _lisp_path(p), wait_seconds)
    if result.startswith(("ERROR", "TIMEOUT", "BLOCKED")):
        return result + note
    msg = "loaded %s -> %s%s" % (p.name, result, note)
    if then_run:
        msg += "; " + then_run + ": " + autocad_command(then_run, wait_seconds)
    return msg


@mcp.tool()
def autocad_cancel() -> dict:
    """Cancel the command AutoCAD is waiting in (sends Ctrl+C twice through COM; nothing is
    typed into any window). Does nothing when no command is active. It cannot close a dialog
    box: those have to be answered in AutoCAD."""
    try:
        app, doc, ca0, lp0 = _ready_doc(time.time() + 10.0)
    except AcadBusy as exc:
        return {"blocked": str(exc)}
    ca, n = ca0, 0
    while ca & 3 and n < 4:
        _retry(lambda: doc.SendCommand("\x03\x03"))
        _wait_idle(app, 2)
        ca, _ = _cmd_state(doc)
        n += 1
    return {"cmdactive_before": ca0, "prompt_before": lp0[-200:], "cancels_sent": n, "cmdactive_after": ca}


@mcp.tool()
def autocad_start(timeout_seconds: float = 300.0) -> dict:
    """Start AutoCAD through COM when it is not running (otherwise attach to the running
    instance), make it visible, open a drawing if none is open and wait until it is idle."""
    pythoncom.CoInitialize()
    started = False
    try:
        app = win32com.client.GetActiveObject(PROG_ID)
    except pywintypes.com_error:
        app = win32com.client.Dispatch(PROG_ID)
        started = True
    end, ready = time.time() + timeout_seconds, False
    while time.time() < end:
        try:
            app.Visible = True
            if app.Documents.Count == 0:
                app.Documents.Add()
            if _wait_idle(app, 2):
                ready = True
                break
        except (pywintypes.com_error, AttributeError):
            time.sleep(2)
    res = {"started": started, "ready": ready}
    if ready:
        res.update(autocad_status())
    return res


@mcp.tool()
def autocad_list_entities(limit: int = 200, layer: str = "") -> dict:
    """List model-space entities (type, layer, handle), optionally filtered by layer."""
    doc = _doc()
    ms = _retry(lambda: doc.ModelSpace)
    count = _retry(lambda: ms.Count)
    items, by_type = [], {}
    for i in range(count):
        ent = _retry(lambda i=i: ms.Item(i))
        lay = _retry(lambda: ent.Layer)
        if layer and lay.upper() != layer.upper():
            continue
        name = _retry(lambda: ent.ObjectName)
        by_type[name] = by_type.get(name, 0) + 1
        if len(items) < limit:
            items.append({"type": name, "layer": lay, "handle": _retry(lambda: ent.Handle)})
    return {"total": count, "by_type": by_type, "entities": items}


@mcp.tool()
def autocad_layers() -> list:
    """List layers with colour, on/off and frozen state."""
    doc = _doc()
    lays = _retry(lambda: doc.Layers)
    out = []
    for i in range(_retry(lambda: lays.Count)):
        l = _retry(lambda i=i: lays.Item(i))
        out.append({"name": l.Name, "color": l.Color, "on": bool(l.LayerOn), "frozen": bool(l.Freeze)})
    return out


@mcp.tool()
def autocad_zoom_extents() -> str:
    """Zoom the active viewport to the drawing extents."""
    app = _acad()
    _retry(lambda: app.ZoomExtents())
    return "ok"


def _print_window(hwnd):
    """Pixels of one window via PrintWindow (works when it is covered, no focus change)."""
    import win32ui
    from PIL import Image as PILImage
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    w, h = r - l, b - t
    if w <= 0 or h <= 0:
        return None
    hdc = win32gui.GetWindowDC(hwnd)
    src = win32ui.CreateDCFromHandle(hdc)
    mem = src.CreateCompatibleDC()
    bmp = win32ui.CreateBitmap()
    bmp.CreateCompatibleBitmap(src, w, h)
    mem.SelectObject(bmp)
    try:
        ok = ctypes.windll.user32.PrintWindow(hwnd, mem.GetSafeHdc(), 2)   # PW_RENDERFULLCONTENT
        img = PILImage.frombuffer("RGB", (w, h), bmp.GetBitmapBits(True), "raw", "BGRX", 0, 1)
    finally:
        win32gui.DeleteObject(bmp.GetHandle())
        mem.DeleteDC()
        src.DeleteDC()
        win32gui.ReleaseDC(hwnd, hdc)
    if not ok or img.getbbox() is None:
        return None
    return img


@mcp.tool()
def autocad_screenshot(max_width: int = 1600) -> Image:
    """Capture the AutoCAD main window as a PNG so the drawing can be inspected.

    Only AutoCAD's own window is captured (other applications on the screen never are) and
    the window is not brought to the front. A minimised window is restored without focus."""
    from PIL import ImageGrab
    app = _acad()
    hwnd = _retry(lambda: app.HWND)
    if win32gui.IsIconic(hwnd):
        win32gui.ShowWindow(hwnd, 4)   # SW_SHOWNOACTIVATE
        time.sleep(0.5)
    img = _print_window(hwnd)
    if img is None:   # fallback: screen grab of the window rectangle (may include overlapping windows)
        img = ImageGrab.grab(bbox=win32gui.GetWindowRect(hwnd), all_screens=True)
    if img.width > max_width:
        img = img.resize((max_width, int(img.height * max_width / img.width)))
    path = WORK_DIR / "screenshot.png"
    img.save(path)
    return Image(path=str(path))


@mcp.tool()
def autocad_save(path: str = "") -> str:
    """Save the active drawing (to path if given, e.g. C:/work/rotor.dwg)."""
    doc = _doc()
    if path:
        _retry(lambda: doc.SaveAs(str(Path(path).expanduser().resolve())))
    else:
        _retry(lambda: doc.Save())
    return "saved " + (_retry(lambda: doc.FullName) or "")


@mcp.tool()
def autocad_new_drawing() -> str:
    """Open a new blank drawing and make it active."""
    app = _acad()
    doc = _retry(lambda: app.Documents.Add())
    return "new drawing " + _retry(lambda: doc.Name)


if __name__ == "__main__":
    mcp.run()
