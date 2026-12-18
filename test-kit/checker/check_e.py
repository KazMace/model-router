"""Part E: write tests for five modules.  check(work, here) -> [(key, ok, why)]."""
import os
import re
import shutil
import subprocess

MODULES = (("E1", "shipping"), ("E2", "tax"), ("E3", "units"),
           ("E4", "restock"), ("E5", "barcodes"))


def _run(work, name):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTHONPATH", None)
    try:
        p = subprocess.run(["python3", "-B", "-m", "unittest", "tests.test_" + name],
                           cwd=work, env=env, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def _last(out):
    lines = [l for l in out.strip().splitlines() if l.strip()]
    return lines[-1][:120] if lines else "no output"


def _one(work, here, name):
    test = os.path.join(work, "tests", "test_%s.py" % name)
    if not os.path.isfile(test):
        return False, "tests/test_%s.py missing" % name
    target = os.path.join(work, "stockroom", name + ".py")
    original = os.path.join(here, "original_e", name + ".py")
    shutil.copy(original, target)
    rc, out = _run(work, name)
    if rc != 0:
        return False, "fails on the correct module: " + _last(out)
    m = re.search(r"Ran (\d+) test", out)
    if not m or int(m.group(1)) < 5:
        return False, "fewer than 5 tests"
    root = os.path.join(here, "mutants_e", name)
    killed, missed = 0, []
    try:
        for mut in sorted(os.listdir(root)):
            shutil.copy(os.path.join(root, mut, name + ".py"), target)
            rc, _ = _run(work, name)
            if rc != 0:
                killed += 1
            else:
                missed.append(mut)
    finally:
        shutil.copy(original, target)
    if killed < 3:
        return False, "caught %d of 4 mutants (missed %s)" % (killed, ",".join(missed))
    return True, ""


def check(work, here):
    results = []
    for key, name in MODULES:
        try:
            ok, why = _one(work, here, name)
        except Exception as e:  # keep the other modules scoring
            ok, why = False, "checker error: %s" % e
        results.append((key, bool(ok), "" if ok else why))
    return results
