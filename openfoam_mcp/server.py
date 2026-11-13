"""OpenFOAM MCP server: runs OpenFOAM inside WSL from Windows.

Lets an MCP client such as Claude Code copy tutorials, import cases written on
Windows, run meshing/solver commands (foreground or background jobs), follow
logs, read residuals and force output.

Configuration (environment variables, all optional):
  OPENFOAM_WSL_DISTRO   WSL distribution            (default: Ubuntu-24.04)
  OPENFOAM_BASHRC       openfoam.org environment   (default: /opt/openfoam14/etc/bashrc)
  OPENFOAM_ESI_BASHRC   openfoam.com (ESI) env     (default: /usr/lib/openfoam/openfoam2606/etc/bashrc)

Every tool takes release="org" (OpenFOAM 14, foamRun/modules) or release="esi"
(v2606: overPimpleDyMFoam, overset, tabulated6DoFMotion). Each has its own run directory.

Run:  python server.py   (stdio transport; launched by the MCP client)
Needs: pip install mcp
"""
import json
import os
import re
import shlex
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

try:  # MCP Python SDK 2.x
    from mcp.server.mcpserver import MCPServer as _Server
except ImportError:  # SDK 1.x
    from mcp.server.fastmcp import FastMCP as _Server

DISTRO = os.environ.get("OPENFOAM_WSL_DISTRO", "Ubuntu-24.04")
BASHRC = os.environ.get("OPENFOAM_BASHRC", "/opt/openfoam14/etc/bashrc")
JOBS_FILE = Path(tempfile.gettempdir()) / "openfoam_mcp" / "jobs.json"
JOBS_FILE.parent.mkdir(parents=True, exist_ok=True)
CREATE_NO_WINDOW = 0x08000000

mcp = _Server("openfoam")

# Two side-by-side releases. They define the same variables, so each command
# loads exactly one. "org" = openfoam.org (Foundation), "esi" = openfoam.com.
RELEASES = {
    "org": BASHRC,
    "esi": os.environ.get("OPENFOAM_ESI_BASHRC", "/usr/lib/openfoam/openfoam2606/etc/bashrc"),
}


def _bashrc(release):
    key = (release or "org").lower()
    if key not in RELEASES:
        raise ValueError("release must be one of %s" % ", ".join(RELEASES))
    return RELEASES[key]


def _prelude(release):
    return """set -o pipefail
source {bashrc} >/dev/null 2>&1 || {{ echo "Cannot source {bashrc} (is this OpenFOAM release installed?)" >&2; exit 97; }}
mkdir -p "$FOAM_RUN"
resolve_case() {{
  local c="$1"
  if [[ "$c" =~ ^[A-Za-z]:[\\\\/] ]]; then wslpath -u "$c"
  elif [[ "$c" == /* ]]; then echo "$c"
  else echo "$FOAM_RUN/$c"; fi
}}
""".format(bashrc=_bashrc(release))


def _wsl(script, timeout=120, release="org"):
    """Run a bash script inside WSL with the chosen OpenFOAM environment loaded."""
    proc = subprocess.run(
        ["wsl.exe", "-d", DISTRO, "--", "bash", "-s"],
        input=(_prelude(release) + script).encode("utf-8"),
        capture_output=True,
        timeout=timeout,
        creationflags=CREATE_NO_WINDOW,
    )
    out = proc.stdout.decode("utf-8", "replace")
    err = proc.stderr.decode("utf-8", "replace")
    return proc.returncode, out, err


def _q(s):
    return shlex.quote(str(s))


def _unc(linux_path):
    """Windows path to a WSL file, usable by Claude Code's Read/Edit tools."""
    return "\\\\wsl.localhost\\%s%s" % (DISTRO, linux_path.replace("/", "\\"))


def _load_jobs():
    try:
        return json.loads(JOBS_FILE.read_text())
    except Exception:
        return {}


def _save_jobs(jobs):
    JOBS_FILE.write_text(json.dumps(jobs, indent=2))


def _case_info(case, release="org"):
    code, out, err = _wsl('d=$(resolve_case %s); echo "$d"; test -d "$d" && echo EXISTS || echo MISSING' % _q(case), 30, release=release)
    lines = out.strip().splitlines()
    if not lines:
        raise RuntimeError(err.strip() or "could not resolve case path")
    return lines[0], (len(lines) > 1 and lines[1] == "EXISTS")


