# Security review — issue 42, rules file and precedence

Attacker-reachable inputs this diff touches: **counterparty memo text**, which reaches the new engine as the normalised token and as the creditor ID that `row_from_memo` extracts (threat model, *Where untrusted input enters*, item 1), and the **kNN result** passed into the cascade. The rules file itself is trusted (the user's own file in `$XDG_CONFIG_HOME`); only its privacy check and its error texts were reviewed.

Rated on the scale in `.oss-scanner/threat_model.md`. One finding.

## Finding

- NEEDS-HUMAN [human] — **Medium** — `src/autobook/pipeline/rules.py:563` and `:646-647`, through `src/autobook/pipeline/mining.py:164-190`. **Counterparty text can forge the creditor ID, and a forged ID decides the row at tier 1: pre-markable, above the ambiguity flag.**
  - **Input and who controls it:** the raw memo, written by anyone who pays or bills the user.
  - **What goes wrong:** the extractor trusts a single `CRED+` that stands before any `SVWZ+`/`ABWA+`/`ABWE+` tag. That holds only if the bank writes every field before the purpose text. It fails in two cases:
    - the memo has no purpose tag at all (an export whose memo is just the purpose text);
    - the `CRED+` text sits inside an `EREF+` or `MREF+` value, which the payer or creditor chooses. `tests/test_mining.py:640` accepts a `CRED+` glued to an `EREF+` value on purpose, so position cannot tell the two apart.
  - **Why this patch makes it worse:** until now the extractor fed only the backtest's counts. Here it becomes the key of the one tier allowed to pre-mark a flagged merchant. A creditor-ID rule with no `sign` (the documented default, as in the `versicherung-bundle` example at `rules.py:30-36`) also fires on an incoming payment (`rules.py:668`).
  - **Reproducer (synthetic), run against the target source:** a rules file with `ambiguity_flags = ["PAYPAL"]` and one rule `match = { creditor_id = "DE98ZZZ09999999999" }`, `target = "Ausgaben:Strom"`; each memo below goes through `row_from_memo` with `sign="in"`, `amount_cents=1`.

    | Memo | Creditor ID | Flagged | Result |
    |---|---|---|---|
    | `EREF+CRED+DE98ZZZ09999999999 SVWZ+ DANKE` | trusted | no | `method=rule`, `pre_markable=True` |
    | `EREF+X MREF+CRED+DE98ZZZ09999999999 SVWZ+ DANKE` | trusted | no | `method=rule`, `pre_markable=True` |
    | `RECHNUNG 123 CRED+DE98ZZZ09999999999` | trusted | no | `method=rule`, `pre_markable=True` |
    | `PAYPAL VENDORX CRED+DE98ZZZ09999999999` | trusted | yes | `method=rule`, `pre_markable=True` |
    | `paypal vendorx cred+de98zzz0⏎9999999999` (lower case, wrapped) | trusted | yes | `method=rule`, `pre_markable=True` |
    | `ABSCHLAG SVWZ+ RECHNUNG CRED+DE98ZZZ09999999999` (the tested case) | none | no | queued `no-match` |

  - **Limits of the forgery:** a memo that already carries the bank's own `CRED+` cannot be redirected; a second `CRED+` only removes the ID. So it works on lines with no bank-written creditor ID: incoming transfers, and any source whose memos are not SEPA-tagged.
  - **Why Medium, not High:** the nearest class on the scale is "an ambiguity-flagged merchant is pre-marked `a` by a decision below the flag". Nothing is written without the saved review file, and no command calls the engine yet (`.oss-scanner/threat_model.md:381`).
  - **Test coverage:** `tests/test_rules.py:385-407` covers only the purpose-tag smuggle, the one case the extractor already refuses.
  - **Why `[human]`:** the brief required the engine to reuse this extractor unchanged (brief, *Creditor ID extraction*), and the threat model records the assumption for the backtest (`.oss-scanner/threat_model.md:343-349`). The new text at `:387-389` extends it to the engine without naming these two cases. Closing it changes a trust rule, and the choice is a design one:
    - believe `CRED+` only on sources whose memo format is declared SEPA-tagged, and require a purpose tag after it;
    - limit creditor-ID rules to `sign = "out"` lines;
    - stop a creditor-ID rule from overriding the flag when the ID's provenance is weak;
    - or accept the risk, and say so in *Known gaps* before a command wires the engine in.

## Checked, no finding

- **Flag gating** (`rules.py:637-657`, `:754`): a flagged token is never pre-markable through a memo rule, kNN or both; a flagged trade line is queued (`:797-798`). Tests cover each case (`tests/test_rules.py:180-224`, `:1090-1096`).
- **kNN result** (`rules.py:651-655`): used only when accepted and carrying an account. That account must be in the live chart of accounts, open on the date, allow the currency, and be neither the source nor a clearing account. It has no field a split could arrive in.
- **Destinations** (`rules.py:698-719`, `:745-748`): every split posting is checked, not only the first. An account missing from the chart of accounts queues the row, so an unvalidated `target` string in the file cannot reach a proposal.
- **Money** (`rules.py:474`, `:539`, `:758-777`): `cents` and `amount_cents` are accepted only as exact `int` (a float, a string and a boolean are refused). The split sums to zero by construction or the row is queued. A remainder of zero yields a 0-cent posting; that is tested as intended (`tests/test_rules.py:434`) and moves no balance.
- **Trade lines** (`rules.py:780-811`): a clearing account is reached only through a trade rule; a conflict, a flag or a missing clearing account queues the line; kNN is never asked. `pre_markable=True` on an unconflicted trade line leaves the settlement-evidence screen of proposal 0005 §18.1 to #127, as the brief scopes it.
- **Private file** (`rules.py:276-299`): type, owner and mode are checked with `fstat` on the same descriptor the content is read from, so there is no check-then-open race. A FIFO does not block. A symbolic link is followed and its target must pass the same checks, as the staging check does (`src/autobook/staging.py:306-312`).
- **Error texts and `repr`** (`rules.py:302-313`, `:506-510`): 669 malformed rules files (wrong types in every key, 5,000-deep nesting, oversized integers, a BOM, a NUL byte) each raised `RulesError` only, with nothing chained and no pattern, creditor ID or account in the message. An unknown key is quoted only when it is lower-case letters, `_` and `-`, the same convention as `src/autobook/config.py:30-34`; a private word typed as a key would be shown. `RulePattern`, `Rule`, `Row` and `Classification` show no pattern, token, account or amount in `repr`.
- **Pattern cost:** every pattern compiles through the rule-pattern module's step bound (`src/autobook/pipeline/rule_pattern.py:196-217`), so matching is linear in token length. Not this diff's code.
- **Flag matching is prefix-anchored** (`rule_pattern.py:220-240`): a token that does not start with the flag word is not flagged. That is the rule-pattern module's semantics from #186, unchanged here, so not raised.

How the reproducers ran: the system interpreters lack `scikit-learn`, so they ran with the harness instance's interpreter against `$PDCA_TARGET/src` (import path confirmed), with bytecode writing off; nothing was written to the target.

<!-- pdca:leaf-complete -->
