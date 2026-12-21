# Advisory security review: issue 32 / review-file-render

**Attacker-reachable inputs this diff touches:** OFX counterparty text (`name`; `raw_memo` is read by `pending_queue` but never rendered) and the OFX `currency`, both read from staging into the review file (threat model, *Where untrusted input enters* items 1 and 5; *Counterparty text* row). The renderer also echoes classifier and model output (`proposed_account`, `rule_id`, `queue_reason`, kNN scores; item 7) and ledger-derived candidate fields (narration, accounts; item 4). Staging and the CLI do not take any new untrusted input.

**Verdict: no finding.** Each property I checked holds, and I found nothing that needs a human decision.

## What I checked (target source, patched tree)

- **Forged rows or lines from echoed text (threat model `:459`, `:510-512`).**
  - How it works: every echoed string goes through `_shown` (`src/autobook/pipeline/review_file.py:399-401`). It replaces Unicode categories Cc, Cf, Cs, Zl and Zp with U+FFFD. Strings in the columns before the description also go through `_column` (`:404-406`), which replaces all whitespace too. So a counterparty string cannot add a column there.
  - Synthetic probe: a description holding LF, CR, TAB, NUL, VT, FF, `\x1c-\x1e`, NEL, U+2028/2029, RLO, LRI, RLM, BOM, ALM, a lone surrogate and an embedded fake row `AB0000  a  2026-01-01  -1,00 EUR  Ausgaben:Fake  X`.
  - Result: it renders on one line, `str.splitlines()` equals the LF count, and no character from those categories survives.
  - The same holds for `rule_id` and `queue_reason` in `#` comments (`:439`, `:454`). A currency of `E U R` cannot split the amount column (`:419`).
  - The description is always the last column (`:570-571`), so a parser that takes structure from the leading columns cannot be steered by it.
  - Tests: `tests/test_review_file.py:736-767` cover the typed path. `:960-967` cover the command path end to end, with a hostile `name` and `raw_memo` in a synthetic store. So the attacker-reachable case is tested, not just the friendly one.
- **A row pre-marked `a` without passing the gates (the review-safety property; threat model Medium `:1013-1017`, High `:991`).**
  - How it works: `may_premark` (`:252-291`) requires every `Gates` field to be `is True` and the method to be `rule` or `knn`. It also requires no `queue_reason`, `multi_currency is False`, and every destination to be non-None and different from the source. It bars no-create, orphaned, paused, FX, trade and evidence rows.
  - Synthetic probe: I tried all 3⁵ gate combinations × 4 methods. `a` appeared only when every gate was True and the method was rule or knn.
  - From staging, `_from_staging` (`:680-707`) leaves `batch`, `fx_leg`, `auto`, `unambiguous` and `multi_currency` unset. So every row the command writes is `?`, which matches the brief's *Goal*.
  - Side note, not a finding: a destination that differs from the source only by trailing whitespace or case counts as "elsewhere". It is not attacker-reachable, because the destination comes from the classifier and is not counterparty text. It also could not slip through: it renders as `A:B�` / `a:b`, which the strict parser's CoA validation (#194) rejects.
- **Leaks to stderr, staging or repr (threat model High `:993`).**
  - stderr: `_review_file` (`src/autobook/cli.py:384-411`) never passes on a `TypeError`/`ValueError` message. `StoreError` messages (`staging.py:302-375`) carry no row data, and the `sqlite3.Error` message is fixed.
  - repr: `ReviewRow.description`, `Candidate.narration` and `Review.text` are `repr=False`. The probe confirmed the description is absent from `repr`.
  - staging: `record_review` (`staging.py:645-665`) stores the row ID and revision, per-leg gate results (account components, currency, result), and baselines. `_recorded_line` (`review_file.py:590-608`) leaves the narration out, so no memo or name reaches the `reviews` table.
- **Document content (threat model `:464`, rubric *Documents*).** The hint line takes only `doc_id` and `doc_count`, and both must be of exact type `int` (`review_file.py:218-220`, `:448-452`). No string field can carry a title or a correspondent.
- **Money.**
  - Amounts are integer cents. `_money` (`:413-419`) formats them with integer `//` and `%`.
  - Unit strings must match `-?[0-9]+(\.[0-9]+)?` (`:59`, `:393-396`).
  - Split postings must be `int`, in the row's currency, and sum to exactly `-amount` (`:221-228`).
  - The one float is the kNN confidence score, which is not money.
- **Crash or encoding failure from a statement.**
  - Surrogates are replaced before `text.encode("utf-8")` (`cli.py:608`), so a non-UTF-8 memo cannot raise at write time.
  - `name` and `currency` are `NOT NULL` (`staging.py:95-97`), so `_shown(None)` cannot happen.
  - The `ReviewRow` validators only fire on Autobook-generated fields (proposal ID, integer amount). None of them can be reached from statement text.
- **Ledger writes and the writer rule.**
  - The command opens no ledger. It writes one `reviews` row inside `propose`'s `BEGIN IMMEDIATE` transaction (`cli.py:392-396`), which the human granted as an exception (AGENTS.md amendment).
  - A review that is recorded but never written to stdout is unused. The brief accepts this.
  - The NULL `version_tuple` is covered by `# deferred: #46` (`staging.py:654`), so it is settled under the reviewer protocol.
- **`out_of_scope` rows.** They are still filtered by `pending_queue` (`staging.py:703`) and are neither listed nor counted. The command-level deviation (owner #128) is already raised for the human at Plan, so I am not raising it again.
- **ID forms.** `new_proposal_id` still returns `AB-` + ULID. The review ID must be a bare ULID (`review_file.py:647-648`), so it cannot be mistaken for an `autobook-id`. Displayed row IDs are trailing slices, lengthened until they are unique (`:633-641`).

Gate evidence: C4-ci passes. C4-verify shows red pre-fix (58 of 63 failed) and green post-fix. T2 confirms the threat model was updated alongside the security-relevant paths.

<!-- pdca:leaf-complete -->
