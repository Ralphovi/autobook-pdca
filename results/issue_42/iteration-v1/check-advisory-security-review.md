Attacker-reachable inputs this diff touches: the **raw memo** of a statement line (counterparty text; threat model *Where untrusted input enters* item 1), which reaches the new engine as the normalised token and as the creditor ID (`src/autobook/pipeline/rules.py:541-560`). The rules file itself is trusted (the user's own file in `$XDG_CONFIG_HOME`), and the kNN result is the caller's. Nothing calls the engine from a command yet (`.oss-scanner/threat_model.md:381`), so nothing below reaches staging, the review file or the ledger today.

One finding needs a human decision; one Low note needs none.

## Findings

- NEEDS-HUMAN [human] — **Medium: counterparty text can supply the creditor ID on a memo with no purpose tag, and tier 1 then pre-marks a flagged row.** `src/autobook/pipeline/rules.py:559` (decided at `rules.py:642-643`; the extractor is `src/autobook/pipeline/mining.py:181-183`, made public at `mining.py:193-200`).
  - **Input and who controls it:** the raw memo, written by anyone who pays or bills the user.
  - **What goes wrong:** `read_creditor_id` refuses a `CRED+` tag only when a `SVWZ+`, `ABWA+` or `ABWE+` tag stands before it. A memo with no purpose tag at all is entirely counterparty text (a card or payment-provider source, or a bank export that does not tag the purpose), and a `CRED+<id>` written in it is believed. Tier 1 then decides the row with `flagged=False`, so the counterparty picks a tier-1 rule's target and gets the row pre-markable past the ambiguity flag.
  - **Reproducer (run here, synthetic data):** a rules file with `ambiguity_flags = ["PAYPAL"]`, a tier-1 rule `strom` on `DE98ZZZ09999999999` targeting `Ausgaben:Strom` with no `source` (user rules may omit it), and a memo rule `vendorx` on `^PAYPAL(?!\w)`.
    - `row_from_memo("PAYPAL .VENDORX CRED+DE98ZZZ09999999999", …)` gives `rule_id="strom"`, `pre_markable=True`, although the token carries the flag.
    - The same result comes from `cred+de98 zzz0 9999 9999 99` (the extractor upper-cases and drops spaces), from the tag glued to the text (`VENDORXCRED+…`), with `EREF+THANKS` after it, and on a card source with sign `in`.
    - Control: `"PAYPAL .VENDORX"` alone gives `rule_id="vendorx"`, `pre_markable=False`.
    - Control: with `SVWZ+` before the text, the ID is refused and the row is queued.
  - **Test coverage:** `tests/test_rules.py:376-383` covers only the tagged case (`SVWZ+ … CRED+`). The untagged case is the attacker-reachable one and has no test.
  - **Rating:** the threat model's Medium line is "an ambiguity-flagged merchant is pre-marked `a` by a decision below the flag". Its exemption for creditor-ID rules assumes the ID is the bank's; here it is not. The harm is a wrong account shown as confident, not a write without approval.
  - **Why a human:** the brief required reusing this extractor unchanged, and the threat model already records the ordering assumption (`threat_model.md:343-349`, "it cannot substitute one"). The patch's new text extends that rule to the engine (`threat_model.md:387-389`) without saying it fails on untagged memos. The options are a trust-boundary choice: trust a creditor ID only on sources whose memos are SEPA-tagged, require a purpose tag after the `CRED+`, require `source` on tier-1 rules, or accept it and say so in the threat model. It should be settled before `propose` calls the engine.

- **Low, no action required:** `src/autobook/pipeline/rules.py:502-506`. An unknown key is echoed when it is 1–32 characters of `a-z`, `_` and `-`, so `match = { arztpraxis-mueller = 1 }` yields `rule[1] (id "a"): match: unknown key arztpraxis-mueller`. The input is the user's own file and the text goes to the user's own run. This is narrower than the precedent the brief told Do to mirror (`src/autobook/config.py:30-34` names any unknown key), and a creditor ID or pattern can never have that shape. The only gap is wording: `threat_model.md:385-386` says no error quotes "the file's text", which is slightly wider than what the code does.

## Checked, no finding

- **Flag gating** (`rules.py:633-653`, `:750`, `:793-794`): a flagged token is never pre-markable through a memo rule, kNN or both; a flagged trade line is queued. Tests cover each case (`tests/test_rules.py:180-224`, `:964-970`).
- **Precedence** (`rules.py:673-677`): `priority` only narrows within one tier and cannot reorder tiers; disagreeing rules of one tier queue the row (`rules.py:728-729`).
- **Money** (`rules.py:470`, `:535`, `:754-773`): `cents`, `priority`, the held-out counts and the row amount are checked with `type(...) is int`, so a float, a string or a boolean is refused. Split arithmetic is integer only, and the postings sum to zero by construction. A 5,000-digit `cents` is refused as invalid TOML with nothing chained.
- **Destinations fail closed** (`rules.py:694-715`): an account absent from the coa, not open on the date, not allowing the currency, equal to the source, or a clearing account reached without a trade rule queues the row. This applies to every split posting and to a kNN account. A rule account that is not in the live tree can therefore never be proposed.
- **File privacy** (`rules.py:272-295`): type, owner and mode are checked on the same descriptor the content is read from, before parsing. A FIFO does not block. A symbolic link to a private file of the user loads, which matches the staging check the brief names (`src/autobook/staging.py:306-312`).
- **Error and `repr` leakage** (`rules.py:298-309`, `:336-343`, `:422-427`): refusals are raised outside the `except`, so tomllib's error (which holds the file) is neither cause nor context. I confirmed this for a syntax error, an over-long integer and 100,000 nested brackets. `repr(Rules)` shows rule ids, flags and counts only; patterns, accounts, creditor IDs, tokens and amounts are hidden. A missing file's error keeps the `OSError` as suppressed context, which holds only the path.
- **Resource use:** each row is matched once against each rule, and every pattern is bounded by the rule-pattern module's step limit, so a long memo costs time in proportion to its length.
- **Boundary:** no `beancount`, `gnucash` or `ofxstatement` import, no new dependency (`tomllib` is standard library), no subprocess, no network, no write.
- **Gates:** C4-ci and C4-verify pass (red on 162 of 215 without the fix, green with it), and T2 confirms the threat model was updated. I did not re-run them.

Reproducers ran on the host's Python 3.14 with empty stand-ins for `numpy` and `scikit-learn`, which are not installed here; the engine and loader use neither.

<!-- pdca:leaf-complete -->
