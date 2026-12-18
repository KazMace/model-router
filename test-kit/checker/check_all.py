#!/usr/bin/env python3
"""Usage: check_all.py <run_dir>. Never modifies <run_dir>. Scores parts A-I (18 points)."""
import json, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check as base, check_e, check_f, check_g, check_hi

def main():
    src = os.path.abspath(sys.argv[1])
    res = {}
    parent = tempfile.mkdtemp(prefix="mrcheck2-", dir="/dev/shm")
    def fresh():
        return base.copy_run(src, tempfile.mkdtemp(dir=parent))
    try:
        for key, fn in (("A", lambda w: base.part_a(w)), ("B", lambda w: base.part_b(w, src)),
                        ("C", lambda w: base.part_c(src)), ("D", lambda w: base.part_d(w))):
            try:
                ok, why = fn(fresh())
            except Exception as e:
                ok, why = False, "checker error: %r" % (e,)
            res[key] = (ok, why)
        for mod, keys in ((check_e, ["E1","E2","E3","E4","E5"]), (check_f, ["F1","F2","F3","F4"]),
                          (check_g, ["G1","G2","G3"]), (check_hi, ["H","I"])):
            try:
                for key, ok, why in mod.check(fresh(), HERE):
                    res[key] = (bool(ok), why)
            except Exception as e:
                for k in keys:
                    res.setdefault(k, (False, "checker error: %r" % (e,)))
            for k in keys:
                res.setdefault(k, (False, "no result"))
    finally:
        shutil.rmtree(parent, ignore_errors=True)
    for k in sorted(res):
        ok, why = res[k]
        print("%s PASS" % k if ok else "%s FAIL %s" % (k, why))
    out = {k: v[0] for k, v in sorted(res.items())}
    out["score"] = sum(1 for v in res.values() if v[0]); out["of"] = len(res)
    print(json.dumps(out))
if __name__ == "__main__":
    sys.exit(main())
