# Adversarial review — issue 32 / review-file-render (iteration 2)

What I tried to refute:

- **The red→green evidence.** `gate-logs/C4-verify.log` shows all 67 `tests/test_review_file.py` tests red on the reverted base and green with the fix. The 5 tests that passed on the red leg are all `tests/test_skeleton.py`. The red comes from `AttributeError` and the missing subcommand, as the brief's *Falsifiability* section predicted. It is not a collection error.
- **Re-running it here.** The 54 renderer-only tests pass when I run them against `$PDCA_TARGET`. The 13 CLI tests fail here only because `beancount` is not installed in this sandbox (`ModuleNotFoundError` from `src/autobook/book/reader.py:63`). That is a gap in my environment, not a defect. I relied on the frozen gate log for them.
- **The iteration-1 fixes.** I checked each one against its repro:
  - an empty destination now gives `?` (`review_file.py:283-284`);
  - a kNN split now gives `?` (`:278`);
  - an escaped destination, source or kNN account now gives `?` (`:283-285`);
  - a provisional FX `search` match now gives `?` (`:348-353`, then `:290`);
  - the golden fixture's `PAYPAL` row is now `KLETTERHALLE NORD` (`tests/test_review_file.py:135`).
- **Things I could not break:**
  - row-ID uniqueness within one millisecond (`review_file.py:643-651`);
  - escaping, including NEL, VT/FF, U+2028/2029, the bidi controls and lone surrogates (`:409-416`);
  - `out_of_scope` filtering at the command (`staging.py:705`);
  - `baselines` `{}` and `gate_results` `[]` for rows built from staging (`review_file.py:690-717`, where `multi_currency=None` makes the offer `no_chosen_match`);
  - rollback when rendering fails inside `store.transaction()` (`cli.py` `_review_file`).

Findings:

- NEEDS-HUMAN [impl] — **Four pre-mark bars in `may_premark` are not covered by any test, so removing any one of them leaves the suite green.** I ran mutation tests against the renderer tests, deleting one bar at a time:
  - `row.out_of_scope` (`src/autobook/pipeline/review_file.py:270`);
  - `row.fx_ground` (`:273`);
  - `row.trade_queued` (`:275`);
  - the settlement-screen half of `_has_evidence` (`:302`).

  These mutants are not equivalent to the original. With `or row.out_of_scope` removed, `ReviewRow(..., out_of_scope=True)` with every gate passed and `multi_currency=False` gets `may_premark` True under offer `no_create`. That writes `a` on a row the spec says may not be created, and the suite still passes. The cause is the test's `fx_held` case (`tests/test_review_file.py:272-276`): it also sets `fx_leg=False`, so the `out_of_scope` bar is never the only reason for `?`. The table also has no `fx_ground` or `trade_queued` case, and no case of a settlement `Screen` without `deferring_evidence`. Criterion (2) calls this function the review-safety property. Fix: add single-cause cases to the parametrised table at `tests/test_review_file.py:218-251`:
  - `out_of_scope=True` with the gates passed;
  - `fx_ground=True`;
  - `trade_queued=True`;
  - a settlement screen whose entry is on the confirmed `search` line.

  (The `row.orphaned` mutant also survives, but it is equivalent: `_held_match` returns None for an orphaned row, so `unconfirmed` already bars it.)
- NEEDS-HUMAN [impl] — **The rule "show the account as proposed" does not cover the currency or the column placeholders.** The docstring at `review_file.py:256` and the new threat-model text claim the shown account matches the proposed one, but:
  - **Currency:** `may_premark` checks `_column(x) == x` for accounts (`:283-285`), but not for `row.currency`, which `_money` escapes (`:429`). Repro: `currency="EU R"` with every gate passed renders `XXXXXX  a  2026-07-14  -42,90 EU�R  …`. The row is pre-approved, but the currency shown differs from the one staged, and AGENTS.md *Strict parser* aborts the whole batch on a currency mismatch.
  - **Placeholders:** a destination equal to a placeholder the renderer itself writes passes. Repro: `destination="(split)"` renders `a  …  (split)  REWE` with no posting lines (the same holds for `"(none)"`), and the reader cannot tell it from the real placeholder (`:493-499`).

  In practice admission and the CoA check should stop both before they get here, so this is low severity. But the renderer is the pure, typed-row function the brief makes responsible for this property. Fix: add `_column(row.currency) == row.currency` to the condition, and refuse or `?` a destination that equals `(none)`, `(split)` or `(orphaned match)`.
- NEEDS-HUMAN [human] — **One bad staged row stops the whole review file, and the error does not say which row it is.** `cli.py` `_review_file` turns any `TypeError`/`ValueError` from any row into exit 2, "a staged row cannot be shown; nothing was recorded". `tests/test_review_file.py:1103-1120` asserts exactly this. The rubric's *Failure granularity* class lists "a per-row problem that halts the batch". Here, one unrenderable row blocks the review of every other pending row until someone repairs the store by hand. The message also leaves out the proposal ID, though IDs are not memo, name, account or amount data and could be printed. The alternative would be to leave the bad row out, report it by proposal ID, and still render and record the rest. A human should decide whether failing loudly for the whole file is the intended v1 behaviour.
- NEEDS-HUMAN [human] — **The patch changes the spec (`docs/design/specs/review-file/v1.md:373-377`, plus the `held_match` row in the R3 table).** It adds a rule: a `search` match on an `fx_offered` line is provisional, `held_match` is `null`, and `a` means create. This is the spec change behind the iteration-1 FX fix. It agrees with 0005 §7 (`0005-beancount-ledger.md:1218-1222`, "never matched automatically"), and FX is one of the spec's six topics, so the brief allows it. But it is a binding change to a contract #194's parser will implement. The human should confirm it at sign-off and check that it is listed among the PR's spec corrections.
- **Not NEEDS-HUMAN, for the record.** A `knn` row whose `destination` is not its top `knn` candidate gets `a`. Repro: `destination="Ausgaben:Z"`, `knn=(("Ausgaben:A", .9),)` renders the annotation `knn: Ausgaben:A .90` above an `a` row for `Ausgaben:Z`. This is an inconsistent typed row that the classifier is unlikely to produce, and no staging path builds it today. I mention it only as a candidate invariant for `ReviewRow.__post_init__`.

I could not refute the core fix. After the iteration-1 repairs, the pre-mark function is conservative on every input I built. The findings above are about test strength and edge consistency, not a wrong `a` that can be reached today.

<!-- pdca:leaf-complete -->
