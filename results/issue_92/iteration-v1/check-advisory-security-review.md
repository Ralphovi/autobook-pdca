# Security review: accept-proposal-0004 (#92)

**Attacker-reachable inputs this diff touches: none.** The patch only changes documentation. It moves `docs/design/proposals/draft/0004-rules-first-mined-from-history.md` to `accepted/`, changes its front matter `status: draft` to `status: accepted` (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:4`), and updates the relative links and prose that point at it in README, docs, the issue template and `.oss-scanner/threat_model.md`. No code path in the threat model's *Where untrusted input enters* list (`.oss-scanner/threat_model.md:450`) changes. That covers statement/OFX files, the review file, the ledger, paperless documents and metadata, model responses, and config/credentials.

## What I checked

- **Every hunk in `patch.diff`.** Each is either a link-path rewrite (`draft/0004…` → `accepted/0004…`) or a status/prose edit. No `.py` file, rules pack, config, fixture, CI workflow logic, `noxfile.py` or dependency changes. The `.github/ISSUE_TEMPLATE/enhancement.yml:28` change is only a URL inside the template's markdown body. It adds no new field and does not change the form.
- **The threat model (the rubric itself).** Only its link to 0004 changes (`.oss-scanner/threat_model.md:9`). Its assets, entry points, *What must hold*, *Known gaps* and severity scale are untouched, so this patch moves no trust boundary. Gate T2 agrees: "no security-relevant path touched" (`gate-logs/T2-threat-model.log`).
- **Privacy (rubric class *Privacy*).** The renamed proposal is 99 % similar; the only content change is the status line. The diff adds no memo, IBAN, document, correspondent name, account name or credential. The `## R1 result` section (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:236`) comes from #181 and holds only aggregate figures. This patch does not change it.
- **Licence / dependencies.** None added.
- **Missing test.** This is a docs-only status change with no security behaviour to test. C4-verify is "unverifiable" because the patch ships no test, and that is expected here. It is not a security finding.

## Findings

No security findings.

Outside this lens, for the human: gate C4-ci failed on the `docs` session with 11 "broken link" errors, all pointing at `…/proposals/accepted/0004-rules-first-mined-from-history.md` (`gate-logs/C4-ci.log:122-133`). That file does exist in the target tree (`$PDCA_TARGET/docs/design/proposals/accepted/0004-rules-first-mined-from-history.md`). This suggests the rename was not applied in the gate's worktree, for example because the patch was applied with a tool that ignores git rename headers, rather than that the links are wrong. This is a correctness/gate matter for the deterministic gate and `code-review`, not a security one, so I don't file it as a security finding here.
<!-- pdca:leaf-complete -->
