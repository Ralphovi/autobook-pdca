# Brief — issue 113 / github-setup-onto-ledger

> The Plan artifact (docs 02 §PLAN). Human-authored. Do reads ONLY this file.
> The field labels below are parsed by the driver — keep the `- **Label:** value`
> shape. The success criterion is the load-bearing field: it is the sentence
> Check tests "did this work" against.

- **Slug:** github-setup-onto-ledger
- **Defect:** The repository's issue intake still describes the GnuCash design, so new issues are written and triaged against a scope Autobook no longer has. On `origin/main` (`80f10c1`):
  - **`.github/ISSUE_TEMPLATE/enhancement.yml:11-25`** says:
    - "Everything structural stays in GnuCash … Autobook detects the need and hands off";
    - "Securities transactions and splits denominated in a currency other than the account's are **permanently out of scope**", which ADR-0006 / proposal 0005 §18 reversed (S1, S2, FX);
    - it links proposal 0001 "as amended by" 0002.
    `:45-48` asks "Does GnuCash already do this?".
  - **`.github/ISSUE_TEMPLATE/config.yml:7-9`**: a "Bug in GnuCash itself" link to bugs.gnucash.org. `:10-12` sends parsing bugs to `kedder/ofxstatement` with "Statement formats are handled by ofxstatement plugins", but under 0005 the **driver** (a separate project) converts statements, and Autobook reads OFX.
  - **`.github/ISSUE_TEMPLATE/bug.yml`**:
    - "write to a book" (`:16`);
    - stage options "Statement source / admission (paperless-ngx or files)" and "Book process (export, or applier writing to the book)" (`:42`, `:51`);
    - "Versions: Autobook, GnuCash, Python, and OS" with a GnuCash placeholder (`:59-61`);
    - a "Book backend: xml / sqlite3 / postgres / mysql" field (`:66-70`).
  - **Triage bot:**
    - `.github/triage/prompt.md:1` describes "bank-statement imports into GnuCash", "a separate book process (exporter and applier)", and statements coming from paperless.
    - The severity text (`:16`) names "written under a live GnuCash session, or its lock broken", "a scheduled-transaction occurrence created" and "the reconciled flag".
    - The area list has `book` as "the book process: session, exporter, applier…" (`:42`) and `launcher` (`:43`). There is no launcher any more: sequencing is the driver's (ch.5 §5.4). `contracts` (`:41`) is "between pipeline and book process". `correlator` (`:35`) still lists "scheduled transactions", which 0005 drops (`0005-beancount-ledger.md:110` "no scheduled transactions"; `:3430`).
    - The `booking_integrity` override flag (`:53`) ends "corrupt a book or set the reconciled flag".
    - `.github/triage/labels.json:24-25` describes `area:book` and `area:launcher` the same way. `:23` describes `area:contracts` as "between the pipeline and the book process". `:4` describes `sev:critical` as "…corrupted book, reconciled flag set…".
    - The redaction rule's comment and message say "GnuCash account path" / "an account from a GnuCash chart of accounts" (`.github/triage/triage_priority.py:10`, `:576`, `:609-610`). So does `.github/workflows/triage-priority.yml:17-18`.
  - **`.github/PULL_REQUEST_TEMPLATE.md:17`**: "I ran `nox -s applier` / `nox -s live` (only if this touches the book process or paperless …)". Under 0005 the `applier` session exists only for the B1 conversion's export half (ch.5 §5.1).
  - **ADR-0003** (`docs/design/adr/0003-issue-priority-and-automated-triage.md`, status **Proposed**, so editable under `docs-immutability.yml`) is the written rule the prompt and labels follow. It carries the same text:
    - `:23` "bugs in GnuCash or in statement parsing";
    - the severity table `:35` ("live GnuCash session");
    - the area list with `area:book` (book process) and `area:launcher` `:50`;
    - the booking-integrity override `:70` ("corrupt a book or set the reconciled flag");
    - §5's redaction bullet `:94` ("a GnuCash account path under a standard top-level account");
    - the worked examples `:114-116` ("committed to book", "An XML book batch", "the GnuCash GUI holds the lock");
    - `:127` "a GnuCash account path".
  The milestone part of the issue is already done by hand (2026-11-29, per the issue body; checked at Plan: milestones 02 and 07 are gone, 14–16 exist).
