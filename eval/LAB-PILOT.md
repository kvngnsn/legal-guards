# LAB pilot: pre-registration

Written 26 November 2026, before any run. Any change to this plan is recorded at the bottom with its date, before the runs it affects.

## Question

Does adding the `legal-guards` skill raise scores on Harvey's Legal Agent Benchmark (LAB) for the same model and settings?

LAB's own results report that agents that check and revise their work score higher (about +1.5 points), and that drafting without review scores lower (about −1.2). This pilot tests whether a written error taxonomy and a mechanical review sheet produce that gain on purpose.

## Fixed in advance

- **Benchmark:** `harveyai/harvey-labs` release v1.4.0 (commit `7f9b1ee19`), MIT license.
- **Tasks:** the 40 in [`pilot_tasks.txt`](pilot_tasks.txt), produced by `select_tasks.py` (seed 20261126):
  - intellectual-property 16, litigation-dispute-resolution 12, emerging-companies-venture-capital 12;
  - stratified by work type (analyze / review / draft), in proportion to each area's counts.
- **Arms:**
  - Baseline: `--skills docx pptx xlsx`.
  - Guards: `--skills docx pptx xlsx legal-guards`.
  - Everything else identical: agent model, reasoning effort, `--max-turns 200`, default temperature, sandbox image.
  - After installing legal-guards, the harness's default skill set includes it, so the baseline must pass `--skills` explicitly.
- **Agent model:** one model, recorded here before the first scored run.
- **Judges:** LAB default dual judges (`claude-sonnet-4-6`, `gpt-5.5`), all-pass rubric scoring.
- **Primary metric:** paired difference in pooled criterion pass rate (`dual_criterion_pass`). At about 7% all-pass, 40 tasks can't detect an all-pass change, so criterion pass carries the statistical power.
- **Secondary metrics:** all-pass rate (`dual_all_pass_rate`, LAB's headline), exact McNemar on tasks where both judges agree, mean tokens per run.
- **Uncertainty:** a percentile bootstrap 95% CI on paired differences (10,000 resamples), computed by `analyze.py`.
- **One run per arm per task.** Run order is interleaved by task (baseline then guards, alternating which goes first), so provider drift hits both arms equally.
- **Failures:**
  - `max_turns_exceeded` and `context_overflow` count as scored runs, not exclusions.
  - Only infrastructure failures (sandbox crash, provider outage, ungraded criteria) are rerun, and each rerun is logged below.
- **No tuning on pilot tasks.** The skill was written without reading these tasks' rubric criteria. Any skill change uses non-pilot tasks only, and a changed skill means a new pre-registered run.
- **Reporting:** results are published whatever they show, including null or negative results, with per-task scores and the exact commands.

## Cost check (before the full pilot)

Run two non-pilot tasks per arm, read `input_tokens` and `output_tokens` from `metrics.json`, and estimate the cost of 80 runs plus judging. Harvey reports roughly $50 per task for frontier agents. If the estimate is too high, use a cheaper agent model and record that here before any scored run.

## Commands

```sh
sh eval/install_into_lab.sh /path/to/harvey-labs
cd /path/to/harvey-labs && uv sync      # needs podman and pandoc 3.5+
export ANTHROPIC_API_KEY=... OPENAI_API_KEY=...

M=anthropic/claude-sonnet-4-6           # record the real choice above
i=0
while read -r T; do
  i=$((i+1))
  if [ $((i % 2)) -eq 1 ]; then ORDER="base guards"; else ORDER="guards base"; fi
  for ARM in $ORDER; do
    if [ "$ARM" = base ]; then S="docx pptx xlsx"; else S="docx pptx xlsx legal-guards"; fi
    uv run python -m lab_core.harness.run --model "$M" --task "$T" --skills $S \
      --run-id "$T/pilot-$ARM/$(date +%Y%m%d-%H%M%S)"
  done
done < /path/to/legal-guards/eval/pilot_tasks.txt

# score every run, then:
python3 /path/to/legal-guards/eval/analyze.py results --tasks /path/to/legal-guards/eval/pilot_tasks.txt
```

## Change log

- 26 Nov 2026: plan written. No runs yet.
