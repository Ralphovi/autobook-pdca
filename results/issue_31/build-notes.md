# Build notes: issue 31 / staging-dedup-and-overlap (iteration 3)

Base: the wave's folded base `13e8831` (`pdca-integration/main-ra9a0e7eafcd7`, #160 and
#161 folded in). `patch.diff` applies to it. Nothing was committed or pushed.

This iteration starts from `iteration-v2/patch.diff`, applied unchanged. It adds only
the round-2 sign-off's two fixes. Everything else is kept as built, as the sign-off asked:
- dedup and bank IDs;
- the memo format;
- balance once-counting;
- schema v2;
- the round-1 rule that a line only observed must be inside a covering statement that
  carries its currency.

Line numbers below are on the patched tree.

## Iteration 3: what changed and why

Both fixes are in one place: the "neither carries" branch of `_matched`. That branch
used to be `agreed = identified`. It is now `src/autobook/pipeline/admission.py:1099`,
and calls the new `_told_apart` (`:1105-1122`).

The rule now takes each line in that currency, in either statement and on any day. A
line passes if either of these is true:
- **A carrier holds it.** Its key is a proposal that an admitted statement carrying the
  currency holds (`line.key in held`).
- **Bank IDs on both sides.** The source uses bank IDs and the line's key is not a
  synthesised `(checksum, ordinal)` key (`identified and not
  _SYNTHESISED.fullmatch(key)`).

Any other line rejects the incoming statement with "overlap with an admitted statement
is incomplete".

### Fix 1 (C5): a change of ID mode staged the same payment twice

- **The rule.** The bank-ID shortcut now applies line by line, and only to a line whose
  staged key is a bank ID. A line an admitted statement staged under `checksum:ordinal`
  before the source turned to `ids = "bank"` needs a carrier. Without one, the statement
  is rejected.
- **The key shape.** `_SYNTHESISED` (`admission.py:130-132`) is the exact shape `_key`
  writes (`:1266-1271`). That is a lowercase SHA-256 hex digest, `:` and an ordinal (the
  checksum comes from `hashlib.sha256(...).hexdigest()`, `:194`).
  - A synthesised key is always recognised.
  - A bank FITID of the same shape would be taken for a synthesised key and need a
    carrier. That fails closed.
- **Why per line and not per statement.**
  - No mode is recorded per statement. Adding a column to record it is outside 0005 §11,
    which this patch builds to.
  - A statement admitted under synthesised IDs can still reuse a bank-keyed proposal,
    through the tuple dedup at `_dedup` (`:959-1003`). That line really is a bank-ID
    proposal, so the per-line test is the more precise one.
  - v1 rows need no special handling, because the key shape says it all.

### Fix 2 (adversary): narrowing the round-1 "neither carries" rule

- **`_held`.** `_held(old)` (`:1061-1071`, called once per statement at `:1041`) collects,
  for each currency, the keys that admitted statements carrying that currency hold in
  it.
- **Coverage is implied.** A statement's lines all lie inside its coverage
  (`_lines_inside`, `:931-938`). So a carrier that holds a key covers that line's day.
- **Repeats are counted.** An incoming line in synthesised mode has a held key only if
  `_dedup` gave it one. `_dedup` hands out one proposal per line (the `taken` set,
  `:988-1000`). So a repeat the carrier holds only once gets a fresh key, which is not
  held, and the statement is rejected.
- **Probe (b) is admitted.** A statement with no line in the currency is not rejected
  because an admitted observer has a line that a carrier holds. That observer line is in
  `held`.
- **Kept: rejection when nothing carries the currency.** With no carrier, `held` is
  empty and synthesised keys never pass. The five both-orders cases of
  `test_where_neither_carries_a_currency_any_line_of_it_rejects` (`tests/test_staging.py:325-355`)
  are unchanged and still pass.

### Docs (same PR)

- **Module docstring:** `admission.py:33-50`.
- **ch.5 *Admission and dedup*:** `docs/design/architecture/05-building-block-view.md:459-470`.
- **0005 §5 *Overlap is judged per currency*:** `docs/design/proposals/draft/0005-beancount-ledger.md:780-796`.
  The round-2 sign-off asked for this, and it reverses round 1's "do not amend 0005".
