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

Issue #145 updates Autobook’s reviewer-facing threat model to Beancount proposal 0005 and clarifies rejection holds and read-only paperless access in no-AI mode.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 and chapter 14 give reviewers a concrete standard, and the latest sign-off narrows the round to rejection holds and the no-AI wording (`brief.md:22`, `brief.md:149`, `docs/design/architecture/14-threat-model.md:13`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced 41 legacy-term hits and the false no-network rule, which would misgrade the existing configured paperless GET client (`.oss-scanner/threat_model.md:224` on the stashed base, `src/autobook/pipeline/paperless.py:600`). |
| C3 Change | PASS | The patch stays in the two authorized Markdown files, leaves the rest of the security policy alone, and changes no admission or network behavior (`.oss-scanner/threat_model.md:167`, `SECURITY.md:42`, `SECURITY.md:76`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept or decline the docs-only evidence at sign-off — the restored patch has 14 allowed legacy-term hits and matching no-AI prose, and docs and spelling passed locally, but the behavioral gate exited 77 because no test ships (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:96`). |
| C5 Causal adequacy | PASS | An early rejection no longer implies no hold, and a model connection in AI mode no longer violates the no-AI rule. Both corrections address what the old grading reference got wrong (`.oss-scanner/threat_model.md:164`, `.oss-scanner/threat_model.md:851`, `.oss-scanner/threat_model.md:628`, `SECURITY.md:43`). |
| T1 Structure | PASS | The existing reviewer-facing sections still lead from components and trust boundaries to invariants and severity, with built behavior distinguished from proposed behavior (`.oss-scanner/threat_model.md:15`, `.oss-scanner/threat_model.md:348`, `.oss-scanner/threat_model.md:779`). |
| T2 Shape | PASS | The security-policy edit updates the paired threat model, while admissions and no-AI configuration remain clearly marked as design rather than shipped behavior (`gate-logs/T2-threat-model.log:10`, `.oss-scanner/threat_model.md:78`, `.oss-scanner/threat_model.md:632`). |
| T3 Runtime | N/A | This patch changes the grading reference, not the executable, configuration, dependencies or test environment (`.oss-scanner/threat_model.md:15`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The gate ran before the contribution artifacts were drafted by design. The substantive PR-body and commit-message audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | The hold and network rules follow the settled decisions without reopening them or extending scope. Merged prior art was checked by affected filename and no closed-unmerged PR was returned (`brief.md:89`, `.oss-scanner/threat_model.md:167`, `.oss-scanner/threat_model.md:638`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to use the new model to grade subsequent patches — it must flag a missing hold after an early rejection while allowing configured paperless reads in no-AI mode and configured model calls in AI mode (`.oss-scanner/threat_model.md:167`, `.oss-scanner/threat_model.md:628`, `.oss-scanner/threat_model.md:851`). |

**Independent evidence.** Stashed the applied patch in the disposable target, reproduced the old prose, then popped the stash and checked the restored diff. All 14 remaining legacy-term hits are supersession, conversion or import exceptions, driver converters, or explicitly historical leftovers. The two no-AI statements match after whitespace normalization. Proposal 0005 requires the separate hold scan on rejected files, even when the file’s own balance check fails (`docs/design/proposals/draft/0005-beancount-ledger.md:568`, `docs/design/proposals/draft/0005-beancount-ledger.md:591`, `docs/design/proposals/draft/0005-beancount-ledger.md:694`, `docs/design/proposals/draft/0005-beancount-ledger.md:778`). The updated grading rule preserves that distinction. There is no new runtime guard or capability probe.

**Gate and host evidence.** `nox -s typos docs`, `typos --hidden .oss-scanner/threat_model.md SECURITY.md` and `git diff --check` all passed locally. Frozen CI records 746 passing tests and zero broken relative links (`gate-logs/C4-ci.log:70`, `gate-logs/C4-ci.log:96`). The frozen collection gate was a no-op, not an actual collection run (`gate-logs/C4-testenv-collect.log:10`). An extra local run passed 46 socket-free Paperless cases. The full Paperless rerun hit the sandbox’s socket restriction, and the linkage tests could not collect without scikit-learn. Those are host limitations in unchanged code, not patch failures (`tests/test_paperless.py:115`, `src/autobook/pipeline/classifier.py:30`). The brief declares no external dependency for this documentation change (`brief.md:84`).

**Prior art and handoff.** Checked the exact affected filenames in the creation and prior rewrite commits and in merged PR file lists. The creation, older design rewrite and the three component updates touched `.oss-scanner/threat_model.md`. The older rewrite and the reporting-address PR touched `SECURITY.md`. GitHub returned no closed-unmerged PRs. At publish, retain `Refs #140` and note the separate follow-up for the stale `SECURITY.md` scope (`brief.md:82`, `brief.md:89`, `SECURITY.md:76`). [Threat-model creation](https://github.com/Ralphovi/autobook/commit/381431e77e9f47318da8c034cc05cdfa12077bf7), [prior rewrite](https://github.com/Ralphovi/autobook/commit/2baf4d63b49b0d109de5ca7cc75f62ee57dea8bd), [paperless client](https://github.com/Ralphovi/autobook/pull/147), [bill matcher](https://github.com/Ralphovi/autobook/pull/148), [linkage backtest](https://github.com/Ralphovi/autobook/pull/149), [reporting address](https://github.com/Ralphovi/autobook/pull/89), [closed-unmerged search](https://github.com/Ralphovi/autobook/pulls?q=is%3Apr+is%3Aclosed+is%3Aunmerged).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 145, threat-model-onto-0005 (round 7)

Scope: the two points the round-6 sign-off reopened (the hold scan on every rejection, and the no-AI wording in no-AI mode), the red→green evidence, and whether anything else in the diff regressed. Every citation is to `$PDCA_TARGET` (the patched worktree; `git diff` there is byte-identical to `patch.diff`).

## Evidence: attempted to refute, could not

- `.oss-scanner/threat_model.md:11`: I re-ran the deterministic red→green myself. The criterion-2 grep finds **41** hits in `git show HEAD:.oss-scanner/threat_model.md` (red) and **14** in the patched file (green). Every remaining hit falls under (a)–(e):
  - `:11` is (d).
  - `:596-598` and `:878-879` are (b), and they keep the B1 export-half exception.
  - `:678-679` is (a) and (c).
  - `:687-700` and `:777` are (e).
- **C4-verify exit 77** (`gate-logs/C4-verify.log:10`). This is the docs-only UNVERIFIABLE the brief predicts. It is not evidence against the fix.
- **C4-ci** (`gate-logs/C4-ci.log`): green. The docs lint reports 154 links with 0 broken, and the ADR index reports 0 problems.
- **Code claims are accurate.** I checked them against the tree:
  - `paperless.py:13-14` (no redirect, same origin, no proxy variables), `_origin` at `:326`, `PaperlessClient` at `:419`;
  - `trial.py:701` and `:878`;
  - the ruff ban at `pyproject.toml:87-94`;
  - `tests/test_import_boundary.py:3-4,27-41`, which confines `beancount` to `src/autobook/book/`;
  - the `noqa: TID251` waivers at `tests/book/synthetic_book.py:10-11`.

## Round-6 item 1 (every rejection scans for holds): mostly sound, one gap

- `.oss-scanner/threat_model.md:163-183` and the new High at `:851-855` match proposal 0005 §5. I checked these points against `0005-beancount-ledger.md`:
  - The statement's own balance check runs first. If it fails, it raises no hold of its own, but the scan still runs (`:589-592`).
  - A rejected statement is compared on the same day and over admitted coverage alone. A periodless source gets the same-day comparison only (`:567-575`).
  - Identity is resolved against staged identities as well as the configuration (`:575-577`).
  - Every rejection scans every readable statement, and every intact record of a truncated one (`:693-698`).
  - A conflict between two files of a refused run alone raises no hold (`:1418-1422`).
  - A hold against a statement that a periodless source's first call discards is discarded with it (`:621-624`).

  The earlier wording that implied a failed own check means "no hold" overall is gone (`:164-166`, `:197-199`).
- NEEDS-HUMAN [human] — `.oss-scanner/threat_model.md:851-853` (and the scan bullet `:179-181`) leave out 0005's rule for a statement whose source cannot be identified: "A correction whose source cannot be fully identified holds every source it could belong to" (`0005-beancount-ledger.md:788-789`). The rule is missing from the file (no "could belong" or "every source" anywhere). This produces mis-grades in both directions:
  - **A non-conforming patch passes.** A statement is rejected because its account identity "matches more than one source" (`:100`) and carries a `CORRECTFITID`. The patch holds only the first matching source. That is not "raises no hold", so the new High does not catch it, and the second source stays bookable.
  - **A conforming patch is flagged.** A statement's account ID is in neither the configuration nor staging. The correct implementation raises no hold, because no source exists to hold. Read literally, the High's "whatever reason it was rejected for" grades that as High.

  The fix is about two clauses: "…holds every source it could belong to; with no source it could belong to, none". It is tagged `[human]`, not `[impl]`, because the round-6 sign-off said "fix only these two small points, change nothing else" and AGENTS.md's *Definition of done* warns against chasing silence. Whether this low-severity gap is worth another round, or is better declined into a follow-up issue, is the human's call. A builder could fix it in one pass.

## Round-6 item 2 (no-AI sentence scoped to no-AI mode): attempted to refute, could not

- `.oss-scanner/threat_model.md:628-631` and `SECURITY.md:42-46` match word for word: "No-AI mode sends nothing to a model backend. In no-AI mode, the only network connection Autobook opens is to the configured paperless-ngx instance (the read client: `GET` only, bill metadata), and it opens none when no paperless instance is configured."
  - The High at `:873-877` matches it.
  - The definitions at `:632-645` are kept.
  - `SECURITY.md:47-48` adds the AI-mode carve-out. It no longer contradicts a configured backend.
  - This departs from the brief's criterion-6 text "worded exactly like this". The human ordered the change in the round-6 carry-forward (`brief.md:151`), so it is not a finding.
- I tried to break it with sources of connections the sentence does not mention. None holds:
  - **Redirects and proxies:** the code refuses both (`paperless.py:13-15`, `:604`).
  - **`secret-tool` / D-Bus:** a local socket, not a network connection.
  - **Beancount plugins:** carved out explicitly at `:642-645`.

## Regression check

- I looked for collateral changes against the "change nothing else" constraint. I have no `iteration-v6/` patch to diff against, so I cannot prove that nothing outside the two points moved. What I did check holds: the hits outside items 1 and 2 are unchanged in kind, the claims about the tree are accurate, and the gates are green.

**Net:** the red→green evidence holds up, and both round-6 repairs follow 0005. I found one low-severity omission in the new hold-scan text (sources that cannot be identified). Otherwise I could not refute the fix.

<!-- pdca:leaf-complete -->

### Advisory — security-review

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

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Accept or decline the docs-only evidence at sign-off — the restored patch has 14 allowed legacy-term hits and matching no-AI prose, and docs and spelling passed locally, but the behavioral gate exited 77 because no test ships (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:96`).
- [x] Validation — fitness-to-purpose — Decide whether to use the new model to grade subsequent patches — it must flag a missing hold after an early rejection while allowing configured paperless reads in no-AI mode and configured model calls in AI mode (`.oss-scanner/threat_model.md:167`, `.oss-scanner/threat_model.md:628`, `.oss-scanner/threat_model.md:851`).
- [x] `.oss-scanner/threat_model.md:851-853` (and the scan bullet `:179-181`) leave out 0005's rule for a statement whose source cannot be identified: "A correction whose source cannot be fully identified holds every source it could belong to" (`0005-beancount-ledger.md:788-789`). The rule is missing from the file (no "could belong" or "every source" anywhere). This produces mis-grades in both directions:
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md SECURITY.md)
- [x] **Criterion 2 leaves no allowed category for GnuCash-era code that is still in the tree. Combined with the "describes the code as built" rule, criteria 2 and 3 contradict each other.** AGENTS.md:15-19 says "parts of the tree still date from the GnuCash design: the stubs under `src/autobook/book/`, the tests under `tests/book/`, the test environment's `book` image, the `applier` nox session, and the linter's ban on `gnucash`". The stubs `book/applier.py`, `book/session.py` and `book/exporter.py` are on `origin/main`. `book/applier.py:8` says "Book-process module. It does not import `gnucash` yet". ch.5 `05-building-block-view.md:30,33` names `session`, `exporter` and `applier` as historical stubs. The brief's own invariant (`:69`) says that where the design and the code differ, the file "describes the code". Yet criterion 2 (a)–(d) gives Do nowhere to put "the `book/` stubs are GnuCash-era leftovers named `applier`/`exporter`/`session`; do not extend". Do must either break the "applier" grep or leave the leftovers out. Leaving them out means a security reviewer who sees a patch touching `book/applier.py` gets no guidance. Revise: add a category (e) for leftovers in AGENTS.md:15-19 / ch.5:30-33, stated as "historical, do not extend". Or say explicitly that the stubs go unmentioned.
- [x] **Criterion 2(b) misstates the import rule it mandates.** The brief requires the wording "nothing imports `ofxstatement` or `gnucash`; only the ledger package imports `beancount`". AGENTS.md:121-122 says "**Nothing imports `gnucash`**, except the export half of the one-off conversion tool". The review rubric at AGENTS.md:681-682 flags "`ofxstatement` or `gnucash` imported anywhere but the conversion's export half". The criterion's wording follows `src/autobook/__init__.py:7-8` instead. A threat model graded against (b) would mark the B1 conversion's legitimate `gnucash` import as a finding. Revise (b) to carry AGENTS.md's exception, and tie it to (a).
- [x] **SECURITY.md is cited as a source but is itself stale, and the brief rewrites only `:42-43`.** Brief `:69` lists "SECURITY.md scope" among the sources of truth, and criterion 1 has the threat model link to SECURITY.md "for reporting". But SECURITY.md:73-77 (*In scope*) still lists "the book process (exporter and applier) … the launcher wrapper … statement admission (checksum verification, temporary files) … stamping". Line 3 says "currently a design with no implementation", line 16 says "write under a live GnuCash session", and lines 79-80 put GnuCash itself out of scope. After this patch the two files the brief says must "agree" (criterion 6) will disagree on scope. The threat model will also link readers to a scope section that describes the design it just retired. The brief doesn't need to fix all of SECURITY.md, which would be a second change. It does need to (i) drop "SECURITY.md scope" as a source for the rewrite, and (ii) name the stale SECURITY.md scope as a known follow-up, under *out of scope* with an issue to open. Otherwise Check can't tell whether leaving it was intentional.
- [x] **The no-AI rewording (criterion 6) covers only two files, but the repo states the invariant in more places.** README.md:73-74 says "Running with **no LLM at all** is a first-class configuration". `01-introduction-and-goals.md:130` and `04-solution-strategy.md:46` call no-AI mode first-class. None of these claims "no network" literally, so this is not a contradiction today. But the brief's out-of-scope line "adding a no-AI setting to code. No such setting exists yet" means the new invariant constrains a mode that has no definition anywhere. The criterion 6 sentence "opens none when no paperless instance is configured" is checkable only by reading, and the brief's own *Falsifiability* admits that criterion 6 is RED/GREEN only by grep on `:224`. Acceptable for docs, but the human should confirm that "configured paperless instance" is defined somewhere a reviewer can check: `pipeline/paperless.py` config, or ch.5:586 ("that opens a network connection"). Otherwise criterion 6 is close to vibes.
- [x] **"Every GnuCash term goes" (criterion 7) conflicts with the bullets the scope keeps verbatim.** The scope keeps the linkage-backtest bullet `:76-91` "as it stands", and `:81` says "nothing to the book, staging or paperless". "The book" is the GnuCash-era term that criterion 4 removes from the *Trusted* list ("not 'the book'"). The criterion 2 grep doesn't catch "book", so the gate stays green either way, and Check has to guess which instruction wins. Revise: either allow `:81` to say "the ledger", alongside the `:75` "applier" exception, or state that "book" in kept bullets is tolerated.
- [x] size backstop — this slice is behaving oversized: 6 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] **The mandated no-AI sentence has a second sentence that no condition limits.** `.oss-scanner/threat_model.md:369-371` and `SECURITY.md:42-46` say "The only network connection Autobook opens is to the configured paperless-ngx instance". Nothing in the sentence limits it to no-AI mode.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_145 follow-up: threat model omits 0005's rule that a correction whose source cannot be fully identified holds every source it could belong to (none if no candidate) — `0005-beancount-ledger.md:788-789`; add it to the scan bullet (`threat_model.md:179-181`) and the High (`:851-853`).
