# Adversarial review — issue 169 / diagrams-agree-with-0005

`0005` = `docs/design/proposals/draft/0005-beancount-ledger.md`. All lines are on the patched tree at `$PDCA_TARGET`, whose diff is identical to `patch.diff`.

**Result:** the three corrections the brief asks for hold up. Two smaller defects are in what the patch added, and the render criterion has no evidence I could reproduce.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/architecture/diagrams/c4-container.mermaid:53` — splitting the Correlator dropped a ledger input. On the base, the one `corr` node held both the match search and the pairing, and `reader -->|"existing"| corr` fed both. Now that edge reaches only the search; the new `fxgate` (`:20`) and `pair` (`:21`) nodes have no edge from the reader at all. Both need one. Concrete case: A's −105 was booked as +105 to B, and B's +98 line arrives later. 0005 §7 (`:1380-1390`) catches it only by an amount-independent check against booked entries, which is the raw material §4.4 puts in `existing` (`:304`). The gate reads each destination's `open` directive (`:1225-1230`), which is `coa`. The patch contradicts itself here: `06-runtime-view.md:389-392` says `coa` and `existing` are handed over "for the FX-leg gate", while the diagram shows neither reaching it. Suggested fix: add `reader -->|"coa"| fxgate`, `reader -->|"existing"| fxgate` and `reader -->|"existing"| pair`. The brief's scope allows "what a changed flow needs to stay readable".
- NEEDS-HUMAN [impl] — `docs/design/architecture/06-runtime-view.md:393-395` — the new step 1 text gives the gate two outcomes for the whole file: "a refusal there is exit code 5, with nothing recorded. When it passes, the decisions are recorded". 0005 §7 has a third, per row. Concrete case: the `open` directive of an unimported destination changed after the review, and the user typed over none of that row's postings. 0005 (`:1273-1279`) leaves that row out, reports it, and lets the rest of the batch go on; it is not exit 5. Only a row with a typed-over posting that the gate excludes aborts the file. Read literally, the new text turns one row's problem into a halted batch. Suggested fix: one clause saying that a row the gate now excludes, with no typed-over posting, is left out and reported while the rest goes on. The diagram's `booking-run-sequence.mermaid:61` has the same shorthand, but this patch did not change it.
- NEEDS-HUMAN [human] — `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `c4-container.mermaid:43` — criterion 4 (both diagrams render) is not verified here. `mmdc` with the brief's config exits 1 for both files because Chrome cannot start in my sandbox (`socket() failed: Operation not permitted`). A parse without a browser was also inconclusive, since Mermaid needs a DOM. This is a toolchain limit, not evidence of a broken diagram. No gate renders Mermaid either: the `docs` session in `gate-logs/C4-ci.log` runs only the docs lint, the link check and the ADR index. Please render both once at sign-off, and check that the step 6 message, now ten lines long, is still readable.

## Attempted and not refuted

- **Criterion 1, step 6 message** (`booking-run-sequence.mermaid:71`). The grep still prints `1`, which the brief allows because the same message names the exceptions. It carries all the chosen-match conditions of 0005 §8.2 (`:1560-1564`): the predicate, no claim by another row, the review fingerprint, and that other candidates may remain. It also carries the §18.1 counts for trade-screen rows. It would not accept an edited entry. It contains no `;`.
- **Criterion 2, order of the flow** (`c4-container.mermaid:43`). The grep prints `0`, and the fix is real rather than a split statement: match search, bill matcher, classifier, FX-leg gate, pairing, disposition, batch gate, staging. That matches 0005 §7 and `06-runtime-view.md:41`.
- **Criterion 3, order in the §6.5 intro** (`06-runtime-view.md:367-374`). It matches 0005 §10.3's opening (lock, recovery, pre-images, parse, version gate and current review) and §7 (`:1265-1269`, the gate on the step 1 snapshot before any decision is recorded). It also agrees with diagram lines `:54-63`. I found no 0005 sentence that contradicts the mid-apply return.
- **Criterion 5, files changed.** Only the three allowed files.

## On the gate evidence

- `C4-verify` is unverifiable because the patch ships no test, as the brief predicted. There is no red→green proof to attack; the judgement rests on reading.
- `C4-ci` is recorded as `fail`, then `pass`. The first run failed in `tests/test_review_file.py:1141`, where a traceback from a local test HTTP server's thread landed in another test's captured stderr. A docs-only patch cannot cause that, so it is an existing flaky test, not a finding against this diff. I did not re-run the gate.

<!-- pdca:leaf-complete -->
