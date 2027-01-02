#!/usr/bin/env python3
"""Which install commands honour a 7-day release cooldown?

Usage: python3 -I run.py [out_dir]

Needs Linux (run there) or macOS (not tried), Python 3.12+, Node 22+ and npm on PATH. Downloads the pinned
package managers from npm and PyPI into a temporary folder and installs two small
packages with them (electron-to-chromium, boto3). Every case gets its own HOME and
cache, and the tools see none of your environment variables except PATH.

Writes results.json and table.md to out_dir (default: next to this file).
Exit 2 if a control failed or the newest release is too old to test anything.
"""
import datetime as dt, glob, json, os, re, shutil, subprocess, sys, tempfile, urllib.request

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
DAYS, NPM_PKG, PY_PKG = 7, "electron-to-chromium", "boto3"
NOW = dt.datetime.now(dt.timezone.utc)
CUT = NOW - dt.timedelta(days=DAYS)
WORK = tempfile.mkdtemp(prefix="cooldown-")

JS = [("npm", "10.9.11", "7"), ("npm", "11.21.3", "7"), ("npm", "12.2.3", "7"),
      ("pnpm", "10.34.10", "10080"), ("pnpm", "11.1.2", "10080"), ("pnpm", "11.1.3", "10080"),
      ("pnpm", "12.31.0", "10080"), ("yarn", "4.10.3", '"7d"'), ("yarn", "4.10.3", "10080"),
      ("yarn", "4.19.0", '"7d"'), ("bun", "1.5.0", "604800")]
PY = [("pip", "24.0"), ("pip", "25.3"), ("pip", "26.3.1"), ("uv", "0.14.0")]


