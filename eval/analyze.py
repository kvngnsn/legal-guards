#!/usr/bin/env python3
"""Paired comparison of LAB runs with and without the legal-guards skill.

Usage: python3 eval/analyze.py /path/to/harvey-labs/results [--tasks eval/pilot_tasks.txt] [--boot 10000]

A run's arm comes from its config.json: "guards" if "legal-guards" is in skills, else "baseline".
Runs are paired by (task, model); the latest scored run per arm is used. Scores come from
scores_dual.json (default two-judge profile), else scores.json (single judge).

Reports, per model:
  - all-pass rate per arm (LAB's headline metric; dual score averages the two judges)
  - pooled criterion pass rate per arm (more statistical power)
  - paired mean difference with a percentile bootstrap 95% CI
  - exact McNemar test on tasks where both judges agree (all-pass true/false)
  - mean input/output tokens per arm
"""
import json
import math
import os
import random
import sys
from collections import defaultdict

def load_runs(results_dir):
    runs = []
    for dirpath, _, files in os.walk(results_dir):
        if "config.json" not in files:
            continue
        score_file = "scores_dual.json" if "scores_dual.json" in files else ("scores.json" if "scores.json" in files else None)
        if not score_file:
            continue
        with open(os.path.join(dirpath, "config.json")) as f:
            cfg = json.load(f)
        with open(os.path.join(dirpath, score_file)) as f:
            sc = json.load(f)
        metrics = {}
        if "metrics.json" in files:
            with open(os.path.join(dirpath, "metrics.json")) as f:
                metrics = json.load(f)
        if score_file == "scores_dual.json":
            all_pass = float(sc.get("dual_all_pass_rate", 0.0))
            crit = float(sc.get("dual_criterion_pass", 0.0))
        else:
            all_pass = 1.0 if sc.get("all_pass") else 0.0
            crit = sc["n_passed"] / sc["n_criteria"] if sc.get("n_criteria") else 0.0
        runs.append({
            "task": cfg.get("task"),
            "model": cfg.get("model"),
            "arm": "guards" if "legal-guards" in (cfg.get("skills") or []) else "baseline",
            "started": cfg.get("started_at", ""),
            "all_pass": all_pass,
            "crit": crit,
            "in_tok": metrics.get("input_tokens", 0),
            "out_tok": metrics.get("output_tokens", 0),
        })
    return runs

def pair(runs, tasks=None):
    latest = {}
    for r in runs:
        if tasks is not None and r["task"] not in tasks:
            continue
        k = (r["model"], r["task"], r["arm"])
        if k not in latest or r["started"] > latest[k]["started"]:
            latest[k] = r
    pairs = defaultdict(list)
    for (model, task, arm), r in latest.items():
        if arm == "baseline" and (model, task, "guards") in latest:
            pairs[model].append((r, latest[(model, task, "guards")]))
    return pairs

def bootstrap_ci(diffs, n_boot, seed=0):
    rng = random.Random(seed)
    n = len(diffs)
    means = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
    return means[int(0.025 * n_boot)], means[int(0.975 * n_boot) - 1]

def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value. b = baseline pass / guards fail, c = baseline fail / guards pass."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)

def summarize(pairs, n_boot=10000):
    out = []
    for model, ps in sorted(pairs.items()):
        n = len(ps)
        base_ap = sum(b["all_pass"] for b, _ in ps) / n
        grd_ap = sum(g["all_pass"] for _, g in ps) / n
        base_cr = sum(b["crit"] for b, _ in ps) / n
        grd_cr = sum(g["crit"] for _, g in ps) / n
        d_ap = [g["all_pass"] - b["all_pass"] for b, g in ps]
        d_cr = [g["crit"] - b["crit"] for b, g in ps]
        b_only = sum(1 for b, g in ps if b["all_pass"] == 1.0 and g["all_pass"] == 0.0)
        g_only = sum(1 for b, g in ps if b["all_pass"] == 0.0 and g["all_pass"] == 1.0)
        out.append({
            "model": model, "n": n,
            "all_pass": (base_ap, grd_ap, sum(d_ap) / n, bootstrap_ci(d_ap, n_boot)),
            "criterion": (base_cr, grd_cr, sum(d_cr) / n, bootstrap_ci(d_cr, n_boot, seed=1)),
            "mcnemar": (b_only, g_only, mcnemar_exact(b_only, g_only)),
            "tokens": (sum(b["in_tok"] + b["out_tok"] for b, _ in ps) / n,
                       sum(g["in_tok"] + g["out_tok"] for _, g in ps) / n),
        })
    return out

def render(rows):
    lines = ["| Model | N | Metric | Baseline | Guards | Paired diff (95% CI) |", "|---|---|---|---|---|---|"]
    for r in rows:
        for label, key in (("All-pass", "all_pass"), ("Criterion pass", "criterion")):
            base, grd, d, (lo, hi) = r[key]
            lines.append(f"| {r['model']} | {r['n']} | {label} | {base:.1%} | {grd:.1%} | {d:+.1%} ({lo:+.1%} to {hi:+.1%}) |")
        b, c, p = r["mcnemar"]
        tb, tg = r["tokens"]
        lines.append(f"| {r['model']} | {r['n']} | McNemar (agreed all-pass) | {b} baseline-only | {c} guards-only | p = {p:.3f} |")
        lines.append(f"| {r['model']} | {r['n']} | Mean tokens | {tb:,.0f} | {tg:,.0f} | {(tg / tb - 1) if tb else 0:+.0%} |")
    return "\n".join(lines)

def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    tasks = None
    if "--tasks" in argv:
        with open(argv[argv.index("--tasks") + 1]) as f:
            tasks = {l.strip() for l in f if l.strip()}
    n_boot = int(argv[argv.index("--boot") + 1]) if "--boot" in argv else 10000
    pairs = pair(load_runs(argv[0]), tasks)
    if not pairs:
        print("No paired runs found (need a baseline and a guards run of the same task and model).")
        return
    print(render(summarize(pairs, n_boot)))

if __name__ == "__main__":
    main(sys.argv[1:])
