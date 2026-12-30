Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, *Where untrusted input enters*, item 5), in its row-line status character. The memo text echoed there is touched only indirectly. The diff also changes stored rows once: the staging upgrade to version 7.

**No finding against the code in this diff. One advisory note on the design text, for #38.** It needs no action in this bundle, so nothing is tagged NEEDS-HUMAN.

## Note

- **Would be High if built as written ("undo removes … an entry relinquished to the user"); not reachable today, since `resolve`, `apply` and `undo` are not built.** `docs/design/proposals/draft/0005-beancount-ledger.md:2441-2447`, against the new §11.2 paragraph *A rejected row*. Input: the user's own ledger edits; no attacker is needed. Undo protects an entry given up with `resolve --reject` only while its row's status is `rejected`. The new paragraph says that `propose` makes such a row `pending` again. It carries the bar on a *create* past that return, but not the bar on *undo*.
  - Case to test: `c1` is created in batch B and then rejected with `resolve --reject`. `propose` finds its entry and returns the row as `pending`. The user edits the entry's amount, so the match falls away and the row's disposition is `create` again. If the row still carries batch B, `undo B` meets every condition listed in §10.5 and removes the entry that was left to the user. The texts I read do not say whether the batch is cleared.
  - The record that #38 must already keep for the create bar (`docs/design/specs/recovery/v1.md:2051-2055`) could serve undo as well. It would help to name undo there.

## What I checked

- **`x` on a row line.** `src/autobook/pipeline/review_parser.py:342-351` refuses it while the lines are read, with one fixed text and a line number, and quotes nothing from the row or its memo. I called the check directly: `x` gets that text; `X`, `x` with a trailing space and a Cyrillic look-alike get "unknown status". None falls through.
- **The new fall-through in `_decoded`** (`review_parser.py:849`) now returns `skip` for any status left over. Only `s` can reach it, because `_check_status` has already limited row statuses to `a`, `?` and `s`. No unknown mark becomes a decision.
- **No wider approval.** `_STATUSES` (`review_parser.py:82-90`) only loses `x`; no offer gains `a` or `m`. `evidence_only` stays readable for reviews recorded earlier, and takes only `?`. In `decide.py` the removed branches were all rejections. An edit on an `unverified` row is still refused.
- **A `rejected` row is never offered `a`.** With `evidence_only` gone it could have fallen through to an ordinary offer, but `_offer` raises instead (`src/autobook/pipeline/review_file.py:494-495`).
- **The version 7 upgrade** (`src/autobook/staging.py:306-317`, `:783-804`). It runs once, in the upgrade's transaction, with constant SQL. It approves nothing and releases no active claim, since neither `rejected` nor `skipped` counts as one. The version 6 step is now guarded, so a version 6 store does not repeat it. A fresh store reached version 7 when I ran the upgrade.
- **An old review file after the upgrade.** The row keeps its `revision`, so a review written before the rejection can still approve it, but only with the user's own `a`, as on the base. The next `propose` raises the revision (`Store.return_skipped`, `staging.py:1438`), and that file then exits 3. The threat model now says this, and says it correctly.
- **Privacy, money and network.** No new log, model, paperless or network path, no float, and no new dependency. The test data I read is synthetic.
- **Test coverage of the reachable case.** `tests/test_review_no_reject.py` tries `x` under every offer and status and checks that the store is byte-identical. It also covers one `x` refusing a whole file, a rolled-back upgrade, a second open that changes nothing, and `decide` upgrading nothing.

I could not re-run the full test module: `beancount` is not installed in this sandbox, and 62 of its 74 tests failed here (the import error I inspected was the missing `beancount`). For those I rely on the frozen gate evidence, where `C4-ci` and `C4-verify` both pass.

<!-- pdca:leaf-complete -->