- **Threat model, admission bullet:** `.oss-scanner/threat_model.md:292-298`.
- **ch.6 runtime view, step 4:** `docs/design/architecture/06-runtime-view.md:145-149`.
  - This file is **not** in the brief's docs list, and was not in v1 or v2.
  - It stated the old literal rule ("any observed line in the overlap rejects"), which
    now contradicts 0005 §5. That is one sentence.
  - Drop this hunk if you want the PR kept to the brief's list.

### Tests added (`tests/test_staging.py`)

- **`:358-370` `test_where_neither_carries_a_currency_a_carrier_holding_its_line_settles_it`.**
  The adversary's probe (a):
  - steps: a USD carrier, then a EUR observer of the same line, then a re-export of the
    EUR statement;
  - asserts: the re-export is admitted, there is one USD proposal, and the re-export's
    lines are the observer's proposals, the USD one being the carrier's.
- **`:373-382` `test_an_observed_line_a_carrier_holds_rejects_no_statement_without_one`.**
  The adversary's probe (b):
  - setup: a EUR March with a USD line on the 5th, which a USD carrier holds;
  - steps: hand over a EUR statement for 25 March to 30 April with no USD line;
  - asserts: it is admitted, and there is one USD proposal.
- **`:501-507` `banked_ids`, and `:510-525` `test_a_line_staged_before_the_source_turned_to_bank_ids_is_not_staged_again`.**
  The C5 regression:
  - setup: Assets:Banked (EUR `CURDEF`, `ids = "bank"`), with one USD-override line,
    FITID `F-1`, and no other line;
  - steps:
    1. switch the source to `ids = "synthesised"` and admit (the staged key is asserted
       to be `checksum:0`);
    2. switch back to `ids = "bank"`;
    3. hand over the `DTSERVER`-only re-export;
  - asserts:
    - the re-export is rejected "overlap with an admitted statement is incomplete";
    - `proposals` still holds the one original row, unchanged and compared whole;
    - there is exactly one USD proposal;
    - the shared `propose` helper also checks exit 7 and that nothing was staged.
  - **Why the file has no EUR line.** A EUR line would be rejected by the carried-EUR
    key comparison whatever the fix, and the test would no longer bind it.

## For you to decide or know at sign-off

1. **Observed lines may now be dropped from a re-export.** Under the narrowed rule:
   - an incoming statement that **leaves out** an observed line a carrier holds is
     admitted;
   - this holds whether or not the line is on a shared day, as long as the carrier pair
     passes;
   - this is the meaning of the sign-off's "must not be rejected because of an
     observed-only line elsewhere".

   It is safe for the ledger:
   - the carrier owns that line, and the line was staged once;
   - the balance views count only carriers' lines (`_View`, `:568`, keyed by proposal at `:588-593`).

   It is listed because it is a relaxation compared with v2.
2. **The memo-format reason can be lost.** Take a statement whose only difference is
   name and memo, on an observed line in a currency neither statement of the pair
   carries.
   - The `_facts` pass of the memo-format reason (`:1053`) goes through `_told_apart`,
     which compares keys, and a reworded line keeps a fresh key.
   - So such a statement gets "overlap with an admitted statement is incomplete", not
     "memo format changed".
   - It is still a rejection, only a less specific reason.
   - I kept the check key-based because matching on the tuple would not count repeats.
     Two identical incoming lines would both be "held" by one carried proposal, and the
     second would be staged as a new one.
3. **A FITID shaped like `<64 lowercase hex>:<digits>`** is treated as a synthesised key
   and needs a carrier (fail closed). No real bank is expected to send that.
4. **Not acted on: the adversary's low-severity nit** on the memo-format reason with
   mixed versions (v2 adversary report).
   - The sign-off said to keep the memo format as built.
   - That reason names the version of the first statement the overlap fails against.
     It still only rejects.
