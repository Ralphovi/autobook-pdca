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
