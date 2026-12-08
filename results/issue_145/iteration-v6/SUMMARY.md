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

Review of issue #145 to align Autobook’s reviewer-facing threat model with proposal 0005 and document the configured paperless exception in no-AI mode.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable docs-only change and settles the no-AI policy at Plan, with proposal 0005 as the grading reference (`brief.md:22–24`, `brief.md:59`, `docs/design/architecture/14-threat-model.md:13–15`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the prescribed scan found 41 hits and neither document contained the agreed no-AI invariant. The base even denies the paperless connection the client makes (pre-fix `.oss-scanner/threat_model.md:224`, `src/autobook/pipeline/paperless.py:600–618`). |
| C3 Change | PASS | Only the reviewer-facing model and the no-AI paragraph in SECURITY.md changed. The three previously updated component bullets and bill-matcher caveat are preserved apart from the two authorized terminology changes (`.oss-scanner/threat_model.md:57–77`, `.oss-scanner/threat_model.md:212–251`, `.oss-scanner/threat_model.md:710–733`, `SECURITY.md:42–48`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept or decline the docs-only evidence at sign-off. The stashed/reapplied scan went from 41 stale hits to 14 permitted references, the exact no-AI text passed in both files, and docs and spelling passed locally and in frozen CI, but the behavioral gate exited 77 without a bundle test (`.oss-scanner/threat_model.md:610–612`, `SECURITY.md:42–45`, `gate-logs/C4-ci.log:83–108`, `gate-logs/C4-verify.log:7–10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the closing-balance hold independent of the recorded rejection reason so a reviewer does not pass an admission path that rejects a conflicting file early but leaves the suspect source bookable (`.oss-scanner/threat_model.md:153–165`, `.oss-scanner/threat_model.md:192–207`, `.oss-scanner/threat_model.md:808–826`, `docs/design/proposals/draft/0005-beancount-ledger.md:560–596`). |
| T1 Structure | PASS | The established section order and relative design links are intact, and the ledger and pipeline inventory distinguishes shipped components from the design, so reviewers are not asked to treat stubs as live controls (`.oss-scanner/threat_model.md:5–18`, `.oss-scanner/threat_model.md:47–56`, `.oss-scanner/threat_model.md:277–295`). |
| T2 Shape | PASS | The two security documents agree on the no-AI boundary and the independent changed-path check agrees with the frozen threat-model-touch gate (`SECURITY.md:42–48`, `.oss-scanner/threat_model.md:610–627`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Neither file changes runtime behavior, fixtures, or dependencies. The collection gate explicitly found nothing to check (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description was absent by design at Check. The contribution-artifact audit is deferred and must run at publish (`gate-logs/T4-contribution.log:8–10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by both affected paths before sign-off. The brief records threat-model history and a closed-unmerged PR check, but no SECURITY.md path history is shown, and the disposable target has only the snapshot commit and no remote (`brief.md:89`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the corrected rubric is ready to grade admission and later ledger changes. Those designed-only controls are not proven by a green docs scan (`.oss-scanner/threat_model.md:78–85`, `.oss-scanner/threat_model.md:293–295`). |

**C5 evidence.** Consider a different OFX conversion of an already admitted original for the same source and currency that also reports a different valid close on the same day. Proposal 0005 keeps the original-checksum rejection reason and still raises a source hold. Its independent scan covers parseable rejected statements and also checks different-date pairs where already admitted coverage suffices. The patch states the rejection and conflict rules separately but does not require the scan to run despite an earlier rejection or a failed ordinary balance check. The High rubric only catches admission despite a conflict, not a missing hold after rejection (`docs/design/proposals/draft/0005-beancount-ledger.md:425–452`, `docs/design/proposals/draft/0005-beancount-ledger.md:568–596`, `.oss-scanner/threat_model.md:162–165`, `.oss-scanner/threat_model.md:808–832`).

**Gate evidence.** The offline local `nox -s gate` rerun could not install Ruff, mypy, pytest, or the build dependencies. Typos, docs lint, the six docs-check tests, the relative-link check, and the ADR index passed locally. The frozen CI log shows the full gate passed on its own host with 746 tests passed, one historical GnuCash test skipped, and 15 deselected. This is a local toolchain limitation, not an undischarged dependency of the docs fix (`gate-logs/C4-ci.log:36–70`, `gate-logs/C4-ci.log:83–108`, `brief.md:84`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 145 / threat-model-onto-0005 (round 6)

Scope: the six sign-off repairs of iteration 5, judged on the patched
`.oss-scanner/threat_model.md` and `SECURITY.md` at `$PDCA_TARGET`, against proposal 0005,
chapter 14 and AGENTS.md.

## Evidence

- Attempted to refute the red→green evidence; could not. C4-verify exits 77 by design
  (`gate-logs/C4-verify.log`: "patch ships no test"). This is a docs-only slice, and the brief
  names that outcome in *Falsifiability*. It is not a defect. I re-ran the deterministic check
  from criterion 2 on the patched file and got 13 hits. Each one is an allowed category:
  - `.oss-scanner/threat_model.md:11` is (d), proposal 0001 superseded.
  - `:578-580` and `:855-856` are (b), the import rule with the B1 export-half exception.
  - `:660-661` is (a) and (c), the one-off conversion and the driver's converters.
  - `:669-682` and `:759` are (e), the leftovers, "do not extend".

  The no-AI sentence matches criterion 6 word for word at `.oss-scanner/threat_model.md:610-612`
  and `SECURITY.md:42-45`. The only network code in `src/` is `pipeline/paperless.py:37` and
  `:608` (`http.client`, one origin), and the only `subprocess` call is `secret-tool` at `:387`.
  So the invariant holds for the code as built. C4-ci is green (`gate-logs/C4-ci.log`: docs
  links 0 broken, ADR index 0 problems).
- I spot-checked every code citation the file adds, and each one holds:
  - `pyproject.toml:87-94`, the ruff ban;
  - `tests/test_import_boundary.py:3-4`, `:29`;
  - `tests/book/synthetic_book.py:10-11`, the `noqa: TID251` waiver;
  - `paperless.py:13-14`, `:326`, `:419`;
  - `trial.py:701`, `:878`;
  - `reader.py:37-38`;
  - the six `book/` stubs, and the seven 18-line `pipeline/` stubs named at `:55-56`.

## The six repairs

I tried to refute each repair and could not refute five of them:
- **Repair 1, read-back mismatch.** `.oss-scanner/threat_model.md:510-518` and the High at
  `:781-788` match 0005 `:1719-1722`, step 8 `:1913-1917`, `:2882` and `:3173-3174`. The matched-only
  batch is covered too: exit 6 with nothing to restore, 0005 `:280` and `:1688-1693`.
- **Repair 2, undo recovery.** `:478-491` and the High at `:792-798` match 0005 `:2056-2063`. The
  refusal exception says "a journal recovery (by `apply` or `undo`)" in all four places:
  `:565`, `:630`, `:835` and `:877`.
- **Repair 4, relinquished entries.** `:304-308`, `:499-505` and `:804-806` match 0005
  `:2134-2144`.
- **Repair 5, symbolic link.** `:443-449` and `:742-744` match 0005 `:2275-2281`, and ch.14
  `:159` is cited as the open item without being edited.
- **Repair 6, ambiguity flag.** `:869-873` matches AGENTS.md `:483` and `:495-497`.

Repair 3 does not hold in one case:

- NEEDS-HUMAN [impl] — **The rewritten *Conflicting balances* bullet says a hold is never
  raised in a case where 0005 requires one, and it leaves out the rule that every rejection
  still scans for holds.**
  - **The bullet.** `.oss-scanner/threat_model.md:163-165` ends: "The pair the balance check
    itself compares … is that check, whose failure rejects without a hold."
  - **What 0005 says.** 0005 `:591-594` says the statement's own check runs first, and that if
    it fails, "the statement is rejected without a hold and no pair … is evaluated (the scan
    above, same-date and over admitted coverage alone, **still runs and holds**)". 0005
    `:567-571` and `:693-698` widen this: every rejection, for any reason, still scans every
    readable statement of the file for cash correction markers and for end-of-day closing
    balances that conflict with an admitted one. It records their holds before stopping. 0005
    `:780-782` says the same for correction records "in every intact record of a file rejected
    for another reason".
  - **What the threat model says.** `grep -n -i 'scan\|rejected for another'` on the patched
    file returns nothing. Neither the admission bullet (`:86-115`, `:153-165`, `:192-194`) nor
    the High list (`:807-832`) carries the rule.
  - **Failing case.** Statement A is admitted with a closing balance of 1,000.00 EUR on
    31 March. Statement B, another export of the same account, states 950.00 EUR for 31 March.
    B's own opening→closing check fails, or B is rejected first for an unresolved overlap or
    for holding two statements. An implementation that stops at the first rejection reason
    raises no `balance_conflict` hold, so booking goes on into a source whose two files
    disagree. A reviewer grading against this file finds no rule broken, and `:163-165` even
    reads as endorsing "no hold".
  - **Fix.** One clause in the *Conflicting balances* bullet: "any rejection, this one
    included, still scans the file's readable statements for correction markers and for
    closing balances that conflict with an admitted one, and records their holds (0005 §5,
    `:567-571`, `:693-698`)". Also one High: "a rejected statement's correction marker or
    conflicting closing balance raises no hold".
  - **Scope.** This lies inside the bullet that repair 3 rewrote, so it is within this
    round's "fix exactly these six" mandate. If the human reads it as outside that mandate,
    defer it with an issue reference instead.

## The verdict

- I could not refute the verdict except on the point above. The sign-off premise that "the
  rewrite is otherwise sound" holds as far as my spot-checks went. Five of the six repairs are
  stated in the words of 0005, and the file makes no false claim about the tree that I found. I
  did not re-audit sections the human froze ("change nothing else"), and I raise no
  pre-existing or out-of-round item.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: issue 145 / threat-model-onto-0005

**Attacker-reachable inputs this diff touches: none.** The patch changes only
`.oss-scanner/threat_model.md` and `SECURITY.md`. It changes no code, test, fixture,
dependency or config. No statement line, memo, review-file edit, paperless response,
model output or rule pack reaches a changed line, so there is nothing to exploit.

The patch rewrites the rubric that this review and later reviews grade against, so I
checked that it doesn't quietly weaken any property or severity rating.

- **Cited code is accurate.** I checked every `path:line` in the new text against
  `$PDCA_TARGET` (base 80f10c1):
  - `src/autobook/book/reader.py:37-38`: plugins are the user's own configuration and
    the reader adds none.
  - `src/autobook/pipeline/paperless.py:13-14`, `:326` (`_origin`) and `:419`
    (`PaperlessClient`): the client connects only to the configured origin.
  - `src/autobook/pipeline/trial.py:701`, `:878`: `--paperless-url` is the only place a
    client gets built.
  - `pyproject.toml:87-94`: the `gnucash` and `ofxstatement` bans.
  - `tests/book/synthetic_book.py:10-11`: the `noqa: TID251` waivers.
  - `tests/test_import_boundary.py`: exists.

  No finding.
- **Trust boundaries match the design.** I compared each changed boundary with chapter
  14 and proposal 0005:
  - The new "plugin the main file names is trusted; a program or connection it opens at
    load is not a finding" exemption (threat_model.md *Where untrusted input enters*
    item 4, and the High bullets on no-AI mode and starting programs) matches chapter 14
    `docs/design/architecture/14-threat-model.md:54-55` ("Trusted, but concurrent") and
    `:97`.
  - The guards against `gpg` for an encrypted include, `insert_pythonpath` and the
    pickle cache are kept, and are still rated High when a program is started.
  - Making the review file's location the driver's job matches chapter 14 `:105` and
    `:161`.

  No finding.
- **Removed severity entries are replaced or no longer apply.** The entries removed
  were:
  - `SESSION_BREAK_LOCK` / live session;
  - review file or download left readable;
  - scheduled-transaction creation;
  - Imbalance;
  - "FITID collision drops a real transaction without a warning" (Medium);
  - "a refusal blocks GnuCash".

  Each one either names a GnuCash mechanism that no longer exists, or has a stricter
  replacement in the new text:
  - compare-before-replace, the checked exchange and the writer lock (High);
  - the exchange keeping file modes and ACLs, and staging and the journal being private
    (High);
  - an explicit amount on every posting and an exact sum (High);
  - bank-ID dedup that rejects a missing, duplicate or conflicting ID, with synthesised
    IDs not trusted (proposal 0005 §5, lines 685-771) (High);
  - a refusal that blocks bookkeeping (Medium).

  One case remains: a bank that reuses an FITID for a different line with the same
  date, amount and currency in a later statement is treated as a repeat. That is the
  design's stated trust in IDs the configuration declares bank-supplied (proposal 0005
  §5), not something this patch weakens. No finding.
- **SECURITY.md:39-48**: the no-AI / no-network statement is reworded to "nothing to a
  model backend; the only connection is to the configured paperless instance (`GET`
  only)". This matches the built client (`paperless.py:10-16`). It is more precise than
  "the no-network path", not looser. No finding.
- **Tests and gates.** No test is expected for a docs-only change. `C4-verify` is
  `unverifiable` because the patch ships no test, which is correct here. `C4-ci`
  (including the docs lint) passes, and `T2-threat-model` passes.

No security finding. Nothing needs a human decision from this review.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Accept or decline the docs-only evidence at sign-off. The stashed/reapplied scan went from 41 stale hits to 14 permitted references, the exact no-AI text passed in both files, and docs and spelling passed locally and in frozen CI, but the behavioral gate exited 77 without a bundle test (`.oss-scanner/threat_model.md:610–612`, `SECURITY.md:42–45`, `gate-logs/C4-ci.log:83–108`, `gate-logs/C4-verify.log:7–10`).
- [ ] C5 Causal adequacy — Make the closing-balance hold independent of the recorded rejection reason so a reviewer does not pass an admission path that rejects a conflicting file early but leaves the suspect source bookable (`.oss-scanner/threat_model.md:153–165`, `.oss-scanner/threat_model.md:192–207`, `.oss-scanner/threat_model.md:808–826`, `docs/design/proposals/draft/0005-beancount-ledger.md:560–596`).
- [x] T5 Judgment — Confirm prior art by both affected paths before sign-off. The brief records threat-model history and a closed-unmerged PR check, but no SECURITY.md path history is shown, and the disposable target has only the snapshot commit and no remote (`brief.md:89`).
- [x] Validation — fitness-to-purpose — Decide whether the corrected rubric is ready to grade admission and later ledger changes. Those designed-only controls are not proven by a green docs scan (`.oss-scanner/threat_model.md:78–85`, `.oss-scanner/threat_model.md:293–295`).
- [ ] **The rewritten *Conflicting balances* bullet says a hold is never raised in a case where 0005 requires one, and it leaves out the rule that every rejection still scans for holds.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md SECURITY.md)
- [x] **Criterion 2 leaves no allowed category for GnuCash-era code that is still in the tree. Combined with the "describes the code as built" rule, criteria 2 and 3 contradict each other.** AGENTS.md:15-19 says "parts of the tree still date from the GnuCash design: the stubs under `src/autobook/book/`, the tests under `tests/book/`, the test environment's `book` image, the `applier` nox session, and the linter's ban on `gnucash`". The stubs `book/applier.py`, `book/session.py` and `book/exporter.py` are on `origin/main`. `book/applier.py:8` says "Book-process module. It does not import `gnucash` yet". ch.5 `05-building-block-view.md:30,33` names `session`, `exporter` and `applier` as historical stubs. The brief's own invariant (`:69`) says that where the design and the code differ, the file "describes the code". Yet criterion 2 (a)–(d) gives Do nowhere to put "the `book/` stubs are GnuCash-era leftovers named `applier`/`exporter`/`session`; do not extend". Do must either break the "applier" grep or leave the leftovers out. Leaving them out means a security reviewer who sees a patch touching `book/applier.py` gets no guidance. Revise: add a category (e) for leftovers in AGENTS.md:15-19 / ch.5:30-33, stated as "historical, do not extend". Or say explicitly that the stubs go unmentioned.
- [x] **Criterion 2(b) misstates the import rule it mandates.** The brief requires the wording "nothing imports `ofxstatement` or `gnucash`; only the ledger package imports `beancount`". AGENTS.md:121-122 says "**Nothing imports `gnucash`**, except the export half of the one-off conversion tool". The review rubric at AGENTS.md:681-682 flags "`ofxstatement` or `gnucash` imported anywhere but the conversion's export half". The criterion's wording follows `src/autobook/__init__.py:7-8` instead. A threat model graded against (b) would mark the B1 conversion's legitimate `gnucash` import as a finding. Revise (b) to carry AGENTS.md's exception, and tie it to (a).
- [x] **SECURITY.md is cited as a source but is itself stale, and the brief rewrites only `:42-43`.** Brief `:69` lists "SECURITY.md scope" among the sources of truth, and criterion 1 has the threat model link to SECURITY.md "for reporting". But SECURITY.md:73-77 (*In scope*) still lists "the book process (exporter and applier) … the launcher wrapper … statement admission (checksum verification, temporary files) … stamping". Line 3 says "currently a design with no implementation", line 16 says "write under a live GnuCash session", and lines 79-80 put GnuCash itself out of scope. After this patch the two files the brief says must "agree" (criterion 6) will disagree on scope. The threat model will also link readers to a scope section that describes the design it just retired. The brief doesn't need to fix all of SECURITY.md, which would be a second change. It does need to (i) drop "SECURITY.md scope" as a source for the rewrite, and (ii) name the stale SECURITY.md scope as a known follow-up, under *out of scope* with an issue to open. Otherwise Check can't tell whether leaving it was intentional.
- [x] **The no-AI rewording (criterion 6) covers only two files, but the repo states the invariant in more places.** README.md:73-74 says "Running with **no LLM at all** is a first-class configuration". `01-introduction-and-goals.md:130` and `04-solution-strategy.md:46` call no-AI mode first-class. None of these claims "no network" literally, so this is not a contradiction today. But the brief's out-of-scope line "adding a no-AI setting to code. No such setting exists yet" means the new invariant constrains a mode that has no definition anywhere. The criterion 6 sentence "opens none when no paperless instance is configured" is checkable only by reading, and the brief's own *Falsifiability* admits that criterion 6 is RED/GREEN only by grep on `:224`. Acceptable for docs, but the human should confirm that "configured paperless instance" is defined somewhere a reviewer can check: `pipeline/paperless.py` config, or ch.5:586 ("that opens a network connection"). Otherwise criterion 6 is close to vibes.
- [x] **"Every GnuCash term goes" (criterion 7) conflicts with the bullets the scope keeps verbatim.** The scope keeps the linkage-backtest bullet `:76-91` "as it stands", and `:81` says "nothing to the book, staging or paperless". "The book" is the GnuCash-era term that criterion 4 removes from the *Trusted* list ("not 'the book'"). The criterion 2 grep doesn't catch "book", so the gate stays green either way, and Check has to guess which instruction wins. Revise: either allow `:81` to say "the ledger", alongside the `:75` "applier" exception, or state that "book" in kept bullets is tolerated.
- [ ] size backstop — this slice is behaving oversized: 5 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] T5 Judgment — Confirm prior-art coverage for both affected paths — the brief records the threat-model file’s merged history and no competing work, but the supplied one-commit snapshot has no remote or PR refs to corroborate merged and closed/rejected work or show a merged-history check for `SECURITY.md` (`brief.md:89`).
- [x] Low (rubric gap; the brief made it). Lines `.oss-scanner/threat_model.md:298-428` (*What must hold*) and `:555-594` (severity).
- [x] T5 Judgment — Confirm prior-art coverage for both changed paths before relying on it to rule out duplicate or rejected work. Plan records the threat-model history and says no PR was closed unmerged, but has no merged-history result for SECURITY.md, and the one-commit local target cannot verify either path’s remote history (`brief.md:89`).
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
- Iteration delta (if iterating): Rewrite is otherwise sound; fix only these two small points, change nothing else: 1. Conflicting balances (threat_model.md *Conflicting balances* bullet, ~:180-182): drop the implication that a failed own balance check means "no hold" overall. Add the 0005 §5 rule (`0005-beancount-ledger.md:567-571`, `:591-594`, `:693-698`, `:780-782`): any rejection, for any reason, still scans the file's readable statements for correction markers and for closing balances that conflict with an admitted one, and records their holds before stopping. Add a matching High: "a rejected statement's correction marker or conflicting closing balance raises no hold". 2. No-AI sentence (threat_model.md ~:708 and SECURITY.md ~:42): scope the second sentence to no-AI mode, e.g. "In no-AI mode, the only network connection Autobook opens is to the configured paperless-ngx instance …", so it does not contradict a configured model backend in AI mode. Keep the rest of the option-(a) wording and the definitions unchanged; both files must still agree.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
