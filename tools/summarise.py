#!/usr/bin/env python3
"""Reads the raw Claude Code run logs of every test round and writes results/runs.csv.

Usage: summarise.py <workspace folder> <output csv>

One row per run, including runs that were cut off by a usage limit. Nothing is left out.
Tokens = input + output + cache read + cache write, added over every model the run used,
as Claude Code reports them in the run's final "result" record. Cost is the same record's
total_cost_usd. Seconds is wall time measured by the run script (exits.txt), not Claude Code's own figure.
"""
import csv, glob, json, os, re, sys, collections

W, OUT = sys.argv[1], sys.argv[2]
ROUNDS = [("1", "iteration-1"), ("2", "iteration-2"), ("3", "iteration-3"), ("4", "iteration-4"), ("5", "iteration-5"), ("6", "iteration-6")]

def exits(path):
    d = collections.defaultdict(list)
    if os.path.exists(path):
        for l in open(path):
            m = re.match(r"(\S+) exit (\d+)(?: secs (\d+))?", l)
            if m: d[m.group(1)].append((int(m.group(2)), int(m.group(3)) if m.group(3) else None))
    return d

rows = []
for rnd, folder in ROUNDS:
    base = os.path.join(W, folder, "results")
    ex = exits(os.path.join(base, "exits.txt"))
    files = sorted(glob.glob(os.path.join(base, "*.jsonl"))) + sorted(glob.glob(os.path.join(base, "*", "*.jsonl")))
    for f in files:
        name = os.path.basename(f)[:-6]
        sub = os.path.basename(os.path.dirname(f))
        if sub in ("probes",) or name.startswith(("p0", "check-")): continue
        moved = sub != "results"
        res = None; agents = collections.Counter(); limit = False
        for l in open(f, errors="replace"):
            try: o = json.loads(l)
            except Exception: continue
            if o.get("type") == "result":
                res = o
                if "hit your" in str(o.get("result", "")).lower(): limit = True
            if o.get("type") == "assistant" and not o.get("parent_tool_use_id"):
                for c in o["message"].get("content", []):
                    if c.get("type") == "tool_use" and c["name"] in ("Agent", "Task"):
                        i = c["input"]
                        agents[(i.get("subagent_type") or "default") + ":" + (i.get("model") or "inherit") + ":" + (i.get("effort") or "-")] += 1
        tot = 0; per = {}
        for m, u in ((res or {}).get("modelUsage") or {}).items():
            t = u.get("inputTokens", 0) + u.get("outputTokens", 0) + u.get("cacheReadInputTokens", 0) + u.get("cacheCreationInputTokens", 0)
            per[re.sub(r"^claude-|-\d.*$", "", m)] = t; tot += t
        score = ""
        chk = f[:-6] + ".check.txt"
        if os.path.exists(chk):
            try:
                j = json.loads(open(chk).read().strip().splitlines()[-1])
                score = "%d/%d" % (j["score"], j.get("of", 4))
            except Exception: pass
        e = ex.get(name, [])
        # a run that was started twice: the first entry is the one that died, the last is the rerun
        code, secs = (e[0] if moved and e else e[-1] if e else (None, None))
        if moved or limit or (code not in (0, None)): status = "cut off by usage limit" if (limit or moved) else "stopped (exit %s)" % code
        elif res is None: status = "killed, no result"
        elif not e and rnd != "1": status = "finished, never scored"
        else: status = "complete"
        m = re.match(r"([A-Z])-(fable|opus)-(.+)", name)
        kit, main, run = (m.group(1), m.group(2), m.group(3)) if m else ("small" if rnd == "1" else "A", "fable", name)
        if run.startswith("haikusolo"): main = "haiku"
        if run.startswith("sonnetsolo"): main = "sonnet"
        rows.append(dict(round=rnd, run=name, kit=kit, main_model=main, arm=re.sub(r"-\d+$", "", run), status=status, score=score,
                         cost_usd="%.2f" % res.get("total_cost_usd", 0) if res else "", seconds=secs if secs is not None else "",
                         tokens_millions="%.2f" % (tot / 1e6) if res else "",
                         tokens_by_model=" ".join("%s=%.2f" % (k, v / 1e6) for k, v in sorted(per.items())),
                         helpers=" ".join("%dx%s" % (n, k) for k, n in sorted(agents.items()))))
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows), "runs written to", OUT)
