# Adversarial review: issue 145 / threat-model-onto-0005

Lines cited as `.oss-scanner/threat_model.md:N` are from the patched file at `$PDCA_TARGET`. Code citations are from the base tree (`80f10c1`).

## Evidence attacked

- **The proof holds up.** I re-ran criterion 2's grep on the patched file: 41 hits on base, 11 after the patch. Each remaining hit falls under one of the allowed categories:
  - `:11`: proposal 0001 superseded, category (d).
  - `:348-350` and `:526-527`: the import rule with the B1 export-half exception, categories (b) and (a).
  - `:408-409`: the driver's converters and the one-off conversion, categories (c) and (a).
  - `:417-424` and `:490`: the GnuCash-era leftovers, category (e).

  C4-verify exits 77 because this is a docs-only patch (`gate-logs/C4-verify.log:10`). That is the brief's own Falsifiability posture, not a refutation. C4-ci is green (`gate-logs/C4-ci.log`: docs_links 0 broken, adr_index 0 problems).
- **The criterion 6 wording is exact.** The no-AI sentence matches criterion 6 word for word, at `.oss-scanner/threat_model.md:369-371` and in the `SECURITY.md:42-46` diff.
- **The kept bullets are unchanged.** I diffed the paperless-client, bill-matcher and linkage-backtest bullets against base. Only `applier`→`writer` (`:136`) and `book`→`ledger` (`:152`) changed.
- **Iteration-1 findings are addressed:**
  - the `staging.py` stub (`:50-53`);
  - all six `book/` stubs (`:418-420`);
  - the journal-recovery refusal exception (`:381-383`, `:537-538`);
  - the rolling-origin backtest bullet (`:137-146`).
- **Code claims I checked and could not refute:**
  - Reader:
    - the uncached loader, `reader.py:13` and `:280`;
    - the encrypted-file refusal, `reader.py:346-348`;
    - the `insert_pythonpath` refusal outside the main file, `reader.py:352`;
    - the regular-file check, `reader.py:377`;
    - one load at a time, `reader.py:245`.
  - Identity fields: `identity.py:74-80`.
  - kNN:
    - no threshold defaults and errors instead of clamps, `classifier.py:9` and `:331-334`;
    - provenance and normaliser version, `classifier.py:58` and `:345-349`.
  - Backtest report privacy: `trial.py:22-23`.
  - ±5-day match window: `0005-beancount-ledger.md:1223`.
  - Review-file hand-back checks: 0005 §12.
  - Coverage and predecessor rules: `0005-beancount-ledger.md:521-540`.
  - The `init` header exception: 0005 §10.1 and `:2305`.

## Refutations

- NEEDS-HUMAN [impl] — **`.oss-scanner/threat_model.md:487-491` makes a false claim about the gate.** It says "`nox -s gate` runs everything … with no Docker image."
  - The `test` session runs `pytest -m "not applier and not live_paperless"` (`noxfile.py:93`). The live-paperless tests for the **built** paperless client (`tests/live/test_paperless_client.py`) run only under `nox -s live` (`noxfile.py:168-171`), which needs Docker. AGENTS.md says the same: "They are not part of `gate`".
  - **Mis-grade:** a reviewer grading a change to `pipeline/paperless.py` (component #10 at `:401`) accepts it on a green gate, never knowing the token-origin and `GET`-only behaviour was not exercised against a live paperless.
  - The brief's criterion 7 ("runs everything against synthetic ledgers") invited this wording. The fix is still one sentence: add "`nox -s live` runs the paperless client against a throwaway paperless-ngx 3.3.0 in the test environment; it is not part of `gate`."
- NEEDS-HUMAN [impl] — **A refusal that changes a ledger file is graded only Medium, and the version and batch gates have no must-hold rule.**
  - `.oss-scanner/threat_model.md:537-539` (Medium) is the only severity item that covers "a refusal writes anything of its own". The *What must hold* refusal bullet (`:379-385`) treats refusal only as an availability matter.
  - AGENTS.md's hard rule says "A refusal writes nothing. The batch gate, the version gate and an unwritable ledger leave every ledger file byte-identical … a review generated before a rule or model change is never booked."
  - The project rubric lists "a refusal that changes a ledger file" (*Ledger writes*) and "a batch-level problem … that still writes" (*Failure granularity*) as recurring defect classes.
  - **Concrete failing case:** `apply --from FILE` hits a stale version tuple (exit 3), or the batch gate trips on a coverage drop, and the code still appends the approved rows to the owned file. The user marked the rows `a`, so Critical `:499` arguably does not fire. Only the owned file changed, so `:501` does not fire. No High item matches, and the file grades it Medium.
  - **Fix:** add a must-hold bullet ("the batch gate, the version gate and an unwritable ledger leave every ledger file byte-identical"), and a High item: "a refusal, or a batch-level gate failure, changes a ledger file".
- NEEDS-HUMAN [impl] — **`.oss-scanner/threat_model.md:422-424` states something false about the tree.** It says the leftovers "change when the ledger package is built (… the linter's ban gains `ofxstatement` and the rule confining `beancount` to the ledger package)".
  - Both already exist on `main`. `pyproject.toml:94` bans `ofxstatement`. `tests/test_import_boundary.py:3,29,41` enforces the `beancount` confinement and the `gnucash`/`ofxstatement` ban.
  - The parenthetical copies 0005 *Backward compatibility* (`0005-beancount-ledger.md:3647-3648`), which is itself out of date. The file's own rule (`:17-18`) is that where design and code differ, it describes the code.
  - **Mis-grade:** a reviewer could treat a patch adding the `ofxstatement` ban as outstanding work, or think the `beancount` rule has no mechanical check yet. Drop the parenthetical, or cite the two existing checks.
- NEEDS-HUMAN [impl] — **A GnuCash-era term remains at `.oss-scanner/threat_model.md:270`.** Model output "may name … a placeholder account".
  - Beancount has no placeholder accounts. 0005 §14 (`0005-beancount-ledger.md:2627`) opens or drops them at conversion. The LLM label check this file states (`:168-169`) is open on the date, currency allowed, not under Equity, with no placeholder check.
  - Criterion 7 says "Every GnuCash term goes". The grep misses this one because "placeholder" is not in its pattern. A reviewer could flag a correct LLM label check for lacking a placeholder test. Replace it with "an account not open on the line's date, or under the Equity root".
- NEEDS-HUMAN [human] — **The mandated no-AI sentence has a second sentence that no condition limits.** `.oss-scanner/threat_model.md:369-371` and `SECURITY.md:42-46` say "The only network connection Autobook opens is to the configured paperless-ngx instance". Nothing in the sentence limits it to no-AI mode.
  - Read literally, as a must-hold property, it forbids the model adapter's connection in AI mode. A local Ollama or llama.cpp endpoint is still a network connection (0005 §15). The severity item at `:524-525` *is* limited to no-AI mode, so the two disagree.
  - **Mis-grade:** the first model-adapter patch is flagged for opening a connection to its configured backend.
  - The wording was fixed verbatim by the human at Plan (option a), so the builder could not change it. The human should decide whether to make it "In no-AI mode, the only network connection …".

## Not refuted

I also attacked:
- the admission, coverage and balance-chain restatement;
- the `match_existing` predicate and rebound-match exception;
- the writer-lock scope;
- the `init` header exception;
- the review-file hand-back checks;
- the reader's load-guard claims;
- the built-or-designed classification of every `pipeline/` and `book/` module.

Each matched 0005, ch.14 or the code. I found no refutation there.

<!-- pdca:leaf-complete -->
