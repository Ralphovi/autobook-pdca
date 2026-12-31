# Adversarial review: issue 303, drop `x` for bank lines

**Result:** I could not refute the code change or its red→green proof. I found one
contradiction in the new text of proposal 0005. It affects only behaviour that is not
built yet (`resolve --reject` and undo).

## Finding

- NEEDS-HUMAN [impl] — `docs/design/proposals/draft/0005-beancount-ledger.md:2498-2499` (§10.5) against `:2914-2920` (§11.2, *A rejected row*): two paragraphs added by this patch contradict each other for a no-create row. §10.5 says of such a row on a single-currency source: "Only the user's `m` matches such a row, so a `pending` one holds no entry." §11.2 says of any rejected row for which `propose` finds exactly one candidate: "the row is `pending` again with that entry as its match". It makes no exception for no-create rows. The sentence before it in §11.2 (`:2876-2879`) also has `propose` propose the match for an `out_of_scope` line.
  - **Failing case:** an FX-held line of a single-currency account is matched with `m` to the entry a first side created in batch B. The `apply` is interrupted, `resolve --keep-current` leaves the line `unverified`, and `resolve --reject` rejects it. The next `propose` finds that same entry as the only candidate. By §11.2 the row is now `pending` and holds the entry, so undo of B refuses. By §10.5 this state does not exist, so no way out is given: the offer `no_create` takes no `s`, there is no user `m` to clear, and `?` on a `pending` row is a no-op that keeps a `search` match (`docs/design/specs/review-file/v1.md`, R4, first row of the decide table).
  - §11.2 also conflicts here with §7 (`:1322`, `:1334`), which says a row the gate holds back is "never matched automatically", and that no line of a multi-currency source is.
  - **Fix:** in §11.2, say that a returned no-create row, or a line of a multi-currency source, is only *offered* the entry for `m` and holds no match until then. Say the same for the `out_of_scope` line at `:2876-2879`. No code changes.

## Observations that need no action now

- `.oss-scanner/threat_model.md:1083-1087` (*Every row is written at most once*) states as a property that a rejected row "is never created again … also once it is back in the review". The review-file specification says its rules do not hold that yet: "an `a` creates the line wherever it confirms no match" (`docs/design/specs/review-file/v1.md:3387`, open question 61). The patch records the gap itself and assigns it to #38, and no row can reach the state before then. The threat-model sentence is therefore a requirement on #38, not a description of the code.
- The gate's "63 of 1680 failed" (`check-gates.json`, C4-verify) overstates how much of the red shows the defect. Several of the 63 only check the schema number. Of the 42 cases of `test_x_is_refused_and_the_advice_of_the_refusal_holds` (`tests/test_review_no_reject.py:124`), 12 are red on the message text alone: six under `no_create` and six on `applied` rows, where the base already exits 5. The proof holds without them, because the other 30 are red on the exit code: the base accepts the `x` and exits 0.

## Attempted and not refuted

- **The red→green proof.** I re-ran the 12 bundle test files in a fresh Python 3.14 environment. With the base source and the patched tests: 63 failed, 1617 passed. With the patched source: 1680 passed. Both match `gate-logs/C4-verify.log`. The tests drive the real `decide`, `review-file` and `propose` commands and a real SQLite store.
- **Tests that pass for the wrong reason.** I broke the fix in five ways, one at a time, and the tests failed each time: keeping the `chosen` entry on upgrade; skipping the upgrade for a version 6 store; letting the renderer list a `rejected` row; allowing `s` under `no_create`; and allowing an edit on an `unverified` row.
- **The refusal of `x`** (`src/autobook/pipeline/review_parser.py:93`, `:348`). It runs before the offer or status is looked at, so no combination avoids it. `x` in the rule candidate file is read by other code, which the patch does not touch.
- **The upgrade** (`src/autobook/staging.py:312`, `:803`). By reading and by the tests, it runs once, under the write lock, and rolls back with the caller's transaction. A row rejected after the upgrade stays `rejected`. A review saved before the row was rejected can still approve it until the next `propose`, as on the base; the threat model says so.
- **The removed branches in `src/autobook/pipeline/decide.py`.** In `applied()`, only `match` can reach the shortened `return "rebind"`, because `only_orphan_decisions` has already refused the other kinds. I found no outcome left without a case in `_changes`.
- **Withdrawn IDs.** A search for G1, F5, questions 35, 36 and 55, and the withdrawn cases found them only where they are listed as withdrawn.

Not re-run: the full `nox -s gate`. For that I rely on `gate-logs/C4-ci.log` (4671 passed, all sessions successful).

<!-- pdca:leaf-complete -->