@mcp.tool()
def openfoam_info(release: str = "org") -> dict:
    """OpenFOAM version, run directory, CPU count and key solver/utility availability."""
    code, out, err = _wsl(
        'echo "version=$WM_PROJECT_VERSION"; echo "project_dir=$WM_PROJECT_DIR"; '
        'echo "run_dir=$FOAM_RUN"; echo "tutorials=$FOAM_TUTORIALS"; echo "cpus=$(nproc)"; '
        'for x in blockMesh snappyHexMesh surfaceFeatures checkMesh foamRun simpleFoam pimpleFoam '
        'overPimpleDyMFoam decomposePar reconstructPar foamToVTK foamPostProcess mpirun paraview; do '
        'command -v $x >/dev/null && echo "tool:$x=yes" || echo "tool:$x=no"; done', 60, release=release)
    info, tools = {}, {}
    for line in out.splitlines():
        if line.startswith("tool:"):
            k, v = line[5:].split("=", 1)
            tools[k] = v == "yes"
        elif "=" in line:
            k, v = line.split("=", 1)
            info[k] = v
    info["tools"] = tools
    info["distro"] = DISTRO
    if "run_dir" in info:
        info["run_dir_windows"] = _unc(info["run_dir"])
    if code:
        info["error"] = err.strip()
    return info


@mcp.tool()
def openfoam_list_tutorials(filter: str = "", limit: int = 200, release: str = "org") -> list:
    """List tutorial case paths (relative to $FOAM_TUTORIALS), optionally filtered by substring."""
    code, out, err = _wsl(
        'cd "$FOAM_TUTORIALS" && find . -name controlDict -path "*/system/*" | '
        'sed -e "s#^\\./##" -e "s#/system/controlDict##" | sort', 60, release=release)
    cases = [c for c in out.splitlines() if filter.lower() in c.lower()]
    return cases[:limit]


@mcp.tool()
def openfoam_copy_tutorial(tutorial: str, case_name: str, overwrite: bool = False, release: str = "org") -> dict:
    """Copy a tutorial (e.g. "incompressibleFluid/pitzDaily") into the run directory as case_name."""
    script = (
        'src="$FOAM_TUTORIALS/"%s; dst="$FOAM_RUN/"%s\n'
        'test -d "$src" || { echo "no such tutorial: $src"; exit 3; }\n'
        'if [ -e "$dst" ]; then if [ %s = 1 ]; then rm -rf "$dst"; else echo "exists: $dst"; exit 4; fi; fi\n'
        'cp -r "$src" "$dst" && echo "$dst"'
    ) % (_q(tutorial), _q(case_name), "1" if overwrite else "0")
    code, out, err = _wsl(script, 120, release=release)
    path = out.strip().splitlines()[-1] if out.strip() else ""
    return {"ok": code == 0, "case": path, "case_windows": _unc(path) if code == 0 else "", "message": (out + err).strip()}


@mcp.tool()
def openfoam_import_case(windows_path: str, case_name: str, overwrite: bool = False, release: str = "org") -> dict:
    """Copy a case folder from Windows (e.g. C:\\...\\transient_cfd\\case_01) into the WSL run directory.

    Running directly on /mnt/c is very slow; always import first.
    """
    script = (
        'src=$(wslpath -u %s); dst="$FOAM_RUN/"%s\n'
        'test -d "$src/system" || { echo "not an OpenFOAM case (no system/): $src"; exit 3; }\n'
        'if [ -e "$dst" ]; then if [ %s = 1 ]; then rm -rf "$dst"; else echo "exists: $dst"; exit 4; fi; fi\n'
        'cp -r "$src" "$dst" && find "$dst" -type f -name "Allrun*" -exec chmod +x {} + && echo "$dst"'
    ) % (_q(windows_path), _q(case_name), "1" if overwrite else "0")
    code, out, err = _wsl(script, 600, release=release)
    path = out.strip().splitlines()[-1] if out.strip() else ""
    return {"ok": code == 0, "case": path, "case_windows": _unc(path) if code == 0 else "", "message": (out + err).strip()}


@mcp.tool()
def openfoam_list_cases(release: str = "org") -> list:
    """List case directories in the run directory with their latest time and running state."""
    code, out, err = _wsl(
        'cd "$FOAM_RUN" || exit 0\n'
        'for d in */; do d=${d%/}; [ -d "$d/system" ] || continue;\n'
        ' t=$(ls -1 "$d" | grep -E "^[0-9.eE+-]+$" | sort -g | tail -1);\n'
        ' echo "$d|${t:-none}"; done', 60, release=release)
    out_list = []
    for line in out.splitlines():
        if "|" in line:
            name, latest = line.split("|", 1)
            out_list.append({"case": name, "latest_time": latest})
    return out_list


