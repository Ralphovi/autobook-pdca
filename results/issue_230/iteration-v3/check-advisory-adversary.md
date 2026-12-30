# Adversarial review: issue 230, written split on a queued FX row

I re-ran the tests in a scratch copy of the target, with probe tests against the production `propose`, `decide`, renderer and parser. The code behaves as the brief describes. Two sentences of the new rule text are wrong.

- NEEDS-HUMAN [impl] — `docs/design/proposals/draft/0005-beancount-ledger.md:3051-3053`: the new overlap sentence is too wide, and it contradicts R10. It says that a row queued with "destination currency unknown" that "also has a candidate on its own ground" **is** FX-gated, with no further condition. The definition above it (`:3046`) says **only because** of a candidate's own ground.
  - **Failing case:** a "destination currency unknown" row that the trade screens queued, or that has settlement evidence deferring an assertion, and that also has an `fx_offered` candidate. `_offer` (`src/autobook/pipeline/review_file.py:374-381`) and *Conventions*, *Offer*, item 3 (`docs/design/specs/review-file/v1.md`) give it `full`, because the row has its own ground for `m`.
  - **Result:** R10 (`v1.md:1593-1597`) then says the parser MUST accept the split, while 0005 says the user may not write it. I ran this with `trade_queued=True` and with `deferring_evidence=True`. Both recorded the offer `full`, and the split parsed as a `create`. Without either flag the offer is `fx_confirmation` and the split is refused.
  - **Fix:** limit the sentence to a row with no other ground for `m`. The `fx_confirmation` case of the test at `tests/test_fx_gate.py:2230` covers only the row without such a ground, so a `full` variant would hold the boundary.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1597-1602`: R10's new exception is false where the search found several entries. It says `decide` refuses `a` "where an entry already in the ledger may be the row's line and only the user can confirm it". The code refuses only on `match_held` (`src/autobook/pipeline/review_parser.py:959`). On a queued row that is set for exactly one candidate (`src/autobook/pipeline/disposition.py:526-533`). Chapter 5 says so too: "ambiguous match" "bars no `a`" (`docs/design/architecture/05-building-block-view.md:1714-1715`).
  - **Failing case:** two hand-written −10,00 EUR entries on the row's date, then `propose`, `review-file`, and `decide` with a split into `FOOD` and `FEES`. Exit 0, and the row is `approved`. This holds for "possible FX leg; ambiguous match" and for "destination currency unknown; ambiguous match". With one such entry, `decide` refuses the `a`, as the text says.
  - **Also undocumented:** where both entries go to `Assets:Multi`, each candidate has its own FX ground. By the new 0005 definition the "currency unknown" row is then FX-gated and takes no split, yet `decide` approves it today, because no review shows the candidates before #299.
  - **Fix:** say "exactly one entry", and say that until #299 a row with several candidates is not barred. The guard test at `tests/test_fx_gate.py:2260` books one entry only.

- Minor, no action required: `docs/design/specs/review-file/v1.md:2731-2734` (question 27) now covers only rows L1 queues "with no account typed over". A row whose account is typed over from `FOOD` to `FEES`, and whose source account's `open` no longer names a currency, is also queued by L1, but not *for* the typed account. It is recorded through the `create` row with Edited `no` (I ran it: `pending`, edit kept). "Other than for an account typed over" would cover it.

## Attempted and not refuted

- **Red→green.** C4-verify is unverifiable (`gate-logs/C4-verify.log`) because the patch has no production hunk, as the brief expects. All 272 tests of `tests/test_fx_gate.py` pass here. I ran `test_fx_gate.py`, `test_decide.py` and `test_review_file.py` against these mutations, and new tests failed each time:
  - `_WRITABLE` emptied: the approved, refused, unknown-currency, shown-candidate and waiting-entry tests fail.
  - `_WRITABLE` widened by `no_create` and `fx_confirmation`: both cases of the FX-gated test fail, and nothing else does.
  - The gate skipped in the parser: the refused-part and unknown-currency tests fail.
  - `searches_changed` forced to false: the shown-candidate test fails.
  - `match_held` ignored for a written split: only the new waiting-entry test fails.
  - `fx_confirmation` returned for a possible FX leg with an `fx_offered` candidate: only the new shown-candidate test fails. This was the round 2 gap, and it is closed.
- **Production path.** The approved, refused and unknown-currency tests use the real `propose` and `decide`. The shown-candidate test stops at the parser, since `decide` records no file with a candidate line before #299.
- **Other round 2 findings.** G3 now agrees with the definition of Edited (`v1.md:1015-1021`), and "destination currency unknown" rows have accepting tests.
- **Other statuses.** A split with a part into `Assets:Multi`, saved at `?`, `s` or `x`, approves nothing on either kind of queued row.
- **C342.** I found no conflict with C318, C107 or the decide table. `Aktiva:Bank:Sparkonto` is used in no other case.

<!-- pdca:leaf-complete -->
