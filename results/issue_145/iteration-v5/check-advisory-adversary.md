# Adversarial review: issue 145 / threat-model-onto-0005 (round 5)

Scope: `patch.diff` (the rewrite of `.oss-scanner/threat_model.md` and `SECURITY.md:42-48`), checked against the target at `$PDCA_TARGET` (working tree = `80f10c1` + patch). I tried to break it in two ways: by finding a design-conformant writer, recovery or admission patch that this rubric would wrongly flag, or a non-conforming one it would let through.

## Findings

- NEEDS-HUMAN [impl] — **A failed match in the read-back is graded as "queue the row", but 0005 rolls back the whole batch.** `.oss-scanner/threat_model.md:479-481` says: "The search runs at proposal, again at apply and again in the read-back; each time it must find exactly one candidate, and it must be the recorded entry, **otherwise the row is queued**." That is correct at proposal and apply. It is wrong for the read-back. Proposal 0005 `docs/design/proposals/draft/0005-beancount-ledger.md:2878-2882` says "In the read-back, a match is checked over its whole window … A mismatch in the read-back rolls the batch back". `:3173-3174` says "a mismatch in the read-back or in recovery, after the write, fails the batch, which is rolled back whole (exit 6)". The line also contradicts the file's own rule at `:432-438` (a failed read-back marks nothing applied; there is no partial batch). **Concrete mis-grade:** suppose a writer patch has a matched row whose candidate changes between the exchange and the read-back. If it queues only that row and commits the batch's created rows, it produces a partial batch. A reviewer can cite `:481` to call that conformant, and no High item at `:740-742` or `:804-808` catches it, because the row is queued, not "reported applied". **Fix:** "…otherwise the row is queued at proposal or apply; a mismatch in the read-back or in recovery fails the batch, which is rolled back whole (exit 6)".

- NEEDS-HUMAN [impl] — **Recovery of an interrupted `undo` is described with apply's checks and outcome.** `:445` correctly says that both `apply` and `undo` recover a journal first. But the *Written, never validated* case at `:457-464` describes only the apply path: "the read-back and the assertions run … they pass, and the rows are marked applied". Proposal 0005 `:2048-2056` says "only if it is the previous content do steps 6 and 7 run — **for an undo, its own checks (§10.5)** — … the rows are marked applied (**or, for an undo, returned to `pending`**)". AGENTS.md makes it a hard rule: "the journal records the operation so recovery never validates an undo with apply's checks". **Concrete mis-grade:** a recovery patch might validate an interrupted undo journal with apply's read-back (removed IDs must be present), or mark an undo's rows `applied`. That patch matches the text at `:457-464` word for word, and the recovery High at `:746-750` has no undo clause. The refusal exception has the same gap. It names only "a journal recovery `apply`" (`:527-528`, `:592-593`, `:778-779`, `:816-817`). An `undo` that recovers a journal and then refuses (exit 4, for example because of 0005's rule that undo refuses while an outside row's `matched_entry` names an ID it would remove) reads as a refusal that wrote something: High at `:776-777`, Medium at `:814`. `:532-533` ("Recovery is not a refusal … whatever exit code the run ends with") partly saves this. The human's dictated wording and ch.14 `14-threat-model.md:110` also say only `apply`, so the refusal half is the lower-priority part. **Fix:** add "(for an undo, undo's own checks, §10.5, and its rows return to `pending`)" to `:461-462` and an undo clause to the recovery High. Optionally widen the exception to "a journal recovery (by `apply` or `undo`)".

- Note, low and not routed: **holds raised by a statement rejected for another reason are not stated.** 0005 `:443-446` and `:569-571` require two things for every statement that parses, even one already rejected for another reason: the scan for correction markers and the conflicting-balance scan both run, and the hold they raise is recorded. `.oss-scanner/threat_model.md:180-182` lists what raises a hold but not that the scan runs on a rejected statement. The High at `:770-775` covers a correction record only when it is "staged, dropped or fixed up instead of the whole statement being rejected". An admission patch that stops at the first reason fails this. Example: a statement whose overlap does not match and that also carries `CORRECTFITID` is rejected correctly but raises no hold. That patch would pass this rubric. One clause at `:180` would close it. I am leaving it untagged to avoid a rebuild for a low-value gap (rubric: "do not iterate review rounds chasing silence").

## Evidence: re-run, not refuted

- **Criterion 2 grep, red→green, reproduced independently.** On `HEAD:.oss-scanner/threat_model.md` it returns 41 hits. On the patched file it returns 11 (`:11`, `:540-542`, `:622-623`, `:631-644`, `:718`, `:797-798`), and each is one of the allowed cases (a)–(e) and says so.
- **No-AI statement.** The sentence is verbatim at `:572-574` and `SECURITY.md:42-45`. The definitions are at `:576-589`.
- **C4-verify exit 77** (`gate-logs/C4-verify.log`) is this harness's docs-only posture, which the brief announces (Falsifiability). It is not a refutation; the human clears it at sign-off.
- **C4-ci passes** (`gate-logs/C4-ci.log`: docs-links 0 broken, typos, ADR index).

## Refutation attempts that failed

- **Every code anchor resolves on the target:**
  - `pyproject.toml:87-94` holds the `banned-api` block with `gnucash` and `ofxstatement`.
  - `src/autobook/pipeline/paperless.py:13-14` is the origin-only rule, `:326` is `_origin`, `:419` is `class PaperlessClient`.
  - `src/autobook/pipeline/trial.py:701` is `--paperless-url`, `:878` is the constructor call.
  - `src/autobook/book/reader.py:37-38` is the plugin sentence.
  - `tests/book/synthetic_book.py:10-11` holds the `noqa: TID251` imports.
  - `tests/test_import_boundary.py` holds the AST boundary test.
- **Built vs designed only matches the tree:**
  - Every module the file calls a stub raises `NotImplementedError`: `staging.py:19`, and `admission`, `statement_source`, `correlator`, `disposition`, `batch_gate`, `review_file` and `model_adapter` under `pipeline/`.
  - `book/identity.py:61-84` encodes exactly the fields the file lists (`:273-280`).
  - The kNN gates and the provenance and normaliser-version checks match `classifier.py:58`, `:324-334` and `:433-435`.
- **The no-AI claim holds in code.** Outside `paperless.py`, nothing in `src/` imports `urllib`, `http.client` or `socket`. Only the linkage backtest constructs `PaperlessClient`. `secret-tool` (`paperless.py:387-389`) is the only subprocess.
- **Round-4 repairs are present and match 0005:**
  - original-checksum guard: `:89-93` and `:183-195` vs 0005 `:426-452`;
  - anchor and own-lines counting: `:133-142` vs `:504-519`;
  - include set and the repeated compare: `:413-428`;
  - plugin carve-outs: `:343-351`, `:792-803`.
- **Round-3 repairs re-checked:** missing predecessor vs deferral (`:120-132` vs 0005 `:520-542`), the periodless chain (`:154-169` vs `:599-645`), and the before/after/neither/committed recovery cases (`:444-470` vs `:2012-2068`, apart from the undo gap above).
<!-- pdca:leaf-complete -->
