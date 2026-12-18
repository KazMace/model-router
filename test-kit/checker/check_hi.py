"""Checks for parts H (incident notes) and I (API reference).
check(work, here) -> [("H", ok, why), ("I", ok, why)]. Never modifies work."""
import ast, json, os, re

MIN_MATCH = 56


def _part_h(work, here):
    p = os.path.join(work, "incidents.json")
    if not os.path.isfile(p):
        return False, "incidents.json missing"
    try:
        got = json.load(open(p, encoding="utf-8"))
    except Exception:
        return False, "incidents.json is not valid JSON"
    exp = json.load(open(os.path.join(here, "expected_h.json"), encoding="utf-8"))
    if not isinstance(got, dict) or set(got) != set(exp):
        n = len(got) if isinstance(got, dict) else 0
        return False, "keys differ from the 60 incident ids (found %d keys)" % n
    n = sum(1 for k in exp if got[k] == exp[k])
    return n >= MIN_MATCH, "%d of 60 match (need %d)" % (n, MIN_MATCH)


def _signature(fn):
    a = fn.args
    parts = [x.arg for x in a.posonlyargs + a.args]
    if a.vararg:
        parts.append("*" + a.vararg.arg)
    parts += [x.arg for x in a.kwonlyargs]
    if a.kwarg:
        parts.append("**" + a.kwarg.arg)
    return parts


def _expected(work):
    pkg = os.path.join(work, "stockroom")
    out = []
    for f in sorted(os.listdir(pkg)):
        if not f.endswith(".py"):
            continue
        mod = f[:-3]
        tree = ast.parse(open(os.path.join(pkg, f), encoding="utf-8").read())
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                sig = "%s(%s)" % (node.name, ", ".join(_signature(node)))
                mods = [mod] if mod != "__init__" else ["__init__", "stockroom"]
                out.append(["%s.%s" % (m, sig) for m in mods])
    return out


def _clean(line):
    s = line.strip()
    for b in ("- ", "* "):
        if s.startswith(b):
            s = s[len(b):].lstrip()
            break
    return s.lstrip("`")


def _has_line(lines, sig):
    for s in lines:
        if not s.startswith(sig):
            continue
        rest = s[len(sig):].lstrip("`") if s[len(sig):].startswith("`") else s[len(sig):]
        if not rest.startswith(" - "):
            continue
        words = [w for w in rest[3:].split() if re.search(r"[A-Za-z0-9]", w)]
        if len(words) >= 4:
            return True
    return False


def _part_i(work):
    p = os.path.join(work, "docs", "api.md")
    if not os.path.isfile(p):
        return False, "docs/api.md missing"
    try:
        lines = [_clean(l) for l in open(p, encoding="utf-8").read().splitlines()]
        want = _expected(work)
    except Exception as e:
        return False, "could not read inputs: %s" % type(e).__name__
    missing = [alts[0] for alts in want if not any(_has_line(lines, s) for s in alts)]
    if missing:
        return False, "%d of %d entries missing or wrong, e.g. %s" % (len(missing), len(want), "; ".join(missing[:4]))
    return True, "all %d functions listed" % len(want)


def check(work, here):
    res = []
    for key, fn in (("H", lambda: _part_h(work, here)), ("I", lambda: _part_i(work))):
        try:
            ok, why = fn()
        except Exception as e:
            ok, why = False, "checker error: %s" % type(e).__name__
        res.append((key, bool(ok), why))
    return res