- **Success criterion:** With the patch applied:
  1. **No GnuCash scope in intake or triage.** `git grep -n -i -E 'gnucash|book process|applier|launcher|exporter|scheduled.transaction|reconciled.flag|book backend|SESSION' -- .github/ISSUE_TEMPLATE .github/PULL_REQUEST_TEMPLATE.md .github/triage .github/workflows/triage-priority.yml .github/workflows/triage-new-issue.yml docs/design/adr/0003-issue-priority-and-automated-triage.md` returns only lines that name the one-off GnuCash conversion (B1, proposal 0005 §14) as such. On `origin/main` (`80f10c1`) it returns 35 lines, among them every grep-visible location in *Defect* (re-run at Plan revision). The pattern is `reconciled.flag`, not bare `reconciled`: under 0005 "reconciled" is live ledger wording for S2 trades (`0005:973`, `:3286`), so restated text may use it.
  2. **The templates describe the ledger design.**
     - `enhancement.yml` states Autobook's scope as proposal 0005 §1 does: OFX statements in, transactions proposed and, after review, written to one owned file of the user's Beancount ledger. Securities and foreign currency are in scope in phases (ADR-0006, 0005 §18), not "permanently out of scope". It links proposal 0005 (with 0002 and 0004 as 0005 lists them) and `docs/design/architecture/`.
     - The "Does GnuCash already do this?" field becomes "Does the ledger, Fava or the driver already do this?" Same purpose: a handoff may be the right answer.
     - `config.yml` drops the GnuCash link. It keeps the security link. The parsing link says a wrong amount, date or FITID in the OFX file is the **converter's** (the driver's) and points to `https://github.com/kedder/ofxstatement` as the converter framework. It names no bank, plugin or institution (Ralphovi/autobook#152, institution-neutral). It gives **no URL** for the driver, only "the driver, a separate project" (human decision at Plan).
     - `bug.yml`: "a write to the ledger" replaces "a write to a book". The stage options follow ch.5's blocks:
       - "Statement input / admission (OFX files)";
       - normalisation; each classification tier; correlation;
       - bill matching (paperless-ngx); staging or dedup; review file;
       - "Ledger (reader, or writer writing to the owned file)";
       - `autobook` command line; not sure.
       "Versions" asks for Autobook, Beancount, Python and OS, with a placeholder free of GnuCash. The *Book backend* field is gone.
  3. **The triage bot classifies against the ledger design.**
     - `prompt.md:1` describes Autobook per 0005 §3: one process; the ledger package (reader and writer) is the only part that imports `beancount`; the driver hands over OFX files; bills come from paperless.
     - Severity `critical` keeps its meaning in ledger terms, as ch.14 §14.3 and AGENTS.md state them: an entry written that the user did not approve or that differs from what was shown; booked twice or lost; reported applied without read-back; a ledger file other than the owned file changed, an entry Autobook did not create changed, or the owned file's write not compared before the exchange; a float or an assumed currency; personal data leaving the machine; an unattended run touching a real ledger.
     - Reach `common` and `edge` (`prompt.md:25-26`, ADR-0003 `:44-45`) say "ledger", not "book". The "backend" example, which meant GnuCash's storage backends, is dropped from "an unusual ledger (currency, structure, plugins)". This applies to both files.
     - `labels.json`'s `sev:critical` description is restated in the same ledger terms (no "corrupted book", no "reconciled flag").
     - The `correlator` area (`prompt.md:35`) drops "scheduled transactions" (0005 `:110`); recurring debits are ordinary rule candidates (0005 `:3447`). This is a deliberate area-definition change; the PR body names it.
     - The `booking_integrity` flag (`prompt.md:53`) is restated in ledger terms (e.g. "…skip the read-back, change a ledger file other than the owned file or an entry Autobook did not create"). Its meaning — what raises the P1 floor — and the floor itself are unchanged.
     - `area:launcher` is removed from `prompt.md` and `labels.json`. `area:book` is described as "the ledger package: reader, writer, read-back, assertions, undo (5.3)", and `area:contracts` as between the pipeline and the ledger package. No label name changes, so labels already on issues stay valid.
     - The account-path comment and the held-back message say "a ledger account path" (ADR-0003 `:94` and `:127` likewise), for example `Expenses:Medical` or a renamed root such as `Ausgaben:Arzt`. The regex `_ACCOUNT_PATH` (`triage_priority.py:581-584`) already covers Beancount's default roots and the German names and **does not change**.
  4. **ADR-0003 says the same as the bot.** Every location listed under *Defect* in ADR-0003 is restated in ledger terms. The `area:launcher` entry is removed. The worked examples become ledger cases: for example, "a crash between the exchange and marking rows applied re-creates entries on re-run", "a batch reported applied that the read-back never confirmed", "the owned file replaced without the compare-before-exchange check". Each keeps its current severity, reach and priority. The booking-integrity override (`:70`) gets the same ledger restatement as `prompt.md:53`. The decision (two dimensions, the P0–P3 table, the overrides' **meaning and floors**, the bot's job split) is unchanged; only the overrides' GnuCash **wording** changes.
  5. The triage bot's tests pass: `python3 -I -m unittest discover -s .github/triage -v`, the command of the `test` job (`.github/workflows/triage-priority.yml:78-90`, Python 3.14 in CI; the local interpreter is 3.14 as well), run on a PR touching `.github/triage`. `engine/nox.sh gate` (C4-ci) passes — `engine/nox.sh` is this **harness's** script (the autobook-pdca checkout), not the target's; the driver runs it against the target checkout, where it wraps the target's `noxfile.py`. It must pass including typos and the docs checks (`docs_links.py`, `adr_index.py`; ADR-0003's status stays **Proposed**).
- **Falsifiability:** C4-verify **cannot** go red→green here, by design: `engine/scripts/run-verify.sh` (this harness) classifies `.github/*`, `docs/*` and `*.md` as non-behavioural. `.github/triage/test_*.py` does not match its `tests/**/test_*.py` pattern either, so the bundle reports UNVERIFIABLE (77) to §6, and the human clears it at sign-off. The deterministic red→green is criterion 1's grep: RED on `origin/main` today, GREEN only once every hit is a B1-conversion mention. Criterion 5 is the regression guard: the triage suite must stay green, since `prompt.md`, `labels.json` and `triage_priority.py` feed the bot's schema (`area_names`, `triage_priority.py:110`). Do runs it, and Check's C4-ci does not cover it (it is not in `nox -s gate`). Criteria 2–4 are a reading check against the cited sources. That is the honest posture for an intake and wording slice, not a Plan-blocking gap.
- **Invariant to restore:** Every artifact that shapes how an issue is filed or triaged states the design in force (proposal 0005), so no new issue is typed, scoped or prioritised against the GnuCash design. Sources: proposal 0005 §1, §3 and *Relation to the other proposals*; ADR-0006 (securities and FX in scope); ch.14 §14.3 (the triage-bot rows); ADR-0003 (the triage rules, still Proposed). Self-test: fixing one template cannot satisfy this, because it spans the three templates, the bot's prompt, labels and messages, and the ADR they implement.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** none
- **Conflicts with:** none
- **Ordering note:** Wave 1. It touches only `.github/` and ADR-0003, which no other bundle of this batch edits. #145 edits `.oss-scanner/threat_model.md` and SECURITY.md, #114 edits the diagrams, and #30/#31 edit `src/` and the design chapters. Ch.14's triage-bot rows mention no GnuCash, so this bundle leaves ch.14 alone.
- **Surfaces:** data
- **Difficulty:** medium. Wording only, but across nine files in three places: the templates, the bot (prompt, labels, script messages, workflow comment) and ADR-0003. They must agree with each other, and the bot's area set is read from `labels.json` into its JSON schema.
- **Scope:** Restate the GitHub intake and triage artifacts for the ledger design. The files are:
  - `.github/ISSUE_TEMPLATE/enhancement.yml`, `config.yml` and `bug.yml`;
  - `.github/PULL_REQUEST_TEMPLATE.md:17`: the checkbox applies to a change to the B1 conversion's export half or to paperless, not to "the book process";
  - `.github/triage/prompt.md` and `labels.json`;
  - the comment and docstring at `triage_priority.py:10` and `:576-580`, and the held-back message at `:609-610`;
  - the comment at `.github/workflows/triage-priority.yml:17-18`;
  - ADR-0003.
  The templates stay institution-neutral: no bank, plugin or institution name. / out of scope:
  - **the milestones**, already done by hand;
  - **GitHub label objects.** The workflow never edits or deletes an existing label (`labels.json:2`), so deleting the `area:launcher` label and updating the `sev:critical`, `area:book` and `area:contracts` label descriptions on GitHub are tracker actions for the human (`gh label delete area:launcher`, `gh label edit sev:critical --description …`, `gh label edit area:book --description …`, `gh label edit area:contracts --description …`); the PR body lists all four. Only closed #73 carries `area:launcher`.
  - any change to `_ACCOUNT_PATH`, the priority table, the overrides' meaning or floors (their wording is restated, see criteria 3–4), or the bot's job split;
  - ch.14 and the threat model (#145);
- **Repro instruction:** On `origin/main` (`80f10c1`), run the grep of criterion 1. Open `enhancement.yml:19-20` ("permanently out of scope") against ADR-0006, and `prompt.md:43` (`launcher`) against ch.5 §5.4 ("There is no launcher script").
- **External dependencies:** none
- **Test file:** .github/triage/test_triage_priority.py (existing suite, a regression guard only; no new test is required, and C4-verify reports UNVERIFIABLE by design, see *Falsifiability*)
- **Citations expected:** Do must cite path:line on `main` for every change. Peers to mirror:
  - the severity wording in ledger terms: ch.14 §14.3 rows, `docs/design/architecture/14-threat-model.md:66-112`;
  - the scope sentence: proposal 0005 §1, `docs/design/proposals/draft/0005-beancount-ledger.md:94`;
  - the block names for `bug.yml`'s stages: ch.5's package layout, `docs/design/architecture/05-building-block-view.md:24-30`.
- **Prior-art check (triage cycles):** By path. `.github/ISSUE_TEMPLATE/` and `.github/triage/` were last changed by the triage fixes (#99, `8678257` and before), all pre-0005. ADR-0003 has not changed since 0005 merged. No open PR, and no closed-unmerged PRs in the repository. The issue's milestone half was done by hand on 2026-11-29.
- **Disposition hint:** likely-fix
- **Plan-review response:** Revision pass (#301) addressed all five findings: the override wording (`prompt.md:53`, ADR `:70`) is now in *Defect* and criteria 3–4, restated in wording while meaning and floor stay; `labels.json:4`, `prompt.md:35`/`:41` and ADR `:94` added to *Defect*; `sev:critical` and `area:contracts` added to the human's label follow-ups; grep tightened to `reconciled.flag`; criterion 5 now uses CI's exact command and says `engine/nox.sh` is the harness's. Line numbers refer to `origin/main` `80f10c1`, not to `sources/`, which is older.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept the independent 35→1 wording check and 137 passing triage tests for this slice — the sole hit is the allowed B1 reference (`.github/PULL_REQUEST_TEMPLATE.md:17`), and the generic pytest verifier did not run a bundle regression (`gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Disambiguate the old `backend` example in the `reach:edge` label — manual triagers can still read it as a retired ledger storage backend, while the prompt and ADR distinguish ledger plugins from a model backend (`.github/triage/labels.json:11`, `.github/triage/prompt.md:26`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:45`).; `.github/triage/triage_priority.py:127` still tells the model "what goes wrong for the user's **book** or data". This text is in the JSON schema sent with every classify call. It is the same kind of "book" wording that criterion 3 has the patch change to "ledger" in `prompt.md:25-26` and ADR-0003 `:44-45`. It is next to lines this diff edits (`:10`, `:576-610`), but the brief's *Scope* list leaves it out and the criterion-1 pattern does not match a bare `book`, so no gate catches it. The fix is one word, `book` → `ledger`. No test pins this string. Low stakes; the builder may decline it with a recorded reason.. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept the independent 35→1 wording result as the red→green evidence for this slice — the sole hit is the allowed B1 reference, and the generic verifier ran no bundle regression (`.github/PULL_REQUEST_TEMPLATE.md:17`, `gate-logs/C4-verify.log:10`, `brief.md:62`).; C5 Causal adequacy — Explicitly include a bypassed compare-before-exchange check in both booking-integrity definitions — the ADR example promises the P1 floor, but the omitted flag can leave even a critical/edge deferred case at P2 (`.github/triage/prompt.md:52`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:70`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:116`, `.github/triage/triage_priority.py:219`).. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
