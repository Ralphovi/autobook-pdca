# Result — issue 113 / github-setup-onto-ledger

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The repository's issue intake still describes the GnuCash design, so new issues are written and triaged against a scope Autobook no longer has. On `origin/main` (`80f10c1`):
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
- Success criterion: With the patch applied:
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
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Restate the GitHub intake and triage artifacts for the ledger design. The files are:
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

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: .github/ISSUE_TEMPLATE/bug.yml .github/ISSUE_TEMPLATE/config.yml .github/ISSUE_TEMPLATE/en
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #113 updates GitHub issue intake and automated triage to match Autobook’s Beancount ledger design.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable wording check and preserves the priority policy. Its intake scope matches proposal `docs/design/proposals/draft/0005-beancount-ledger.md:94` and the phased scope in `docs/design/adr/0006-securities-and-foreign-currency-in-scope.md:52`. |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the brief’s exact grep returned 35 obsolete hits, including the GnuCash handoff and launcher guidance that would misdirect reporters and triage (`.github/ISSUE_TEMPLATE/enhancement.yml:53`, `docs/design/architecture/05-building-block-view.md:37`). |
| C3 Change | PASS | All nine edited paths are within the intake and triage slice. ADR-0003 remains Proposed and its priority table and job split are unchanged (`docs/design/adr/0003-issue-priority-and-automated-triage.md:4`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:52`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:75`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept the independent 35→1 wording check and 137 passing triage tests for this slice — the sole hit is the allowed B1 reference (`.github/PULL_REQUEST_TEMPLATE.md:17`), and the generic pytest verifier did not run a bundle regression (`gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Disambiguate the old `backend` example in the `reach:edge` label — manual triagers can still read it as a retired ledger storage backend, while the prompt and ADR distinguish ledger plugins from a model backend (`.github/triage/labels.json:11`, `.github/triage/prompt.md:26`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:45`). |
| T1 Structure | PASS | Both issue forms parse, keep their type labels and have unique field IDs. The handoff and ledger-stage fields agree with where the work belongs (`.github/ISSUE_TEMPLATE/enhancement.yml:50`, `.github/ISSUE_TEMPLATE/bug.yml:37`, `docs/design/architecture/05-building-block-view.md:24`). |
| T2 Shape | PASS | The threat-model gate found no relevant path change, and the executable triage comparison and synthetic checks confirm the rewritten account notice does not change filtering or model-call permissions (`gate-logs/T2-threat-model.log:10`, `.github/triage/triage_priority.py:581`, `.github/triage/triage_priority.py:753`). |
| T3 Runtime | PASS | The prompt, ADR, model schema and apply allowlist agree on 14 areas, with only launcher removed. English and German account paths still take the no-model, no-echo path in the offline check (`.github/triage/triage_priority.py:110`, `.github/triage/triage_priority.py:617`, `.github/triage/triage_priority.py:653`). |
| T4 Contribution | N/A | The PR description was absent by design at Check. The contribution artifacts receive their substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm merged and closed or rejected work by all nine affected paths before relying on the prior-art claim — the brief records the check, but per-path history in the supplied target returned only the synthetic base commit and no tracker history (`brief.md:89`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the forms and triage wording give reporters the right ledger guidance, and whether to reconcile the live reach labels alongside the planned tracker edits — the bot never updates an existing label, so both old reach descriptions can otherwise persist (`.github/ISSUE_TEMPLATE/enhancement.yml:11`, `.github/triage/labels.json:10`, `.github/triage/triage_priority.py:911`). |

Evidence and sign-off notes

- Stashed and restored the patch in the disposable target, whose synthetic base identifies `80f10c1`. Re-ran the brief’s exact grep and `python3 -I -m unittest discover -s .github/triage -v` on Python 3.14.4. The restored patch passed `git diff --check` and the reverse-apply check. C5’s capability-probe smell test did not fire.
- Local `nox -s gate` ran spelling and docs successfully, including the ADR index and link checks. Its remaining sessions stopped during dependency installation because the runner could not resolve Ruff, mypy, pytest or hatchling. This is a host limitation. The frozen run completed all eight sessions and reports 746 core tests passed, one skipped and 15 deselected (`gate-logs/C4-ci.log:69`, `gate-logs/C4-ci.log:100`). The collection gate correctly skipped collection because no test, dependency or testenv file changed (`gate-logs/C4-testenv-collect.log:10`).
- At sign-off, preview the Bug and Enhancement forms in GitHub’s issue chooser once the revised templates are available on the default branch. Check that the bug form offers OFX admission and the owned-file writer, the enhancement form points to the phased ledger scope, and the chooser routes bad OFX data to the converter while retaining private security reporting. The independent local YAML and link-target checks passed, but they do not exercise GitHub’s rendering or a live model’s classification.
- Compare live descriptions with `.github/triage/labels.json` using `gh label list --repo Ralphovi/autobook --limit 500 --json name,description`. With the prior labels present in a stubbed tracker, the real `ensure_labels` only listed labels. The repository descriptions changed for `sev:critical`, `area:book`, `area:contracts`, `reach:common` and `reach:edge`, and the repository removed `area:launcher`. Keep any live reconciliation as a maintainer follow-up, outside the patch.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 113 / github-setup-onto-ledger

I could not refute the fix. I tried to break the evidence, the wording and the bot's runtime path. The patch does what the brief asks. There is one small leftover the builder could fix in a second, and two notes that need no action.

## Evidence I re-ran (against `$PDCA_TARGET`, patch applied over `80f10c1`)

- **Criterion 1 grep, red to green, confirmed.** On `HEAD` (pre-fix) the grep finds **35** lines, as the brief says. With the patch applied it finds **1**: `.github/PULL_REQUEST_TEMPLATE.md:17`. That line names "the one-off GnuCash conversion (B1, proposal 0005 §14)", which the criterion allows. The check is not circular: the grep runs over the real files the bot and GitHub read, not over a copy.
- **Criterion 5, confirmed.** `python3 -I -m unittest discover -s .github/triage` on Python 3.14.4 ran 137 tests, all OK. `gate-logs/C4-ci.log` shows all 8 sessions passing, including `typos` and `docs`. ADR-0003 still has `status: Proposed` (`docs/design/adr/0003-issue-priority-and-automated-triage.md:4`).
- **C4-verify UNVERIFIABLE (exit 77) is expected.** The patch changes no test that run-verify picks up (`gate-logs/C4-verify.log`). The brief's *Falsifiability* section predicted exactly this. It is not a refutation.
- **Bot schema and runtime path checked.** `area_names` (`.github/triage/triage_priority.py:110-111`) reads `labels.json`, so removing `area:launcher` shrinks the model's area enum on its own. No code or test refers to `launcher` (grep of `.github/triage`). An issue that already carries `area:launcher` (only closed #73) keeps it through `have_areas` (`triage_priority.py:441`, `:477`). The only owner key is `"*"` (`labels.json:39-41`), so assignment cannot break.
- **Label length checked.** The new `sev:critical` description is exactly 100 characters (`.github/triage/labels.json:4`). That is the limit `labels.json:2` states, so it is allowed, with no room left.
- **Links and scope text checked.** Every link in `enhancement.yml:22-30` (ADR-0006, proposals 0005, 0002 and 0004) points to a file that exists. The scope paragraph and the handoff list (`enhancement.yml:11-19`) match proposal 0005 §1 (`docs/design/proposals/draft/0005-beancount-ledger.md:94-115`). "0002 and 0004 as it lists them" matches `0005:3436-3452`.

## Findings

- NEEDS-HUMAN [impl] — `.github/triage/triage_priority.py:127` still tells the model "what goes wrong for the user's **book** or data". This text is in the JSON schema sent with every classify call. It is the same kind of "book" wording that criterion 3 has the patch change to "ledger" in `prompt.md:25-26` and ADR-0003 `:44-45`. It is next to lines this diff edits (`:10`, `:576-610`), but the brief's *Scope* list leaves it out and the criterion-1 pattern does not match a bare `book`, so no gate catches it. The fix is one word, `book` → `ledger`. No test pins this string. Low stakes; the builder may decline it with a recorded reason.
- Note, no action needed — `.github/triage/prompt.md:16` and ADR-0003 `:35` describe the compare check as "the owned file is replaced without the write being compared before the exchange". That garbles ch.14 §14.3, where every loaded file's SHA-256 is compared before the replace and the exchange is a checked `RENAME_EXCHANGE` (`docs/design/architecture/14-threat-model.md:71-73`). The rubric's own class, "a plain rename instead of a checked exchange", is not named. An issue that reports only "the writer uses `os.replace`" could therefore be labelled `major` rather than `critical`. The wording follows the brief's criterion 3 almost word for word, and the case still reaches `critical` through "lost" once the editor-save race is shown. So I am not counting it as a refutation; at most it is a wording polish.
- Note, settled at Plan — `.github/ISSUE_TEMPLATE/config.yml:7-9` labels the link "Wrong data in the OFX file", says the fix is the driver's, but links to `kedder/ofxstatement`. A user whose bank plugin wrote a wrong date will click it and file the bug against the framework's core repository. The old text pointed to "the plugin" instead. The brief records this shape as a human decision at Plan (no driver URL, no plugin name, #152), so I am not raising it again.

## Reviewer claims I tried to break

- **The overrides keep their meaning (criteria 3-4).** The `booking_integrity` text drops "corrupt a book" and the reconciled flag. I tested whether real ledger cases would lose the P1 floor:
  - an apply that leaves the ledger unloadable: covered by "skip the read-back" and "unverified";
  - undo removing a user's entry: covered by "an entry Autobook did not create";
  - the compare check being skipped (ADR worked example row 3, `0003:116`): covered by "unverified booking" and "lose a transaction".

  I found no ch.14 integrity row that falls out of the floor.
- **The worked examples keep their severity, reach and priority (`0003:114-116`).** All three new rows keep critical/edge+override/P1, critical/common/P0 and critical/edge+override/P1. Each describes a real 0005 failure mode in ch.14 §14.3.

Tried to refute: the red-to-green grep, the triage suite, the bot's area schema and existing-label path, the label length limit, the links, the scope fidelity to 0005 §1, and the override and severity meanings. I could not refute any of them.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 113 / github-setup-onto-ledger

**Attacker-reachable inputs this diff touches: none from the threat model's "Where untrusted input enters" list.** The patch changes only issue/PR templates, triage label descriptions, the triage prompt's wording, comments and one static hold-back message in `.github/triage/triage_priority.py`, the workflow's header comment, and ADR-0003's text. No statement, memo, FITID, model output, rule pack, review file, paperless or ledger code path is touched. The one place hostile text does flow through changed files is the issue-triage bot (any GitHub user controls the issue title and body). That surface sits outside the runtime threat model and is governed by ADR-0003 §5, so I checked it below anyway.

## What I checked

- **Hold-back filter (keeps IBANs, credentials and account paths away from the model).** `target/.github/triage/triage_priority.py:581-584`: the `_ACCOUNT_PATH` regex itself is unchanged. Only the comment above it (`:576-580`) and the `"account"` message text (`:609-613`) changed. The regex already covers all five Beancount default roots (`Assets|Liabilities|Equity|Income|Expenses`) plus the German roots, so a synthetic `Expenses:Health:Dentist` in an issue body is still held back before any model call. The new message is a static string and does not echo the match. Accounts under user-renamed roots are still not recognised. ADR-0003 already records that as accepted residual risk, and this patch does not widen it. **No finding.**
- **Prompt (`.github/triage/prompt.md`).** Only the product description, the severity/reach wording and the area list changed. The rule that issue text arrives inside `<issue>` tags and must be treated as data is unchanged. No new instruction would let issue text steer labels, assignees or comments. The model's output is still constrained by `verdict_schema(areas)` and `validate()` (`triage_priority.py:122-204`) and by `check_plan()` (`:634-664`) on the write side. **No finding.**
- **Removing the `area:launcher` label (`labels.json`).** The allowed areas come from `labels.json` (`area_names`, `triage_priority.py:110`), so the schema enum and the plan validator shrink together. On a re-run, an issue that already carries `area:launcher` keeps it (`:441-445`) and falls back to the `"*"` owner (`:477-478`). It is never re-added or rejected by `check_plan`, and labels are never deleted. No new way to forge or escalate a label. **No finding.**
- **Label description length.** All descriptions are still ≤100 characters (checked by script; the test at `test_triage_priority.py:615` enforces it, and the gate log `gate-logs/C4-ci.log` shows `nox -s gate` passing). Not a security item, but it confirms the label-creation step won't fail.
- **Issue templates.** `bug.yml` still sends a wrong or unapproved ledger write, or anything that could leak data, to the private security policy. The synthetic-data guidance and the hygiene checkbox are untouched. The `config.yml` contact link to `kedder/ofxstatement` existed before this patch with the same URL. Only its wording changed, and it does not newly invite anyone to paste real statements. **No finding.**
- **Workflow (`.github/workflows/triage-priority.yml`).** Only a comment changed. Permissions, triggers and secrets are unchanged. **No finding.**
- **Test coverage.** `C4-verify` is `unverifiable` because the patch ships no test. That fits a docs/templates-only change with no security-relevant behaviour. The existing triage tests (`test_triage_priority.py`) still cover hold-back and label validation and pass in the gate run.

## Findings

None. No attacker-reachable input from the threat model is touched, and the triage bot's untrusted-input handling (hold-back regex, schema enum, plan validation) works exactly as before.

(Not raised: `.oss-scanner/threat_model.md` still describes the GnuCash design. Updating it is outside this brief's scope, and the threat model's own "Known gaps" / design-vs-code note covers it.)

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Accept the independent 35→1 wording check and 137 passing triage tests for this slice — the sole hit is the allowed B1 reference (`.github/PULL_REQUEST_TEMPLATE.md:17`), and the generic pytest verifier did not run a bundle regression (`gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Disambiguate the old `backend` example in the `reach:edge` label — manual triagers can still read it as a retired ledger storage backend, while the prompt and ADR distinguish ledger plugins from a model backend (`.github/triage/labels.json:11`, `.github/triage/prompt.md:26`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:45`).
- [ ] T5 Judgment — Confirm merged and closed or rejected work by all nine affected paths before relying on the prior-art claim — the brief records the check, but per-path history in the supplied target returned only the synthetic base commit and no tracker history (`brief.md:89`).
- [ ] Validation — fitness-to-purpose — Decide whether the forms and triage wording give reporters the right ledger guidance, and whether to reconcile the live reach labels alongside the planned tracker edits — the bot never updates an existing label, so both old reach descriptions can otherwise persist (`.github/ISSUE_TEMPLATE/enhancement.yml:11`, `.github/triage/labels.json:10`, `.github/triage/triage_priority.py:911`).
- [ ] `.github/triage/triage_priority.py:127` still tells the model "what goes wrong for the user's **book** or data". This text is in the JSON schema sent with every classify call. It is the same kind of "book" wording that criterion 3 has the patch change to "ledger" in `prompt.md:25-26` and ADR-0003 `:44-45`. It is next to lines this diff edits (`:10`, `:576-610`), but the brief's *Scope* list leaves it out and the criterion-1 pattern does not match a bare `book`, so no gate catches it. The fix is one word, `book` → `ledger`. No test pins this string. Low stakes; the builder may decline it with a recorded reason.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .github/ISSUE_TEMPLATE/bug.yml .github/ISSUE_TEMPLATE/config.yml .github/ISSUE_TEMPLATE/en
- [ ] **Criterion 1 can't pass without changing the overrides, and the scope forbids that.** The grep in criterion 1 includes `reconciled` (and `book process`). Two override lines match it:
- [ ] **The *Defect* list leaves out locations that criterion 1 will flag.** Criterion 4 binds Do only to "Every location listed under *Defect* in ADR-0003", but the grep goes wider. Locations in the target that the brief doesn't list:
- [ ] **The list of tracker actions misses the `sev:critical` label description.** The out-of-scope bullet says the workflow never edits an existing label (`labels.json:2`). It names only `gh label delete area:launcher` and `gh label edit area:book` / `area:contracts` as human follow-ups. If Do rewrites `sev:critical` in `labels.json` (criterion 1 forces it), the label on GitHub keeps "corrupted book, reconciled flag set". The PR body should list `gh label edit sev:critical --description …` too. Otherwise the stated invariant ("every artifact that shapes how an issue is … triaged states the design in force") stays false on GitHub.
- [ ] **The grep's `reconciled` term clashes with valid ledger wording.** Under 0005, "reconciled" is a live ledger concept: S2 trades are "not yet reconciled" (`0005-beancount-ledger.md:973`, `:3286`). If the restated severity or override text needs it, criterion 1 counts that line as a GnuCash hit, because its escape clause allows only "lines that name the one-off GnuCash conversion (B1)". Either drop `reconciled` from the pattern or tighten it to `reconciled flag`. As written, the criterion can mark correct ledger wording red.
- [ ] **Criterion 5's command is missing from the target, and the test command differs from CI.** There is no `engine/nox.sh` in the target repo, only `noxfile.py`. The brief says it is the harness's own, so Check needs to know which checkout provides it, or the criterion can't be checked on the target. Also, the brief's command is `python3 -I -m unittest discover -s .github/triage`, while the CI job runs `python -I -m unittest discover -s .github/triage -v` on Python 3.14 (`.github/workflows/triage-priority.yml:88-90`). This is small, but "the test job runs it" is only true with that interpreter.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept the independent 35→1 wording check and 137 passing triage tests for this slice — the sole hit is the allowed B1 reference (`.github/PULL_REQUEST_TEMPLATE.md:17`), and the generic pytest verifier did not run a bundle regression (`gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Disambiguate the old `backend` example in the `reach:edge` label — manual triagers can still read it as a retired ledger storage backend, while the prompt and ADR distinguish ledger plugins from a model backend (`.github/triage/labels.json:11`, `.github/triage/prompt.md:26`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:45`).; `.github/triage/triage_priority.py:127` still tells the model "what goes wrong for the user's **book** or data". This text is in the JSON schema sent with every classify call. It is the same kind of "book" wording that criterion 3 has the patch change to "ledger" in `prompt.md:25-26` and ADR-0003 `:44-45`. It is next to lines this diff edits (`:10`, `:576-610`), but the brief's *Scope* list leaves it out and the criterion-1 pattern does not match a bare `book`, so no gate catches it. The fix is one word, `book` → `ledger`. No test pins this string. Low stakes; the builder may decline it with a recorded reason.. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
