# Adversarial review: issue 317, propose-again-with-typed-account

I re-ran the proof in scratch copies of the target, with a venv built from `pyproject.toml`. The two findings below were reproduced through the CLI commands, using the bundle's own `Books` helper. Neither breaks the main path.

## Findings

- NEEDS-HUMAN [impl] — **Low to medium. On a source account that is not configured, a kept edit is still not told of ledger entries that fit, in two cases.** `src/autobook/pipeline/disposition.py:824-832` stores a result for such a row only where there is exactly one candidate and it does not move the typed account.
  - *Two entries that fit:* X is typed over with B, A is taken out of the configuration, and the ledger holds two entries `A -10 / Expenses:Fees 10`. X is queued with only "the source account is not configured", and `match_held` is NULL. `decide` accepts `a` (exit 0, `approved` with B). With one such entry the reason does tell of it. With a configured source, two entries give "ambiguous match".
  - *One entry `A -10 / B 10`:* this is exactly the booking the user typed. X gets the same bare reason and `a` is accepted. So the row is warned about an entry that is probably not its booking, but not about the one that probably is.
  - The base is silent here too, so this is not a regression. But this diff says otherwise: "No other reason hides it, since nothing else tells of the entry and `a` is not refused" (`docs/design/architecture/05-building-block-view.md:1661-1664`; compare `disposition.py:590-593`). The round 3 fix covered only the single entry that is passed over.
  - `tests/test_propose_typed_over.py:1138` books one entry that does not move B, in three variants. It covers neither case.
  - *Fix:* for an edited row of such a source, keep the search's reason where there are several candidates, and give a reason (or `match_held`) where the one entry moves the typed account. Otherwise narrow the sentence in ch.5.

- NEEDS-HUMAN [human] — **Low. `s` or `x` brings back an edit that the user has already taken back.** `src/autobook/pipeline/decide.py:420-421` and `:438-440`.
  - *Sequence:* X is proposed with B. `Expenses:Food` is typed back in a review that holds `shown`, so X is `pending` with `{"proposed": Food, "kept_edit": B}`. Before the next `propose`, X is marked `s` or `x` with nothing typed over, in the same review (its row line as first written) or a new one. The record becomes `{"proposed": Food, "saved": B, "kept_edit": B}`.
  - *Effect today:* `rule_staleness.corrected` for R, with target Food, goes from no rows to one, so R's numbers list a correction the user had withdrawn. The count stays 1.
  - *Effect later:* by the brief's *Open questions* 1, #279 proposes a returned row with its `saved` account. That would be B.
  - The code comment "nobody has taken the edit back" (`decide.py:439`) is false here. ch.5 says a `pending` row without `saved` "has no edit" (`05-building-block-view.md:1668`).
  - *Why a human:* the brief supports both readings. "`saved` is the destination the file gives the row, … shown unedited" gives B, because the review still shows B. "A record without `saved` is no edit … so does an account typed back" gives no `saved`. If the second is meant, the fix is small: use `edit` as `saved` only where the `pending` record still holds `saved`.
  - `tests/test_propose_typed_over.py:830` types Food and marks `s` or `x` in one step, so it does not reach this sequence.

## The evidence: attempted to refute, could not

- **Red to green is real.** With the change: 72 passed. With `src/` put back to the pre-fix commit: the module fails inside the test bodies, on `proposed_account`, `queue_reason`, `disposition` or `human_correction`. There are no import or collection errors, which agrees with `gate-logs/C4-verify.log`. The commands run through `autobook.cli.main`.
- **Stand-ins, both named in the module docstring:** a match confirm and a rebind go through `decide.record`, because no review can show them before #299. The `shown` baseline is added with SQL, as the brief allows. So the `typed_over` results that depend on `shown` are proven against a hand-written baseline, not one that `review-file` wrote.

## The fix: attempted to refute, could not

- **Rows without a kept edit.** In 250 random worlds (1 to 5 lines in A, up to 3 in B, up to 4 entries, gate-held accounts, sometimes an unconfigured source), base and patch gave the same disposition, reason, proposal, match, `match_held`, `fx_gate`, revision and reservations. Splitting the search into batches (`disposition.py:836`) changed nothing for them.
- **Stability.** In 500 random worlds with kept edits, a second `propose` changed no column and no reservation. Every edited row that was not matched kept the typed account proposed.
- **A warning lost on a configured source.** In those worlds, a row without a warning had only entries in its window that move the typed account and that another line had taken. ch.5 states that case (`05-building-block-view.md:1665`).
- **Pairing or the screen replacing the reason that tells of an entry.** Both write only to rows that are eligible, and such a row is not.
- **Other sequences tried without a fault:** the edit approved as shown before it is proposed again, then withdrawn; the typed account missing from the ledger (queued with `account-not-open`, still shown); kept edits on both sides of one transfer (one `create` with its reservation, the other "pending transfer").

<!-- pdca:leaf-complete -->
