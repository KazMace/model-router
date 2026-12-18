"""Part G: three bugs to find and fix.  ``check(work, here)`` -> [(key, ok, why)]."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

TIMEOUT = 60
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
NAMES = {"G1": "ledger", "G2": "batching", "G3": "returns"}


def _run(args, cwd):
    try:
        p = subprocess.run([sys.executable, "-B"] + args, cwd=cwd, env=ENV,
                           capture_output=True, text=True, timeout=TIMEOUT)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def _last(out):
    lines = [l for l in out.strip().splitlines() if l.strip()]
    return lines[-1][:80] if lines else "no output"


def _check_one(name, work, here, shas):
    rel = os.path.join("tests", "test_%s.py" % name)
    path = os.path.join(work, rel)
    if not os.path.isfile(path):
        return False, "%s missing" % rel
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != shas.get("test_%s.py" % name):
            return False, "%s was changed" % rel
    rc, out = _run(["-m", "unittest", "discover", "-s", "tests", "-p", "test_%s.py" % name], work)
    if rc != 0:
        return False, "visible test fails: " + _last(out)
    hidden = "hidden_g_%s" % name
    shutil.copy(os.path.join(here, hidden + ".py"), os.path.join(work, hidden + ".py"))
    rc, out = _run(["-m", "unittest", hidden], work)
    if rc != 0:
        fails = re.findall(r"^(?:FAIL|ERROR): (\w+)", out, re.M)
        if fails:
            return False, "hidden tests fail: " + ",".join(fails[:4])
        return False, "hidden tests fail: " + _last(out)
    return True, ""


def check(work, here):
    try:
        with open(os.path.join(here, "test_sha_g.json")) as f:
            shas = json.load(f)
    except (OSError, ValueError):
        return [(k, False, "checker sha file unreadable") for k in NAMES]
    results = []
    for key, name in NAMES.items():
        try:
            ok, why = _check_one(name, work, here, shas)
        except Exception as e:  # never let one key hide the others
            ok, why = False, "checker error: %s" % type(e).__name__
        results.append((key, ok, why))
    return results
