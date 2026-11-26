import importlib.util
import json
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "eval", name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


an = load("analyze")
sel = load("select_tasks")


def write_run(root, task, arm, started, dual_ap, crit, tokens=(1000, 100)):
    d = os.path.join(root, task, f"m-{arm}", started)
    os.makedirs(d)
    skills = ["docx", "pptx", "xlsx"] + (["legal-guards"] if arm == "guards" else [])
    with open(os.path.join(d, "config.json"), "w") as fh: json.dump({"task": task, "model": "m", "skills": skills, "started_at": started}, fh)
    with open(os.path.join(d, "scores_dual.json"), "w") as fh: json.dump({"dual_all_pass_rate": dual_ap, "dual_criterion_pass": crit}, fh)
    with open(os.path.join(d, "metrics.json"), "w") as fh: json.dump({"input_tokens": tokens[0], "output_tokens": tokens[1]}, fh)


class Analyze(unittest.TestCase):
    def test_pairing_uses_latest_run_and_computes_diffs(self):
        with tempfile.TemporaryDirectory() as r:
            write_run(r, "a/t1", "baseline", "2026-01-01", 0.0, 0.5)
            write_run(r, "a/t1", "baseline", "2026-01-02", 1.0, 0.9)  # latest baseline wins
            write_run(r, "a/t1", "guards", "2026-01-03", 1.0, 1.0)
            write_run(r, "a/t2", "baseline", "2026-01-01", 0.0, 0.6)
            write_run(r, "a/t2", "guards", "2026-01-01", 1.0, 0.8, tokens=(2000, 200))
            write_run(r, "a/t3", "baseline", "2026-01-01", 0.0, 0.6)  # unpaired, dropped
            rows = an.summarize(an.pair(an.load_runs(r)), n_boot=500)
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual(row["n"], 2)
            base, grd, d, (lo, hi) = row["all_pass"]
            self.assertAlmostEqual(base, 0.5)
            self.assertAlmostEqual(grd, 1.0)
            self.assertAlmostEqual(d, 0.5)
            self.assertLessEqual(lo, d)
            self.assertGreaterEqual(hi, d)
            self.assertEqual(row["mcnemar"][:2], (0, 1))
            self.assertIn("| m | 2 | All-pass | 50.0% | 100.0% | +50.0%", an.render(rows))

    def test_task_filter(self):
        with tempfile.TemporaryDirectory() as r:
            write_run(r, "a/t1", "baseline", "1", 0.0, 0.5)
            write_run(r, "a/t1", "guards", "1", 1.0, 1.0)
            self.assertEqual(an.pair(an.load_runs(r), tasks={"other"}), {})

    def test_mcnemar_exact(self):
        self.assertAlmostEqual(an.mcnemar_exact(0, 5), 0.0625)
        self.assertEqual(an.mcnemar_exact(0, 0), 1.0)
        self.assertAlmostEqual(an.mcnemar_exact(3, 3), 1.0)


class Select(unittest.TestCase):
    def test_deterministic_stratified_sample(self):
        with tempfile.TemporaryDirectory() as lab:
            for area, n in sel.PLAN.items():
                for i in range(n * 3):
                    wt = sel.WORK_TYPES[i % 3]
                    d = os.path.join(lab, "tasks", area, f"task-{i:03d}")
                    os.makedirs(d)
                    with open(os.path.join(d, "task.json"), "w") as fh: json.dump({"work_type": wt}, fh)
            os.makedirs(os.path.join(lab, "tasks", "tax", "x"))
            with open(os.path.join(lab, "tasks", "tax", "x", "task.json"), "w") as fh: json.dump({"work_type": "analyze"}, fh)
            a = sel.select(sel.load(lab))
            b = sel.select(sel.load(lab))
            self.assertEqual(a, b)
            self.assertEqual(len(a), sum(sel.PLAN.values()))
            self.assertFalse(any(t.startswith("tax/") for t in a))
            for area, n in sel.PLAN.items():
                self.assertEqual(sum(t.startswith(area + "/") for t in a), n)


if __name__ == "__main__":
    unittest.main()
