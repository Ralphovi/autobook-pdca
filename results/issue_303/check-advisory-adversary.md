# Adversarial review: issue 303, drop `x` for bank lines

I re-ran the proof in a scratch virtualenv, with the patched tests over the base `src/` and then over the patched `src/`.
Five of the bundle's test modules gave 62 failed / 333 passed on the base and 395 passed with the fix. Eight more modules passed with the fix (1300).
The red→green evidence is real and runs through the production CLI (`cli.main(["decide", …])`, `staging.open_store`). One refutation succeeded.

- NEEDS-HUMAN [impl] — **On an `unverified` row that holds a match, the advice in the new refusal is false, and the new tests avoid that case.** C1 requires "`?` is accepted everywhere", and the refusal says "leave `?`" (`src/autobook/pipeline/review_parser.py:94`).
  - **Failing case:** take a row that is `unverified` with a `chosen` match and an identical copy of the entry in the ledger, which is the state the new comment is for. Save the review **as written**. `decide` exits 5, "the row no longer holds the match the review showed", and records nothing for any row in the file.
  - **How far it goes:** I ran all five offers. With the copy, `?`, `a` and leaving the row out all exit 5, and only `s` passes. Under `no_create`, `s` exits 5 too, so no mark on the row line and no omission lets that review be saved. Without the copy, the file as written also exits 5 until the user clears the pre-marked `m`.
  - **Cause:** `_held_match` treats `unverified` like `approved` (`src/autobook/pipeline/review_file.py:520`), but `_check_reasserted` accepts a held match only on an `approved` row (`src/autobook/pipeline/decide.py:771-784`).
  - **Conflict with the specification:** for this row, R4 in `docs/design/specs/review-file/v1.md` (*An `unverified` row, never pre-marked*) requires `held_match` `null` and no `m`. C190 (`v1.md:2808`), which this patch rewrites, requires "saved as written, and without the row: accepted each time".
  - **Why the tests are green:** `tests/test_review_no_reject.py:140` checks `?` only on `unverified` rows without a match. The test that cites C190 (`:362-365`) tries `a`, `s`, `m` and `u` with the copy but never the unedited file. Without the copy it clears the `m` before saving, and its comment at `:391` admits that the renderer breaks R4.
  - **Scope:** the base refuses the unedited file in the same way, and no command can produce an `unverified` row before #38. The defect is therefore latent. What this patch adds is the advice, the comment and the C190 claim that rest on it.
  - **Fix:** record no held match and write no `m` for an `unverified` row, still write the comment, and assert the unedited and omitted saves. If that is too wide for this narrow rebuild, stop citing C190 as covered and record the gap against #38.

- **Documentation nit, no decision needed.** The rewritten undo paragraph in `docs/design/architecture/06-runtime-view.md:705-713` says how `applied`, `pending` and `approved` rows give up an entry, but leaves out `unverified` rows and `resolve --reject`. `0005` §10.5 and `AGENTS.md:496-502` both include them. The base list lacked `unverified` too, but its general "undone or rejected first" is now gone.

- **"68 of 1685 failed" overstates the behavioural red.** `test_x_is_refused_and_the_advice_of_the_refusal_holds` supplies 42 of the 68 failures. In some of them the base already exited 5 and only the message differs, for example `x` under `no_create` or on an `applied` row. Cases such as `full-pending` are red on the exit code, so the C1 proof stands.

Attempted and could not refute:

- **Version 7 upgrade** (`src/autobook/staging.py:306-317`): it runs once, under the write lock, and rolls back with the caller's transaction. It clears only `chosen` matches, as `s` does on an `approved` row. The module comment warns that a later version must not re-run it.
- **Approval after the upgrade:** an older review can still approve an upgraded row because its revision is kept. The threat model says so, and the base allowed the same on a `rejected` row.
- **`x` on `approved` rows with a match**, under all five offers, with and without a copy: refused each time with the one fixed text.
- **Held-match comment on `approved` rows:** the file saved as written is accepted under all five offers.
- **References:** no undefined link label in the changed specifications, `0005`, `AGENTS.md` or chapter 6. The withdrawn case IDs in `v1.md` are listed there as not reused.
- **Leftover `x`:** I found no text in `0005`, `v1.md`, `AGENTS.md` or chapters 3, 5 and 6 that still offers `x` for a bank line.

<!-- pdca:leaf-complete -->
