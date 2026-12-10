# Advisory security review — issue 92 / accept-proposal-0004

**Attacker-reachable inputs this diff touches: none.** The patch changes only docs and a template. It renames proposal 0004 from `draft/` to `accepted/` and changes its `status:` line. It retargets 12 links (11 relative, plus one absolute GitHub URL in `.github/ISSUE_TEMPLATE/enhancement.yml:28`). It also syncs status wording in `README.md`, the proposals index, ch.9 order 3 and 0005 `:3676`. No source under `src/`, no test, no fixture, no config, no rules file and no CI workflow changes. None of the threat model's untrusted inputs (`.oss-scanner/threat_model.md:450` ff.) reaches any changed line: OFX contents, producer string and checksum, FITID, ledger co-writers and load-time code, the review file, paperless, and model backends.

What I checked:

- **Threat-model edit** (`.oss-scanner/threat_model.md:9`). Only the link target changes, from `draft/` to `accepted/`. No trust boundary, component status, "What must hold" property or known gap is touched. That matches T2-threat-model's "no security-relevant path touched" (`gate-logs/T2-threat-model.log`).
- **Privacy of the text being frozen.** Acceptance freezes 0004's body (ADR-0004 `:44`, `docs-immutability.yml`), so any real data in it would become very hard to remove with a normal edit. I read the `## R1 result` section that gets frozen (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:236-283`). It holds aggregate counts, percentages, a date range and gate values only, and says "Counts only." (`:242`). It contains no memo, merchant, IBAN, account name, correspondent or document text, and an IBAN-shaped grep over the file found nothing. The rename diff is 99 % similar, and its only `-`/`+` lines are `status:`, so the patch adds no new content to the frozen body. No finding.
- **Absolute URL in the issue template** (`enhancement.yml:28`). It points at the same repository (`Ralphovi/autobook/blob/main/...`) and adds no outside origin. No finding.
- **Licence / dependencies / boundary imports.** None added. No finding.
- **Gate status (not a security finding, noted for context).** C4-ci fails with 11 `docs_links.py` "broken link" errors, every one pointing at `accepted/0004-…` (`gate-logs/C4-ci.log:122-133`). `docs_links.py` resolves links only against `git ls-files` (`.github/docs-check/docs_links.py:290-291`). In the target worktree the new file exists but is untracked: `git status` shows ` D draft/0004…` and `git ls-files docs/design/proposals/accepted` prints nothing. That points to the rename not being staged in the gate's checkout, not to a wrong link target. Adequacy and gates belong to the reviewer and the gate, and this does not change the security verdict.

Findings: **none.** No attacker-reachable input is touched, and the text being frozen carries no private data.

<!-- pdca:leaf-complete -->
