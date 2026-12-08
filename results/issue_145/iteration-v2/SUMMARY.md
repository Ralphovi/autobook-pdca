# Result — issue 145 / threat-model-onto-0005

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `.oss-scanner/threat_model.md` is the reviewer-facing threat model, and the PDCA `security-review` leaf grades every patch against it. Except for the paperless-client, bill-matcher and linkage-backtest bullets that #147–#149 rewrote, it still describes the GnuCash design of proposals 0001 + 0002. Its design rewrite was `2baf4d6`; `git log origin/main -- .oss-scanner/threat_model.md` shows only #147, #148 and #149 since. On `origin/main` (`80f10c1`), the stale passages are:
  - **Design reference** (`:4-13`): proposal 0001 "as amended by" 0002. Chapter 14 (`docs/design/architecture/14-threat-model.md:13-15`) cites proposal 0005.
  - **What this project does** (`:16-29`): the summary sentence, and the pipeline sketch with `statement source (paperless | files)`, ofxstatement run at admission, the GnuCash book, a book process with exporter and applier, and the review file opened in `$EDITOR`.
  - **Component bullets:** *Pipeline (no libgnucash)* `:30-31`; *Statement admission* `:53-59`, which downloads originals to `$XDG_RUNTIME_DIR`, verifies them against paperless and runs ofxstatement; *Review file in `$EDITOR`* `:99-103`; *Book process* `:104-108`; *Launcher* `:109-110`; and "document link available to the applier" `:75`.
  - **Who causes harm:** `:133-135` says "adds no exposure beyond what GnuCash and paperless already store".
  - **Untrusted input:** item 1 "from paperless originals or the file path", item 2 "ofxstatement plugin output", and item 8 "Downloaded statement originals" (`:137-170`). The *Trusted* list says "the book".
  - **What must hold** (`:172-225`): session modes, `GncNumeric`, Imbalance, idempotency by `num`, scheduled transactions, "the pipeline never imports `gnucash`", temporary files under `$XDG_RUNTIME_DIR`, "**No-AI mode makes no network connection**" `:224`, and "A refusal never blocks opening GnuCash" `:225`.
  - **Components that matter most** (`:227-251`): the applier write path, `num`, the launcher.
  - **Out of scope / known gaps / how to exercise / severity** (`:249-350`): "Little is built yet … proposal 0001", `nox -s applier` and `python3-gnucash`, `SESSION_BREAK_LOCK`, the reconciled flag, scheduled transactions, Imbalance, and "a refusal blocks GnuCash from opening".

  Under proposal 0005 the picture is different. The driver hands Autobook OFX files, an optional producer string and an optional original checksum. Autobook never runs ofxstatement or an editor, never downloads a statement, and writes transactions only, into one owned file of a Beancount ledger. Separately, the invariant "No-AI mode makes no network connection" is false for the code as built: the paperless read client (`src/autobook/pipeline/paperless.py`, #147) opens a connection whether or not a model backend is configured.

  The **human decided at Plan (2026-12-06)** to keep bill reading in no-AI mode and to word the invariant with the paperless exception (option *a* of the issue).
- Success criterion: With the patch applied, `.oss-scanner/threat_model.md` describes proposal 0005 and the code as built on `origin/main`, agrees with chapter 14, and states the no-AI invariant in a form the paperless client satisfies. Check verifies each point below by reading the patched file against the cited sources:
  1. **Design reference.** The opening paragraph names proposal 0005 as the design, applying proposals 0002 and 0004 where 0005 lists them (0005 *Relation to the other proposals*, `docs/design/proposals/draft/0005-beancount-ledger.md:3423`). It links chapter 14 as the design-level model and SECURITY.md for reporting. Proposal 0001 appears at most as "superseded".
  2. **No GnuCash-era claim remains.** `grep -n -i -E 'gnucash|ofxstatement|\$EDITOR|book process|applier|launcher|GncNumeric|SESSION_|scheduled.transaction|Imbalance|XDG_RUNTIME_DIR|proposal 0001|no network' .oss-scanner/threat_model.md` returns 41 lines on `origin/main`. On the patched file, every remaining hit must be one of these five, each stated as such:
     - (a) the one-off GnuCash conversion (B1, proposal 0005 §14), human-run and outside this model;
     - (b) the import rule as AGENTS.md states it (`AGENTS.md:121-122`, review rubric `:681-682`): "only the ledger package imports `beancount`; nothing imports `ofxstatement`; nothing imports `gnucash` except the export half of the one-off conversion (a)". The exception must be carried, so a B1 export-half `gnucash` import is not mis-graded as a finding;
     - (c) ofxstatement and its plugins as the **driver's** converters, out of scope;
     - (d) the historical note that proposal 0001 is superseded;
     - (e) the GnuCash-era leftovers still in the tree, as AGENTS.md `:15-19` and ch.5 `05-building-block-view.md:30-33` list them — the stubs `src/autobook/book/applier.py`, `session.py` and `exporter.py`, the tests under `tests/book/`, the test environment's `book` image, the `applier` nox session and the linter's `gnucash` ban — stated as "historical, do not extend", so a reviewer seeing a patch touch one knows extending it is itself a finding.
  3. **Pipeline sketch and components follow 0005 §3 and ch.5.** The diagram shows the driver outside Autobook handing over OFX files (with optional producer string and original checksum) and the saved review file. Inside Autobook it shows parse, admit, normalise, dedup, correlate, classify, dispose, batch gate, stage and review file. Below that it shows the ledger package (reader and writer) and the ledger: the main file plus includes, all read, and one owned file, the only one written. Each component bullet says whether it is **built** or **designed only**, judged by the code on `origin/main`:
     - Built: the reader `src/autobook/book/reader.py`; `autobook export` `src/autobook/cli.py`; the normaliser; the kNN classifier tier; the backtest and linkage trial `src/autobook/pipeline/trial.py`; the paperless client; the bill matcher.
     - Designed only: admission, staging, correlator, review file, writer, undo, model adapter, LLM tail, rule packs.
     The *Statement admission* bullet describes 0005 §5: Autobook's own standard-library OFX parser, admission whole or not at all, chained balance check, both-ways overlap, source holds, original-checksum guard. It mentions no download, no paperless checksum and no ofxstatement run. The review file is written to standard output, and the driver keeps it and opens the editor (0005 §12, ch.14 §14.5 last bullet). The paperless-client, bill-matcher and linkage-backtest bullets keep their current content, except that `:75`'s "applier" becomes "the writer" and `:81`'s "nothing to the book, staging or paperless" becomes "nothing to the ledger, staging or paperless".
  4. **Untrusted inputs follow ch.14 §14.2 and 0005 §4.1.** They are:
     - OFX file contents, handed over by the driver;
     - the producer string and the original checksum, which the driver states and Autobook cannot verify, so the checksum is used only to reject;
     - the FITID;
     - the ledger's other writers and the code a ledger load can run: Beancount plugins, the pickle cache, encrypted includes, `insert_pythonpath` (ch.14 §14.3);
     - the review file as handed back;
     - paperless metadata;
     - model output;
     - rule packs.
     Item 8, *Downloaded statement originals*, is gone. The *Trusted* list names the ledger files and the live `coa` read from them, not "the book".
  5. **"What must hold" carries 0005's rules (0005 §17, AGENTS.md hard rules), not GnuCash's.** These are:
     - write only to the owned file, and only transactions (never `open`, `close`, `balance`, `pad`, `price`, `commodity`, `plugin` or `include`);
     - never change an entry Autobook did not create;
     - `autobook-id` only on created entries;
     - exact money (integer cents, explicit amounts, exact zero sum);
     - compare before replacing, through the checked atomic exchange;
     - one writer lock;
     - the durable journal, read-back and assertions, and restore on failure;
     - narrow undo;
     - `match_existing` in the source account, with per-account claims;
     - a statement admitted whole or not at all, and source holds;
     - only the ledger package imports `beancount`;
     - staging and journal `0600` in a `0700` directory;
     - redaction at the model adapter, unchanged.
     "A refusal never blocks opening GnuCash" becomes ch.14's *A refusal blocks the user's bookkeeping* row: a refusal writes nothing of its own, and the ledger stays usable in any editor and in Fava.
  6. **The no-AI invariant (human decision, option a), worded exactly like this:** "No-AI mode sends nothing to a model backend. The only network connection Autobook opens is to the configured paperless-ngx instance (the read client: `GET` only, bill metadata), and it opens none when no paperless instance is configured." The file then defines both terms so the sentence is checkable against code: **no-AI mode** is running with no model backend configured (no such setting exists in code yet; the statement constrains the design, see *out of scope*); a **configured paperless instance** is the base URL handed to `PaperlessClient` (`src/autobook/pipeline/paperless.py:419`) — today only by the linkage backtest's `--paperless-url` (`src/autobook/pipeline/trial.py:701`, `:878`) — and the client connects only to that URL's scheme, host and port (`paperless.py:13-14`, `_origin` `:326`). The High severity item "no-AI mode makes a network connection" is reworded to match: in no-AI mode, anything sent to a model backend, or a connection to any host other than the configured paperless instance. `SECURITY.md:42-43` ("the no-network path is part of what we want kept sound") is reworded to the same statement, so the two files agree **on the no-AI statement**. (The rest of SECURITY.md is stale too; see *out of scope*.)
  7. **Components that matter most, known gaps, how to exercise, and severity** are restated for 0005, mirroring ch.14 §14.3–§14.5:
     - Most-important components: the writer's apply path (compare, journal, exchange, read-back, assertions), the review-file parser, idempotency by `autobook-id`, claims and undo, the redaction boundary, the classification gates, the correlation pass, statement admission (parser, balance chain, overlap, holds), the reader's load guards, the bill matcher, and the paperless client.
     - "Little is built yet" points at proposal 0005.
     - *How to exercise* says `nox -s gate` runs everything against synthetic ledgers in temporary directories, and that a real ledger is opened only by a human. `nox -s applier` appears only under (a) or (e) above.
     - Severity:
       - Critical: an entry written that the user did not approve or that differs from what they approved; any ledger file other than the owned file changed, or an entry Autobook did not create changed; a raw memo, IBAN, document content or credential leaving the machine.
       - High: a row booked twice, a transfer booked from both statements, or a row reported applied without read-back; undo removing an entry Autobook did not create; a statement partly admitted; the owned file's mode widened.
       - Every GnuCash term goes, including "the book" for the ledger (also in the kept bullets, `:81`); the only GnuCash wording left is under criterion 2 (a)–(e).
  8. `./engine/nox.sh gate` (C4-ci) passes: typos, the docs lint, relative links and the ADR index.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Rewrite `.oss-scanner/threat_model.md` onto proposal 0005, keeping its structure: the sections *What this project does*, *Who or what causes harm*, *Where untrusted input enters*, *What must hold*, *Components that matter most*, *Known gaps*, *How to exercise it* and *How we rate severity*. Ch.14 is the source to follow; the threat model is its reviewer-facing summary, so where they would differ, follow ch.14 and 0005. Keep the paperless-client (`:32-52`), bill-matcher (`:62-75`) and linkage-backtest (`:76-91`) bullets and the bill-matcher *Known gaps* as they stand: #147–#149 wrote them against the code and they are current. The only change there is `:75`'s "applier". Reword `SECURITY.md:42-43` to the no-AI statement of criterion 6. / out of scope:
  - editing ch.14, proposal 0005 or AGENTS.md (they are already on 0005);
  - deciding the open questions ch.14 §14.5 lists (pack signing, paperless permissions, owned-file paths, #110);
  - the triage bot (#113) and the diagrams (#114);
  - adding a no-AI setting to code. No such setting exists yet; the statement constrains the design.
  - **the rest of SECURITY.md.** Its opening (`:3` "a design with no implementation", `:14-17` "write under a live GnuCash session … set a reconciled flag") and *Scope* (`:73-82`: "the book process (exporter and applier) … the launcher wrapper … statement admission (checksum verification, temporary files) … stamping"; GnuCash out of scope) still describe the GnuCash design. Rewriting them is a second change: the PR body names this as a known follow-up and asks the human to open an issue for it. The threat model links SECURITY.md only for *Reporting a vulnerability*, not for scope.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md SECURITY.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: SECURITY.md
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #145 replaces Autobook’s GnuCash-era reviewer threat model with proposal 0005’s Beancount model and aligns the no-AI policy in SECURITY.md.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the two-file scope, the five allowed legacy-reference classes and the already-settled paperless exception. The scan is falsifiable and design accuracy is explicitly a source review (`brief.md:21–33`, `brief.md:59–69`, `brief.md:77–85`). |
| C2 Reproduction (red pre-fix) | PASS | On the target’s stashed base, the specified scan returned 41 stale hits and neither document contained the required no-AI sentence. The base still used proposal 0001 and forbade all no-AI network access (pre-fix `.oss-scanner/threat_model.md:5`, `.oss-scanner/threat_model.md:224`). |
| C3 Change | PASS | The changed paths match the agreed scope. SECURITY.md changes only the no-AI paragraph, and the threat model links to it for reporting, not as the design authority (`SECURITY.md:42–48`, `.oss-scanner/threat_model.md:5–18`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide at sign-off whether the independently reproduced documentation red→green, source review and frozen CI are sufficient for this docs-only slice. All 14 remaining hits are allowed and the no-AI sentence matches in both files, but the behavioral gate ran no bundle test and exited 77 (`.oss-scanner/threat_model.md:369–371`, `SECURITY.md:42–45`, `gate-logs/C4-verify.log:7–10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Correct the rewritten acceptance and severity rules before they grade later work. They could approve incomplete admission or ambiguous matches, omit approved currency, or demand rollback over a newer user save (`.oss-scanner/threat_model.md:88–109`, `.oss-scanner/threat_model.md:292–294`, `.oss-scanner/threat_model.md:318–336`, `.oss-scanner/threat_model.md:511–512`). |
| T1 Structure | PASS | The eight review sections and the built-versus-designed distinction remain easy to find, including the staging stub, rolling-origin backtest and legacy-stub inventory (`.oss-scanner/threat_model.md:20`, `.oss-scanner/threat_model.md:47–56`, `.oss-scanner/threat_model.md:137–146`, `.oss-scanner/threat_model.md:412–427`). |
| T2 Shape | PASS | Independently confirmed the security-policy change and the paired threat-model update. The frozen touch check confirms that pairing, not the content’s accuracy (`SECURITY.md:42–46`, `.oss-scanner/threat_model.md:369–378`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Only Markdown changed. There is no new runtime, dependency, test module or test environment behavior to exercise (`patch.diff:1`, `patch.diff:660`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | Contribution artifacts are absent by design at Check. The contribution gate ran and deferred the substantive audit to its required publish rerun (`check-gates.json:104–112`, `gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for both changed paths before relying on it to rule out duplicate or rejected work. Plan records the threat-model history and says no PR was closed unmerged, but has no merged-history result for SECURITY.md, and the one-commit local target cannot verify either path’s remote history (`brief.md:89`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the corrected summary is specific enough to grade the upcoming admission and writer reviews without sending reviewers back to proposal 0005 for each critical decision. This summary will be their grading reference, not a runtime safeguard (`.oss-scanner/threat_model.md:13–18`, `.oss-scanner/threat_model.md:387–399`). |

### Builder-fixable prose findings

1. **Admission can falsely pass on coverage from the wrong currency.** The missing-predecessor and overlap rules describe coverage by source/day and compare “every line of each,” without requiring matching currencies or counts. For example, an admitted USD statement cannot fill a EUR coverage gap, and lines in a currency carried by only one export do not make a shared day fail overlap. Qualify coverage and overlap by currency and make the latter count-aware. Also distinguish periodless sources from the generic “no closing balance” deferral. A periodless first file without a usable closing balance must be rejected, and a first call with any rejected file for that source starts no chain (`.oss-scanner/threat_model.md:88–109`, `docs/design/proposals/draft/0005-beancount-ledger.md:486–503`, `docs/design/proposals/draft/0005-beancount-ledger.md:521–529`, `docs/design/proposals/draft/0005-beancount-ledger.md:601–624`).
2. **A unique search result is not necessarily a unique entry.** A duplicated `autobook-id` outside the five-day window can leave exactly one candidate inside it. The model should distinguish the content fingerprint shown to the user from the canonical ID used for Autobook-created entries and require canonical identity to resolve once across the whole ledger, for searched and chosen matches alike. Qualify the account-only claim rule for multi-currency sources, where a EUR claim cannot block the entry’s USD movement (`.oss-scanner/threat_model.md:196–201`, `.oss-scanner/threat_model.md:328–336`, `docs/design/proposals/draft/0005-beancount-ledger.md:1233–1240`, `docs/design/proposals/draft/0005-beancount-ledger.md:1259–1266`, `docs/design/proposals/draft/0005-beancount-ledger.md:1594–1605`).
3. **Approval and Critical severity omit currency.** The “exactly what is written” rule and the Critical list name amounts but not currency. On an account open in both EUR and USD, the number can stay the same while the booking changes what the user approved. Carry currency through what the review shows, what the parser rejects and what read-back compares, including split postings (`.oss-scanner/threat_model.md:292–294`, `.oss-scanner/threat_model.md:498–500`, `docs/design/architecture/14-threat-model.md:89`, `docs/design/proposals/draft/0005-beancount-ledger.md:2474–2479`, `docs/design/proposals/draft/0005-beancount-ledger.md:2495–2509`, `docs/design/proposals/draft/0005-beancount-ledger.md:1711–1716`).
4. **Unconditional rollback contradicts the post-exchange conflict rule.** If the user saves the owned file after the exchange, the writer must preserve that newer file and the pre-image, report the conflict, and mark nothing applied. The model instead says every failed assertion restores the previous owned file and grades any batch left after failure as High. Distinguish a failed batch that can be safely exchanged back from a conflict that must preserve both versions (`.oss-scanner/threat_model.md:318–322`, `.oss-scanner/threat_model.md:511–512`, `docs/design/proposals/draft/0005-beancount-ledger.md:1739–1755`).
5. **The disposition and batch gate are named but lack the invariant that makes drift detection meaningful.** Add that out-of-scope lines are excluded from coverage and drift denominators and that a batch drift refusal does not write bookings. Otherwise reviewers can miss a patch that counts unbookable rows as low classification coverage and erodes the detector, or lets a fallback spike proceed (`.oss-scanner/threat_model.md:31–34`, `.oss-scanner/threat_model.md:440–444`, `docs/design/proposals/draft/0005-beancount-ledger.md:128–141`, `docs/design/proposals/draft/0005-beancount-ledger.md:1370–1384`, `AGENTS.md:693–703`).

### Re-run and frozen gate evidence

- The target was readable and at the expected base, `80f10c1` in the disposable commit’s subject. After `git stash pop`, its diff matched the supplied patch byte for byte and `git diff --check` passed. The post-fix scan hits are the supersession note (11), the import boundary and conversion exception (348–350, 526–527), out-of-scope converters and conversion (408–409), and the historical leftovers and exercise note (417, 419, 421–423, 490), all in `.oss-scanner/threat_model.md`. The diff adds no capability probe or runtime guard.
- I ran `nox -s typos docs` on the patched target. Spelling, docs lint, all six checker tests, 154 relative links and seven ADRs passed. A full local `nox -s gate` could not install dependencies in the offline sandbox. The frozen C4-ci run actually completed format, lint, types, 746 passing tests, licences, spelling and docs. Its one GnuCash skip and 15 deselections are not passes (`gate-logs/C4-ci.log:12–35`, `gate-logs/C4-ci.log:68–108`). C4-testenv did not collect tests because no relevant paths changed (`gate-logs/C4-testenv-collect.log:10`).
- The configured-origin and GET-only design agrees with the current client and its linkage CLI caller. A separate local runtime spot check was limited by absent scikit-learn and denied loopback sockets. The frozen suite ran the backtest, linkage and paperless test modules, not a live paperless instance. These are host/evidence limits, not regressions or external dependencies of the docs fix (`src/autobook/pipeline/paperless.py:585–619`, `src/autobook/pipeline/trial.py:849–879`, `tests/test_paperless.py:115`, `gate-logs/C4-ci.log:35–42`, `gate-logs/C4-ci.log:51–63`).
- The path-scoped prior-art command `git log --all --oneline -- .oss-scanner/threat_model.md SECURITY.md` returned only the synthetic base commit. There is no remote or historical ref in the supplied target. Plan’s recorded prior art and its requested `Refs #140` remain useful, but they do not independently establish merged and closed/rejected coverage for both paths (`brief.md:89`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Security review (advisory): issue 145, threat-model-onto-0005

**Attacker-reachable inputs this diff touches:** none. The patch changes only `.oss-scanner/threat_model.md` and two sentences of `SECURITY.md`. No code path that reads a statement, memo, review file, ledger file, paperless response or model output changes, so nothing an attacker controls reaches anything new.

Since this file is the rubric that later security reviews are graded against, I read it for one more risk: whether the rewrite weakens a property or a severity rating, so that a later exploitable patch would be under-graded. I found nothing that needs action.

What I checked:

- **The no-AI invariant (criterion 6) against the code.** `src/autobook/pipeline/paperless.py:10-14` says this is the only module that opens a network connection, that every request is a `GET`, and that it connects only to the configured scheme, host and port. `_origin` is at `paperless.py:326`, `PaperlessClient` at `:419`, and the linkage backtest's `--paperless-url` at `src/autobook/pipeline/trial.py:701` and `:878`. A grep of `src/autobook` for `subprocess`, `Popen`, `socket`, `urlopen` and `http.client` finds them only in `paperless.py`. The single `subprocess.run` there is the argv-list `secret-tool lookup` at `paperless.py:387-396`. So the new wording ("connects only to the configured paperless instance; starts only `secret-tool lookup`") is true of the code as built. The new High item for a connection to any other host (`threat_model.md`, *How we rate severity*) is at least as strict as the old "no-AI mode makes a network connection", because the only connection the code makes is the one this item allows. `SECURITY.md:42-46` uses the same wording.
- **The reader's load guards (untrusted input item 4) against the code.** The uncached loader, the pickle-cache note, the refusal of encrypted files and the `insert_pythonpath` refusal outside the main file are all in `src/autobook/book/reader.py`: the pickle cache is at `:9-12` and `:233`, encrypted files are refused at `:123`, `:346-348` and `:451-471` (`gpg` is never run), `insert_pythonpath` at `:352-354`, regular files only at `:372-377` and `:526`, and the serialised load at `:245`. The new High item "starts … a program a ledger load would run, such as `gpg`" matches what the code does.
- **Whether any severity was weakened.** The ratings removed were GnuCash session modes, `GncNumeric`, Imbalance, scheduled transactions and the reconciled flag. Each now has a 0005 equivalent at the same level or higher:
  - The old Critical "admitted from OCR or archive text" becomes "a statement line or amount is taken from anything but the OFX file", which is broader.
  - "Book written under a live session" becomes Critical "any ledger file other than the owned file changes", plus High for a plain rename, no compare, or no writer lock.
  - The old High "review file left readable by others" moved to the driver, following ch.14 (`docs/design/architecture/14-threat-model.md:105`). A swapped or forged review file that Autobook accepts is still Critical as "an entry … the user did not approve".
- **The fixes asked for in the previous round.** The staging stub is now described as a stub. All six `book/` leftovers are named as "historical, do not extend". The journal-recovery exception to the refusal rule appears both in *What must hold* and in the Medium item. The kNN backtest's report-privacy property is now stated. The import rule keeps the export-half `gnucash` exception for the one-off conversion, so a legitimate B1 conversion patch will not be mis-graded. All of these are present.
- **Synthetic data only.** The patch adds no memo, IBAN, document, correspondent name or credential. Its examples (`AMAZON`, `main.beancount`, `autobook.beancount`) are generic.
- **Gates.** `gate-logs/C4-ci.log` passes, including typos, docs and licences. `gate-logs/T2-threat-model.log` passes ("threat model updated"). C4-verify is UNVERIFIABLE because the patch is docs-only; the brief expects that and leaves it to the human at sign-off. It is not a security finding.

No findings.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide at sign-off whether the independently reproduced documentation red→green, source review and frozen CI are sufficient for this docs-only slice. All 14 remaining hits are allowed and the no-AI sentence matches in both files, but the behavioral gate ran no bundle test and exited 77 (`.oss-scanner/threat_model.md:369–371`, `SECURITY.md:42–45`, `gate-logs/C4-verify.log:7–10`).
- [ ] C5 Causal adequacy — Correct the rewritten acceptance and severity rules before they grade later work. They could approve incomplete admission or ambiguous matches, omit approved currency, or demand rollback over a newer user save (`.oss-scanner/threat_model.md:88–109`, `.oss-scanner/threat_model.md:292–294`, `.oss-scanner/threat_model.md:318–336`, `.oss-scanner/threat_model.md:511–512`).
- [ ] T5 Judgment — Confirm prior-art coverage for both changed paths before relying on it to rule out duplicate or rejected work. Plan records the threat-model history and says no PR was closed unmerged, but has no merged-history result for SECURITY.md, and the one-commit local target cannot verify either path’s remote history (`brief.md:89`).
- [ ] Validation — fitness-to-purpose — Decide whether the corrected summary is specific enough to grade the upcoming admission and writer reviews without sending reviewers back to proposal 0005 for each critical decision. This summary will be their grading reference, not a runtime safeguard (`.oss-scanner/threat_model.md:13–18`, `.oss-scanner/threat_model.md:387–399`).
- [ ] **`.oss-scanner/threat_model.md:487-491` makes a false claim about the gate.** It says "`nox -s gate` runs everything … with no Docker image."
- [ ] **A refusal that changes a ledger file is graded only Medium, and the version and batch gates have no must-hold rule.**
- [ ] **`.oss-scanner/threat_model.md:422-424` states something false about the tree.** It says the leftovers "change when the ledger package is built (… the linter's ban gains `ofxstatement` and the rule confining `beancount` to the ledger package)".
- [ ] **A GnuCash-era term remains at `.oss-scanner/threat_model.md:270`.** Model output "may name … a placeholder account".
- [ ] **The mandated no-AI sentence has a second sentence that no condition limits.** `.oss-scanner/threat_model.md:369-371` and `SECURITY.md:42-46` say "The only network connection Autobook opens is to the configured paperless-ngx instance". Nothing in the sentence limits it to no-AI mode.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md SECURITY.md)
- [ ] **Criterion 2 leaves no allowed category for GnuCash-era code that is still in the tree. Combined with the "describes the code as built" rule, criteria 2 and 3 contradict each other.** AGENTS.md:15-19 says "parts of the tree still date from the GnuCash design: the stubs under `src/autobook/book/`, the tests under `tests/book/`, the test environment's `book` image, the `applier` nox session, and the linter's ban on `gnucash`". The stubs `book/applier.py`, `book/session.py` and `book/exporter.py` are on `origin/main`. `book/applier.py:8` says "Book-process module. It does not import `gnucash` yet". ch.5 `05-building-block-view.md:30,33` names `session`, `exporter` and `applier` as historical stubs. The brief's own invariant (`:69`) says that where the design and the code differ, the file "describes the code". Yet criterion 2 (a)–(d) gives Do nowhere to put "the `book/` stubs are GnuCash-era leftovers named `applier`/`exporter`/`session`; do not extend". Do must either break the "applier" grep or leave the leftovers out. Leaving them out means a security reviewer who sees a patch touching `book/applier.py` gets no guidance. Revise: add a category (e) for leftovers in AGENTS.md:15-19 / ch.5:30-33, stated as "historical, do not extend". Or say explicitly that the stubs go unmentioned.
- [ ] **Criterion 2(b) misstates the import rule it mandates.** The brief requires the wording "nothing imports `ofxstatement` or `gnucash`; only the ledger package imports `beancount`". AGENTS.md:121-122 says "**Nothing imports `gnucash`**, except the export half of the one-off conversion tool". The review rubric at AGENTS.md:681-682 flags "`ofxstatement` or `gnucash` imported anywhere but the conversion's export half". The criterion's wording follows `src/autobook/__init__.py:7-8` instead. A threat model graded against (b) would mark the B1 conversion's legitimate `gnucash` import as a finding. Revise (b) to carry AGENTS.md's exception, and tie it to (a).
- [ ] **SECURITY.md is cited as a source but is itself stale, and the brief rewrites only `:42-43`.** Brief `:69` lists "SECURITY.md scope" among the sources of truth, and criterion 1 has the threat model link to SECURITY.md "for reporting". But SECURITY.md:73-77 (*In scope*) still lists "the book process (exporter and applier) … the launcher wrapper … statement admission (checksum verification, temporary files) … stamping". Line 3 says "currently a design with no implementation", line 16 says "write under a live GnuCash session", and lines 79-80 put GnuCash itself out of scope. After this patch the two files the brief says must "agree" (criterion 6) will disagree on scope. The threat model will also link readers to a scope section that describes the design it just retired. The brief doesn't need to fix all of SECURITY.md, which would be a second change. It does need to (i) drop "SECURITY.md scope" as a source for the rewrite, and (ii) name the stale SECURITY.md scope as a known follow-up, under *out of scope* with an issue to open. Otherwise Check can't tell whether leaving it was intentional.
- [ ] **The no-AI rewording (criterion 6) covers only two files, but the repo states the invariant in more places.** README.md:73-74 says "Running with **no LLM at all** is a first-class configuration". `01-introduction-and-goals.md:130` and `04-solution-strategy.md:46` call no-AI mode first-class. None of these claims "no network" literally, so this is not a contradiction today. But the brief's out-of-scope line "adding a no-AI setting to code. No such setting exists yet" means the new invariant constrains a mode that has no definition anywhere. The criterion 6 sentence "opens none when no paperless instance is configured" is checkable only by reading, and the brief's own *Falsifiability* admits that criterion 6 is RED/GREEN only by grep on `:224`. Acceptable for docs, but the human should confirm that "configured paperless instance" is defined somewhere a reviewer can check: `pipeline/paperless.py` config, or ch.5:586 ("that opens a network connection"). Otherwise criterion 6 is close to vibes.
- [ ] **"Every GnuCash term goes" (criterion 7) conflicts with the bullets the scope keeps verbatim.** The scope keeps the linkage-backtest bullet `:76-91` "as it stands", and `:81` says "nothing to the book, staging or paperless". "The book" is the GnuCash-era term that criterion 4 removes from the *Trusted* list ("not 'the book'"). The criterion 2 grep doesn't catch "book", so the gate stays green either way, and Check has to guess which instruction wins. Revise: either allow `:81` to say "the ledger", alongside the `:75` "applier" exception, or state that "book" in kept bullets is tolerated.
- [ ] T5 Judgment — Confirm prior-art coverage for both affected paths — the brief records the threat-model file’s merged history and no competing work, but the supplied one-commit snapshot has no remote or PR refs to corroborate merged and closed/rejected work or show a merged-history check for `SECURITY.md` (`brief.md:89`).
- [ ] Low (rubric gap; the brief made it). Lines `.oss-scanner/threat_model.md:298-428` (*What must hold*) and `:555-594` (severity).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide at sign-off whether the independently reproduced documentation red→green, source review and frozen CI are sufficient for this docs-only slice. All 14 remaining hits are allowed and the no-AI sentence matches in both files, but the behavioral gate ran no bundle test and exited 77 (`.oss-scanner/threat_model.md:369–371`, `SECURITY.md:42–45`, `gate-logs/C4-verify.log:7–10`).; C5 Causal adequacy — Correct the rewritten acceptance and severity rules before they grade later work. They could approve incomplete admission or ambiguous matches, omit approved currency, or demand rollback over a newer user save (`.oss-scanner/threat_model.md:88–109`, `.oss-scanner/threat_model.md:292–294`, `.oss-scanner/threat_model.md:318–336`, `.oss-scanner/threat_model.md:511–512`).; **`.oss-scanner/threat_model.md:487-491` makes a false claim about the gate.** It says "`nox -s gate` runs everything … with no Docker image."; **A refusal that changes a ledger file is graded only Medium, and the version and batch gates have no must-hold rule.**; **`.oss-scanner/threat_model.md:422-424` states something false about the tree.** It says the leftovers "change when the ledger package is built (… the linter's ban gains `ofxstatement` and the rule confining `beancount` to the ledger package)".; **A GnuCash-era term remains at `.oss-scanner/threat_model.md:270`.** Model output "may name … a placeholder account".. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