5. **The hash-seed flake from v2's notes is still present.** It is
   `tests/test_balance_chain.py::test_every_admitted_statement_whose_recheck_fails_is_named`
   (#161's test, not touched here). It did not occur in this iteration's run.

## For the PR body (unchanged from v2, plus the following)

- **Driver-contract requirement:** the driver must put the memo-format version **last**
  in the producer string, space-separated, as a non-negative integer (0005 §4.1).
- **Existing tests rewritten:** as listed in `iteration-v2/build-notes.md`, unchanged.
  - `tests/test_admission.py`:
    - the parametrised `overlap` → `overlap-incomplete` and `bank-id-staged` →
      `bank-id-conflicting`;
    - `test_a_closing_balance_without_an_amount_does_not_move_its_file_ahead`;
    - the unknown versions;
    - `test_a_new_store_has_schema_version_2`.
  - `tests/test_balance_chain.py`:
    - `test_a_missing_statement_rejection_is_tried_again_after_the_others`;
    - `test_a_rejected_file_is_compared_over_admitted_coverage`.
- **Overlap per currency:** in a currency neither statement carries, any line in it in
  either statement rejects the incoming one, with two exceptions:
  - an admitted statement carrying the currency holds the line;
  - a bank ID keys the line on both sides. A line staged under a synthesised key before
    the source's ID mode changed needs a carrier.

## What the folded base held (brief: "Do confirms each")

This is unchanged from v1 and v2:
- the base has four tables at `user_version = 1`;
- D1's two reasons;
- the third, non-D1 reason "line key already staged", which is kept;
- the builder at `tests/fixtures/synthetic/ofx_builder.py`.

**Difference:** there is no `config.toml` or ledger fixture under
`tests/fixtures/synthetic/`. Both are inline in `tests/test_admission.py` (`World`),
which this module reuses.

## Refuting the test

**(a) Genuine red? Yes, at two levels.**
- **Whole patch.** I ran `engine/scripts/run-verify.sh` with `PDCA_BUNDLE` and
  `PDCA_WORKTREE` set, on the final `patch.diff`:
  - red leg: 80 of 433 failed, with 0 setup and 0 collection errors;
  - green leg: all passed;
  - verdict: "PDCA-EVIDENCE: C4 PASS — red without the fix (80 of 433 failed), green
    with it".
- **This iteration's fix alone.**
  - Method: I put back v2's `admission.py` (`git checkout HEAD --` the file, then
    `git apply --include=src/autobook/pipeline/admission.py iteration-v2/patch.diff`),
    with everything else at v3. Then I ran `nox -R -s test-3.14 -- tests/test_staging.py`.
  - Result: 3 failed, 69 passed. The three failures are exactly the three new tests.
    The C5 one failed as `assert None == 'overlap … incomplete'`: v2 admitted the
    re-export.
  - Restore: with v3's file put back, `git diff` of `admission.py` matched `patch.diff`'s
    hunk byte for byte.

**(b) Production path? Yes.** Every test drives `autobook.cli.main(["propose", …])` through
`World.propose`. That uses:
- the real config loader, which is how the ID mode is switched;
- the real ledger reader;
- the real SQLite store, read back with `sqlite3`.

There is no mock or stand-in.

**(c) Fixture includes the fault? Yes.**
- **C5 fixture.** It is the reviewer's reported case exactly: EUR `CURDEF`, one USD
  `CURRENCY`-override line with FITID `F-1`, admitted under synthesised IDs, then the ID
  mode switched back to bank and a `DTSERVER`-only re-export handed over.
- **Adversary probes.** Each puts a real USD carrier in the store. The carrier holding
  the observed line is the element the narrowed rule must see.
- **Kept rejections.** The no-carrier cases still run in both arrival orders.

## What ran, and what did not

- `engine/scripts/run-verify.sh`: C4 PASS, as above. Run twice; the second run was on the
  final patch, after the ch.6 docs hunk.
- `nox -R -s fmt lint types typos docs test-3.14`:
  - every session passed;
  - the test session gave 1524 passed, 1 skipped and 15 deselected;
  - `typos` and `docs` ran again after the ch.6 edit, and passed.
- Target pre-commit hooks: `pre-commit run --files <changed files>` passed. The hooks are
  forbid-machine-local (skipped, no such files), gitleaks, and gitleaks on staged blobs.
- **Not run:**
  - Python 3.11 to 3.13;
  - the testenv collection gate (Docker);
  - the applier and live tests;
  - a Codex review of the branch, which is due before any push.

## Housekeeping

I do not delete files, so two scratch files were left behind.
- **`admission.r3.scratch`** in the worktree root. It is an untracked copy of this
  iteration's `admission.py`, used to restore the file after the red check. It is not in
  `patch.diff`, and the harness reclaims the worktree.
- **`/tmp/x`.** A stray `git diff > /tmp/x` wrote a copy of the patch outside the
  harness roots, by mistake. It holds only the synthetic patch text, no data. It is
  yours to remove.
