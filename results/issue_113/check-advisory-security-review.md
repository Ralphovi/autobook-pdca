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
