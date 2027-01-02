# Build notes: issue 364, hold the other currency side of an FX leg

The patch is against the worktree base `ad5ae74`, which is `main` (`7d10819`) plus the
folded branches for #289, #355 and #361. Line numbers below are post-patch.

## The change

A row that the gate holds as *FX leg* or *two currencies* now holds every opposite-signed
line, within ±5 days, of each account that such a leg names. Those lines are queued
"counterpart not bookable", in any currency and at any amount.

Production code:

- `src/autobook/pipeline/correlator.py:388-391, 403`: new field `TransferRow.held_into`.
- `correlator.py:443-447`: the rule, in `correlate_transfers`' docstring.
- `correlator.py:575-579`: the hold, beside the same-currency one at the end of
  `_pair_reasons`. It comes after the pairs are found and before `_settle`, so a held
  line reserves nothing and its partner keeps its reason.
- `correlator.py:584-598`: `_held_into_account_of`. It compares signs and dates only.
- `src/autobook/pipeline/disposition.py:544-551`: `held_into` is built from the row's own
  legs that `fx_gate.excludes` accepts, and passed on at `:580`, `:1343`, `:1365`.
- `disposition.py:1587-1591`: `_beside`, so that a row with a kept edit is told of the
  hold even where the pairing's one reason is another.
- `disposition.py:173`: `CLASSIFIER_VERSION` 4 → 5.

Docs: `05-building-block-view.md:1007-1015` (Correlator) and `:1856-1866` (FX-leg gate);
`.oss-scanner/threat_model.md:710-715, 720-721`; `14-threat-model.md:90`; the step 3 text
in `disposition.py:40-44`. Proposal 0005 is not edited.

Tests: `tests/test_fx_gate.py:3143-3356` (new section 14). `tests/test_correlator.py:60`
widens `**flags: bool` to `Any`, because mypy rejects the helper once `TransferRow` has a
field that is not a bool.

## Ruled out

- **Using `gate_held`'s postings to pick the accounts.** They are all of the row's
  postings, so a split into B (passed) and G (held) would hold B at any amount.
  `test_of_a_held_split_only_a_held_parts_account_is_held_at_any_amount` covers this.
- **Making the line ineligible in `_transfer_rows`, before the pairing.** It would change
  its partner's reason (case 9 of the brief).
- **Passing `held_into` to `correlate_transfers` as a separate mapping.** It would have to
  go through `_pair` (two calls), `_if_let_in` and `_beside`. As a field it needs one
  declaration. `_if_let_in` needs no change, because the helper checks `gate_held`, which
  it already resets.

## Things to weigh at sign-off

1. **A line that only a newly held line was reserving goes back to `create`.** I ran this
   with a scratch test. G's line (+85 GBP, ruled to B) and B's line (-85 GBP, ruled to an
   expense):
   - without A's line: G `create`, B `queue` "pending transfer";
   - with A's held line: G `queue` "counterpart not bookable", B **`create`**.

   This follows from "reserves nothing" and from the brief's placement of the hold, and
   the same-currency rule behaves the same way. Ch.5 already states the limit ("the second
   side alone where the first is queued"). Approving G's line to B makes the next
   `propose` queue B's line again. Approving both `a` in one review would debit B twice
   until apply's own check exists (#38). Change this only if you want queued rows to keep
   holding what they would reserve, which is a broader change than this issue.
2. **The hold is broad, on purpose.** Any opposite-signed line in the window is queued,
   a salary among them (0005 §7, "every").
3. **An approval made before the held line was staged stays.** This is out of scope
   (#38, #348); the threat model's "Limits" now says so.
4. The `apply-in` spec (W37) does not describe the cross-currency hold. Apply is not built,
   and it is a contract, so I did not edit it.
5. A row with a kept edit that the gate queues can be told three things, for example
   "destination currency unknown; counterpart not bookable; pending transfer".

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` reverted the production hunks:
  12 of 386 failed. With them applied, 386 passed. The failures are cases 1-4 and 6 of
  the brief, the split, the second half of case 9, and the two kept-edit tests. The guards
  (cases 5, 7, 8, the first half of 9, own results, approved row) pass on both legs.
- **(b) Production path?** Yes. Every new test runs `autobook.cli.main(["propose", …])`
  over real admission, the real ledger reader, rules, gate, pairing and staging, and reads
  staging with SQL. Nothing is mocked.
- **(c) Fixture includes the fault?** Yes. A real GBP source G has its own admitted
  statement, A's rule leads into it, and the opposite-signed GBP lines are staged. All
  data is invented.

## Gate

- `nox -R -s fmt lint types typos docs`: all succeed.
- `nox -R -s test-3.14`: 5008 passed, 15 deselected (`live_paperless`).
- `licences` was **not** run: it builds a fresh venv, and no dependency changed.
- `gitleaks` over `patch.diff`: no finding. The target's pre-commit wrapper was not run.

## For Act: the C4 runner in the builder sandbox

`run-verify.sh` failed at first with exit 77: `sync_deps.py` opens a lock file in the
instance's `.venv`, which is read-only to the builder. I ran it with
`PDCA_DEPS_STAMP` pointing at a copy of the stamp in `$TMPDIR`. The dependency list was
unchanged, so the sync installed nothing and the instance was not written.