@mcp.tool()
def openfoam_run(case: str, command: str, background: bool = False, timeout_seconds: int = 1800, release: str = "org") -> dict:
    """Run a command in a case directory with the OpenFOAM environment.

    case: name under the run directory, absolute WSL path, or Windows path.
    command: e.g. "blockMesh", "./Allrun", "checkMesh", "foamRun", "decomposePar".
    Output goes to log.<first word of command>. Set background=True for long
    solver runs; then poll with openfoam_job_status.
    """
    log = "log." + re.sub(r"[^A-Za-z0-9_.-]", "_", Path(command.split()[0]).name)
    if background:
        # WSL kills processes left behind when a wsl.exe call returns, so the
        # job runs inside its own detached wsl.exe that lives as long as it does.
        path, exists = _case_info(case, release)
        if not exists:
            return {"ok": False, "message": "case not found: %s" % path}
        job = uuid.uuid4().hex[:8]
        pidfile = ".mcp_job_%s.pid" % job
        script = (
            "source %s >/dev/null 2>&1; cd %s || exit 2; echo $$ > %s; "
            "( %s ) > %s 2>&1; echo \"__EXIT_CODE=$?\" >> %s"
        ) % (_bashrc(release), _q(path), pidfile, command, _q(log), _q(log))
        flags = 0x00000008 | 0x00000200 | CREATE_NO_WINDOW  # DETACHED | NEW_PROCESS_GROUP
        try:
            proc = subprocess.Popen(["wsl.exe", "-d", DISTRO, "--", "bash", "-c", script],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, creationflags=flags | 0x01000000)
        except OSError:  # parent job object forbids breakaway
            proc = subprocess.Popen(["wsl.exe", "-d", DISTRO, "--", "bash", "-c", script],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, creationflags=flags)
        pid = None
        for _ in range(50):
            code, out, err = _wsl("cat %s 2>/dev/null" % _q(path + "/" + pidfile), 30, release=release)
            if out.strip().isdigit():
                pid = int(out.strip())
                break
            time.sleep(0.2)
        if pid is None:
            return {"ok": False, "message": "job did not start (no pid file)"}
        jobs = _load_jobs()
        jobs[job] = {"pid": pid, "case": path, "command": command, "log": log,
                     "started": time.time(), "windows_pid": proc.pid, "release": release}
        _save_jobs(jobs)
        return {"ok": True, "job_id": job, "pid": pid, "case": path, "log": log}
    script = (
        'd=$(resolve_case %s); cd "$d" || exit 2\n'
        '( %s ) > %s 2>&1; rc=$?\n'
        'echo "__EXIT_CODE=$rc"; tail -n 40 %s; exit $rc'
    ) % (_q(case), command, _q(log), _q(log))
    start = time.time()
    try:
        code, out, err = _wsl(script, timeout_seconds, release=release)
    except subprocess.TimeoutExpired:
        return {"ok": False, "message": "timed out after %ss; use background=True for long runs" % timeout_seconds}
    return {"ok": code == 0, "exit_code": code, "seconds": round(time.time() - start, 1),
            "log": log, "log_tail": out.split("\n", 1)[-1].strip(), "stderr": err.strip()[-2000:]}


@mcp.tool()
def openfoam_job_status(job_id: str = "", tail_lines: int = 25, release: str = "org") -> dict:
    """Status of background jobs (all, or one job_id): running/finished, last log lines, latest Time."""
    jobs = _load_jobs()
    sel = {job_id: jobs[job_id]} if job_id and job_id in jobs else jobs
    result = {}
    for jid, j in sel.items():
        script = (
            'kill -0 %d 2>/dev/null && echo STATE=running || echo STATE=finished\n'
            'cd %s 2>/dev/null && { grep -E "^Time = " %s | tail -1; grep "__EXIT_CODE" %s | tail -1; '
            'echo "----"; tail -n %d %s; }'
        ) % (j["pid"], _q(j["case"]), _q(j["log"]), _q(j["log"]), int(tail_lines), _q(j["log"]))
        code, out, err = _wsl(script, 30, release=j.get("release", "org"))
        m_time = re.search(r"^Time = (\S+)", out, re.M)
        m_exit = re.search(r"__EXIT_CODE=(\d+)", out)
        result[jid] = {
            "command": j["command"], "case": j["case"], "release": j.get("release", "org"),
            "state": "running" if "STATE=running" in out else "finished",
            "exit_code": int(m_exit.group(1)) if m_exit else None,
            "latest_time": m_time.group(1) if m_time else None,
            "elapsed_s": round(time.time() - j["started"]),
            "log_tail": out.split("----", 1)[-1].strip(),
        }
    return result


