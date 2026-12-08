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

Review of #145, which moves Autobook’s reviewer-facing threat model from the superseded GnuCash design to proposal 0005 and documents the approved paperless exception in no-AI mode.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a bounded documentation fix with a reproducible stale-term check and an explicit no-AI decision, without requiring the unbuilt no-AI setting (`brief.md:22`, `brief.md:59`, `brief.md:69`, `brief.md:81`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the prescribed scan found 41 hits and the old text forbade the paperless connection the current client makes (`HEAD:.oss-scanner/threat_model.md:224`, `src/autobook/pipeline/paperless.py:608`). |
| C3 Change | PASS | The change stays within the approved review surface and the narrow no-AI policy edit. It distinguishes designed controls from current runtime behavior (`.oss-scanner/threat_model.md:14`, `.oss-scanner/threat_model.md:537`, `SECURITY.md:42`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide at sign-off whether the independently reproduced documentation red→green and frozen CI are sufficient for this slice. The scan fell from 41 to 14 allowed hits and both policies match, but the behavioral gate exited 77 by design because there is no bundle test (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:99`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Correct the admission and exchange acceptance rules before this text grades later work. It leaves room to reject distinct statements sharing an original, anchor balances outside proven coverage, or exchange against a stale include set (`.oss-scanner/threat_model.md:89`, `.oss-scanner/threat_model.md:131`, `.oss-scanner/threat_model.md:384`). |
| T1 Structure | PASS | The existing section structure and split between the grading summary and design-level model remain intact, so reviewers can still locate both the rule and its source (`.oss-scanner/threat_model.md:14`, `.oss-scanner/threat_model.md:352`, `.oss-scanner/threat_model.md:555`). |
| T2 Shape | PASS | The security policy and its grading model move together, so the approved paperless exception is visible in both places. The path-touch check passed and the local diff confirms both paths changed (`gate-logs/T2-threat-model.log:10`, `.oss-scanner/threat_model.md:533`, `SECURITY.md:42`). |
| T3 Runtime | N/A | Only Markdown changed. This review does not certify a new runtime setting or behavior (`.oss-scanner/threat_model.md:537`, `gate-logs/C4-verify.log:10`). |
| T4 Contribution | N/A | The PR description is absent by design at Check. The contribution gate reruns at publish, when it can audit the drafted artifacts (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by both changed paths before publishing. The brief records a path-based check for the threat model and reports no closed-unmerged PRs, but the disposable target has one synthetic commit and no remote, so merged and rejected work for both paths could not be independently confirmed (`brief.md:89`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the corrected document is fit to grade #30 and later reviews, especially whether it gives reviewers enough detail to distinguish design-conformant admission and recovery from silent ledger corruption (`brief.md:75`, `.oss-scanner/threat_model.md:555`). |

### C5 findings

- Define the original-checksum guard consistently by source, statement-header `CURDEF`, and a **different** OFX checksum. The rejection list states the checksum trigger without those qualifiers, and the later explanation says only “currency.” One PDF can contain separate EUR and GBP statements for the same source. A valid GBP section must not be rejected just because the EUR section with the same original hash was admitted. Identical admitted OFX is a skip, not a rejection. (`.oss-scanner/threat_model.md:89`, `.oss-scanner/threat_model.md:175`, `docs/design/proposals/draft/0005-beancount-ledger.md:426`, `docs/design/proposals/draft/0005-beancount-ledger.md:451`.)
- Require the opening anchor’s statement to cover its own balance as-of day. A closing balance dated after its own statement period cannot anchor a later statement, even if it is the latest dated balance before the incoming period. Otherwise a future implementation can discard part of the interval it is meant to reconcile. The check must also use the incoming file’s own lines on days it covers and use admitted lines only on other covered days, so a prior export cannot supply an omission in a new one. (`.oss-scanner/threat_model.md:131`, `docs/design/proposals/draft/0005-beancount-ledger.md:504`.)
- Require the final comparison to include the resolved include set and to run again after the journal and scratch file are durable. A new file matching an existing include glob changes the ledger without changing the bytes of any originally hashed file. Also state that an exchange back is checked, so a second intervening save produces a reported conflict with every version preserved instead of an unconditional reversal. (`.oss-scanner/threat_model.md:384`, `AGENTS.md:176`, `AGENTS.md:195`, `docs/design/proposals/draft/0005-beancount-ledger.md:1558`.)

### Evidence and limits

- The target’s working diff matched the supplied patch. After stash and pop, the patch ID was unchanged and `git diff --check` passed. The 14 remaining hits are restricted to the superseded design, one-off conversion and import boundary, external converters, and historical leftovers. The exact no-AI wording was absent on the stashed baseline and present in both patched files after normalizing line wraps. The current client uses the configured origin, and the linkage command supplies that URL (`src/autobook/pipeline/paperless.py:588`, `src/autobook/pipeline/paperless.py:608`, `src/autobook/pipeline/trial.py:878`).
- Local spelling, docs lint, the six docs tests, relative links and ADR index passed. Full local `nox -s gate` could not install dependencies because the review host could not resolve PyPI. The targeted Paperless rerun also hit the host’s loopback socket restriction, and linkage collection lacked scikit-learn. These are host caveats, not patch failures. Frozen CI records 746 passing tests, one GnuCash-era skip and 15 deselections. It does not record live Paperless or a behavioral test of this documentation patch (`gate-logs/C4-ci.log:35`, `gate-logs/C4-ci.log:68`, `gate-logs/C4-ci.log:100`). The collect gate had nothing new to exercise because no dependency, test or test-environment file changed (`gate-logs/C4-testenv-collect.log:10`).
- No capability-probe or symptom-guard trigger applies to this documentation-only patch. Leave the unrelated stale `SECURITY.md` scope for the follow-up already called out in the brief, and carry the `Refs #140` overlap into the PR draft (`SECURITY.md:76`, `brief.md:82`, `brief.md:89`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 145 / threat-model-onto-0005 (iteration 4)

I tried to refute the evidence, the five sign-off repairs and the factual claims about the code. The patch stands up well. One finding should go back to Do, and two are notes.

## Evidence

- **The docs red→green reproduces.** I ran criterion 2's grep on `target/.oss-scanner/threat_model.md`:
  - on the base commit (`git show HEAD:`, base `80f10c1`) it returns 41 lines;
  - on the patched file it returns 14 (`:11`, `:501-503`, `:579-580`, `:588`, `:590`, `:592`, `:594`, `:601`, `:675`, `:748-749`).
  - Each remaining hit falls under one of the allowed categories, (a) to (e).
  - The dictated no-AI sentence appears verbatim at `.oss-scanner/threat_model.md:533-535` and `SECURITY.md:42-45`.
  - The kept paperless, bill-matcher and linkage bullets differ from the base only in the two allowed edits: "applier" became "writer" at `:198`, and "the book" became "the ledger" at `:214`.
- **C4-verify exited 77, and that does not refute the fix.** The log (`gate-logs/C4-verify.log:10`) says the patch ships no test. The brief predicted this for a docs-only slice, and C4-ci is green (`gate-logs/C4-ci.log`). The human clears this at sign-off as planned.
- **The code citations are correct.** I checked each against the target:
  - `paperless.py:13-14`, `_origin` at `:326`, `PaperlessClient` at `:419`;
  - `trial.py:701` and `:878`, `pyproject.toml:87-94`, `tests/book/synthetic_book.py:10-11`;
  - the import-boundary test's scope;
  - the stub inventory under `pipeline/` and `book/`;
  - `staging.py:5-7`;
  - the reader's guards (`reader.py:344-378`);
  - the gate's marker exclusion (`noxfile.py:93`).

## Refutation attempts

- NEEDS-HUMAN [impl] — **Beancount plugins are listed as attacker-controlled, but nothing in the file answers them or scopes them out.**
  - `.oss-scanner/threat_model.md:322-328` lists "a Beancount plugin can change entries at load" under *Treat all of the following as attacker-controlled*. It then says the reader's guards "answer the last three" and compare-before-replace answers "the first". The plugin item, second of five, gets no answer.
  - The built reader runs the plugins the main file names, in-process, by design (`src/autobook/book/reader.py:37-38`). Chapter 14 treats them as the user's trusted configuration (`docs/design/architecture/14-threat-model.md:52-55`) and answers an entry-rewriting plugin with the read-back roll-back (`14-threat-model.md:97`).
  - Concrete mis-grade: take a future reader or writer patch on a ledger whose main file names a plugin that calls `subprocess` or opens a socket at load. Graded against this file, that is High twice:
    - `:750-751`: "starts a program … a program a ledger load would run";
    - `:746-747`: "a connection is made to any host other than the configured paperless instance".
  - Yet the code does this by design, and chapter 14 accepts it.
  - Fix: add the missing answer to `:326-328`. A plugin the main file names is the user's own configuration, run by design (`reader.py:37-38`; ch.14 §14.2). One that rewrites entries is caught by the read-back (ch.14 `:97`). Then state whether the High items at `:746-751` count what a user's own plugin does. If the builder cannot settle that from ch.14 alone, it becomes a human question about the scope of the no-AI statement.
- Note (no rebuild needed): **the recovery exception names `apply` only, though this file says `undo` recovers too.**
  - `:406` says "`apply` and `undo` recover a journal they find". Yet the exceptions at `:488-490`, `:548-551`, `:732-733` and `:763-765` say only "a journal recovery `apply`".
  - Failing case: `autobook undo B2` recovers an interrupted batch B1, which marks rows applied or restores the owned file (proposal 0005 §10.4, `0005-beancount-ledger.md:1998-2007`). It then refuses with exit 4 on a dependent match (§10.5, `:2172-2178`). Read literally, `:762-765` grades that as Medium.
  - The general sentence at `:493-494` ("Recovery is not a refusal … whatever exit code the run ends with") already covers this case. The human also dictated the `apply` wording, and 0005 itself names only `apply` (`:279`, `:2811`). So the risk is small, and I am not routing it back.
- **I tried to refute the five iteration-3 repairs against 0005 and could not.**
  - Item 1: recovery before the version gate, matching `:1998-2007` and `:2549-2557`.
  - Item 2: the admission reject list matches `:463`, `:493-495` and `:739-750`. The old FITID Medium is replaced by the High at `:724-729`.
  - Item 3: the `init` header is excepted at `:688-690`.
  - Item 4: the dictated sentence appears verbatim, and the definitions say it describes no-AI mode (`:543-546`, `SECURITY.md:45-48`).
  - Item 5(a)-(e) all match 0005:
    - observed currencies: `:167-171` against 0005 `:763-772`;
    - gap that rejects vs gap that only defers: `:118-130` and `:719-723` against `:521-545`;
    - review fingerprint: `:447-452`;
    - owner, group, ACL and xattrs: `:519-532` and `:736-738` against `:1974-1989`;
    - the three recovery cases: `:405-431` against `:2009-2070`.
  - The new Medium exemption for a pre-image record (`:765-767`) matches 0005 §10.3 step 5 (`:1701-1706`).
- **I tried "How to exercise it" (`:666-675`) for a false claim and could not find one.** `nox -s test` runs `-m "not applier and not live_paperless"` (`noxfile.py:93`), so the gnucash-importing `tests/book/` modules do not run in `gate`. The claim that `gate` needs no Docker image holds.

Overall: I could not refute the red→green, the grep result, the no-AI wording or the five sign-off repairs. The one finding to route back is the missing answer for plugins (`:322-328`).

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 145 / threat-model-onto-0005

**Attacker-reachable inputs this diff touches: none.** The patch only changes two documents, `.oss-scanner/threat_model.md` and `SECURITY.md:42-48`. No code path that reads an OFX file, the review file, ledger files, paperless responses, model output or rule packs is changed (`patch.diff` has only these two `diff --git` headers). No statement line, memo, review-file edit or crash point can behave differently after this patch.

This file is the rubric every later security review is graded against. So I also checked whether the rewrite **weakens a security property** that a later review would depend on. I found none.

## What I checked (no finding)

- **No-AI / network invariant.** `threat_model.md:533-546` and `SECURITY.md:42-48` both carry the dictated sentence word for word. The code supports the claims they make:
  - `paperless.py` is the only module in `src/` that imports `http.client`, `subprocess` or `urllib`. A grep of `src/` for `subprocess|urllib|http.client|socket|requests|httpx` finds them only there (`src/autobook/pipeline/paperless.py:37-41`).
  - The client connects only to the configured origin (`paperless.py:13-14`, `_origin` `:326`).
  - `PaperlessClient` is at `:419`, and its only construction site is `--paperless-url` in `trial.py:701` / `:878`.
  - The AI-mode clause (`threat_model.md:543-546`) does not let anything more cross to a model backend. It points back to *Nothing personal leaves the machine* (`:506-511`).
  - The High row for no-AI mode (`:746-747`) is now narrower than the old "makes a network connection". The new statement is true of the code; the old one was false. This is the human's Plan decision (option a), so it is not a finding.
- **Privacy and redaction properties are kept.** Nothing may reach a model backend except the token, the amount, the sign and the account indices. Raw memos, IBANs, document content, correspondent names and credentials must still never reach a backend, a pack, a log, a crash report or a fixture (`:506-515`). Each is still graded Critical or High (`:691-693`, `:745`). The paperless token-handling bullet is unchanged in substance (`:62-76`).
- **Dropped item: the review file under `$XDG_RUNTIME_DIR`.** Its replacement is the "Autobook checks the handed-back file (regular, user-owned, no group/other permission or ACL, no symlink)" rule (`:246-249`), and *Known gaps* now lists where the review file is kept as the driver's duty (`:661-662`). This matches AGENTS.md *Documents* ("where the review file lives is the driver's decision"), so the trust boundary is not moved further than the design already moves it.
- **Process-spawn boundary.** "Starts only `secret-tool lookup`" (`:43-45`, High at `:750-751`) matches AGENTS.md and the single `subprocess.run` at `paperless.py:387`.
- **Import boundary.** The ban cited at `:600-603` is real: `pyproject.toml:87-94` bans `gnucash` and `ofxstatement`, and `tests/test_import_boundary.py` exists. The B1 export-half exception is carried (`:501-503`, `:748-749`), so a legitimate conversion import is not graded as a finding.
- **Gates.** C4-ci passed. C4-verify was UNVERIFIABLE (exit 77) because this is a docs-only patch with no test. The brief already gives this to the human at sign-off, and it is not a security finding.

No findings. The patch touches no input that an attacker or an accident can reach. It also does not loosen any confidentiality, approval or ledger-integrity property that later reviews are graded against.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide at sign-off whether the independently reproduced documentation red→green and frozen CI are sufficient for this slice. The scan fell from 41 to 14 allowed hits and both policies match, but the behavioral gate exited 77 by design because there is no bundle test (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:99`).
- [ ] C5 Causal adequacy — Correct the admission and exchange acceptance rules before this text grades later work. It leaves room to reject distinct statements sharing an original, anchor balances outside proven coverage, or exchange against a stale include set (`.oss-scanner/threat_model.md:89`, `.oss-scanner/threat_model.md:131`, `.oss-scanner/threat_model.md:384`).
- [ ] T5 Judgment — Confirm prior art by both changed paths before publishing. The brief records a path-based check for the threat model and reports no closed-unmerged PRs, but the disposable target has one synthetic commit and no remote, so merged and rejected work for both paths could not be independently confirmed (`brief.md:89`).
- [ ] Validation — fitness-to-purpose — Decide whether the corrected document is fit to grade #30 and later reviews, especially whether it gives reviewers enough detail to distinguish design-conformant admission and recovery from silent ledger corruption (`brief.md:75`, `.oss-scanner/threat_model.md:555`).
- [ ] **Beancount plugins are listed as attacker-controlled, but nothing in the file answers them or scopes them out.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md SECURITY.md)
- [ ] **Criterion 2 leaves no allowed category for GnuCash-era code that is still in the tree. Combined with the "describes the code as built" rule, criteria 2 and 3 contradict each other.** AGENTS.md:15-19 says "parts of the tree still date from the GnuCash design: the stubs under `src/autobook/book/`, the tests under `tests/book/`, the test environment's `book` image, the `applier` nox session, and the linter's ban on `gnucash`". The stubs `book/applier.py`, `book/session.py` and `book/exporter.py` are on `origin/main`. `book/applier.py:8` says "Book-process module. It does not import `gnucash` yet". ch.5 `05-building-block-view.md:30,33` names `session`, `exporter` and `applier` as historical stubs. The brief's own invariant (`:69`) says that where the design and the code differ, the file "describes the code". Yet criterion 2 (a)–(d) gives Do nowhere to put "the `book/` stubs are GnuCash-era leftovers named `applier`/`exporter`/`session`; do not extend". Do must either break the "applier" grep or leave the leftovers out. Leaving them out means a security reviewer who sees a patch touching `book/applier.py` gets no guidance. Revise: add a category (e) for leftovers in AGENTS.md:15-19 / ch.5:30-33, stated as "historical, do not extend". Or say explicitly that the stubs go unmentioned.
- [ ] **Criterion 2(b) misstates the import rule it mandates.** The brief requires the wording "nothing imports `ofxstatement` or `gnucash`; only the ledger package imports `beancount`". AGENTS.md:121-122 says "**Nothing imports `gnucash`**, except the export half of the one-off conversion tool". The review rubric at AGENTS.md:681-682 flags "`ofxstatement` or `gnucash` imported anywhere but the conversion's export half". The criterion's wording follows `src/autobook/__init__.py:7-8` instead. A threat model graded against (b) would mark the B1 conversion's legitimate `gnucash` import as a finding. Revise (b) to carry AGENTS.md's exception, and tie it to (a).
- [ ] **SECURITY.md is cited as a source but is itself stale, and the brief rewrites only `:42-43`.** Brief `:69` lists "SECURITY.md scope" among the sources of truth, and criterion 1 has the threat model link to SECURITY.md "for reporting". But SECURITY.md:73-77 (*In scope*) still lists "the book process (exporter and applier) … the launcher wrapper … statement admission (checksum verification, temporary files) … stamping". Line 3 says "currently a design with no implementation", line 16 says "write under a live GnuCash session", and lines 79-80 put GnuCash itself out of scope. After this patch the two files the brief says must "agree" (criterion 6) will disagree on scope. The threat model will also link readers to a scope section that describes the design it just retired. The brief doesn't need to fix all of SECURITY.md, which would be a second change. It does need to (i) drop "SECURITY.md scope" as a source for the rewrite, and (ii) name the stale SECURITY.md scope as a known follow-up, under *out of scope* with an issue to open. Otherwise Check can't tell whether leaving it was intentional.
- [ ] **The no-AI rewording (criterion 6) covers only two files, but the repo states the invariant in more places.** README.md:73-74 says "Running with **no LLM at all** is a first-class configuration". `01-introduction-and-goals.md:130` and `04-solution-strategy.md:46` call no-AI mode first-class. None of these claims "no network" literally, so this is not a contradiction today. But the brief's out-of-scope line "adding a no-AI setting to code. No such setting exists yet" means the new invariant constrains a mode that has no definition anywhere. The criterion 6 sentence "opens none when no paperless instance is configured" is checkable only by reading, and the brief's own *Falsifiability* admits that criterion 6 is RED/GREEN only by grep on `:224`. Acceptable for docs, but the human should confirm that "configured paperless instance" is defined somewhere a reviewer can check: `pipeline/paperless.py` config, or ch.5:586 ("that opens a network connection"). Otherwise criterion 6 is close to vibes.
- [ ] **"Every GnuCash term goes" (criterion 7) conflicts with the bullets the scope keeps verbatim.** The scope keeps the linkage-backtest bullet `:76-91` "as it stands", and `:81` says "nothing to the book, staging or paperless". "The book" is the GnuCash-era term that criterion 4 removes from the *Trusted* list ("not 'the book'"). The criterion 2 grep doesn't catch "book", so the gate stays green either way, and Check has to guess which instruction wins. Revise: either allow `:81` to say "the ledger", alongside the `:75` "applier" exception, or state that "book" in kept bullets is tolerated.
- [ ] size backstop — this slice is behaving oversized: 3 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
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
- Iteration delta (if iterating): Rejected at sign-off (round 4): the five round-3 repairs hold, and the security review is clean. Close these four gaps against 0005 / ch.14 and keep everything else in place: 1. Original-checksum guard: in the reject list (~:89) and in the guard bullet (~:175), state 0005 :426-430: reject only when an admitted statement of the same source and CURDEF already carries the original checksum with a DIFFERENT OFX checksum. One PDF's EUR and GBP statements must not reject each other, and an identical admitted OFX file is skipped, not rejected. 2. Balance anchor (~:131): the opening anchor's statement must cover its own balance as-of day (0005 :504). The check uses the incoming file's own lines on the days it covers, and uses admitted lines only on other covered days. 3. Compare before replacing (~:384): the comparison includes the resolved include set (globs expanded), recorded and compared again with every re-hash before the exchange (0005 :1556-1560). It runs again after the journal and scratch file are durable. An exchange back is itself checked, so a second save that gets in between is reported as a conflict with every version kept. 4. Beancount plugins (~:322-328): answer the plugin item. A plugin the main file names is the user's own trusted configuration and runs by design (reader.py:37-38; ch.14 :52-55). A plugin that rewrites entries is caught by the read-back and rolled back (ch.14 :97). State that the High items at ~:746-751 (program started, connection to another host) do not count what the user's own plugin does. Size note from the human: the size backstop is not a reason to re-plan here. The patch is docs only, and the size first counts at 150K of production code.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
