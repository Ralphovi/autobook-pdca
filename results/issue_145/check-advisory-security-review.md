# Advisory security review — issue 145 / threat-model-onto-0005

Attacker-reachable inputs this diff touches: **none.** The patch changes only `.oss-scanner/threat_model.md` and `SECURITY.md`. Both are prose. No code path reads them at runtime, so no OFX file, memo, review-file edit, paperless field or model answer reaches a changed line.

The changed file is the rubric that future security reviews are graded against. Because of that, I also checked whether the rewrite weakens a property, widens a carve-out beyond the code, or cites lines that do not exist. That check found nothing.

## What I checked

- **The no-AI invariant (`threat_model.md:628-645`, `SECURITY.md:42-48`)**
  - The only network code in `src/autobook` is `http.client` inside `src/autobook/pipeline/paperless.py`, at `:37` and `:603-623`.
  - That connection is opened only to the origin built from the `base_url` handed to `PaperlessClient`. The class is at `paperless.py:419` and `_origin` is at `:326`.
  - The only caller is the linkage backtest. Its `--paperless-url` is at `trial.py:701` and it is passed to the client at `trial.py:878`.
  - `secret-tool lookup` (`paperless.py:384-401`) is local D-Bus, not network.
  - Result: the new wording holds against the code. The old wording ("No-AI mode makes no network connection") was false, so this change makes the invariant accurate without loosening it.
- **The Beancount-plugin carve-out (`threat_model.md:375-383`, `:642-645`, `:873-884`)**
  - The patch says that what a main-file plugin does at load (start a program, open a connection) is not a finding against Autobook.
  - This is a trust-boundary statement, but it is not new. Chapter 14 already trusts plugins (`14-threat-model.md:53-55`), `src/autobook/book/reader.py:37-38` already says the reader runs only the main file's plugins and adds none, and the human asked for this carve-out in the round-4 sign-off (brief, sign-off rationale item 4).
  - The carve-out is narrow. It covers only plugins the **main file** names. `insert_pythonpath` in an included file and encrypted includes are still refused (`reader.py:346-354`, `:460-471`), so an included directory cannot supply plugin code without that still counting as a finding.
  - A plugin rewriting entries is still caught by the read-back (`:380-383`).
  - Not settled by the brief: I did not confirm that a `plugin` directive in an *included* file is ignored by Beancount v3, because `beancount` is not installed in this sandbox. Either way the carve-out names only main-file plugins, so an included-file plugin would still be graded as a finding. This gap does not need a human decision.
- **Load guards stated as built (`:296-302`, `:384-387`)**
  - Each claim matches the reader's docstring and code: the uncached `loader._load`, the encrypted-file refusal, the non-regular-file refusal, and `insert_pythonpath` refused outside the main file (`reader.py:9-33`, `:346-354`).
- **Import boundary (`:596-600`, `:699-702`)**
  - The ruff ban is at `pyproject.toml:87-94`, `tests/test_import_boundary.py:29` bans `gnucash` and `ofxstatement` in `src/`, and the `noqa: TID251` waiver is at `tests/book/synthetic_book.py:10-11`. All match the text.
  - The B1 export-half exception is stated, and the leftovers are marked "historical, do not extend" (`:687-698`).
  - One tension for later: the AST test fails on *any* `gnucash` import in `src/`. If the conversion's export half ever lands in `src/`, that test has to change, and `:699-702` grades weakening it as a finding. The rubric is stricter than the rule here, not looser. This is not a finding against this patch.
- **Severity scale and "what must hold"**
  - Every GnuCash-era property was replaced by its proposal 0005 counterpart; none was simply dropped. The replaced properties are session modes, `num` idempotency, Imbalance, and "a refusal never blocks GnuCash".
  - The new counterparts are: write only to the owned file and only transactions, never change an entry Autobook did not create, `autobook-id` only on created entries, exact money, compare plus checked exchange, writer lock, journal recovery, narrow undo, per-account claims, whole-statement admission, staging and journal kept private, and redaction at the model adapter.
  - The privacy Critical items keep raw memo, IBAN, document content, credential, and the remote-backend token and account-name rules (`:793-795`).
  - "Downloaded originals" was removed from the untrusted-input list because Autobook no longer downloads statements. The download-privacy invariant is kept as a design constraint (`:611-613`), so a future download path is still covered.
- **Tests:** this is a docs-only patch, so there is no attacker-reachable code to test. The `C4-verify` result of `unverifiable` ("patch ships no test") is expected and is not a finding. Gate `C4-ci` passed, including `docs` and `typos` (`gate-logs/C4-ci.log`).

## Findings

None. No attacker-reachable input is touched. The rewritten threat model does not weaken any invariant compared with chapter 14, AGENTS.md or the code on the base commit. The one boundary it states explicitly (main-file plugins trusted) is the human's recorded decision, and it is no wider than what the reader does.

<!-- pdca:leaf-complete -->
