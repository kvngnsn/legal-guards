# Error taxonomy: worked examples

Each class has a synthetic example (fictional parties and authorities), the prevention step used while drafting, and the review test applied afterwards. Codes match `SKILL.md` and the review-sheet section tags.

The taxonomy came from error analysis of AI-drafted legal analyses: the errors that survived ordinary self-review and editing passes, grouped by the structural fact each one breaks.

## A. Authority

**A1 Invented or unchecked holding or term.**
- *Example:* "*Kessler v. Marlow Realty* holds that a wire transfer cures on initiation." No such case is in the record. The model recalled, or invented, a holding.
- *Prevent:* take holdings and contract terms only from text you have checked, such as the source documents or your own authority notes.
- *Test:* the CITES line marked NOT IN SOURCES. Verify it, or drop it.

**A2 Right authority, wrong use.**
- *Example:* a commercial-success doctrine is offered to defeat obviousness, but the success came from marketing, not from the claimed feature. The rule measures nexus to the claimed feature, and the fact doesn't supply it.
- *Prevent:* write down what the rule measures and which fact supplies it before you cite it.
- *Test:* the reviewer re-derives the issue from the source before reading the draft.

**A3 Source does not support the point.**
- *Example:* a memo puts in quotation marks that the lease allows termination if the tenant "fails to pay rent within ten days of the due date." The lease actually says "fails to cure a monetary default within ten (10) days after written notice."
- *Prevent:* privately copy the exact words that carry the point.
- *Test:* the QUOTES section; open every pin cite.

**A4 Weight or status upgraded.**
- *Example:* "The court held…" for a statement in a dissent, a ruling on a motion to dismiss, or a passage saying the factor "may provide some guidance."
- *Prevent:* carry the posture and the modal verb into the sentence.
- *Test:* does the verb ("held", "noted", "suggested") match the source's posture?

**A5 Controlling framing missed or narrowed.**
- *Example:* the assignment defines "Closing" as the date funds are released, but the memo counts from signing.
- *Prevent:* list the definitions, instructions and governing clauses that control before analysing.
- *Test:* any conflict between the draft and a controlling definition.

## B. Structure

**B1 Party swap.**
- *Example:* "The landlord argues that notice was effective only on delivery on March 4, so the cure period ran from that date." A later start helps the tenant, not the landlord.
- *Prevent:* fill the Helps column ("if accepted, ___ is more likely to win").
- *Test:* the PARTY section: the blank must be the named speaker.

**B2 Rule used against an actor it doesn't bind.**
- *Example:* a confidentiality covenant binding "the Recipient" is used against the Recipient's lender, who signed nothing.
- *Prevent:* quote the addressee from the text.
- *Test:* the reviewer names the addressee for every rule invoked.

**B3 Remedy or right not available to that party.**
- *Example:* a lender-only step-in right is offered to an equity investor.
- *Prevent:* check that each remedy is available to the client the question names.
- *Test:* check each remedy against the named party.

**B4 Wrong regime, clause or version of the law.**
- *Example:* the analysis applies the forum state's statute when the governing-law clause picks another state, or applies a statute as amended to events before the amendment's effective date.
- *Prevent:* name the regime, its nearest neighbour, and why the neighbour doesn't apply.
- *Test:* the Regime row.

## C. Coverage

**C1 Element or verb skipped before a fallback.**
- *Example:* "The supplier is liable only as a contributor." This skips direct liability for "makes" and "sells" under the governing provision.
- *Prevent:* list every element and operative verb, each with its fact, before any fallback theory.
- *Test:* walk the elements; ABSOLUTES flags the "only".

**C2 Missed fact, document or controlling provision.**
- *Example:* the security-deposit question is never answered, though the deposit clause sits in the lease.
- *Prevent:* do a fact sweep (use or dismiss every distinctive fact) and an authority sweep (check every provision that touches the issue).
- *Test:* ASKS; the fact ledger's USED/DISMISSED marks.

**C3 Absolute claim a source contradicts.**
- *Example:* "Lost profits are outside standard coverage." That is true of one insurer's form, while another provider's policy covers business interruption.
- *Prevent:* before writing "only", "never" or "standard", check every source, provider and clause.
- *Test:* ABSOLUTES.

## D. Facts and numbers

**D1 Arithmetic or interval error.**
- *Example:* a ten-day cure period counted from the notice's date (March 3) instead of its delivery date (March 4), under a clause making notice "effective upon delivery."
- *Prevent:* compute with the stated trigger and counting rule (calendar or business days, how weekends and holidays are treated), and show the math.
- *Test:* INTERVALS, DATES, NUMBERS.

**D2 Inferred fact stated as given.**
- *Example:* "the landlord may also claim a late fee of $225". No late-fee clause appears in the record.
- *Prevent:* every fact comes from a source or is flagged as an assumption.
- *Test:* DATES and NUMBERS: where in the record is it?

**D3 Answer not in the terms asked.**
- *Example:* the assignment asks for a deadline "and whether the tenant cured in time," but the memo gives only a conclusion.
- *Prevent:* answer each ask in its own words, in the requested format and deliverable.
- *Test:* ASKS.

## E. Process

**E1 A fix creates a new error.**
- *Example:* a reviewer's fix to a date also flips which party benefits.
- *Prevent:* make each fix a packet: old → new, its source, and the guard codes re-checked.
- *Test:* a fresh review of the packets only.

**E2 Verified content deleted, or a valid flag rejected.**
- *Example:* a correct, sourced figure is cut on a style complaint.
- *Prevent:* sources outrank style, and a "wrong" verdict needs a source.
- *Test:* the flag ledger.

**E3 Grading your own draft.**
- *Example:* the drafting context scores its own work generously.
- *Prevent:* grade in a fresh context or with a separate reviewer.

**E4 Too long or repeated.**
- *Example:* the same paragraph appears under two headings.
- *Prevent:* budget words per ask.
- *Test:* REPEATS, WORDS.
