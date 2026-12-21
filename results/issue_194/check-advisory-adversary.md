# Adversarial review — issue #194 (review-file parser and `decide`)

**Bottom line.** I re-ran the red→green proof and tried to break the parser and the decide table with concrete inputs. I could not refute the fix on its core claims. Two of the findings below are the sign-off questions that were left open, and both are still live in this patch. One is a note only.

## Evidence re-run

- **The green leg reproduces.** In a scratch venv (beancount 3.x, Python 3.14), `tests/test_decide.py` gives **94 passed**. The red leg in `gate-logs/C4-verify.log` is sound:
  - All 95 failures are in `tests/test_decide.py`. The 4 tests that passed are all in `tests/test_skeleton.py`, which is not evidence for this fix.
  - Every failure comes from a `ModuleNotFoundError` inside a test body, or from argparse's `invalid choice: 'decide'`.
  - The CLI tests call `autobook.cli.main([... "decide" ...])` (`tests/test_decide.py:157-170`), so they exercise the production path, not a copy of it.
  - The record-step tests (`_record`, `tests/test_decide.py:310-319`) call production `decide.record` with typed decisions, as brief A4 allows.
- **No step was silently skipped.** `gate-logs/C4-ci.log` shows every nox session green; the only skip is the GnuCash-image test. All the changed modules also parse under the Python 3.11 grammar, so the 3.11–3.14 CI matrix is not at risk from syntax.

## Refutation attempts that failed

Each of these was checked against the code or run as a probe:

- **Framing:**
  - `_decode` (`src/autobook/pipeline/review_parser.py:221-246`) refuses a BOM, invalid UTF-8, CRLF, NUL, a tab, bidi controls, U+2028 and a missing final LF.
  - The line limit is checked on raw bytes before decoding.
  - The CLI reads `MAX_FILE_BYTES + 1` bytes (`src/autobook/cli.py:460-461`).
  - A NBSP or a homoglyph in an account falls through to the byte-exact chart lookup (`review_parser.py:445-447`).
- **IDs:**
  - Duplicate keys are `(proposal, candidate, posting)` (`review_parser.py:358-360`).
  - A posting number is at most 4 digits.
  - A leading `01` is refused as malformed.
  - A comment-indented `#` line is refused as malformed.
- **Atomicity:**
  - `open_current` (`src/autobook/staging.py:393-430`) creates, upgrades and writes nothing.
  - Every fact is read inside `Store.transaction` (`cli.py:494-497`), and the rollback is on `BaseException` (`staging.py:494-499`).
  - The store is in rollback-journal mode (no WAL), so the byte-identical claim holds.
- **Close-date boundary.** `bookable` uses `row.date > close` (`review_parser.py:406`). That matches Beancount, which sorts `Close` after transactions on the same day (`validate_active_accounts`), so a posting on the close date is valid.
- **Older review replayed after an `x`.** I decided `x`, then re-decided the same file with `a`: the row came back as `approved` with exit 0. That matches spec C128/C34 (the R4 `skipped`/`rejected` + `create` cell). G2's "never overridden by an older review" covers re-asserted *matches* only (`docs/design/specs/review-file/v1.md:1011-1022`), so this is not a defect.
- **`?` with an account typed over.** Probe: exit 0 and nothing recorded. The spec's R4 cell is "keep … Edited any → no-op" (`v1.md:814`), so this is not a defect.
- **Leaking memo text.** No error path quotes a memo, a description or a typed account. Uncaught `TypeError`/`ValueError`/`KeyError` are masked (`cli.py:474-478`).

## Findings

- NEEDS-HUMAN [human] — **`a` to the user's own account is recorded as an approved create, with no transfer search ever run.** The spec sentence the builder added, which sign-off explicitly left unruled, is still in the patch (`docs/design/specs/review-file/v1.md:684-686`). Its effect in this slice is concrete:
  - No review rendered from staging carries `shown`, so `searches_changed` is always false (`review_parser.py:803-809`).
  - Probe: stage a pending row proposed to `Expenses:Food`, then save it with `a` and the account typed over to `Assets:Savings`. Result: exit 0, `status='approved'`, `approved_account='Assets:Savings'`, `human_correction={"proposed":["Expenses","Food"],"saved":["Assets","Savings"]}`.

  Today, the only guard against booking a transfer twice is apply's re-search of own-account destinations, and apply is not built (#38). Keeping the sentence in `v1.md` effectively rules on the open question. A human should either confirm it, or have `decide` refuse or queue an own-account create while no search baseline exists (spec C91/C129 treat this edit as "pending, no approval").
- NEEDS-HUMAN [human] — **`human_correction` holds a rebind and a rejected rebind, not just destination edits.** This is the second unruled question, and the patch writes into the column anyway:
  - `rebind` and `rebind_unverified` write the replaced match into `human_correction` (`src/autobook/pipeline/decide.py:416-422`, `:448-449`).
  - `reject` keeps the rebind record there (`decide.py:433-440`).

  So a row whose destination was never edited has `human_correction IS NOT NULL`. Brief A4 says that column means "corrected", and #179's staleness count relies on it. The decide-level path cannot produce a rebind before order 7, but `record()` already does, and it is exported. The spec (R4/C178) and the brief disagree here, and the patch follows the spec without a ruling.
- **Note, not NEEDS-HUMAN — one malformed staged split blocks the whole review loop.**
  - `_from_staging` now passes the staged splits to `ReviewRow` (`src/autobook/pipeline/review_file.py:778-781`).
  - `ReviewRow.__post_init__` refuses a split that does not balance (`review_file.py:247-255`).
  - `review_pending` then refuses the **whole** pending queue (`review_file.py:826-829`).

  Probe: one row with `proposed_splits` summing to 8901 against −8900 makes `autobook review-file` exit 2 (`the staged row AB-… cannot be shown`), so no review can be written and `decide` has nothing to read. Before this patch that row rendered as `(none)` and the review was written. The rubric names this class ("a per-row problem that halts the batch"). I am not raising it as NEEDS-HUMAN because:
  - The refuse-the-review policy is #32's, and it already exists.
  - Nothing in `src/` writes `proposed_splits` yet.

  It should be settled before the rules-tier split producer lands.

No other refutation held up: I could not break the parser framing, the ID handling, atomicity, the A1 withdrawal semantics, the A3 staleness checks, or the corrected-row reader.
<!-- pdca:leaf-complete -->
