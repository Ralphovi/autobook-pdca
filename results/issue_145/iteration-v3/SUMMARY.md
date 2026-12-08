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

Review of issue #145 — align Autobook’s reviewer-facing threat model with Beancount proposal 0005 and document the paperless exception to no-AI mode.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable docs-only change and settles the no-AI policy without adding a setting or reopening unrelated design decisions (`brief.md:21`, `brief.md:59`, `brief.md:69`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced 41 legacy-term hits and showed that neither file stated the agreed invariant (target HEAD `.oss-scanner/threat_model.md:26`, `.oss-scanner/threat_model.md:224`). |
| C3 Change | PASS | The restored patch exactly matches the bundle and stays within the threat-model rewrite and the no-AI passage in SECURITY.md (`.oss-scanner/threat_model.md:5`, `SECURITY.md:42`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the reproduced documentation red→green, local docs checks and frozen CI are sufficient for sign-off — the behavioral verifier ran no test and exited 77 (`.oss-scanner/threat_model.md:429`, `SECURITY.md:42`, `gate-logs/C4-verify.log:7`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Correct the overlap, chosen-match and writer rules before using this as the grading reference — otherwise a later review could accept incomplete admission checks, stale match approval or weaker ledger access controls, or demand an unsafe restore (`.oss-scanner/threat_model.md:121`, `.oss-scanner/threat_model.md:367`, `.oss-scanner/threat_model.md:354`, `.oss-scanner/threat_model.md:426`). |
| T1 Structure | PASS | The reviewer can still locate the original eight sections and distinguish the built pipeline and ledger parts from planned behavior (`.oss-scanner/threat_model.md:16`, `.oss-scanner/threat_model.md:47`, `.oss-scanner/threat_model.md:203`, `.oss-scanner/threat_model.md:565`). |
| T2 Shape | PASS | The reporting-policy edit is accompanied by a threat-model update and both state the same no-AI boundary (`SECURITY.md:42`, `.oss-scanner/threat_model.md:429`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Only Markdown changed. The frozen testenv gate confirmed there was no dependency, test module or testenv change to collect (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred the substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art for both changed paths against merged and closed/rejected work — Plan records a path-based check and #140, but the supplied target has only a synthetic base commit, no remote and no PR history (`brief.md:89`, `.oss-scanner/threat_model.md:187`, `SECURITY.md:42`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the corrected summary is specific enough to grade upcoming admission and writer patches without treating planned controls as already shipped (`.oss-scanner/threat_model.md:15`, `.oss-scanner/threat_model.md:78`, `.oss-scanner/threat_model.md:219`). |

## Builder-fixable findings

- **Admission misses overlap in currencies only present on individual lines.** The rule at `.oss-scanner/threat_model.md:121` only covers currencies both statements carry. Two overlapping EUR statements can each contain a CHF line without carrying CHF. With synthesised IDs the incoming statement must be rejected, even if the EUR lines agree, because the two CHF lines cannot be safely disambiguated. If one statement carries CHF, it must contain the other statement’s observed CHF lines over the shared days. Carry these checks into the summary so agreement in the statement currencies does not suffice (`docs/design/proposals/draft/0005-beancount-ledger.md:763`).
- **The balance summary can penalize legitimate admission.** `.oss-scanner/threat_model.md:107` limits “not possible” to printed-period sources, but the first statement in a periodless chain is also recorded as not possible for lack of a predecessor. The High item at `.oss-scanner/threat_model.md:593` also treats any gap as a defect. The design distinguishes the rejectable missing-predecessor gap from a gap further back or after the covered period that only defers the balance check and assertion. State the distinction in both places (`docs/design/proposals/draft/0005-beancount-ledger.md:521`, `docs/design/proposals/draft/0005-beancount-ledger.md:537`, `docs/design/proposals/draft/0005-beancount-ledger.md:645`).
- **A chosen match must still be what the user saw.** `.oss-scanner/threat_model.md:367` requires the recorded identity and match predicate to survive, but not the reviewed fingerprint. An Autobook entry can keep its ID, date and source movement while its destination changes. Treating that as a valid chosen match would accept a different booking than the one the user approved. Require the reviewed fingerprint as well (`docs/design/proposals/draft/0005-beancount-ledger.md:1325`).
- **Keeping the mode alone does not preserve ledger access.** `.oss-scanner/threat_model.md:426` and `.oss-scanner/threat_model.md:601` describe only mode preservation. A replacement can keep mode `0640` while changing the group allowed to read it. An inherited ACL on the scratch inode can also grant access without changing the displayed mode. Require matching owner and group and refusal on ACLs or extended attributes on either file, as specified for the exchange (`docs/design/architecture/14-threat-model.md:87`, `docs/design/proposals/draft/0005-beancount-ledger.md:1974`).
- **Recovery is not always validate-or-restore.** `.oss-scanner/threat_model.md:354` should distinguish a recoverable uncommitted write from a conflict or an already committed operation. When the live file matches neither journal hash, recovery must keep the file and journal and report the conflict, not restore over a newer user save. When staging committed before the crash, recovery only cleans up the journal and must not validate or roll back again (`docs/design/proposals/draft/0005-beancount-ledger.md:2009`, `docs/design/proposals/draft/0005-beancount-ledger.md:2068`).

## Evidence and limits

- The post-fix scan found 14 hits, all in the allowed categories: superseded proposal 0001, conversion and import rules, driver converters, or historical leftovers. The exact no-AI sentence was absent in both base files and present in both restored files. I traced the production client construction to the linkage command’s `--paperless-url`, and the client’s request to a GET on that configured origin (`.oss-scanner/threat_model.md:11`, `.oss-scanner/threat_model.md:408`, `.oss-scanner/threat_model.md:469`, `.oss-scanner/threat_model.md:478`, `.oss-scanner/threat_model.md:563`, `.oss-scanner/threat_model.md:610`, `src/autobook/pipeline/trial.py:701`, `src/autobook/pipeline/trial.py:878`, `src/autobook/pipeline/paperless.py:600`). The diff adds no capability probe or runtime guard.
- The independent `nox -s typos docs` rerun passed, including six checker tests, 154 relative links with none broken, and seven ADRs with no index problems. The focused matcher and import-boundary rerun passed 45 tests. Local paperless loopback tests were blocked by socket permissions, and the backtest and linkage tests could not collect without scikit-learn. These are reviewer-host limits, not patch failures. Frozen CI actually ran the affected suites and reported 746 passing tests, one skipped legacy GnuCash test and 15 deselected. It did not run live paperless, which this docs-only bundle does not require (`tests/test_paperless.py:115`, `src/autobook/pipeline/classifier.py:30`, `gate-logs/C4-ci.log:35`, `gate-logs/C4-ci.log:51`, `gate-logs/C4-ci.log:70`, `gate-logs/C4-ci.log:83`).
- `git log --all -- .oss-scanner/threat_model.md SECURITY.md` returned only the synthetic base (`f7be78e`). This confirms the local history limit, not the absence of prior work. The patch itself restored cleanly and matches `patch.diff` byte for byte.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 145 / threat-model-onto-0005 (iteration 3)

## Evidence: I tried to refute it and could not

- **Criterion 2 grep reproduced.** `git show HEAD:.oss-scanner/threat_model.md` returns 41 hits; the patched file returns 11. Each remaining hit is an allowed category:
  - `.oss-scanner/threat_model.md:11` is (d).
  - `:408-410` and `:610-611` are (b), with the B1 export-half exception carried.
  - `:469-470` is (c) plus (a).
  - `:478-491` and `:563` are (e).
  
  Other GnuCash-era terms the grep does not cover (`book`, `GUID`, `num`, `reconcil`, `placeholder`) appear only as package paths (`book/`) or inside the (e) leftover passage (`:52`, the `staging.py` docstring). The red→green is real and not tautological.
- **Code claims match the source.** I checked the file's statements about the code and found no false claim:
  - `paperless.py:13-14`, `:326` (`_origin`) and `:419` (`PaperlessClient`); `trial.py:701` and `:878` (the only `PaperlessClient(` call site in `src/`).
  - `pyproject.toml:87-94` (the ruff bans) and `tests/test_import_boundary.py`.
  - `tests/book/synthetic_book.py:10-11` (`noqa: TID251`).
  - The reader's guards: uncached `_load`, encrypted-file refusal, `insert_pythonpath`, `_LOADING` lock (`book/reader.py:9-33`, `:245`).
  - `book/identity.py:7-15`.
  - The kNN gates and their range errors (`classifier.py:327-334`, `:433-435`).
  - The 7 pipeline modules named as stubs are 18-line `NotImplementedError` stubs.
  - `trial.py:22-23` (report contents) and `:796-809` (written beside `--out` and moved over it).
- **Gates.** C4-ci is green (`gate-logs/C4-ci.log`: 0 broken links, ADR index clean). C4-verify exits 77 by design for a docs-only patch (brief *Falsifiability*). That is not a refutation; the harness already lifts it to §6.

## Refutations (rules that would mis-grade a later patch)

- NEEDS-HUMAN [impl] — **A refusal after a journal recovery is graded High, but proposal 0005 orders recovery before the version gate.**
  - What the file says: `.oss-scanner/threat_model.md:396-401` states "A refusal leaves every ledger file byte-identical" for the batch gate, the version gate and an unwritable ledger. `:596-598` rates it **High** when "a refusal (the batch gate, the version gate, an unwritable ledger) changes a ledger file". The only recovery exception, `:439-443` and `:623-626`, is pinned to refusing the review file with **exit 5**.
  - What 0005 says: `docs/design/proposals/draft/0005-beancount-ledger.md:1490-1496` has `apply` take the lock, then recover any journal, and only then check the version gate (exit 3). `:2549-2557` says "a recovery that ran stands". The exit-3 row (`:277`) and 0005 §17 (`:2810-2812`) say a refusal writes nothing **of its own**.
  - Concrete failing case: an `apply` crashes after the exchange and leaves a journal. The user then changes a rule, so the version tuple changes. `apply --from old-review` recovers by restoring the owned file's previous content through the exchange back, then refuses with exit 3. The owned file has changed during a version-gate refusal. This file grades that High, although it is design-conformant.
  - Fix: write the exception as "a journal recovery `apply` completed before any later refusal (exit 3, 4 or 5) stands and is reported", in all three places.
- NEEDS-HUMAN [impl] — **Admission rejection reasons from 0005 §5 are missing, and a GnuCash-era Medium survives that contradicts them.**
  - What the file says: the rejection list at `.oss-scanner/threat_model.md:84-87` omits several 0005 §5 rejections:
    - a cash statement holding a correction or reversal record (0005 `:463`, `:3671-3672`; the file only treats a correction record as hold-raising, `:125`);
    - "bank ID missing" on a bank-supplied source (0005 `:740-742`);
    - "duplicate bank ID in the statement" (0005 `:742-744`);
    - "conflicting line for a known bank ID" (0005 `:745-751`);
    - "period missing" and intraday cutoffs (0005 `:497-501`).
    
    AGENTS.md's hard rule *A statement is admitted whole or not at all* lists the bank-ID and correction cases.
  - Meanwhile the patch keeps the old **Medium** "a FITID collision drops a real transaction without a warning" (`:629`; pre-patch `:341`), even though it rewrote untrusted item 3 at `:268-270` around it.
  - Concrete failing case: a #30 admission patch drops the second of two lines that share a bank-supplied FITID and logs a warning. Under 0005 it should reject the whole statement ("duplicate bank ID in the statement"). Graded against this file, no must-hold bullet is broken and the severity is at most Medium. AGENTS.md's rubric (*Admission*: a statement "repaired" instead of rejected) makes it at least High.
  - Fix: add these reasons to `:84-87`. Replace the Medium with a High item for a duplicate or conflicting bank ID, a missing bank ID, or a correction record that is staged or dropped instead of rejecting the statement.
- NEEDS-HUMAN [impl] — **The Critical severity bullet drops the `autobook init` header exception that "What must hold" carries.**
  - What the file says: `.oss-scanner/threat_model.md:320-323` allows the owned file's header, which `autobook init` writes: the five root-name `option` lines and the store UUID comment (0005 `:233`, `:2305`; AGENTS.md *Write only to the owned file*). The Critical item at `:576-577` rates "Autobook writes a directive other than a transaction" with no exception.
  - Concrete failing case: the build-step-8 writer patch implements `init` (0005 `:2711`) and writes `option "name_assets" "…"` into the new owned file. A reviewer grading against the severity list rates that Critical.
  - Fix: add "(beyond the header `autobook init` writes when it creates the owned file)".
- NEEDS-HUMAN [human] — **Read alone, the mandated no-AI wording forbids the model backend in AI mode.**
  - What the file says: `.oss-scanner/threat_model.md:429-431` and `SECURITY.md:42-46` say: "The only network connection Autobook opens is to the configured paperless-ngx instance … and it opens none when no paperless instance is configured." Nothing in that sentence ties it to no-AI mode.
  - Where it contradicts the design: the file's own *Model adapter* bullet (`:224-229`) has a model backend that is "local by default", which is an HTTP endpoint. Only the High item at `:608-609` adds "in no-AI mode".
  - Concrete mis-grade: the model-adapter patch connects to a configured Ollama at `http://localhost:11434` while AI mode is on. A reviewer reading the must-hold sentence literally can flag it.
  - Why [human]: the human dictated this wording word for word (brief criterion 6, option a), so changing or scoping it is their decision. The cheap fix leaves the sentence as dictated and adds "Both sentences describe no-AI mode" to the definitions at `:432-438`.

## Note (no action required)

- Low, and plausibly covered by `:632` (a misconfiguration the user made). The claim that Autobook "opens none when no paperless instance is configured" (`:431`) does not hold for in-process Beancount plugins. The reader runs the plugins the user's main file names inside Autobook's process (`src/autobook/book/reader.py:36-37`), so a plugin that does network I/O opens a connection in no-AI mode. The file treats plugins as untrusted input (item 4, `:271-277`), but does not say they are outside the no-AI statement. One clause in the definitions at `:432-438` would close this. It is not raised as a §6 item, to avoid a rebuild for wording alone.

## Verdict

The mechanical evidence holds: the grep red→green, the code citations and the gate. Four of the rewritten grading rules would mis-grade a later patch that conforms to the design, or let a non-conforming one through. Three are wording fixes the builder can make; the fourth needs the human's call on the dictated no-AI wording.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: issue 145 / threat-model-onto-0005

**Attacker-reachable inputs this diff touches: none.** The patch changes only `.oss-scanner/threat_model.md` and `SECURITY.md:42-46`. It changes no code path, so no OFX file, memo, review file, paperless response, model output or rule pack reaches any changed line. It does rewrite the rubric that every later `security-review` uses for grading. So I also checked whether the rewrite weakens any property or misstates code a future grade will depend on.

## What I checked (no finding)

- **The no-AI invariant matches the code.** I checked `.oss-scanner/threat_model.md:429-438` and `:608-609`, plus `SECURITY.md:42-46`. The only module in `src/` that imports a network library is `src/autobook/pipeline/paperless.py`. Its docstring at `paperless.py:10-15` says it connects only to the configured scheme, host and port, with no redirects and no proxy variables. `_origin` is at `paperless.py:326`. `PaperlessClient` is at `paperless.py:419` (the class line, not `__init__`; close enough to find). Its only caller is the linkage backtest, which builds it from `--paperless-url` (`trial.py:701`, `:878`). With no paperless URL configured, no connection opens, so the new statement holds for the code as built. The High item "no-AI mode makes a network connection" is now narrower: a connection to the configured paperless instance is allowed. That narrowing moves a trust boundary, but the brief records the human's decision at Plan (option *a*), so I don't raise it as a finding. `SECURITY.md` and the threat model state the no-AI rule in the same words.
- **The import-boundary text matches the tree.** `.oss-scanner/threat_model.md:408-412` and `:490-493` carry the B1 export-half `gnucash` exception (`AGENTS.md`, *ledger-package boundary*). They cite `pyproject.toml:87-94` (the ruff bans on `gnucash` and `ofxstatement`, confirmed) and `tests/book/synthetic_book.py:10-11` (the `noqa: TID251` waivers, confirmed). Removing these bans is still graded a finding, so this protection is not weakened.
- **The severity scale is not weakened** compared with `AGENTS.md`'s hard rules and the review rubric:
  - Critical still covers an unapproved or altered entry, a write outside the owned file, a non-transaction directive, and personal data leaving the machine. It now also covers a token off the allowlist and a line taken from anything but the OFX file (`:570-581`).
  - A refusal that changes a ledger file is High (`:596-598`). Only staging-side extras are Medium (`:623-626`).
  - The journal-recovery exception matches `AGENTS.md`'s *Preflight before decisions*. It is limited to rows approved for the interrupted batch (`:308-310`), so it does not open a path to an unapproved booking.
- **Privacy and process rules:**
  - Redaction at the adapter, account indices for a remote backend, and the staging limits on paperless data are all kept (`:413-422`).
  - "Starts no program but `secret-tool lookup`" is now High, with `gpg` named (`:612-613`). That is stricter than before.
- **The GnuCash-era leftovers are marked "historical, do not extend".** `:478-489` names all six `book/` stubs and the `staging.py` docstring. A future patch that extends one on its old terms is flagged, which closes the earlier mis-grade risk.
- **Test coverage:** this is a docs-only patch, so no attacker-reachable test is expected. C4-verify is UNVERIFIABLE (exit 77) by design. C4-ci passed (`gate-logs/C4-ci.log`: typos and docs succeeded).

No security finding: no changed line sits on a path an attacker can reach, and the rewritten rubric does not loosen any property `AGENTS.md` requires, apart from the no-AI change the human decided at Plan.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether the reproduced documentation red→green, local docs checks and frozen CI are sufficient for sign-off — the behavioral verifier ran no test and exited 77 (`.oss-scanner/threat_model.md:429`, `SECURITY.md:42`, `gate-logs/C4-verify.log:7`).
- [ ] C5 Causal adequacy — Correct the overlap, chosen-match and writer rules before using this as the grading reference — otherwise a later review could accept incomplete admission checks, stale match approval or weaker ledger access controls, or demand an unsafe restore (`.oss-scanner/threat_model.md:121`, `.oss-scanner/threat_model.md:367`, `.oss-scanner/threat_model.md:354`, `.oss-scanner/threat_model.md:426`).
- [ ] T5 Judgment — Confirm prior art for both changed paths against merged and closed/rejected work — Plan records a path-based check and #140, but the supplied target has only a synthetic base commit, no remote and no PR history (`brief.md:89`, `.oss-scanner/threat_model.md:187`, `SECURITY.md:42`).
- [ ] Validation — fitness-to-purpose — Decide whether the corrected summary is specific enough to grade upcoming admission and writer patches without treating planned controls as already shipped (`.oss-scanner/threat_model.md:15`, `.oss-scanner/threat_model.md:78`, `.oss-scanner/threat_model.md:219`).
- [ ] **A refusal after a journal recovery is graded High, but proposal 0005 orders recovery before the version gate.**
- [ ] **Admission rejection reasons from 0005 §5 are missing, and a GnuCash-era Medium survives that contradicts them.**
- [ ] **The Critical severity bullet drops the `autobook init` header exception that "What must hold" carries.**
- [ ] **Read alone, the mandated no-AI wording forbids the model backend in AI mode.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md SECURITY.md)
- [ ] **Criterion 2 leaves no allowed category for GnuCash-era code that is still in the tree. Combined with the "describes the code as built" rule, criteria 2 and 3 contradict each other.** AGENTS.md:15-19 says "parts of the tree still date from the GnuCash design: the stubs under `src/autobook/book/`, the tests under `tests/book/`, the test environment's `book` image, the `applier` nox session, and the linter's ban on `gnucash`". The stubs `book/applier.py`, `book/session.py` and `book/exporter.py` are on `origin/main`. `book/applier.py:8` says "Book-process module. It does not import `gnucash` yet". ch.5 `05-building-block-view.md:30,33` names `session`, `exporter` and `applier` as historical stubs. The brief's own invariant (`:69`) says that where the design and the code differ, the file "describes the code". Yet criterion 2 (a)–(d) gives Do nowhere to put "the `book/` stubs are GnuCash-era leftovers named `applier`/`exporter`/`session`; do not extend". Do must either break the "applier" grep or leave the leftovers out. Leaving them out means a security reviewer who sees a patch touching `book/applier.py` gets no guidance. Revise: add a category (e) for leftovers in AGENTS.md:15-19 / ch.5:30-33, stated as "historical, do not extend". Or say explicitly that the stubs go unmentioned.
- [ ] **Criterion 2(b) misstates the import rule it mandates.** The brief requires the wording "nothing imports `ofxstatement` or `gnucash`; only the ledger package imports `beancount`". AGENTS.md:121-122 says "**Nothing imports `gnucash`**, except the export half of the one-off conversion tool". The review rubric at AGENTS.md:681-682 flags "`ofxstatement` or `gnucash` imported anywhere but the conversion's export half". The criterion's wording follows `src/autobook/__init__.py:7-8` instead. A threat model graded against (b) would mark the B1 conversion's legitimate `gnucash` import as a finding. Revise (b) to carry AGENTS.md's exception, and tie it to (a).
- [ ] **SECURITY.md is cited as a source but is itself stale, and the brief rewrites only `:42-43`.** Brief `:69` lists "SECURITY.md scope" among the sources of truth, and criterion 1 has the threat model link to SECURITY.md "for reporting". But SECURITY.md:73-77 (*In scope*) still lists "the book process (exporter and applier) … the launcher wrapper … statement admission (checksum verification, temporary files) … stamping". Line 3 says "currently a design with no implementation", line 16 says "write under a live GnuCash session", and lines 79-80 put GnuCash itself out of scope. After this patch the two files the brief says must "agree" (criterion 6) will disagree on scope. The threat model will also link readers to a scope section that describes the design it just retired. The brief doesn't need to fix all of SECURITY.md, which would be a second change. It does need to (i) drop "SECURITY.md scope" as a source for the rewrite, and (ii) name the stale SECURITY.md scope as a known follow-up, under *out of scope* with an issue to open. Otherwise Check can't tell whether leaving it was intentional.
- [ ] **The no-AI rewording (criterion 6) covers only two files, but the repo states the invariant in more places.** README.md:73-74 says "Running with **no LLM at all** is a first-class configuration". `01-introduction-and-goals.md:130` and `04-solution-strategy.md:46` call no-AI mode first-class. None of these claims "no network" literally, so this is not a contradiction today. But the brief's out-of-scope line "adding a no-AI setting to code. No such setting exists yet" means the new invariant constrains a mode that has no definition anywhere. The criterion 6 sentence "opens none when no paperless instance is configured" is checkable only by reading, and the brief's own *Falsifiability* admits that criterion 6 is RED/GREEN only by grep on `:224`. Acceptable for docs, but the human should confirm that "configured paperless instance" is defined somewhere a reviewer can check: `pipeline/paperless.py` config, or ch.5:586 ("that opens a network connection"). Otherwise criterion 6 is close to vibes.
- [ ] **"Every GnuCash term goes" (criterion 7) conflicts with the bullets the scope keeps verbatim.** The scope keeps the linkage-backtest bullet `:76-91` "as it stands", and `:81` says "nothing to the book, staging or paperless". "The book" is the GnuCash-era term that criterion 4 removes from the *Trusted* list ("not 'the book'"). The criterion 2 grep doesn't catch "book", so the gate stays green either way, and Check has to guess which instruction wins. Revise: either allow `:81` to say "the ledger", alongside the `:75` "applier" exception, or state that "book" in kept bullets is tolerated.
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] T5 Judgment — Confirm prior-art coverage for both affected paths — the brief records the threat-model file’s merged history and no competing work, but the supplied one-commit snapshot has no remote or PR refs to corroborate merged and closed/rejected work or show a merged-history check for `SECURITY.md` (`brief.md:89`).
- [ ] Low (rubric gap; the brief made it). Lines `.oss-scanner/threat_model.md:298-428` (*What must hold*) and `:555-594` (severity).
- [ ] T5 Judgment — Confirm prior-art coverage for both changed paths before relying on it to rule out duplicate or rejected work. Plan records the threat-model history and says no PR was closed unmerged, but has no merged-history result for SECURITY.md, and the one-commit local target cannot verify either path’s remote history (`brief.md:89`).
- [ ] **The mandated no-AI sentence has a second sentence that no condition limits.** `.oss-scanner/threat_model.md:369-371` and `SECURITY.md:42-46` say "The only network connection Autobook opens is to the configured paperless-ngx instance". Nothing in the sentence limits it to no-AI mode.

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
- Iteration delta (if iterating): Rejected at sign-off: the rewritten threat model is the grading rubric, and five rules in it would mis-grade design-conformant or non-conforming patches. Keep the rewrite; repair these against 0005 / ch.14 / AGENTS.md: 1. Journal recovery vs. later refusal: 0005 :1490-1496, :2549-2557 run recovery before the version gate. Write the exception as "a journal recovery `apply` completed before any later refusal (exit 3, 4 or 5) stands and is reported", in all three places (threat_model.md ~:396-401, :596-598, :439-443/:623-626), not only for exit 5. 2. Admission reject reasons (0005 §5): add a correction/reversal record in a cash statement (:463), bank ID missing (:740-742), duplicate bank ID in the statement (:742-744), conflicting line for a known bank ID (:745-751), period missing / intraday cutoff (:497-501) to the list at ~:84-87. Replace the GnuCash-era Medium "a FITID collision drops a real transaction without a warning" (~:629) with a High for a duplicate/conflicting/missing bank ID or correction record that is staged or dropped instead of rejecting the statement. 3. Critical "writes a directive other than a transaction" (~:576-577): add "(beyond the header `autobook init` writes when it creates the owned file)", matching What-must-hold ~:320-323 (0005 :233, :2305). 4. No-AI wording: keep the human's dictated sentence verbatim (criterion 6) in both threat_model.md and SECURITY.md, and add to the definitions that both sentences describe no-AI mode, so a configured model backend in AI mode is not a finding. 5. Reviewer C5 rules: (a) overlap must also cover currencies present only on individual lines, not just statement currencies (0005 :763); (b) distinguish the first statement of a periodless chain / rejectable missing-predecessor gap from a gap that only defers the balance check (0005 :521, :537, :645), at ~:107 and the High at ~:593; (c) a chosen match must still match the reviewed fingerprint, not only identity and predicate (0005 :1325), ~:367; (d) the exchange must preserve owner and group and refuse ACLs/xattrs on either file, not just mode (ch.14 :87, 0005 :1974), ~:426 and ~:601; (e) recovery distinguishes uncommitted write (validate-or-restore), conflict (live file matches neither journal hash: keep file and journal, report) and already-committed (journal cleanup only) (0005 :2009, :2068), ~:354.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
