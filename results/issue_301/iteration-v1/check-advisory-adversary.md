# Adversarial review: spec-apply-in (#301)

Paths are relative to `$PDCA_TARGET`. "Spec" is `docs/design/specs/apply-in/v1.md`; "0005" is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Refuted

- NEEDS-HUMAN [impl] — **A create's FX-gate comparison has no input.** Spec `v1.md:184` makes `rows.proposed_postings` `null` for every create. W26 (`v1.md:469`) names that field as a source, and its first job is creates. 0005 §7 needs both sets at apply: "at `decide` and `apply` the gate is run again on the **proposed** postings, and a result that differs from the one the review showed leaves the row out"; the **saved** postings are then checked separately, for results only the edit produces. Failing case: the review shows `currency_unknown` for proposed account A, and the user retypes the destination to `Expenses:X`. `rows.gate` holds the leg for A, and `rows.postings` holds only X. The writer cannot re-run the gate on A, so it cannot tell an unchanged result from a changed one. Compared literally, the valid edit is queued as `fx-gate-changed`. This breaks success criteria 2 ("the FX gate's results per leg and its inputs") and 3. Creates need their proposed postings, and all create examples (C1, C2, C3, C5, C7) need the field filled.

- NEEDS-HUMAN [impl] — **An undated closing balance cannot be expressed, so W59 is unreachable.** Spec `v1.md:320` says `closing_balance.currency` is never null and comes from `statements.balance_currency`. `v1.md:321` allows `date: null` for exactly the undated case. Staging records `balance_currency` only from a balance with a usable date: `docs/design/architecture/05-building-block-view.md:2069` ("NULL if none states an amount with a usable date"), 0005 `:4261-4264`, and the code at `src/autobook/pipeline/admission.py:844` and `:875-882`. Failing case: a statement whose only balance is a `LEDGERBAL` without a usable `DTASOF`. The source column is NULL, and "a document that breaks a table is refused whole" (`v1.md:57-58`). The batch is then refused instead of deferring with `undated_balance` (W59, `v1.md:502`). Allow null with a stated meaning, or name another source.

- NEEDS-HUMAN [impl] — **W62 to W65 omit the batch's own rows as a source.** The spec says **Reads** names "every source of a check, and only these" (`v1.md:432`). W61 and W66 list "result of step 6"; W62, W63, W64 and W65 (`v1.md:505-508`) do not. 0005 step 7 says the batch's own rows "count as applied here". `claims` holds only `applied` or `unverified` creates (`v1.md:411-412`), and an entry no claim names "counts as created from another account's line" (`v1.md:413-416`). Two failing cases:
  - In the spec's own C1, `claims` is `[]`. By that rule the entry just created in Checking is a counterpart posting under W63, not the account's own line. The example nevertheless shows `asserted` and completed.
  - A batch creates an S1 trade entry while a fee line one day later is still pending. The new entry has no claim and no `applied_hash`, so W62 cannot apply 0005's exemption for an unchanged S1 trade entry. It defers with `settlement_evidence`. W52 supplies this rule for step 6 only.

- NEEDS-HUMAN [impl] — **Conformance examples C3, C4 and C6 contradict the spec's own definitions.** `applied_hash` is "the review fingerprint of the entry as validated" (`v1.md:558`), and the fingerprint has the value of the content hash (`v1.md:70-71`; enforced at `src/autobook/contracts.py:491`). In C4 the approved `match.hash` is `d1beedf2…` (`v1.md:1292`), but the row is reported `matched` with `applied_hash` `15be97ca…` (`v1.md:1419`). W20 requires those to be equal, so the example shows a match that must have been queued or rolled back. The hand-written matches in C3 (`b28111b0…` against `c7ec85a3…`, `v1.md:1244`) and C6 (`4d57c96d…` against `a527b95b…`, `v1.md:1863`) have the same fault: the identity is the content hash, so `applied_hash` must equal it. A test built from these documents would fix the wrong relation. The brief's key-and-null script cannot catch this.

- NEEDS-HUMAN [impl] — **Criterion 3's "every check" is not met.** Three checks are missing or listed for too few steps:
  - W01 and W02 (`v1.md:444-445`) are listed for step 1 only. 0005 §10.3 step 1 says "Every later load (the read-back, the fresh load of a matched-only batch, recovery) is taken the same way", so the snapshot retries and the include refusal also run in step 6. The spec gives no batch outcome if they fail there, after the exchange.
  - §10.6: "Where it is not available, `apply` refuses with exit code 4 instead of falling back to a plain rename". There is no row for a file system without the atomic exchange, although other §10.6 checks (W06, W07) are listed.
  - §10.4: the writer refuses (exit 4) where the user is not a member of the owned file's group. W46 (`v1.md:489`) covers only the later `fstat` comparison.

## Gate evidence

- NEEDS-HUMAN [human] — **The red C4-ci gate looks like a harness artefact, not a defect in the patch.** `gate-logs/C4-ci.log` fails only on `docs/design/specs/README.md:22: broken link: apply-in/v1.md`. `docs_links.py` accepts only files in `git ls-files`, and the new file is untracked in the tree. With a temporary index that includes it, I got "228 relative links in 46 Markdown files, 0 broken", and `adr_index.py`, which the failed session never reached, reported 0 problems. The gate as recorded is still `fail`, so criterion 7 ("`nox -s gate` passes") is unproven until a run with the file tracked. I did not re-run the full `nox` gate.
- C4-verify is unverifiable because the patch ships no test, as the brief expected. There is no red→green proof beyond the file not existing on the base.

## Attempted and not refuted

- All 71 quotes in the R6 table are in 0005, in the section each row links (checked by script, ignoring whitespace and Markdown emphasis).
- Every JSON example parses, has exactly the keys of its table, and has no `null` where the table says never. All proposal, batch and operation IDs match the ULID pattern.
- Every staging column named under **Source** exists in 0005 §11, except `proposals.doc_id` and `proposals.doc_match`, which the spec attributes to proposal 0002.
- The closing balances in C1, C2, C3, C4, C5, C6 and C7 agree with their bookmarks and lines.
- Not checked: the queue-reason texts attributed to #36 and #297. Neither issue was available here, and `src/` does not contain the texts.

<!-- pdca:leaf-complete -->
