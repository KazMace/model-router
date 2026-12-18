"""Part F checker: four features implemented from written specs."""
import os, re, shutil, subprocess, sys

TIMEOUT = 60
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0")
FEATURES = [("F1", "csv_export"), ("F2", "picklist"), ("F3", "suppliers"), ("F4", "stocktake")]


def _one(work, here, name):
    mod = "hidden_f_" + name
    src = os.path.join(here, mod + ".py")
    if not os.path.isfile(src):
        return False, "hidden test file missing"
    shutil.copy(src, os.path.join(work, mod + ".py"))
    try:
        p = subprocess.run([sys.executable, "-B", "-m", "unittest", mod], cwd=work, env=ENV,
                           capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    finally:
        try:
            os.remove(os.path.join(work, mod + ".py"))
        except OSError:
            pass
    if p.returncode == 0:
        return True, ""
    out = p.stdout + p.stderr
    fails = re.findall(r"^(?:FAIL|ERROR): (\w+)", out, re.M)
    if fails:
        return False, "failing: " + ",".join(fails[:4])
    lines = [l for l in out.strip().splitlines() if l.strip()]
    return False, (lines[-1][:80] if lines else "no output")


def check(work, here):
    return [(key, *_one(work, here, name)) for key, name in FEATURES]
