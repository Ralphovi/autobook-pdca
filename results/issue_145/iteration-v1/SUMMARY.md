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

Review issue #145’s rewrite of Autobook’s reviewer-facing threat model for the Beancount design, including the no-AI paperless exception.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a bounded documentation correction, a reproducible stale-claim scan and an exact no-AI policy, with runtime settings and the rest of the security policy out of scope (`brief.md:22`, `brief.md:59`, `brief.md:77`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced all 41 stale-term hits on the frozen base, including the prohibition on any network connection, and both files lacked the approved replacement (`brief.md:83`). |
| C3 Change | FAIL | The patch stays within the two authorized files, but its built-versus-designed inventory is not reliable for reviewers. The staging stub exists and the separate working classifier backtest is omitted (`.oss-scanner/threat_model.md:47`, `src/autobook/staging.py:17`, `src/autobook/pipeline/trial.py:669`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept docs-only evidence at sign-off — the stale-term scan fell from 41 to 11 allowed hits and the exact no-AI statement passed in both files, but the behavioral gate exited 77 because the patch ships no test (`gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Correct the admission, match and writer rules before using this as the grading reference. As written, it can misgrade a deferred balance check, permit a different match after approval, and flag legitimate initialization or recovery (`.oss-scanner/threat_model.md:85`, `.oss-scanner/threat_model.md:251`, `.oss-scanner/threat_model.md:287`, `.oss-scanner/threat_model.md:328`). |
| T1 Structure | PASS | The top-level headings and order are unchanged, and the opening distinguishes the governing proposal, the design-level threat model and the reporting policy (`.oss-scanner/threat_model.md:3`). |
| T2 Shape | PASS | The security policy change has a corresponding threat-model update, and the patched Markdown passes the spelling, docs, relative-link and ADR checks (`gate-logs/T2-threat-model.log:10`, `gate-logs/C4-ci.log:83`). |
| T3 Runtime | N/A | Only Markdown changed. This does not implement a no-AI switch, alter a caller or change the runtime dependency graph (`.oss-scanner/threat_model.md:318`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design during Check. The substantive audit re-runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for both affected paths — the brief records the threat-model file’s merged history and no competing work, but the supplied one-commit snapshot has no remote or PR refs to corroborate merged and closed/rejected work or show a merged-history check for `SECURITY.md` (`brief.md:89`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the corrected summary is specific enough to grade future ledger and privacy changes, and whether the chosen no-AI wording should explicitly rule out TCP-backed PostgreSQL staging in that mode. The paperless origin is checkable today, but no-AI and PostgreSQL staging are still design constraints (`.oss-scanner/threat_model.md:318`, `src/autobook/pipeline/paperless.py:326`, `docs/design/proposals/draft/0005-beancount-ledger.md:2289`). |

### Findings for the document revision

- **Component inventory.** Call staging an existing stub, not a missing module, and name the built rolling-origin classifier backtest alongside the separate linkage trial. Otherwise reviewers can mistake existing tooling for planned work. `.oss-scanner/threat_model.md:47`, `.oss-scanner/threat_model.md:117`, `src/autobook/staging.py:17`, `src/autobook/pipeline/trial.py:669`, `src/autobook/pipeline/trial.py:905`.
- **Statement admission.** Distinguish the missing-predecessor coverage check from the chained balance check. A new coverage gap can reject even without a stated balance, while a gap further back or an unavailable opening anchor can leave the balance check recorded as not possible rather than fail admission. The blanket gap/reconciliation rule points reviewers toward the wrong verdict on valid first and out-of-order statements. `.oss-scanner/threat_model.md:85`, `docs/design/proposals/draft/0005-beancount-ledger.md:521`, `docs/design/proposals/draft/0005-beancount-ledger.md:652`.
- **Matched rows.** Require the same recorded entry to still qualify within the date window at apply and read-back, not merely one candidate with equal amount and currency. An explicit choice waives the uniqueness requirement, not the chosen entry’s eligibility. Otherwise a sole replacement can be accepted without the user having approved it. `.oss-scanner/threat_model.md:287`, `docs/design/architecture/14-threat-model.md:83`, `AGENTS.md:216`.
- **Writer exceptions.** Scope the approval and transaction-only rules to bookings, preserving the owned-file header exception for `init`. Also distinguish a refused current request from completed, reported recovery of a previously approved batch. Otherwise the summary teaches reviewers to report both permitted writes as violations. `.oss-scanner/threat_model.md:251`, `.oss-scanner/threat_model.md:257`, `.oss-scanner/threat_model.md:328`, `AGENTS.md:141`, `docs/design/architecture/14-threat-model.md:110`.
- **Privacy boundary.** Scope the metadata-only rule to paperless-derived data and explicitly exclude document content and correspondent names from staging. The current blanket list contradicts both the threat model’s own OFX input section and proposal 0005’s private staging schema, which deliberately keeps raw OFX memo text. `.oss-scanner/threat_model.md:205`, `.oss-scanner/threat_model.md:308`, `docs/design/proposals/draft/0005-beancount-ledger.md:2354`, `AGENTS.md:686`.

### Evidence notes

- Stashed and restored the patch in the disposable target, then confirmed it still matched the supplied diff byte for byte and passed `git diff --check`. The 11 remaining scanner hits are the supersession note, the import and conversion rules, the driver’s out-of-scope converters, and the historical leftovers. The exact no-AI sentence was absent in both base files and present in both patched files after normalizing line wraps. The source walk found the linkage backtest as the only production `PaperlessClient` caller, with the origin defined by scheme, host and port. No capability probe or runtime guard was added. `.oss-scanner/threat_model.md:11`, `.oss-scanner/threat_model.md:303`, `.oss-scanner/threat_model.md:318`, `.oss-scanner/threat_model.md:354`, `.oss-scanner/threat_model.md:363`, `.oss-scanner/threat_model.md:430`, `.oss-scanner/threat_model.md:466`, `SECURITY.md:42`, `src/autobook/pipeline/trial.py:878`, `src/autobook/pipeline/paperless.py:326`.
- The local `nox -s gate` reran spelling, docs lint, the six docs-tool tests, link resolution and the ADR index successfully. It could not install dependencies for format, lint, types, the application tests or the installed-runtime licence audit because PyPI DNS was unavailable in the review sandbox. The frozen run shows those sessions actually ran and passed, with 746 tests passed, one historical GnuCash import skip and 15 deselections. The collection gate only checked applicability and did not collect tests. No external dependency is listed for the patch itself. `gate-logs/C4-ci.log:10`, `gate-logs/C4-ci.log:68`, `gate-logs/C4-ci.log:72`, `gate-logs/C4-ci.log:83`, `gate-logs/C4-testenv-collect.log:10`, `brief.md:84`.
- Keep the remaining GnuCash-era sections of the security policy out of this patch. The brief leaves them to a follow-up issue and calls for `Refs #140` in the later PR body. Neither is a reason to expand this revision. `SECURITY.md:74`, `brief.md:82`, `brief.md:89`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 145 / threat-model-onto-0005

All references are to the patched working tree at `$PDCA_TARGET` (base `80f10c1`).

## The evidence

- **Re-ran the deterministic check (criterion 2): it holds.** The grep returns 41 lines on `HEAD:.oss-scanner/threat_model.md`. On the patched file it returns 10: `:11` (d), `:303-305` (b, with the export-half exception), `:354-355` (c and a), `:363-366` (e), `:430` (e) and `:466` (b). Every hit falls under (a)–(e). The criterion-6 sentence at `.oss-scanner/threat_model.md:318-320` matches the brief word for word, and so does `SECURITY.md:42-46`. C4-ci is green in `gate-logs/C4-ci.log` (docs_links 0 broken, adr_index 0 problems, typos OK). C4-verify is UNVERIFIABLE because the brief designed it that way for a docs-only patch; that is not a refutation.
- **Checked the cited code anchors against the code: they are accurate.** `paperless.py:13-14` (only the configured scheme, host and port), `:326` (`_origin`), `:419` (`PaperlessClient`), `:614-615` (`GET` only), `trial.py:701` (`--paperless-url`, `required=True`) and `:878`. The only `http.client`/`subprocess` use in `src/` is in `paperless.py`, so the "only network connection" claim is true of the code as built. The reader guards in `book/reader.py:9-30`, `:245`, `:346-377` (uncached `_load`, encrypted/FIFO/`insert_pythonpath` refusal, one load at a time) and the kNN claims in `classifier.py:7-13`, `:324-334` are stated correctly. `0005:893` backs "not under the Equity root", and `0005:3425` backs "0001 and 0003 superseded".

## Refutations

- NEEDS-HUMAN [impl] — **The patch states something false about the tree.** `.oss-scanner/threat_model.md:49-51` says staging is designed only because "`src/autobook/staging.py` does not exist yet". The file exists (`src/autobook/staging.py:1-19`). It is a stub whose docstring is GnuCash-era: "the book process's read-back records `applied` and undo reads the GUID list … never `gnucash`" (`staging.py:5-7`). The file's own rule (`:16-19`) is to describe the code as built. A reviewer who reads this line will not recognise a patch that extends `staging.py` under its GnuCash framing. Fix: say "`staging.py` is a stub (designed only)".
- NEEDS-HUMAN [impl] — **The list of GnuCash-era leftovers is narrower than the sources it cites.** `.oss-scanner/threat_model.md:363-368` names only the `book/` stubs `applier.py`, `session.py` and `exporter.py`, and cites "AGENTS.md, chapter 5". AGENTS.md:16-19 says "the stubs under `src/autobook/book/`". Ch.5 `05-building-block-view.md:32-33` lists six: `session`, `exporter`, `applier`, `readback`, `assertions`, `undo`. `book/undo.py:8` still calls itself a "Book-process module". Concrete mis-grade: a later writer patch that fills in `book/undo.py` or `book/readback.py` on the GnuCash stub's terms is not flagged as "extends a leftover", even though AGENTS.md says "do not extend those". The brief itself names only three, so the builder followed it literally. The fix is still cheap: name all six, or write "the stubs under `src/autobook/book/`" as AGENTS.md does.
- NEEDS-HUMAN [impl] — **The refusal rule leaves out ch.14's journal-recovery exception, so a design-conformant writer would be graded Medium.** `.oss-scanner/threat_model.md:328-331` ("A refusal writes nothing of its own (a refused `propose` records only the source holds …)") and the Medium item at `:473-474` allow one exception only. Ch.14 `14-threat-model.md:110` (the row criterion 5 tells the patch to mirror) and proposal 0005 `:279` and `:2811` add a second: "a journal recovery `apply` completed before refusing its review file stands and is reported". Concrete failing case: an `apply` recovers an interrupted batch (§10.3) and then exits 5 on an unparseable review file. 0005 requires the recovered batch to stay, but this file grades that as a Medium "a refusal writes anything of its own". Carry the clause in both places.
- NEEDS-HUMAN [impl] — **A built component has no bullet (criterion 3).** Criterion 3 counts "the backtest and linkage trial `src/autobook/pipeline/trial.py`" as built, and `trial.py:5-8` and `:669` ship a rolling-origin `backtest` subcommand next to `linkage`. The patched file describes only the linkage backtest (`:117`). The kNN backtest's report-privacy property (`trial.py:22-23`: "counts, rates, versions, thresholds and months only: no memo, token, merchant, account, amount or day") is not stated anywhere a reviewer can grade against. Low severity, but it is a gap against the built/designed-only inventory the success criterion asks for.

## Attempted, could not refute

- The no-AI invariant against the code: there is no other socket, HTTP or subprocess path in `src/`, and `secret-tool lookup` is local D-Bus, not network.
- The import-boundary bullet against AGENTS.md:115-122 and rubric :681-682: the export-half `gnucash` exception is carried.
- The writer-lock list against 0005:2201-2206: `forget` also writes staging under the lock (`0005:241`), but the patch's list is the same as §10.6's sentence, so I don't count it.
- The kept paperless-client, bill-matcher and linkage-backtest bullets: the only changes are "applier" → "writer" (`:116`) and "book" → "ledger" (`:122`), as the brief required.
- Residual "the book": none outside the (a)/(e) contexts and the historical directory name `book/`.

None of the above makes the patch unsafe to merge as a docs change. The four `[impl]` items are factual or coverage slips the builder can fix in one more pass. Because every later `security-review` is graded against this file, they are worth fixing before sign-off.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory) — issue 145 / threat-model-onto-0005

Attacker-reachable inputs this diff touches: **none.** The patch changes only `.oss-scanner/threat_model.md` and two sentences of `SECURITY.md`. It changes no code, so no statement line, memo, review-file edit or model answer reaches anything new. The rubric (`.oss-scanner/threat_model.md`, read as patched in `$PDCA_TARGET`) is the patch itself. So this review asks a different question: does the rewrite weaken the scale that later `security-review` leaves will use to grade patches?

## What I checked (no finding)

- **No-AI / network claim.** The new invariant says the only network connection Autobook opens is to the configured paperless instance. `paperless.py` is the only module in `src/` that imports `http.client` or `urllib`. No other module imports `socket`, `requests` or `httpx`. The cited lines hold:
  - `src/autobook/pipeline/paperless.py:13-14` (configured origin only);
  - `_origin` at `:326`;
  - `PaperlessClient.__init__` at `:419`;
  - `src/autobook/pipeline/trial.py:701` and `:878` (`--paperless-url` is the only caller).
- **The one program Autobook starts.** The only `subprocess` use in the tree is `secret-tool` at `paperless.py:387`. That matches the new prose at `threat_model.md:65-67`.
- **Reader load guards stated as built.** The code does what the file says:
  - uncached load, no pickle cache: `src/autobook/book/reader.py:233`;
  - encrypted file refused: `:346-348`;
  - `insert_pythonpath` refused outside the main file: `:352-354`;
  - anything but a regular file refused: `:369-378`;
  - loads run one at a time: `:245`.
- **kNN gates.** `max_distance`/`min_margin`, `observed`/`corrected` only, and range errors instead of clamping match `src/autobook/pipeline/classifier.py:58`, `:300-328`.
- **Weakening check.** None of the rewritten Critical or High rows moves a property AGENTS.md's hard rules treat as critical into a lower class:
  - the import exception is carried, so a conversion export-half `gnucash` import is not mis-graded;
  - the original checksum is described as reject-only;
  - the reader's three load hazards are listed as untrusted input.

## Findings

- NEEDS-HUMAN [impl] — Low (rubric gap, not exploitable). Lines:
  - `.oss-scanner/threat_model.md:302-306` and `:582-583` (the must-hold and the High row);
  - `:65-67` (the "one program Autobook starts" prose).

  The patch deletes the old High row "the pipeline imports `gnucash`". The new High row (`:582-583`) rates only `beancount` outside the ledger package and `ofxstatement` anywhere. The must-hold at `:302-306` still forbids `gnucash` everywhere except the conversion's export half. So a pipeline `gnucash` import now breaks a stated property but has no severity. The same goes for Autobook starting a program other than `secret-tool lookup`, for example a future reader change that lets Beancount run `gpg`. The prose forbids it (`:65-67`), ch.14 §14.3 treats it as an integrity and confidentiality hazard, and the AGENTS.md *Boundary* class names it, but no severity row covers it.

  To show it: a synthetic patch adding `import gnucash` to `src/autobook/pipeline/normaliser/__init__.py` has no severity in the patched file, while on `main` it was High.

  Fix: extend the High bullet at `:582-583` to "…or `gnucash` anywhere but the export half of the one-off conversion; or Autobook starts a program other than `secret-tool lookup`." That wording falls under the brief's grep category (b), so criterion 2 stays green.

- NEEDS-HUMAN [human] — Low (rubric gap; the brief made it). Lines `.oss-scanner/threat_model.md:298-428` (*What must hold*) and `:555-594` (severity).

  The patch drops the old must-hold "Temporary files are private" and the High row "a downloaded … original … left readable by others or left behind after a run", and puts nothing in their place. AGENTS.md still carries the rule for anything Autobook downloads (`AGENTS.md:575-577`: `$XDG_RUNTIME_DIR/autobook/`, `0600`, removed in a `finally`), and its review rubric still lists "a downloaded file outside `$XDG_RUNTIME_DIR`, readable by others, or left behind after a failure" (`AGENTS.md:690`). Downloading statements is gone under 0005, but downloading a paperless document for a link is not ruled out.

  To show it: a future synthetic patch that writes a fetched document to `/tmp/doc.pdf` with mode `0644` and keeps it after a failure breaks AGENTS.md, but the patched threat model has no property for it and no severity row.

  This needs a human, not the builder. The brief's criterion 2 grep forbids `XDG_RUNTIME_DIR` outside categories (a)–(e), and criterion 5's list leaves the rule out. Restoring it as AGENTS.md words it would turn the brief's own check red. Decide whether to amend the brief (add a category, or word the rule without the path, for example "anything Autobook downloads is private to the user, `0600`, and removed on failure") or record the omission as deliberate.

No other finding. The `SECURITY.md:42-46` rewording matches criterion 6 word for word, and the code above backs it.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Accept docs-only evidence at sign-off — the stale-term scan fell from 41 to 11 allowed hits and the exact no-AI statement passed in both files, but the behavioral gate exited 77 because the patch ships no test (`gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Correct the admission, match and writer rules before using this as the grading reference. As written, it can misgrade a deferred balance check, permit a different match after approval, and flag legitimate initialization or recovery (`.oss-scanner/threat_model.md:85`, `.oss-scanner/threat_model.md:251`, `.oss-scanner/threat_model.md:287`, `.oss-scanner/threat_model.md:328`).
- [ ] T5 Judgment — Confirm prior-art coverage for both affected paths — the brief records the threat-model file’s merged history and no competing work, but the supplied one-commit snapshot has no remote or PR refs to corroborate merged and closed/rejected work or show a merged-history check for `SECURITY.md` (`brief.md:89`).
- [ ] Validation — fitness-to-purpose — Decide whether the corrected summary is specific enough to grade future ledger and privacy changes, and whether the chosen no-AI wording should explicitly rule out TCP-backed PostgreSQL staging in that mode. The paperless origin is checkable today, but no-AI and PostgreSQL staging are still design constraints (`.oss-scanner/threat_model.md:318`, `src/autobook/pipeline/paperless.py:326`, `docs/design/proposals/draft/0005-beancount-ledger.md:2289`).
- [ ] **The patch states something false about the tree.** `.oss-scanner/threat_model.md:49-51` says staging is designed only because "`src/autobook/staging.py` does not exist yet". The file exists (`src/autobook/staging.py:1-19`). It is a stub whose docstring is GnuCash-era: "the book process's read-back records `applied` and undo reads the GUID list … never `gnucash`" (`staging.py:5-7`). The file's own rule (`:16-19`) is to describe the code as built. A reviewer who reads this line will not recognise a patch that extends `staging.py` under its GnuCash framing. Fix: say "`staging.py` is a stub (designed only)".
- [ ] **The list of GnuCash-era leftovers is narrower than the sources it cites.** `.oss-scanner/threat_model.md:363-368` names only the `book/` stubs `applier.py`, `session.py` and `exporter.py`, and cites "AGENTS.md, chapter 5". AGENTS.md:16-19 says "the stubs under `src/autobook/book/`". Ch.5 `05-building-block-view.md:32-33` lists six: `session`, `exporter`, `applier`, `readback`, `assertions`, `undo`. `book/undo.py:8` still calls itself a "Book-process module". Concrete mis-grade: a later writer patch that fills in `book/undo.py` or `book/readback.py` on the GnuCash stub's terms is not flagged as "extends a leftover", even though AGENTS.md says "do not extend those". The brief itself names only three, so the builder followed it literally. The fix is still cheap: name all six, or write "the stubs under `src/autobook/book/`" as AGENTS.md does.
- [ ] **The refusal rule leaves out ch.14's journal-recovery exception, so a design-conformant writer would be graded Medium.** `.oss-scanner/threat_model.md:328-331` ("A refusal writes nothing of its own (a refused `propose` records only the source holds …)") and the Medium item at `:473-474` allow one exception only. Ch.14 `14-threat-model.md:110` (the row criterion 5 tells the patch to mirror) and proposal 0005 `:279` and `:2811` add a second: "a journal recovery `apply` completed before refusing its review file stands and is reported". Concrete failing case: an `apply` recovers an interrupted batch (§10.3) and then exits 5 on an unparseable review file. 0005 requires the recovered batch to stay, but this file grades that as a Medium "a refusal writes anything of its own". Carry the clause in both places.
- [ ] **A built component has no bullet (criterion 3).** Criterion 3 counts "the backtest and linkage trial `src/autobook/pipeline/trial.py`" as built, and `trial.py:5-8` and `:669` ship a rolling-origin `backtest` subcommand next to `linkage`. The patched file describes only the linkage backtest (`:117`). The kNN backtest's report-privacy property (`trial.py:22-23`: "counts, rates, versions, thresholds and months only: no memo, token, merchant, account, amount or day") is not stated anywhere a reviewer can grade against. Low severity, but it is a gap against the built/designed-only inventory the success criterion asks for.
- [ ] Low (rubric gap, not exploitable). Lines:
- [ ] Low (rubric gap; the brief made it). Lines `.oss-scanner/threat_model.md:298-428` (*What must hold*) and `:555-594` (severity).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md SECURITY.md)
- [ ] **Criterion 2 leaves no allowed category for GnuCash-era code that is still in the tree. Combined with the "describes the code as built" rule, criteria 2 and 3 contradict each other.** AGENTS.md:15-19 says "parts of the tree still date from the GnuCash design: the stubs under `src/autobook/book/`, the tests under `tests/book/`, the test environment's `book` image, the `applier` nox session, and the linter's ban on `gnucash`". The stubs `book/applier.py`, `book/session.py` and `book/exporter.py` are on `origin/main`. `book/applier.py:8` says "Book-process module. It does not import `gnucash` yet". ch.5 `05-building-block-view.md:30,33` names `session`, `exporter` and `applier` as historical stubs. The brief's own invariant (`:69`) says that where the design and the code differ, the file "describes the code". Yet criterion 2 (a)–(d) gives Do nowhere to put "the `book/` stubs are GnuCash-era leftovers named `applier`/`exporter`/`session`; do not extend". Do must either break the "applier" grep or leave the leftovers out. Leaving them out means a security reviewer who sees a patch touching `book/applier.py` gets no guidance. Revise: add a category (e) for leftovers in AGENTS.md:15-19 / ch.5:30-33, stated as "historical, do not extend". Or say explicitly that the stubs go unmentioned.
- [ ] **Criterion 2(b) misstates the import rule it mandates.** The brief requires the wording "nothing imports `ofxstatement` or `gnucash`; only the ledger package imports `beancount`". AGENTS.md:121-122 says "**Nothing imports `gnucash`**, except the export half of the one-off conversion tool". The review rubric at AGENTS.md:681-682 flags "`ofxstatement` or `gnucash` imported anywhere but the conversion's export half". The criterion's wording follows `src/autobook/__init__.py:7-8` instead. A threat model graded against (b) would mark the B1 conversion's legitimate `gnucash` import as a finding. Revise (b) to carry AGENTS.md's exception, and tie it to (a).
- [ ] **SECURITY.md is cited as a source but is itself stale, and the brief rewrites only `:42-43`.** Brief `:69` lists "SECURITY.md scope" among the sources of truth, and criterion 1 has the threat model link to SECURITY.md "for reporting". But SECURITY.md:73-77 (*In scope*) still lists "the book process (exporter and applier) … the launcher wrapper … statement admission (checksum verification, temporary files) … stamping". Line 3 says "currently a design with no implementation", line 16 says "write under a live GnuCash session", and lines 79-80 put GnuCash itself out of scope. After this patch the two files the brief says must "agree" (criterion 6) will disagree on scope. The threat model will also link readers to a scope section that describes the design it just retired. The brief doesn't need to fix all of SECURITY.md, which would be a second change. It does need to (i) drop "SECURITY.md scope" as a source for the rewrite, and (ii) name the stale SECURITY.md scope as a known follow-up, under *out of scope* with an issue to open. Otherwise Check can't tell whether leaving it was intentional.
- [ ] **The no-AI rewording (criterion 6) covers only two files, but the repo states the invariant in more places.** README.md:73-74 says "Running with **no LLM at all** is a first-class configuration". `01-introduction-and-goals.md:130` and `04-solution-strategy.md:46` call no-AI mode first-class. None of these claims "no network" literally, so this is not a contradiction today. But the brief's out-of-scope line "adding a no-AI setting to code. No such setting exists yet" means the new invariant constrains a mode that has no definition anywhere. The criterion 6 sentence "opens none when no paperless instance is configured" is checkable only by reading, and the brief's own *Falsifiability* admits that criterion 6 is RED/GREEN only by grep on `:224`. Acceptable for docs, but the human should confirm that "configured paperless instance" is defined somewhere a reviewer can check: `pipeline/paperless.py` config, or ch.5:586 ("that opens a network connection"). Otherwise criterion 6 is close to vibes.
- [ ] **"Every GnuCash term goes" (criterion 7) conflicts with the bullets the scope keeps verbatim.** The scope keeps the linkage-backtest bullet `:76-91` "as it stands", and `:81` says "nothing to the book, staging or paperless". "The book" is the GnuCash-era term that criterion 4 removes from the *Trusted* list ("not 'the book'"). The criterion 2 grep doesn't catch "book", so the gate stays green either way, and Check has to guess which instruction wins. Revise: either allow `:81` to say "the ledger", alongside the `:75` "applier" exception, or state that "book" in kept bullets is tolerated.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept docs-only evidence at sign-off — the stale-term scan fell from 41 to 11 allowed hits and the exact no-AI statement passed in both files, but the behavioral gate exited 77 because the patch ships no test (`gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Correct the admission, match and writer rules before using this as the grading reference. As written, it can misgrade a deferred balance check, permit a different match after approval, and flag legitimate initialization or recovery (`.oss-scanner/threat_model.md:85`, `.oss-scanner/threat_model.md:251`, `.oss-scanner/threat_model.md:287`, `.oss-scanner/threat_model.md:328`).; **The patch states something false about the tree.** `.oss-scanner/threat_model.md:49-51` says staging is designed only because "`src/autobook/staging.py` does not exist yet". The file exists (`src/autobook/staging.py:1-19`). It is a stub whose docstring is GnuCash-era: "the book process's read-back records `applied` and undo reads the GUID list … never `gnucash`" (`staging.py:5-7`). The file's own rule (`:16-19`) is to describe the code as built. A reviewer who reads this line will not recognise a patch that extends `staging.py` under its GnuCash framing. Fix: say "`staging.py` is a stub (designed only)".; **The list of GnuCash-era leftovers is narrower than the sources it cites.** `.oss-scanner/threat_model.md:363-368` names only the `book/` stubs `applier.py`, `session.py` and `exporter.py`, and cites "AGENTS.md, chapter 5". AGENTS.md:16-19 says "the stubs under `src/autobook/book/`". Ch.5 `05-building-block-view.md:32-33` lists six: `session`, `exporter`, `applier`, `readback`, `assertions`, `undo`. `book/undo.py:8` still calls itself a "Book-process module". Concrete mis-grade: a later writer patch that fills in `book/undo.py` or `book/readback.py` on the GnuCash stub's terms is not flagged as "extends a leftover", even though AGENTS.md says "do not extend those". The brief itself names only three, so the builder followed it literally. The fix is still cheap: name all six, or write "the stubs under `src/autobook/book/`" as AGENTS.md does.; **The refusal rule leaves out ch.14's journal-recovery exception, so a design-conformant writer would be graded Medium.** `.oss-scanner/threat_model.md:328-331` ("A refusal writes nothing of its own (a refused `propose` records only the source holds …)") and the Medium item at `:473-474` allow one exception only. Ch.14 `14-threat-model.md:110` (the row criterion 5 tells the patch to mirror) and proposal 0005 `:279` and `:2811` add a second: "a journal recovery `apply` completed before refusing its review file stands and is reported". Concrete failing case: an `apply` recovers an interrupted batch (§10.3) and then exits 5 on an unparseable review file. 0005 requires the recovered batch to stay, but this file grades that as a Medium "a refusal writes anything of its own". Carry the clause in both places.; **A built component has no bullet (criterion 3).** Criterion 3 counts "the backtest and linkage trial `src/autobook/pipeline/trial.py`" as built, and `trial.py:5-8` and `:669` ship a rolling-origin `backtest` subcommand next to `linkage`. The patched file describes only the linkage backtest (`:117`). The kNN backtest's report-privacy property (`trial.py:22-23`: "counts, rates, versions, thresholds and months only: no memo, token, merchant, account, amount or day") is not stated anywhere a reviewer can grade against. Low severity, but it is a gap against the built/designed-only inventory the success criterion asks for.; Low (rubric gap, not exploitable). Lines:. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
