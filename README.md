# legal-guards

A Claude skill that catches the errors that make AI legal analysis read well but come out wrong: party swaps, misapplied holdings, rules used against parties they don't bind, skipped elements, missed facts, quotes the source never says, and bad date math.

## What it does

- **Guard table before drafting.** One row per issue: who acts, whom the point helps, which regime governs, whom the rule binds, every element with its fact, the source words that carry it, the counterargument, and the result under each reading.
- **Review sheet after drafting.** `scripts/review_sheet.py` lists every sentence likely to hide a structural error, so a reviewer checks each one instead of sampling:
  - instructions the draft barely touches;
  - authorities not found in the record;
  - quotes that aren't verbatim;
  - "X argues" sentences, each with a test of whom the point helps;
  - absolute claims;
  - intervals, and dates and figures that appear in no source;
  - repeats, and word counts per heading.
- **A 19-class error taxonomy** (authority, structure, coverage, facts and numbers, process). Each class has a prevention step and a review test: [`references/error-taxonomy.md`](references/error-taxonomy.md).
- **Blind-review protocol** for teams or subagents: re-derive before reading, verdicts need sources, fix packets, blind selection among drafts ([`references/blind-review.md`](references/blind-review.md)).

## Quick start

As a Claude Code skill:

```sh
git clone https://github.com/kvngnsn/legal-guards ~/.claude/skills/legal-guards
```

Then ask, for example: "Use legal-guards to review this memo against the documents in ./record."

The review sheet on its own (Python 3.9+, standard library only; `.pdf` sources need `pdfplumber` or `pdftotext`):

```sh
python3 scripts/review_sheet.py draft.docx --sources ./record --asks assignment.md
```

To see it work, run it on the worked example, a fictional lease dispute with seven planted errors (answer key in `examples/memo-review/ANSWER-KEY.md`). Its output is saved in [`examples/memo-review/expected-review-sheet.txt`](examples/memo-review/expected-review-sheet.txt):

```sh
cd examples/memo-review
python3 ../../scripts/review_sheet.py draft-memo.md --sources sources --asks assignment.md
```

## Testing it on Harvey's LAB benchmark

[`eval/`](eval/) runs the skill on Harvey's open Legal Agent Benchmark ([harveyai/harvey-labs](https://github.com/harveyai/harvey-labs), MIT). It compares the same model with and without the skill on 40 pre-registered tasks and reports paired differences with bootstrap confidence intervals.
- Plan: [`eval/LAB-PILOT.md`](eval/LAB-PILOT.md).
- Status: pre-registered, not yet run.

## Limits

- The review sheet flags; it never decides. A flagged sentence may be correct, and an unflagged one may still be wrong. The guard table and the reviewer do the reasoning.
- QUOTES, DATES and NUMBERS check against the sources you pass, not against law outside the record. A case marked NOT IN SOURCES may still be real: verify it.
- The heuristics are tuned to English-language US-style legal writing.

## Tests

```sh
python3 -m unittest discover -s tests
```

## Disclaimer

Not legal advice. Outputs are drafts for review by a licensed attorney; verify everything against official sources. If documents contain confidential or privileged information, run the tools locally, and don't send client data to third-party services without authorization.

## License

MIT. See [LICENSE](LICENSE).
