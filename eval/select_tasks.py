#!/usr/bin/env python3
"""Pre-registered, deterministic task sample for the LAB pilot.

Usage: python3 eval/select_tasks.py /path/to/harvey-labs [--out eval/pilot_tasks.txt]

Stratified by practice area and work type, seeded, so anyone can regenerate the same list
from the same LAB release. Change PLAN or SEED only by recording the change in LAB-PILOT.md
before any run.
"""
import json
import os
import random
import sys
from collections import defaultdict

SEED = 20261126
PLAN = {  # practice area -> number of tasks
    "intellectual-property": 16,
    "litigation-dispute-resolution": 12,
    "emerging-companies-venture-capital": 12,
}
WORK_TYPES = ("analyze", "review", "draft")

def load(lab_root):
    by = defaultdict(list)
    tasks_dir = os.path.join(lab_root, "tasks")
    for dirpath, _, files in os.walk(tasks_dir):
        if "task.json" not in files:
            continue
        rel = os.path.relpath(dirpath, tasks_dir)
        area = rel.split(os.sep)[0]
        if area not in PLAN:
            continue
        with open(os.path.join(dirpath, "task.json")) as f:
            t = json.load(f)
        wt = t.get("work_type")
        if wt in WORK_TYPES:
            by[(area, wt)].append(rel.replace(os.sep, "/"))
    for k in by:
        by[k].sort()
    return by

def select(by):
    rng = random.Random(SEED)
    chosen = []
    for area, n in PLAN.items():
        strata = {wt: by.get((area, wt), []) for wt in WORK_TYPES}
        total = sum(len(v) for v in strata.values())
        if total < n:
            raise SystemExit(f"{area}: only {total} tasks for a quota of {n}")
        # proportional allocation, largest remainder
        raw = {wt: n * len(v) / total for wt, v in strata.items()}
        alloc = {wt: int(r) for wt, r in raw.items()}
        for wt in sorted(raw, key=lambda w: raw[w] - alloc[w], reverse=True)[: n - sum(alloc.values())]:
            alloc[wt] += 1
        for wt in WORK_TYPES:
            chosen += sorted(rng.sample(strata[wt], alloc[wt]))
    return chosen

def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    chosen = select(load(argv[0]))
    text = "\n".join(chosen) + "\n"
    if out:
        with open(out, "w") as f:
            f.write(text)
    sys.stdout.write(text)

if __name__ == "__main__":
    main(sys.argv[1:])
