---
name: legal-guards
description: Catches the errors that make AI legal analysis read well but come out wrong, such as party swaps, misapplied holdings, rules used against actors they don't bind, skipped elements, missed facts, quotes the source never says, and bad date math. It uses a guard table written before drafting and a mechanical review sheet after. Use when drafting or reviewing a legal memo, brief section, issues list, contract review, diligence report or exam-style analysis, or when asked to "check this analysis", "review my memo", "red-team this draft" or "make sure nothing is wrong or missing".
---

# Legal guards

The errors that survive review are sentences that read well on their own:
- an argument given to the party it hurts;
- a rule applied to someone it doesn't bind;
- a quote the document never says;
- a deadline counted from the wrong day.

Each one breaks a structural fact the writer never wrote down: who the point helps, whom the rule binds, what the doctrine measures, where the number came from. These guards make that fact explicit before the sentence is written. Then every sentence is tested against it. Rereading the prose is not enough.

Outputs are drafts for attorney review, not legal advice. Verify against the governing sources.

## Workflow

Keep all notes **outside the deliverable**: a private notes file, or `$WORKSPACE_DIR/notes/` in a sandboxed harness, never the output folder. Deliverables contain only the finished work.

1. **Ask sweep.** List every instruction, question, deliverable, format and audience requirement in the assignment as a numbered checklist. Each item must be answered in its own terms (D3).
2. **Fact sweep.** Read every source document, all of it, including attachments, schedules and spreadsheets. In the ledger, list each distinctive fact, date, amount, party, defined term and provision, with its location (document and section, page or cell). Later mark each one USED or DISMISSED, with a reason (C2, D2).
3. **Guard table.** One row per issue or argument. Write prose only from completed rows.

   | Column | Write | Prevents |
   |---|---|---|
   | Actor | who did what, when, to which claim, asset or party | B1, D2 |
   | Helps | "if accepted, ___ is more likely to win", and why | B1 |
   | Regime | governing law or contract clause, the closest other regime, and why it doesn't apply | B4 |
   | Addressee | whom the rule, clause or duty binds or protects, quoted from its text | B2, B3 |
   | Elements | every element or operative verb, each with its fact, or "not met because" | C1 |
   | Authority | the source and the exact words that carry the point; its posture and weight | A1–A5 |
   | Counter | the other side's best point and why it loses (or doesn't) | |
   | Result | "likely X", or the result under each reading of a disputed fact | D1 |

4. **Draft from the rows.**
   - Copy quotes exactly from the source.
   - Take every number and date from a source, or show the arithmetic.
   - Keep the source's hedges: "may", "suggests", "held", "dicta".
   - Where a fact is disputed, give the result under each reading.
5. **Run the review sheet** on the draft:
   `python3 skills/legal-guards/scripts/review_sheet.py <draft> --sources <documents dir> --asks <instructions file>`
   - In a standalone install, the script is at `scripts/review_sheet.py` in this skill's folder.
   - In a sandboxed harness with `$DOCUMENTS_DIR` and `$OUTPUT_DIR`, pass `--sources "$DOCUMENTS_DIR"`. Save the assignment text to `$WORKSPACE_DIR/notes/assignment.md` and pass that to `--asks`. Run the script once per deliverable.
   - It reads `.md`, `.txt` and `.docx` drafts and most source formats.
   - Add `--cards <notes.md>` if you keep authority notes.
   - Work every line it prints: fix it, or record in your notes why it is correct.
6. **Re-derive, then compare.** For each major issue, decide it fresh from the sources and the guard row *before* rereading the draft's reasoning. Any disagreement is a defect until resolved.
7. **Source-use check.** Ask these of every sentence that relies on an authority, clause or document:
   1. Does it state the holding or term the way the source does? (A1)
   2. What does the rule measure, and does this fact supply it? (A2)
   3. Which exact words at the pin carry this point? (A3)
   4. Is it a holding, dicta, dissent, party argument, preliminary ruling or settlement? Does the verb match? (A4)
   5. Does the controlling framing (instructions, defined terms, governing-law clause) say otherwise? (A5)
   6. Who won in the source, and does the analogy help the party the sentence says it helps? (B1)
   7. What is the biggest factual difference between the source and these facts? Raise it if it matters.
8. **Fix packets.** Make each fix old text → new text, with its source and the guard codes re-checked. A fix adds no unchecked fact. Re-run the review sheet on the changed sections (E1). A source outranks a style preference, and a "wrong" verdict needs a source (E2).
9. **Final coverage check.**
   - Every ask is answered.
   - Every USED fact appears in the work, and every DISMISSED fact has a reason.
   - Every deliverable exists with the required filename and format.
   - No notes or guard tables leaked into the deliverable.

## Error taxonomy (19 classes)

| Code | Error | Prevention | Review test |
|---|---|---|---|
| A1 | Invented or unchecked holding or term | Holdings and terms only from checked text | CITES not in sources; CARDS |
| A2 | Right authority, wrong use | Write what the rule measures and which fact supplies it | Re-derive |
| A3 | Source does not support the point | Privately copy the words that carry it | QUOTES; open the pin |
| A4 | Weight or status upgraded | Carry posture and modal verbs | Verb matches posture? |
| A5 | Controlling framing missed or narrowed | Note the instructions, definitions and governing clauses that control | Conflicts resolved? |
| B1 | Party swap | Fill the Helps column | PARTY |
| B2 | Rule used against an actor it doesn't bind | Quote the addressee | Name the addressee |
| B3 | Remedy or right not available to that party | Check availability to the named client | Each remedy against its party |
| B4 | Wrong regime, clause or version of the law | Name the regime and its nearest neighbour | Regime row |
| C1 | Element or verb skipped before a fallback | List every element first | Walk the elements; ABSOLUTES |
| C2 | Missed fact, document or controlling provision | Fact sweep and authority sweep | ASKS; ledger |
| C3 | Absolute claim a source contradicts | Check every source before "only", "never", "standard" | ABSOLUTES |
| D1 | Arithmetic or interval error | Compute with the stated trigger and counting rule; show the math | INTERVALS, DATES, NUMBERS |
| D2 | Inferred fact stated as given | Every fact is sourced or flagged as an assumption | DATES, NUMBERS: where in the record? |
| D3 | Answer not in the terms asked | Answer each ask in its own words and format | ASKS |
| E1 | A fix creates a new error | Fix packets | Re-run on the packets |
| E2 | Verified content deleted or a valid flag rejected | Source outranks style | Flag ledger |
| E3 | Grading your own draft | Grade in a fresh context or with a separate reviewer | n/a |
| E4 | Too long or repeated | Budget words per ask | REPEATS, WORDS |

More detail and worked examples: `references/error-taxonomy.md`. Multi-reviewer protocol: `references/blind-review.md`.

## Rules

- Never invent an authority, quote, date or figure. If you can't verify it from the sources, say so, or drop it.
- A point you can't place in a guard row doesn't go in the deliverable.
- When the facts allow two readings, state both results, not the convenient one.
- Don't grade your own draft in the same context that wrote it.
