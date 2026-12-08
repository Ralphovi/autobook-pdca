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

Review of #113 — bring Autobook’s GitHub intake and automated triage into line with its Beancount ledger design.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable wording check, separate triage regression coverage, and a clear boundary between repository changes and live tracker work (`brief.md:38–62,70–81`, `docs/design/proposals/draft/0005-beancount-ledger.md:94–113`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the prescribed scan found 35 legacy lines, including a false exclusion of securities/FX and a route to the retired launcher (pre-fix `.github/ISSUE_TEMPLATE/enhancement.yml:18–19`, `.github/triage/prompt.md:43`). |
| C3 Change | PASS | The nine paths stay within intake and triage. The model-facing schema wording is within the carry-forward, and the proposed ADR remains editable (`brief.md:70–81,100–102`, `.github/triage/triage_priority.py:124–134`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:4`). |
| C4 Verification (red→green) | PASS | Restoring the patch reduced 35 legacy hits to the sole permitted B1 reference. All 137 triage tests passed in both states as a regression guard. The frozen CI gate passed, and the generic verifier ran no bundle test (`.github/PULL_REQUEST_TEMPLATE.md:17`, `.github/workflows/triage-priority.yml:90`, `gate-logs/C4-ci.log:101–108`, `gate-logs/C4-verify.log:7–10`). |
| C5 Causal adequacy | PASS | The fix addresses the stale intake and classification rules at their sources, with no added guard or fallback. In particular, a skipped compare-before-exchange check now qualifies for the same P1 floor in the prompt and ADR (`.github/ISSUE_TEMPLATE/enhancement.yml:11–30`, `.github/triage/prompt.md:52`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:70,116`). |
| T1 Structure | PASS | All three intake YAML files parsed, form IDs are unique, and the 14 permitted areas agree across generated schema, prompt and ADR, so filing and automated routing do not use conflicting area sets (`.github/ISSUE_TEMPLATE/bug.yml:37–55`, `.github/triage/labels.json:14–29`, `.github/triage/prompt.md:29–46`, `.github/triage/triage_priority.py:110–111,144–145`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:50`). |
| T2 Shape | PASS | The privacy boundary is unchanged. The workflow parsed identically before and after, the account-path detector is unchanged and both documented synthetic examples were held back. The frozen threat-model gate reported no relevant path trigger (`.github/workflows/triage-priority.yml:17–19`, `.github/triage/triage_priority.py:577–599`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The local triage suite passed, and an independent priority check confirmed the booking-integrity flag still raises a deferred P2 to P1. Docker collection was inapplicable because its inputs did not change, not a collection run (`.github/triage/triage_priority.py:219–236`, `.github/workflows/triage-priority.yml:90`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The gate defers its substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm there is no duplicate or rejected work on the affected paths and assign the live-label handoff — the one-commit copy cannot establish upstream history, and the workflow does not update existing label descriptions (`brief.md:79,89`, `.github/triage/triage_priority.py:912–921`, `.github/triage/labels.json:2,4,10–11,23–24`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered intake and ledger-triage wording let reporters route OFX problems correctly and triagers preserve the integrity priority — the local checks establish the wording change and regressions, not GitHub rendering or a live triage judgment (`.github/ISSUE_TEMPLATE/config.yml:4–9`, `.github/ISSUE_TEMPLATE/bug.yml:42–53`, `.github/triage/prompt.md:16–17,52`). |

- **Gate evidence.** The checkout matched the supplied patch, and the same diff was restored after the replay. The leaf’s direct Nox rerun passed spelling and docs, including 6 docs-check tests, 153 links with none broken, and 7 ADRs with no problems. Its dependency-backed sessions could not install their toolchain. This is a leaf-host limitation, not a patch defect. The frozen Nox log shows those sessions ran successfully, including 746 tests passed, one skipped, and 15 deselected (`gate-logs/C4-ci.log:12–82`). The independent grep and triage suite did not depend on those installs.
- **Prior art and tracker handoff.** The Plan records path checks for the issue templates, triage directory and ADR, and reports no closed-unmerged PRs. Local history across all nine changed paths returned only synthetic root `f7be78e` with no remote, so it cannot confirm the PR template or workflow history or the closed/rejected search. The publish handoff should cover five label-description edits (`sev:critical`, `reach:common`, `reach:edge`, `area:contracts`, `area:book`) and the planned removal of `area:launcher`. The two reach edits are in addition to the brief’s four tracker actions (`brief.md:79,89`, `.github/triage/labels.json:2,4,10–11,23–24`).
- **Manual validation.** On a GitHub branch or test repository where this patch is the default branch, open **Issues → New issue** and preview the bug and enhancement forms without submitting. Check the OFX and ledger stages and the Beancount version field in the bug form, the ledger/Fava/driver handoff and phased securities/FX scope in the enhancement form, and that the chooser routes incorrect OFX data to the converter framework while retaining the private security contact. For triage, walk the ADR’s owned-file replacement example against the prompt and confirm it is critical and retains at least P1 even at edge reach (`.github/ISSUE_TEMPLATE/bug.yml:42–64`, `.github/ISSUE_TEMPLATE/enhancement.yml:11–30,50–54`, `.github/ISSUE_TEMPLATE/config.yml:4–9`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:70,116`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 113 / github-setup-onto-ledger

I tried to refute the evidence, the fix and the verdict. All three held. **No NEEDS-HUMAN findings.**

## What I tried to break

- **Is the red→green real?** I re-ran criterion 1's grep myself. On `HEAD` (the pre-fix base `80f10c1`) it returns **35** lines. On the patched tree it returns **1**: `.github/PULL_REQUEST_TEMPLATE.md:17`, which names "the one-off GnuCash conversion (B1, proposal 0005 §14)". Criterion 1 allows exactly that. C4-verify reporting `unverifiable` (exit 77, `gate-logs/C4-verify.log`) is by design (brief *Falsifiability*), and the grep is the actual red→green check.
  - Could the grep pass for the wrong reason? I searched the same scope for a bare `book` outside the word "booking". What is left:
    - the label *name* `area:book`, kept on purpose so existing labels stay valid. Its description now says "Ledger package" (`.github/triage/labels.json:24`, `.github/triage/prompt.md:42`, ADR-0003 `:50`);
    - test fixtures in `test_triage_priority.py`, which the brief leaves out of scope.
  - The `triage_priority.py:127` "book" wording carried forward from round 1 is fixed: the schema text at `.github/triage/triage_priority.py:126-127` now says "ledger".
- **Regression guard.** `python3 -I -m unittest discover -s .github/triage` on Python 3.14.4 ran **137 tests, OK**. C4-ci (`nox -s gate`, typos and docs included) passes in `gate-logs/C4-ci.log`, with `adr_index: 7 ADRs, 0 problems`. ADR-0003 still says `status: Proposed` (`docs/design/adr/0003-issue-priority-and-automated-triage.md:4`).
- **Schema / area drift.** Removing `launcher` could leave the prompt, labels.json and the ADR disagreeing about which areas exist. That matters because labels.json feeds the bot's JSON schema through `area_names` (`.github/triage/triage_priority.py:110`). No test checks the prompt's area list against labels.json, so I compared the three sets by hand. They are **identical**. Nothing in the script or the `owners` table refers to `launcher`. `validate_plan` (`.github/triage/triage_priority.py:655-667`) checks only the labels the plan *adds*, so the `area:launcher` label left on closed #73 cannot break `apply`.
- **Label length limit.** The new `sev:critical` description is exactly 100 characters (`.github/triage/labels.json:4`), which is at GitHub's limit but not over it. All other descriptions are 86 characters or fewer.
- **Redaction comment vs. regex.** The new comment says Beancount's default roots are covered (`.github/triage/triage_priority.py:576-580`). I tested `Assets:`, `Liabilities:`, `Equity:`, `Income:`, `Expenses:` and `Ausgaben:Arzt` against `_ACCOUNT_PATH` (`:581-584`). All match, and the regex is unchanged, as criterion 3 requires.
- **Did the severity restatement drop a ledger-critical case?** I compared `prompt.md:16` and ADR-0003 `:35` with ch.14 §14.3 (`docs/design/architecture/14-threat-model.md:70-112`).
  - The best candidate was a bypassed **writer lock**, the ledger counterpart of the old "its lock broken". ch.14 `:72` says its effect is that "the second replace discards the first batch". That is a lost entry, which the critical text and the `booking_integrity` flag still cover ("or lost", "lose a transaction").
  - The round-2 gap is closed. "Replace the owned file without the compare-before-exchange check" is now in both override definitions (`.github/triage/prompt.md:52`, ADR-0003 `:70`). So the ADR's P1 example at `:116` really gets its floor.
- **Do the templates match the design?**
  - The `enhancement.yml` scope (`.github/ISSUE_TEMPLATE/enhancement.yml:11-19`) matches 0005 §1 (`docs/design/proposals/draft/0005-beancount-ledger.md:96-110`). That covers the driver's role, the user's part (accounts, commodities, balance assertions, prices) and the links to proposals 0005, 0002 and 0004.
  - The `bug.yml` stage list (`.github/ISSUE_TEMPLATE/bug.yml:42-53`) follows ch.5's blocks (`docs/design/architecture/05-building-block-view.md:24-30`), including the ledger package and `cli.py`.
  - The config.yml link names no institution and gives no driver URL, as the brief requires.

## Not raised (settled by the brief or the rubric)

- The "Wrong data in the OFX file" contact link points to `kedder/ofxstatement` while its text says the fix belongs to the driver (`.github/ISSUE_TEMPLATE/config.yml:7-9`). A reporter may click through to the upstream tracker. The brief records this as a human decision made at Plan, so I am not reopening it.
- Deleting the `area:launcher` label and editing the label descriptions on GitHub are tracker actions for the human, as the brief lists them. They are not a defect in this diff.

**Verdict:** I tried to refute the grep evidence, the triage schema and area consistency, the label limits, the redaction regex claim, the coverage of the severity and override wording, and how well the templates match the design. I could not refute any of them.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 113 / github-setup-onto-ledger

Attacker-reachable inputs this diff touches: **none of the threat model's "Where untrusted input enters" list** (no statement, OFX, FITID, model output, rule pack, review file, paperless metadata or downloaded original). The only externally controlled input near the diff is **public GitHub issue text** (anyone can file an issue), which reaches the ADR-0003 triage workflow. The patch changes only the wording that sits around that input, not how it is handled.

**Verdict: no attacker-reachable input touched in a way that changes behaviour. No findings.**

What I checked:

- **Triage prompt** (`.github/triage/prompt.md:1`, `:15`, `:25-26`, `:35-42`, `:52`): the changes replace GnuCash wording with ledger wording in the system description, the severity/reach/area rubric and the flag definitions. The unchanged paragraph that tells the model the issue title and body inside `<issue>` tags are untrusted and written by anyone (`prompt.md:~13`) is still there. The model's output is still checked against a schema and `validate()` (`triage_priority.py:176-205`), and only a fixed set of labels can be applied (`allowed_labels`, `:114-118`). A hostile issue body has no more control over labels, the assignee or the comment than it had before.
- **Area enum** (`labels.json:22-25`, `prompt.md` area list): `area:launcher` is removed from both. The schema enum is built from `labels.json` (`area_names`, `triage_priority.py:110-111`, used at `:144`/`:1035`), so the prompt and the enum stay in step. If the model answers `launcher`, `validate()` rejects the answer rather than applying an unknown label (`:188-190`). The owners map is only `"*"` (`labels.json:39-41`), so the assignee lookup at `:477-479` is unaffected, and the assignee allowlist at `:666` is unchanged.
- **Hold-back of personal data before the model call** (`triage_priority.py:577-585`, `:588-599`): only the comment changed. The `_ACCOUNT_PATH` regex is byte-identical and already covers Beancount's five default English roots (`Assets|Liabilities|Equity|Income|Expenses`), as well as the German renamed roots. An issue that pastes a Beancount account path such as `Expenses:Medical:Dentist` (synthetic) is still held back and never sent to the model. The documented residual risk (a user-named root is not recognised) is unchanged and is already recorded in ADR-0003. The `_HELD_BACK["account"]` text (`:610-614`) is user-facing wording only.
- **`verdict_schema` description** (`triage_priority.py:127-128`): a string literal split across two lines with no change in meaning.
- **Workflow** (`.github/workflows/triage-priority.yml:17`): a comment changed. No `permissions:`, action pin, trigger or step changed.
- **Issue and PR templates** (`.github/ISSUE_TEMPLATE/*.yml`, `.github/PULL_REQUEST_TEMPLATE.md`): text and links only. Dropping the `backend` input and renaming `gnucash` to `handoff` changes form field IDs. Nothing in the triage code reads those IDs (it reads the title and body), so neither the hold-back check nor the classification path changes. The new links point to in-repo documents on `Ralphovi/autobook`. No external URL was added; the bugs.gnucash.org link was removed.
- **ADR-0003 text**: documentation only.
- **Ledger, money, admission, idempotency, double-booking, documents and privacy rubric classes**: none of these surfaces is touched. No `src/` change, no new dependency (no licence question), no fixture data.
- **Tests**: the patch ships no test (`C4-verify` is unverifiable), but nothing it changes is security-relevant. The hold-back regex and the label validation it relies on are unchanged, so a missing friendly-path-only test is not a finding here. T2 (threat-model touch) passed: no security-relevant path was touched.

Out of scope, noted for the record and not raised: `.oss-scanner/threat_model.md` itself still describes the GnuCash design (book process, `num`, `GncNumeric`). It is outside this patch, which is about issue intake. Updating it belongs to the proposal 0005 migration, not to this PR.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm there is no duplicate or rejected work on the affected paths and assign the live-label handoff — the one-commit copy cannot establish upstream history, and the workflow does not update existing label descriptions (`brief.md:79,89`, `.github/triage/triage_priority.py:912–921`, `.github/triage/labels.json:2,4,10–11,23–24`).
- [x] Validation — fitness-to-purpose — Decide whether the rendered intake and ledger-triage wording let reporters route OFX problems correctly and triagers preserve the integrity priority — the local checks establish the wording change and regressions, not GitHub rendering or a live triage judgment (`.github/ISSUE_TEMPLATE/config.yml:4–9`, `.github/ISSUE_TEMPLATE/bug.yml:42–53`, `.github/triage/prompt.md:16–17,52`).
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .github/ISSUE_TEMPLATE/bug.yml .github/ISSUE_TEMPLATE/config.yml .github/ISSUE_TEMPLATE/en
- [x] **Criterion 1 can't pass without changing the overrides, and the scope forbids that.** The grep in criterion 1 includes `reconciled` (and `book process`). Two override lines match it:
- [x] **The *Defect* list leaves out locations that criterion 1 will flag.** Criterion 4 binds Do only to "Every location listed under *Defect* in ADR-0003", but the grep goes wider. Locations in the target that the brief doesn't list:
- [x] **The list of tracker actions misses the `sev:critical` label description.** The out-of-scope bullet says the workflow never edits an existing label (`labels.json:2`). It names only `gh label delete area:launcher` and `gh label edit area:book` / `area:contracts` as human follow-ups. If Do rewrites `sev:critical` in `labels.json` (criterion 1 forces it), the label on GitHub keeps "corrupted book, reconciled flag set". The PR body should list `gh label edit sev:critical --description …` too. Otherwise the stated invariant ("every artifact that shapes how an issue is … triaged states the design in force") stays false on GitHub.
- [x] **The grep's `reconciled` term clashes with valid ledger wording.** Under 0005, "reconciled" is a live ledger concept: S2 trades are "not yet reconciled" (`0005-beancount-ledger.md:973`, `:3286`). If the restated severity or override text needs it, criterion 1 counts that line as a GnuCash hit, because its escape clause allows only "lines that name the one-off GnuCash conversion (B1)". Either drop `reconciled` from the pattern or tighten it to `reconciled flag`. As written, the criterion can mark correct ledger wording red.
- [x] **Criterion 5's command is missing from the target, and the test command differs from CI.** There is no `engine/nox.sh` in the target repo, only `noxfile.py`. The brief says it is the harness's own, so Check needs to know which checkout provides it, or the criterion can't be checked on the target. Also, the brief's command is `python3 -I -m unittest discover -s .github/triage`, while the CI job runs `python -I -m unittest discover -s .github/triage -v` on Python 3.14 (`.github/workflows/triage-priority.yml:88-90`). This is small, but "the test job runs it" is only true with that interpreter.
- [x] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] T5 Judgment — Confirm merged and closed or rejected work by all nine affected paths before relying on the prior-art claim — the brief records the check, but per-path history in the supplied target returned only the synthetic base commit and no tracker history (`brief.md:89`).
- [x] T5 Judgment — Confirm prior-art coverage for all nine paths and include both reach labels in the tracker follow-up if still stale — the copy has no history beyond the baseline, and the create-only job cannot fix existing labels (`brief.md:79`, `brief.md:89`, `.github/triage/labels.json:10`, `.github/triage/triage_priority.py:912`).
- [x] **The writer lock and a non-loading ledger lost their place in the `critical` wording.** The old `critical` row named "the book is corrupted, written under a live GnuCash session, or its lock broken" (pre-fix `prompt.md:16`, ADR `:35`). The ledger restatement (`.github/triage/prompt.md:16`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:35`) has no counterpart for two threats in ch.14 §14.3:
- [x] `.github/triage/prompt.md:16` / `docs/design/adr/0003-issue-priority-and-automated-triage.md:35`, `:70`. Decide whether the restated `sev:critical` and booking-integrity wording should also name (a) an `apply`, `undo` or `decide` run without Autobook's writer lock (ch.14 `14-threat-model.md:72`; AGENTS.md idempotency) and (b) a batch left in the ledger after a failed read-back or assertion (ch.14 `:77`, `:79`). These are the ledger equivalents of the dropped "lock broken" and "book corrupted". Without them, the meaning of the P1-floor override narrows a little, which criterion 4 rules out. The brief prescribed the list, so the decision is a scope call on the brief, not a builder defect.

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
- Follow-up (issue_113): restated `sev:critical` / booking-integrity wording has no explicit ledger counterpart for a run without the writer lock (ch.14:72) or a batch left after a failed read-back/assertion (ch.14:77,79) — consider adding.
