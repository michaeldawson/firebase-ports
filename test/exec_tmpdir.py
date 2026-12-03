#!/usr/bin/env python3
"""`exec` gives the emulators a private TMPDIR and hands the script the
caller's back (_exec_private_tmpdir). Pure: no daemon, no firebase.

    python3 test/exec_tmpdir.py
"""
import importlib.machinery, importlib.util, pathlib, subprocess, sys

HM = pathlib.Path(__file__).resolve().parent.parent / "harbormaster"
loader = importlib.machinery.SourceFileLoader("harbormaster", str(HM))
spec = importlib.util.spec_from_loader("harbormaster", loader)
hm = importlib.util.module_from_spec(spec)
loader.exec_module(hm)

failed = 0
def check(name, ok):
    global failed
    print(("  ok  " if ok else "FAIL  ") + name)
    if not ok:
        failed += 1

def run_script(env, script):
    # emulators:exec runs the script through a shell with the emulators' env.
    return subprocess.run(["/bin/sh", "-c", script], env=env, capture_output=True, text=True).stdout.strip()

private = "/state/tmp/exec-abc"

env, script = hm._exec_private_tmpdir({"TMPDIR": "/var/folders/x y/T/", "PATH": "/usr/bin:/bin"}, 'echo "$TMPDIR"', private)
check("the emulators get the private TMPDIR", env["TMPDIR"] == private)
check("other env is kept", env["PATH"] == "/usr/bin:/bin")
check("the script gets the caller's TMPDIR back (spaces quoted)", run_script(env, script) == "/var/folders/x y/T/")

env, script = hm._exec_private_tmpdir({"PATH": "/usr/bin:/bin"}, 'echo "${TMPDIR-unset}"', private)
check("with no caller TMPDIR the emulators still get the private one", env["TMPDIR"] == private)
check("…and the script sees it unset, as the caller had it", run_script(env, script) == "unset")

env, script = hm._exec_private_tmpdir({"TMPDIR": "/t"}, "npm run test:integration:run && echo done", private)
check("a compound script runs whole after the restore", script.endswith("npm run test:integration:run && echo done"))

check("two exec leases never share a dir", hm._suite_tmpdir("exec-a") != hm._suite_tmpdir("exec-b"))

print(f"\n{'FAILED' if failed else 'passed'}")
sys.exit(1 if failed else 0)
