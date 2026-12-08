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
