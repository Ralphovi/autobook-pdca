# Adversarial review: issue 303, drop-x-for-bank-lines

**Verdict: attempted to refute the evidence, the fix and the gate verdict; could not.** No NEEDS-HUMAN finding. Two limits are noted below, neither a reason to rebuild.

## Limits found (untagged on purpose: nothing to adjudicate)

- `docs/design/proposals/draft/0005-beancount-ledger.md:2501`: the way out of a blocked undo has a corner it does not fit. It says to remove the identical copy, "not the entry Autobook wrote". Concrete case: a single-currency no-create row is `approved` with a chosen match on entry A (Autobook's), and a later batch creates an identical entry B (same day, amount, accounts and narration, another `autobook-id`). I rendered and decided this state with hand-built typed rows: the review shows "match kept, not marked", no `m`; saved as written it keeps the row `approved` on A; `s` exits 5. Both entries are Autobook's, so the sentence does not say which to remove, and deleting B by hand would leave B's own row `applied` without its entry. Undoing B's batch first looks like the right order. Minor: undo is not built, the state needs two indistinguishable transfers in separate batches, and nothing is written wrongly. Worth a clause when undo (#39) is written.
- `tests/test_review_no_reject.py:252` and `:304`: the held no-create test proves the renderer, parser and `decide`, not the `review-file` command. `_reviewed` hands `out_of_scope`, the match and the candidate line to the renderer itself. The command lists no `out_of_scope` row today (`docs/design/architecture/05-building-block-view.md:1898`), so "take a new review, clear the `m`" cannot yet be done end to end. The document says so; do not read the test as more than that.

## Attempted, not refuted

- **Red to green** (re-run here). `tests/test_review_no_reject.py` against the base `src`: 52 failed, 22 passed. Against the patched `src`: 74 passed. It drives the production `decide`, `review-file`, `propose` and `open_store`; the base failures I read include the upgrade and `propose` tests, not just message text. The gate's 63 red tests also include some that only pin the version number, for example `tests/test_admission.py:2660`; the claim does not depend on them. Whole suite on the patch: 4668 passed, 16 skipped (the skips listed need a live paperless).
- **`x` with odd input** (`src/autobook/pipeline/review_parser.py:348`). `X`, `x` with `(none)`, and `x` on a duplicated row line all exit 5. `x` in a file naming an unknown review, or on a row proposed again since, exits 3 and records nothing. That is the specification's order of checks (`docs/design/specs/review-file/v1.md:2851`, C332), not a gap in C1.
- **The upgrade** (`src/autobook/staging.py:801`). The new guard around the version 6 step could have left a version 5 store without its FX columns. Breaking the guard on a copy passes the five store and decide test files I tried first, but fails 5 tests in `tests/test_fx_gate.py`, so it is covered. The step runs once, rolls back with its caller's transaction, and leaves a later `rejected` row alone.
- **`evidence_only` kept in the parser** (`src/autobook/pipeline/review_parser.py:87`). Letting it accept `s` fails 6 tests, so the retained entry is pinned.
- **"A `pending` no-create row holds no entry"** (`docs/design/proposals/draft/0005-beancount-ledger.md:2497`). I looked for a counterexample in the decide table, apply's queueing rule (`docs/design/specs/apply-in/v1.md:1057`) and `src/autobook/pipeline/disposition.py:45`. Each clears a chosen match or stores none.
- **Documents.** No `x` is offered for a bank line in the files D1 names. Every withdrawn case ID, C149 included, is listed as withdrawn (`docs/design/specs/review-file/v1.md:2198`), and none is still cited as live. The findings carried forward from rounds 1 and 2 are addressed: the threat model, the Correlator section and the undo guidance.

Not re-run: `nox -s gate` itself (lint, types, licences, typos, docs). I read its log, `gate-logs/C4-ci.log`, which reports success for each session.

<!-- pdca:leaf-complete -->
