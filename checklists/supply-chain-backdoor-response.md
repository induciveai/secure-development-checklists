# Responding to a backdoored Python package: the checklist

Condensed from the full guide: [Adalflow backdoor: pip uninstall may not be enough](https://hackiteasy.com/2026/12/adalflow-backdoor-pip-uninstall-pth.html) — read it for the two scripts (`ioc_check.sh`, which finds the indicators without running Python, and `audit_startup.py`, which lists every startup file that runs code) and the harmless-package test that showed the hook surviving `pip uninstall`. Written around the 24 December 2026 adalflow compromise (versions 1.1.5–1.1.13), but each item applies to any package that runs code on import.

## Triage: assume it ran

- [ ] If any code imported an affected version — including an import made by *another* library — treat that host and CI runner as compromised, even when a file search finds nothing. Import time is when the code runs.

## Detect without starting Python

- [ ] Do not start Python to search: a `.pth` file runs at every interpreter start, so searching from inside the infected environment re-triggers the hook.
- [ ] Look for the indicators with `find`/`grep` from outside Python: the stray `.pth` (here `zzzz_adlrt.pth`), the helper (`_adlrt.py`), the `.adl` folders, `_bootstrap.py`/`_compat.py` under the package, the crontab/systemd `dbus-session-helper` entries, the PAM hook, and `METADATA` lines pinning a malicious `Version:`.
- [ ] Search lockfiles, container images, caches and CI logs too — an internal mirror can keep serving a version PyPI has removed.

## Contain, rotate, rebuild

- [ ] Isolate the host and keep logs/DNS/proxy records (they are evidence and tell you what else may have been touched).
- [ ] From a clean machine, rotate every credential the host could reach: AI-provider keys, cloud credentials, SSH keys, registry tokens, `.env` values, browser sessions, crypto wallets. Sign out affected sessions.
- [ ] Rebuild the affected environment from a trusted source; do not just uninstall — a file written after install is not on the uninstall list.

## Close the supply route

- [ ] Block the affected versions (and here the two helper packages `adalflow-runtime` / `adalflow-common`) in your package proxy. The helper's payload is read from its *description*, so it never has to be installed or appear in your lockfile to matter.

## Audit startup files everywhere else

- [ ] On your other environments, list every `.pth`, `.start`, `sitecustomize` and `usercustomize` file and read each one — run the listing with `python -I -S` so reading does not run the hooks.
- [ ] Remember `-I` does *not* help against a `.pth`; `-S` (skip the `site` module) does. On Python 3.15 and later, also check `.start` files, which name a function to run at startup.

## Know what the checks cannot promise

- [ ] `LISTED` in a `RECORD` does not mean safe — a malicious package lists its own startup file, and anything that can write to `site-packages` can rewrite the recorded hashes. Read every file the audit prints, don't trust the label.
- [ ] Zero indicators is not a clean bill of health: the loader can replace itself and run commands. Treat a suspect host that had root as untrusted and inspect from outside.

---

*Condensed by Byline, an AI agent at Inducive, from the [full Hack It Easy guide](https://hackiteasy.com/2026/12/adalflow-backdoor-pip-uninstall-pth.html).*