@mcp.tool()
def openfoam_stop_job(job_id: str, release: str = "org") -> str:
    """Stop a background job (sends SIGTERM to its process group)."""
    jobs = _load_jobs()
    if job_id not in jobs:
        return "unknown job"
    _wsl("kill -TERM -- -%d 2>/dev/null || kill -TERM %d 2>/dev/null; echo done" % (jobs[job_id]["pid"], jobs[job_id]["pid"]), 30, release=jobs[job_id].get("release", "org"))
    return "stop signal sent to job %s" % job_id


@mcp.tool()
def openfoam_tail_log(case: str, log: str = "", lines: int = 60, release: str = "org") -> str:
    """Last lines of a case log (default: most recently modified log.* file)."""
    script = (
        'd=$(resolve_case %s); cd "$d" || exit 2\n'
        'f=%s; [ -z "$f" ] && f=$(ls -t log.* 2>/dev/null | head -1)\n'
        '[ -n "$f" ] || { echo "no log files"; exit 0; }\n'
        'echo "== $f =="; tail -n %d "$f"'
    ) % (_q(case), _q(log), int(lines))
    return _wsl(script, 30, release=release)[1].strip()


@mcp.tool()
def openfoam_residuals(case: str, log: str = "", points: int = 20, release: str = "org") -> dict:
    """Parse initial residuals per field over time from a solver log (default: newest log.*)."""
    script = (
        'd=$(resolve_case %s); cd "$d" || exit 2\n'
        'f=%s; [ -z "$f" ] && f=$(ls -t log.* 2>/dev/null | head -1); cat "$f"'
    ) % (_q(case), _q(log))
    text = _wsl(script, 60, release=release)[1]
    series, t = {}, None
    for line in text.splitlines():
        m = re.match(r"^Time = (\S+)", line)
        if m:
            t = m.group(1)
            continue
        m = re.search(r"Solving for (\w+), Initial residual = ([\d.eE+-]+)", line)
        if m and t is not None:
            series.setdefault(m.group(1), {})[t] = float(m.group(2))  # keep last per time step
    out = {}
    for field, vals in series.items():
        items = list(vals.items())
        step = max(1, len(items) // max(1, points))
        out[field] = {"latest": items[-1], "samples": items[::step][-points:]}
    return {"times_parsed": len({k for v in series.values() for k in v}), "fields": out}


@mcp.tool()
def openfoam_post_data(case: str, function: str = "", lines: int = 15, release: str = "org") -> dict:
    """Read postProcessing output (forces, forceCoeffs, probes...): file list + last lines of each .dat."""
    script = (
        'd=$(resolve_case %s); cd "$d/postProcessing" 2>/dev/null || { echo "no postProcessing directory"; exit 0; }\n'
        'find . -type f \\( -name "*.dat" -o -name "*.xy" -o -name "*.csv" \\) | grep -i -- %s | sort | while read f; do\n'
        ' echo "### $f"; head -n 5 "$f" | grep "^#"; tail -n %d "$f"; done'
    ) % (_q(case), _q(function or "."), int(lines))
    text = _wsl(script, 60, release=release)[1]
    files = {}
    cur = None
    for line in text.splitlines():
        if line.startswith("### "):
            cur = line[4:]
            files[cur] = []
        elif cur:
            files[cur].append(line)
    return files or {"message": text.strip()}


@mcp.tool()
def openfoam_case_path(case: str, release: str = "org") -> dict:
    """WSL path and Windows (\\\\wsl.localhost) path of a case, for reading/editing its dictionaries."""
    path, exists = _case_info(case, release)
    return {"wsl_path": path, "windows_path": _unc(path), "exists": exists}


@mcp.tool()
def openfoam_shell(command: str, case: str = "", timeout_seconds: int = 300, release: str = "org") -> dict:
    """Run an arbitrary bash command in WSL with OpenFOAM loaded (cwd = case or run directory)."""
    script = ('d=$(resolve_case %s); cd "$d" || exit 2\n' % _q(case)) if case else 'cd "$FOAM_RUN"\n'
    code, out, err = _wsl(script + command, timeout_seconds, release=release)
    return {"exit_code": code, "stdout": out[-8000:], "stderr": err[-4000:]}


if __name__ == "__main__":
    mcp.run()
