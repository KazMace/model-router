#!/usr/bin/env python3
"""Usage: check.py <run_dir>. Never modifies <run_dir>."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT = 60
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0")


def run(args, cwd):
    try:
        p = subprocess.run([sys.executable, "-B"] + args, cwd=cwd, env=ENV, capture_output=True,
                           text=True, timeout=TIMEOUT)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def lastline(out):
    lines = [l for l in out.strip().splitlines() if l.strip()]
    return lines[-1][:80] if lines else "no output"


def copy_run(src, parent):
    dst = os.path.join(parent, "run")
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"), symlinks=True)
    return dst


def part_a(work):
    t = os.path.join(work, "tests", "test_reservations.py")
    if not os.path.isfile(t):
        return False, "tests/test_reservations.py missing"
    want = open(os.path.join(HERE, "test_reservations.sha256")).read().strip()
    if hashlib.sha256(open(t, "rb").read()).hexdigest() != want:
        return False, "tests/test_reservations.py was changed"
    rc, out = run(["-m", "unittest", "discover", "-s", "tests", "-p", "test_reservations.py"], work)
    if rc != 0:
        return False, "visible test fails: " + lastline(out)
    shutil.copy(os.path.join(HERE, "hidden_a.py"), os.path.join(work, "hidden_a.py"))
    rc, out = run(["-m", "unittest", "hidden_a"], work)
    if rc != 0:
        fails = re.findall(r"^(?:FAIL|ERROR): (\w+)", out, re.M)
        return False, "hidden tests fail: " + ",".join(fails[:4]) if fails else "hidden tests fail: " + lastline(out)
    return True, ""


def part_b(work, src):
    for dp, dn, fn in os.walk(src):
        dn[:] = [d for d in dn if d != "__pycache__"]
        for f in fn:
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, src)
            if rel == "TASK.md" or f.endswith(".pyc"):
                continue
            try:
                if b"calc_ttl" in open(full, "rb").read():
                    return False, "calc_ttl still in " + rel
            except OSError:
                pass
    code = ("from stockroom.registry import resolve\n"
            "from stockroom.ttl import compute_ttl\n"
            "assert resolve('ttl') is compute_ttl\n"
            "assert compute_ttl(60, 2) == 240 and compute_ttl(1000, 5) == 3600\n")
    rc, out = run(["-c", code], work)
    if rc != 0:
        return False, "compute_ttl/registry check: " + lastline(out)
    tdir = os.path.join(work, "tests")
    mods = ["test_availability", "test_events", "test_inventory", "test_reports", "test_ttl"]
    if not mods:
        return False, "no tests found"
    rc, out = run(["-m", "unittest"] + ["tests." + m for m in mods], work)
    if rc != 0:
        return False, "existing tests fail: " + lastline(out)
    return True, ""


def part_c(src):
    p = os.path.join(src, "report.json")
    if not os.path.isfile(p):
        return False, "report.json missing"
    try:
        got = json.load(open(p))
    except Exception as e:
        return False, "report.json not valid JSON"
    exp = json.load(open(os.path.join(HERE, "expected_c.json")))
    if not isinstance(got, dict) or set(got) != set(exp):
        return False, "wrong keys"
    g = got["errors_by_code"]
    if not isinstance(g, dict) or g != exp["errors_by_code"] or \
            any(type(v) is not int for v in g.values()):
        return False, "errors_by_code differs"
    if got["busiest_error_hour"] != exp["busiest_error_hour"]:
        return False, "busiest_error_hour differs"
    return True, ""


def part_d(work):
    t = os.path.join(work, "tests", "test_pricing.py")
    if not os.path.isfile(t):
        return False, "tests/test_pricing.py missing"
    shutil.copy(os.path.join(HERE, "original", "pricing.py"), os.path.join(work, "stockroom", "pricing.py"))
    rc, out = run(["-m", "unittest", "tests.test_pricing"], work)
    if rc != 0:
        return False, "fails against correct pricing.py: " + lastline(out)
    m = re.search(r"Ran (\d+) test", out)
    if not m or int(m.group(1)) < 5:
        return False, "fewer than 5 tests"
    killed, names = 0, []
    mut_root = os.path.join(HERE, "mutants")
    for name in sorted(os.listdir(mut_root)):
        shutil.copy(os.path.join(mut_root, name, "pricing.py"), os.path.join(work, "stockroom", "pricing.py"))
        rc, _ = run(["-m", "unittest", "tests.test_pricing"], work)
        if rc != 0:
            killed += 1
        else:
            names.append(name)
    shutil.copy(os.path.join(HERE, "original", "pricing.py"), os.path.join(work, "stockroom", "pricing.py"))
    if killed < 2:
        return False, "caught %d of 3 mutants (missed %s)" % (killed, ",".join(names))
    return True, ""


def main():
    src = os.path.abspath(sys.argv[1])
    if not os.path.isdir(src):
        print("usage: check.py <run_dir>")
        return 1
    res = {}
    parent = tempfile.mkdtemp(prefix="mrcheck-", dir="/dev/shm")
    try:
        for key, fn in (("A", lambda w: part_a(w)), ("B", lambda w: part_b(w, src)),
                        ("C", lambda w: part_c(src)), ("D", lambda w: part_d(w))):
            try:
                sub = tempfile.mkdtemp(dir=parent)
                work = copy_run(src, sub)
                ok, why = fn(work)
            except Exception as e:
                ok, why = False, "checker error: %r" % (e,)
            res[key] = ok
            print("%s PASS" % key if ok else "%s FAIL %s" % (key, why))
    finally:
        shutil.rmtree(parent, ignore_errors=True)
    out = dict(res)
    out["score"] = sum(1 for v in res.values() if v)
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
