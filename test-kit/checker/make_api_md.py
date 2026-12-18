#!/usr/bin/env python3
"""Usage: make_api_md.py <project_dir>. Writes <project_dir>/docs/api.md for stockroom/*.py."""
import ast, os, sys


def signature(fn):
    a = fn.args
    parts = [x.arg for x in a.posonlyargs + a.args]
    if a.vararg:
        parts.append("*" + a.vararg.arg)
    parts += [x.arg for x in a.kwonlyargs]
    if a.kwarg:
        parts.append("**" + a.kwarg.arg)
    return parts


def public_functions(project):
    """Yield (module, name, params, docstring) for each public top-level function."""
    pkg = os.path.join(project, "stockroom")
    for f in sorted(os.listdir(pkg)):
        if not f.endswith(".py"):
            continue
        mod = f[:-3]
        tree = ast.parse(open(os.path.join(pkg, f), encoding="utf-8").read())
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                yield mod, node.name, signature(node), ast.get_docstring(node) or ""


def main():
    project = os.path.abspath(sys.argv[1])
    lines = ["# API reference", ""]
    for mod, name, params, doc in public_functions(project):
        first = doc.strip().split("\n")[0].strip().rstrip(".") if doc.strip() else ""
        if len(first.split()) < 4:
            first = "Public function %s of the %s module" % (name, mod)
        lines.append("- %s.%s(%s) - %s." % (mod, name, ", ".join(params), first))
    os.makedirs(os.path.join(project, "docs"), exist_ok=True)
    with open(os.path.join(project, "docs", "api.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
