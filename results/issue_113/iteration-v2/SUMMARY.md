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

Issue #113 updates GitHub issue intake, PR guidance, and automated triage to reflect Autobook’s Beancount ledger design instead of the retired GnuCash workflow.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable wording check, ties the intake to proposal 0005, and separates repository edits from tracker administration (`brief.md:38`, `brief.md:62`, `brief.md:79`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced all 35 legacy grep hits on the bundled 80f10c1 base, including permanently excluded securities/FX and routing to a nonexistent launcher (pre-fix `.github/ISSUE_TEMPLATE/enhancement.yml:19`, `.github/triage/prompt.md:43`). |
| C3 Change | PASS | The nine changed files stay within intake and triage, close both carry-forward wording gaps, and leave the priority table, redaction regex, and workflow execution unchanged (`.github/triage/labels.json:11`, `.github/triage/triage_priority.py:89`, `.github/triage/triage_priority.py:127`, `.github/triage/triage_priority.py:582`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept the independent 35→1 wording result as the red→green evidence for this slice — the sole hit is the allowed B1 reference, and the generic verifier ran no bundle regression (`.github/PULL_REQUEST_TEMPLATE.md:17`, `gate-logs/C4-verify.log:10`, `brief.md:62`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Explicitly include a bypassed compare-before-exchange check in both booking-integrity definitions — the ADR example promises the P1 floor, but the omitted flag can leave even a critical/edge deferred case at P2 (`.github/triage/prompt.md:52`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:70`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:116`, `.github/triage/triage_priority.py:219`). |
| T1 Structure | PASS | The three forms parse, their design links resolve in the target, and the prompt and schema agree on the available routing areas, so no remaining prompt area is invalid (`.github/ISSUE_TEMPLATE/enhancement.yml:22`, `.github/triage/prompt.md:29`, `.github/triage/triage_priority.py:110`). |
| T2 Shape | PASS | The wording does not change the redaction boundary or workflow permissions, and both synthetic English and German account paths were withheld locally (`.github/triage/triage_priority.py:582`, `.github/triage/triage_priority.py:588`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | All 137 offline triage tests passed on Python 3.14.4 before and after the patch, and neither the model schema’s field shape nor the ranking code changed (`.github/workflows/triage-priority.yml:88`, `.github/workflows/triage-priority.yml:90`, `.github/triage/triage_priority.py:136`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check, so the substantive audit re-runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for all nine paths and include both reach labels in the tracker follow-up if still stale — the copy has no history beyond the baseline, and the create-only job cannot fix existing labels (`brief.md:79`, `brief.md:89`, `.github/triage/labels.json:10`, `.github/triage/triage_priority.py:912`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the intake gives reporters a usable handoff for errors already in the OFX and gives triagers the right scope for phased securities/FX and ledger-integrity bugs — local tests cannot settle whether those instructions work for real reports (`.github/ISSUE_TEMPLATE/config.yml:7`, `.github/ISSUE_TEMPLATE/enhancement.yml:21`, `.github/triage/prompt.md:16`). |

### Evidence and follow-up

- **C4.** I restored the patch after the stash and checked it against the supplied diff. The direct typo, docs lint, docs-check unit, link, and ADR index runs passed (six docs-check tests, 153 links with none broken, seven ADRs with no index issues). The restricted runner could not install the pinned tools and dependencies for the other nox sessions. The frozen full run shows successful formatting, lint and type checks, 746 tests passed (one skipped and 15 deselected), and green licence, typo and docs sessions (`gate-logs/C4-ci.log:15`, `gate-logs/C4-ci.log:70`, `gate-logs/C4-ci.log:81`, `gate-logs/C4-ci.log:100`). The collection wrapper did not collect tests because no applicable path changed (`gate-logs/C4-testenv-collect.log:10`).
- **C5.** Exercising the priority function locally for a critical/edge finding with a retained review priority of P2 returned P2 with the flag off, P1 with it on. The ADR’s example identifies the omission of the pre-exchange check itself as grounds for the floor, even before a wrong transaction is observed. No new capability probe or runtime guard needs a root-cause decision.
- **T5.** The brief records path-based Plan history for `.github/ISSUE_TEMPLATE/`, `.github/triage/`, and ADR-0003 and reports no closed-unmerged PRs. A history query by each of the nine changed paths returned only the synthetic baseline, with no remote or object for `8678257`, so I could not confirm the merged and rejected history independently. For tracker handover, a local run against synthetic existing labels made only a list call and left both old reach descriptions intact. Use `gh label list -R Ralphovi/autobook --json name,description` to compare live descriptions against `.github/triage/labels.json`. Include `reach:common` and `reach:edge` alongside the four actions in the brief if the old wording remains.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 113 / github-setup-onto-ledger

I tried to refute the evidence, the fix and the verdict. I could not refute the patch on any criterion. I found one wording gap, and the brief's own enumerated list causes it.

## Evidence (re-run at `$PDCA_TARGET`)

- **Criterion-1 grep, red→green: holds.** I ran the grep on the pre-fix base `129bbf4` (= `80f10c1`) and got **35** lines, the number the brief states. Post-patch it returns **1** line: `.github/PULL_REQUEST_TEMPLATE.md:17`, which names "the one-off GnuCash conversion (B1, proposal 0005 §14)" as such. That is the allowed exception. `proposal 0005:2602` is "### 14. Converting the GnuCash book", and `noxfile.py:9-14` confirms that the `applier` session now exists only for the GnuCash-era tests kept until B1. The grep is a real red→green on the production files, not on a copy. It is not a tautology: the pattern is the brief's frozen pattern, and every `Defect` location changed. (To run the red side I took a `git stash` round-trip in the target. Afterwards I confirmed that `git diff` is byte-identical to `patch.diff` and that the stash list is empty.)
- **Criterion 5: holds.** `python3 -I -m unittest discover -s .github/triage` runs 137 tests, all OK, on Python 3.14.4. The `sev:critical` description is now exactly 100 characters, which is the limit. `test_triage_priority.py:615` pins `<= 100`, so it passes by 0 characters of margin, but it does pass. C4-ci is green, including typos, `docs_links.py` (0 broken) and `adr_index.py` (`gate-logs/C4-ci.log`). C4-verify is UNVERIFIABLE (77), as the brief's *Falsifiability* says it would be (`gate-logs/C4-verify.log:10`). That is the harness's path classifier and not a defect.
- **Templates are well-formed.** All three `.github/ISSUE_TEMPLATE/*.yml` files parse with `yaml.safe_load`. The new link targets `docs/design/adr/0006-securities-and-foreign-currency-in-scope.md` and `docs/design/proposals/draft/0004-rules-first-mined-from-history.md` exist. No workflow or script reads the removed `backend` field id or the renamed `gnucash` → `handoff` field id. A repo-wide grep finds no consumer.

## Attempts to break the fix

- **Removing `area:launcher` from `labels.json`: could not break it.** The schema's area set is rebuilt from `labels.json` (`.github/triage/triage_priority.py:111`). Suppose an issue already carries `area:launcher` (only closed #73 does). The bot keeps existing areas without re-adding them (`triage_priority.py:442-446`), so `validate_plan`'s "labels outside the scheme" check (`:654-656`) never sees `area:launcher`. With `"*"` as the only owner, the owner lookup (`:476-478`) falls back to `"*"`. No crash path.
- **Override meaning and floors (criterion 4): unchanged in effect.** The ADR's worked example now reads "The owned file is replaced without the compare-before-exchange check … plus the booking-integrity override" (`docs/design/adr/0003-issue-priority-and-automated-triage.md:116`). The restated override (`:70`) no longer has the catch-all "corrupt a book" that the old example relied on. The example still lands on P1, though: critical/edge is already P1 in the table (`:56`), so the override does not move it.
- **Scope sentence (criterion 2): matches 0005 §1** (`docs/design/proposals/draft/0005-beancount-ledger.md:94-110`). The new text in `enhancement.yml:11-19` names the same split: what the driver does, and what the user keeps (chart, commodities, balance assertions, prices, non-statement transactions). It names no institution or plugin. `config.yml` has no driver URL, as the brief requires.

## Findings

- NEEDS-HUMAN [human] — **The writer lock and a non-loading ledger lost their place in the `critical` wording.** The old `critical` row named "the book is corrupted, written under a live GnuCash session, or its lock broken" (pre-fix `prompt.md:16`, ADR `:35`). The ledger restatement (`.github/triage/prompt.md:16`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:35`) has no counterpart for two threats in ch.14 §14.3:
  - "Two Autobook runs write at once … the second replace discards the first batch", whose mitigation is the writer lock (`docs/design/architecture/14-threat-model.md:71`);
  - "A written batch that does not load as intended" (`:75`).

  The override (`prompt.md:52`, ADR `:70`) also dropped "corrupt a book" without naming a ledger equivalent.

  Concrete case: an issue titled "`autobook undo` runs without taking the writer lock". It matches word-for-word the `major` wording "a safety check is off or can be bypassed without a wrong booking yet" (`prompt.md:17`). That gives major/edge = P2 unless the model reasons through to "lose a transaction" and sets `booking_integrity`. The old text would have read it as critical ("its lock broken"). The repo's own rubric lists "an `apply` or `undo` that runs without the writer lock" as a recurring defect class.

  The patch follows the brief's enumerated critical list exactly, and that list omits both items. So this is a question about the brief, not a builder slip. A human should decide whether to add "an `apply` or `undo` runs without the writer lock" (and possibly "a written batch leaves the ledger not loading") to `critical`/`booking_integrity`, or to accept the narrower wording. Low stakes: the consequence ("lost") is still listed.

Apart from that bullet, I could not refute the fix after attacking the grep evidence, the triage suite, the label-length limit, the template YAML and links, the `area:launcher` removal path, the override floors and the scope sentence.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 113 / github-setup-onto-ledger

**Attacker-reachable inputs this diff touches: none in Autobook's threat model.** The diff changes only wording in the issue templates, the PR template, the triage bot's prompt, labels and messages, a workflow comment, and ADR-0003. None of it runs on statement files, memos, model output, rule packs, the review file or paperless data (`.oss-scanner/threat_model.md`, *Where untrusted input enters* 1–8). One untrusted input sits next to the changed code: the text of public GitHub issues, which the triage bot reads (ADR-0003 §5). The diff changes no code on that path, only prose around it.

## What I checked

- **The pre-send check is unchanged.** Only the comment above `_ACCOUNT_PATH` changes (`.github/triage/triage_priority.py:577-581`). The regex itself (`:582+`) and `_SECRETS` are untouched, so an issue holding a checksum-valid IBAN, a credential or a German or English account path is still held back before any model call. I ran `python3 -I -m unittest discover -s .github/triage` (Python 3.14.4): 137 tests, OK. That includes the held-back cases (`not sent to the model (iban)`).
- **The held-back message still does not echo the match.** The new `account` text at `triage_priority.py:610-614` names only the kind of data ("a ledger account path") and never the matched string. It still asks the reporter to edit the original out of the issue history.
- **The schema change does not widen what is sent.** The `severity` reason description at `triage_priority.py:127-128` (book → ledger; this closes a carry-forward finding) changes only the description of a schema field. The model receives no extra issue data.
- **The privacy override keeps its scope.** The `security_or_privacy` flag (`.github/triage/prompt.md:53`) and its P1 floor (ADR-0003 `:71`) are unchanged. The `sev:critical` list still names "a raw memo, IBAN, account name, document content or credential leaves the machine" (`prompt.md:16`, ADR-0003 `:35`).
- **The templates leak nothing and stay neutral.** `bug.yml` keeps the security-policy redirect for "a wrong or unapproved write to the ledger" (`bug.yml:16`). `config.yml` keeps the private security link (`config.yml:4-6`). The new parsing link names no bank, plugin or institution, and gives no URL for the driver. The synthetic examples in the comment (`Expenses:Medical`, `Ausgaben:Arzt`) are not real data.
- **The PR-template checkbox wording is fine.** `PULL_REQUEST_TEMPLATE.md:17` still tells contributors to use "Docker test environment, synthetic data", and the hygiene checkbox at `:19` is kept.

## Findings

- Low (*Low*: wording in triage text; no Autobook data path) — `.github/triage/prompt.md:16`, `:52` and `docs/design/adr/0003-issue-priority-and-automated-triage.md:35`, `:70`. **Input:** a public issue that reports a concurrency or failed-rollback bug, written by any GitHub user. **What goes wrong:** the restated `sev:critical` list and `booking_integrity` flag lose two cases the GnuCash text covered:
  1. a write without the writer lock. This replaced "written under a live GnuCash session, or its lock broken". See ch.14 `docs/design/architecture/14-threat-model.md:72`: two runs both pass the compare, and the second replace discards the first batch.
  2. a written batch that fails read-back or assertions but stays in the ledger. This replaced "the book is corrupted". See ch.14 `:77`, `:79`.

  The new text covers only "replaced without the write being compared" and "reported applied without a read-back". A synthetic issue shows the gap: "Running `autobook apply` twice in parallel: the second run's replace drops the first batch's entries, and both report success." The model can now place this outside `booking_integrity` (the old "lock broken" / "lose a transaction" reading is gone), so the P1 floor for `reach:edge` no longer applies and the issue can land at P2. "Lose a transaction" arguably still covers it, but the anchor is weaker. The brief listed which ledger-terms items to use and does not include these two, so this is a question of whether the brief's list was complete, not a builder slip. The brief's criterion 4 says the overrides' meaning is unchanged; adding "run without the writer lock" and "leave a batch in the ledger that failed its read-back or assertions" to both files would keep that promise.
- NEEDS-HUMAN [human] — `.github/triage/prompt.md:16` / `docs/design/adr/0003-issue-priority-and-automated-triage.md:35`, `:70`. Decide whether the restated `sev:critical` and booking-integrity wording should also name (a) an `apply`, `undo` or `decide` run without Autobook's writer lock (ch.14 `14-threat-model.md:72`; AGENTS.md idempotency) and (b) a batch left in the ledger after a failed read-back or assertion (ch.14 `:77`, `:79`). These are the ledger equivalents of the dropped "lock broken" and "book corrupted". Without them, the meaning of the P1-floor override narrows a little, which criterion 4 rules out. The brief prescribed the list, so the decision is a scope call on the brief, not a builder defect.

## Notes (not findings)

- The rubric itself, `.oss-scanner/threat_model.md`, still describes the GnuCash design: its severity scale is written in `SESSION_*`, `num`, reconciled-flag and Imbalance terms. That file is being updated under #145, outside this diff's scope, so I did not raise it. I applied its severity scale by meaning (as in "a booking … differs from what they approved"), not by its GnuCash mechanics.
- The criterion-1 grep and the C4-ci gate are the builder's and the gates' concern. C4-ci passed (`gate-logs/C4-ci.log`). The triage suite is outside `nox -s gate`, so I re-ran it above.

Nothing else found. This is wording only: no Autobook input path, money path, ledger write or model payload changes, and the triage bot's local pre-send checks are unchanged and their tests pass.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Accept the independent 35→1 wording result as the red→green evidence for this slice — the sole hit is the allowed B1 reference, and the generic verifier ran no bundle regression (`.github/PULL_REQUEST_TEMPLATE.md:17`, `gate-logs/C4-verify.log:10`, `brief.md:62`).
- [ ] C5 Causal adequacy — Explicitly include a bypassed compare-before-exchange check in both booking-integrity definitions — the ADR example promises the P1 floor, but the omitted flag can leave even a critical/edge deferred case at P2 (`.github/triage/prompt.md:52`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:70`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:116`, `.github/triage/triage_priority.py:219`).
- [ ] T5 Judgment — Confirm prior-art coverage for all nine paths and include both reach labels in the tracker follow-up if still stale — the copy has no history beyond the baseline, and the create-only job cannot fix existing labels (`brief.md:79`, `brief.md:89`, `.github/triage/labels.json:10`, `.github/triage/triage_priority.py:912`).
- [ ] Validation — fitness-to-purpose — Confirm the intake gives reporters a usable handoff for errors already in the OFX and gives triagers the right scope for phased securities/FX and ledger-integrity bugs — local tests cannot settle whether those instructions work for real reports (`.github/ISSUE_TEMPLATE/config.yml:7`, `.github/ISSUE_TEMPLATE/enhancement.yml:21`, `.github/triage/prompt.md:16`).
- [ ] **The writer lock and a non-loading ledger lost their place in the `critical` wording.** The old `critical` row named "the book is corrupted, written under a live GnuCash session, or its lock broken" (pre-fix `prompt.md:16`, ADR `:35`). The ledger restatement (`.github/triage/prompt.md:16`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:35`) has no counterpart for two threats in ch.14 §14.3:
- [ ] `.github/triage/prompt.md:16` / `docs/design/adr/0003-issue-priority-and-automated-triage.md:35`, `:70`. Decide whether the restated `sev:critical` and booking-integrity wording should also name (a) an `apply`, `undo` or `decide` run without Autobook's writer lock (ch.14 `14-threat-model.md:72`; AGENTS.md idempotency) and (b) a batch left in the ledger after a failed read-back or assertion (ch.14 `:77`, `:79`). These are the ledger equivalents of the dropped "lock broken" and "book corrupted". Without them, the meaning of the P1-floor override narrows a little, which criterion 4 rules out. The brief prescribed the list, so the decision is a scope call on the brief, not a builder defect.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .github/ISSUE_TEMPLATE/bug.yml .github/ISSUE_TEMPLATE/config.yml .github/ISSUE_TEMPLATE/en
- [ ] **Criterion 1 can't pass without changing the overrides, and the scope forbids that.** The grep in criterion 1 includes `reconciled` (and `book process`). Two override lines match it:
- [ ] **The *Defect* list leaves out locations that criterion 1 will flag.** Criterion 4 binds Do only to "Every location listed under *Defect* in ADR-0003", but the grep goes wider. Locations in the target that the brief doesn't list:
- [ ] **The list of tracker actions misses the `sev:critical` label description.** The out-of-scope bullet says the workflow never edits an existing label (`labels.json:2`). It names only `gh label delete area:launcher` and `gh label edit area:book` / `area:contracts` as human follow-ups. If Do rewrites `sev:critical` in `labels.json` (criterion 1 forces it), the label on GitHub keeps "corrupted book, reconciled flag set". The PR body should list `gh label edit sev:critical --description …` too. Otherwise the stated invariant ("every artifact that shapes how an issue is … triaged states the design in force") stays false on GitHub.
- [ ] **The grep's `reconciled` term clashes with valid ledger wording.** Under 0005, "reconciled" is a live ledger concept: S2 trades are "not yet reconciled" (`0005-beancount-ledger.md:973`, `:3286`). If the restated severity or override text needs it, criterion 1 counts that line as a GnuCash hit, because its escape clause allows only "lines that name the one-off GnuCash conversion (B1)". Either drop `reconciled` from the pattern or tighten it to `reconciled flag`. As written, the criterion can mark correct ledger wording red.
- [ ] **Criterion 5's command is missing from the target, and the test command differs from CI.** There is no `engine/nox.sh` in the target repo, only `noxfile.py`. The brief says it is the harness's own, so Check needs to know which checkout provides it, or the criterion can't be checked on the target. Also, the brief's command is `python3 -I -m unittest discover -s .github/triage`, while the CI job runs `python -I -m unittest discover -s .github/triage -v` on Python 3.14 (`.github/workflows/triage-priority.yml:88-90`). This is small, but "the test job runs it" is only true with that interpreter.
- [ ] T5 Judgment — Confirm merged and closed or rejected work by all nine affected paths before relying on the prior-art claim — the brief records the check, but per-path history in the supplied target returned only the synthetic base commit and no tracker history (`brief.md:89`).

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept the independent 35→1 wording result as the red→green evidence for this slice — the sole hit is the allowed B1 reference, and the generic verifier ran no bundle regression (`.github/PULL_REQUEST_TEMPLATE.md:17`, `gate-logs/C4-verify.log:10`, `brief.md:62`).; C5 Causal adequacy — Explicitly include a bypassed compare-before-exchange check in both booking-integrity definitions — the ADR example promises the P1 floor, but the omitted flag can leave even a critical/edge deferred case at P2 (`.github/triage/prompt.md:52`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:70`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:116`, `.github/triage/triage_priority.py:219`).. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