def when(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def fetch(url):
    return json.load(urllib.request.urlopen(url, timeout=60))


def newest_and_old(published):
    key = lambda v: tuple(int(x) for x in v.split("."))
    stable = {v: t for v, t in published.items() if v.replace(".", "").isdigit()}
    return max(stable, key=key), max((v for v, t in stable.items() if t < CUT), key=key)


reg = fetch(f"https://registry.npmjs.org/{NPM_PKG}")
js_times = {v: when(reg["time"][v]) for v in reg["versions"]}
JS_NEW, JS_OLD = newest_and_old(js_times)
py = fetch(f"https://pypi.org/pypi/{PY_PKG}/json")
py_times = {v: min(when(f["upload_time_iso_8601"]) for f in fs) for v, fs in py["releases"].items()
            if fs and not all(f["yanked"] for f in fs)}
PY_NEW, PY_OLD = newest_and_old(py_times)
for name, v, t in [(NPM_PKG, JS_NEW, js_times[JS_NEW]), (PY_PKG, PY_NEW, py_times[PY_NEW])]:
    if t < CUT:
        print(f"INCOMPLETE: newest {name} {v} is older than {DAYS} days, so nothing can be tested today")
        sys.exit(2)


def env(d, extra=None):
    os.makedirs(d + "/home", exist_ok=True)
    e = {"PATH": os.environ["PATH"], "HOME": d + "/home", "XDG_CACHE_HOME": d + "/xdg",
         "XDG_CONFIG_HOME": d + "/xdgc", "XDG_DATA_HOME": d + "/xdgd", "npm_config_cache": d + "/npmc",
         "YARN_GLOBAL_FOLDER": d + "/yg", "YARN_ENABLE_GLOBAL_CACHE": "false", "YARN_ENABLE_TELEMETRY": "0",
         "BUN_INSTALL_CACHE_DIR": d + "/bunc", "UV_CACHE_DIR": d + "/uvc", "PIP_CACHE_DIR": d + "/pipc",
         "PIP_CONFIG_FILE": os.devnull, "COREPACK_ENABLE_STRICT": "0"}
    e.update(extra or {})
    return e


def sh(cmd, d, cwd=None, extra=None):
    p = subprocess.run(cmd, cwd=cwd or d + "/p", env=env(d, extra), capture_output=True, text=True, timeout=600)
    text = re.sub(r"/(home|Users)/[^/\s]+", "~", (p.stdout + p.stderr).replace(d, "<dir>"))
    return p.returncode, text[-600:]


def fresh():
    d = tempfile.mkdtemp(dir=WORK)
    os.makedirs(d + "/p")
    return d


def tool_bin(tool, version):
    d = fresh()
    if tool in ("pip", "uv"):
        sh([sys.executable, "-m", "venv", "venv"], d, d)
        code, out = sh([d + "/venv/bin/pip", "install", "-q", f"{tool}=={version}"], d, d)
        path = f"{d}/venv/bin/{tool}"
    else:
        package = "@yarnpkg/cli-dist" if tool == "yarn" else tool
        with open(d + "/package.json", "w") as f:
            json.dump({"name": "tool", "version": "1.0.0"}, f)
        code, out = sh(["npm", "install", "--no-audit", "--no-fund", f"{package}@{version}"], d, d)
        path = f"{d}/node_modules/.bin/{tool}"
    if code:
        sys.exit(f"INCOMPLETE: could not install {tool} {version}: {out}")
    return path


def write(d, name, text):
    with open(f"{d}/p/{name}", "w") as f:
        f.write(text)


def configure(tool, d, value):
    if tool == "npm":
        write(d, ".npmrc", f"min-release-age={value}\n")
    elif tool == "pnpm":
        write(d, "pnpm-workspace.yaml", f"minimumReleaseAge: {value}\n")
    elif tool == "yarn":
        write(d, ".yarnrc.yml", f"nodeLinker: node-modules\nenableImmutableInstalls: false\nnpmMinimalAgeGate: {value}\n")
        if not os.path.exists(d + "/p/yarn.lock"):
            write(d, "yarn.lock", "")
    elif tool == "bun":
        write(d, "bunfig.toml", f"[install]\nminimumReleaseAge = {value}\n")


def js_command(tool, b, frozen):
    if tool == "npm":
        return [b, "ci" if frozen else "install", "--ignore-scripts", "--no-audit", "--no-fund"]
    if tool == "pnpm":
        return [b, "install", "--ignore-scripts", "--frozen-lockfile" if frozen else "--no-frozen-lockfile"]
    if tool == "yarn":
        return [b, "install", "--mode=skip-build"] + (["--immutable"] if frozen else [])
    return [b, "install", "--ignore-scripts"] + (["--frozen-lockfile"] if frozen else [])


def js_installed(d):
    f = f"{d}/p/node_modules/{NPM_PKG}/package.json"
    if not os.path.exists(f):
        return None
    with open(f) as h:
        return json.load(h)["version"]


def manifest(d, spec):
    write(d, "package.json", json.dumps({"name": "t", "version": "1.0.0", "private": True,
                                          "dependencies": {NPM_PKG: spec}}))


cases, void = [], []


def verdict(installed, code, new, old):
    if code and installed is None:
        return "refused"
    return "INSTALLED" if installed == new else "held" if installed == old else f"other {installed}"


def add(tool, version, setting, case, installed, code, new, old, output):
    v = verdict(installed, code, new, old)
    if v == "refused" and "no such option" in output:
        v = "error, no such option"
    cases.append({"tool": tool, "version": version, "setting": setting, "case": case,
                  "installed": installed, "exit": code, "verdict": v, "output": output})
    print(f"{tool:5} {version:8} {setting:7} {case:9} {v}", flush=True)
    return v


for tool, version, value in JS:
    b = tool_bin(tool, version)
    for case, spec in [("control", f"^{JS_OLD}"), ("range", f"^{JS_OLD}"), ("exact", JS_NEW)]:
        d = fresh()
        manifest(d, spec)
        configure(tool, d, "0" if case == "control" else value)
        code, out = sh(js_command(tool, b, False), d)
        got = js_installed(d) if code == 0 else None
        add(tool, version, value, case, got, code, JS_NEW, JS_OLD, out)
        if case == "control" and got != JS_NEW:
            void.append(f"{tool} {version}: control did not install {JS_NEW}")
    for case, frozen in [("lock", False), ("frozen", True)]:
        d = fresh()
        manifest(d, f"^{JS_OLD}")
        configure(tool, d, "0")
        code, out = sh(js_command(tool, b, False), d)
        if js_installed(d) != JS_NEW:
            void.append(f"{tool} {version}: could not make a lockfile holding {JS_NEW}: {out}")
            continue
        for x in ["p/node_modules", "p/.yarn", "npmc", "yg", "bunc", "xdg", "xdgd", "home"]:
            shutil.rmtree(f"{d}/{x}", ignore_errors=True)
        configure(tool, d, value)
        code, out = sh(js_command(tool, b, frozen), d)
        add(tool, version, value, case, js_installed(d) if code == 0 else None, code, JS_NEW, JS_OLD, out)


def py_installed(d):
    hits = glob.glob(f"{d}/p/.venv/lib/python*/site-packages/{PY_PKG}-*.dist-info")
    return os.path.basename(hits[0])[len(PY_PKG) + 1:-len(".dist-info")] if hits else None


for tool, version in PY:
    b = tool_bin(tool, version)
    flag = ["--exclude-newer", f"{DAYS} days"] if tool == "uv" else ["--uploaded-prior-to", f"P{DAYS}D"]
    variable = ({"UV_EXCLUDE_NEWER": f"{DAYS} days"} if tool == "uv" else {"PIP_UPLOADED_PRIOR_TO": f"P{DAYS}D"})
    for case, spec, args, extra in [("control", f">={PY_OLD}", [], None), ("range", f">={PY_OLD}", flag, None),
                                    ("exact", f"=={PY_NEW}", flag, None), ("env", f">={PY_OLD}", [], variable)]:
        d = fresh()
        sh([sys.executable, "-m", "venv", "--without-pip", ".venv"], d)
        head = [b, "pip", "install", "--python", ".venv/bin/python"] if tool == "uv" else [b, "--python", ".venv/bin/python", "install"]
        code, out = sh(head + ["--no-deps", PY_PKG + spec] + args, d, extra=extra)
        got = py_installed(d) if code == 0 else None
        add(tool, version, "7 days", case, got, code, PY_NEW, PY_OLD, out)
        if case == "control" and got != PY_NEW:
            void.append(f"{tool} {version}: control did not install {PY_NEW}")

uv = tool_bin("uv", "0.14.0")
for case, args in [("lock", []), ("frozen", ["--frozen"]), ("locked", ["--locked"])]:
    d = fresh()
    write(d, "pyproject.toml", f'[project]\nname = "t"\nversion = "0"\nrequires-python = ">=3.12"\ndependencies = ["{PY_PKG}>={PY_OLD}"]\n')
    sh([uv, "lock"], d)
    with open(d + "/p/uv.lock") as h:
        if f'version = "{PY_NEW}"' not in h.read():
            void.append(f"uv {case}: lockfile does not hold {PY_NEW}")
    code, out = sh([uv, "sync", "--exclude-newer", f"{DAYS} days"] + args, d)
    add("uv", "0.14.0", "7 days", "sync-" + case, py_installed(d) if code == 0 else None, code, PY_NEW, PY_OLD, out)


def cell(tool, version, setting, case):
    for c in cases:
        if (c["tool"], c["version"], c["setting"], c["case"]) == (tool, version, setting, case):
            return {"INSTALLED": "**installed it**"}.get(c["verdict"], c["verdict"])
    return "n/a"


lines = ["| Tool | Setting value | Version range | Exact pin | Install, lockfile already holds it | Frozen install, lockfile already holds it |",
         "| --- | --- | --- | --- | --- | --- |"]
for tool, version, value in JS:
    lines.append(f"| {tool} {version} | `{value}` | " + " | ".join(cell(tool, version, value, c) for c in ["range", "exact", "lock", "frozen"]) + " |")
lines += ["", "| Tool | Flag, version range | Flag, exact pin | Environment variable |", "| --- | --- | --- | --- |"]
for tool, version in PY:
    lines.append(f"| {tool} {version} | " + " | ".join(cell(tool, version, "7 days", c) for c in ["range", "exact", "env"]) + " |")
lines += ["", "| uv 0.14.0 project command, cooldown on, lockfile already holds it | Result |", "| --- | --- |"]
for c, label in [("sync-lock", "`uv sync`"), ("sync-frozen", "`uv sync --frozen`"), ("sync-locked", "`uv sync --locked`")]:
    lines.append(f"| {label} | {cell('uv', '0.14.0', '7 days', c)} |")
meta = {"run_utc": NOW.isoformat(timespec="seconds"), "cooldown_days": DAYS,
        "npm": {"package": NPM_PKG, "newest": JS_NEW, "newest_published": js_times[JS_NEW].isoformat(), "old_enough": JS_OLD},
        "pypi": {"package": PY_PKG, "newest": PY_NEW, "newest_published": py_times[PY_NEW].isoformat(), "old_enough": PY_OLD},
        "void": void}
os.makedirs(OUT, exist_ok=True)
with open(OUT + "/results.json", "w") as f:
    json.dump({"meta": meta, "cases": cases}, f, indent=1)
with open(OUT + "/table.md", "w") as f:
    f.write("\n".join(lines) + "\n")
shutil.rmtree(WORK, ignore_errors=True)
if void:
    print("INCOMPLETE:", *void, sep="\n  ")
    sys.exit(2)
print(f"{len(cases)} cases, all controls passed")
