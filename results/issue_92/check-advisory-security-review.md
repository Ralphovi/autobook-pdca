# Security review: accept-proposal-0004 (#92)

**Attacker-reachable inputs this diff touches: none.** The patch changes only documentation and one link in an issue template. It moves proposal 0004 from `draft/` to `accepted/`, changes `status: draft` to `status: accepted`, updates relative links in ten files, and rewords the *Documents* bullet in 0005. It touches no code and no config, and none of the untrusted-input surfaces listed in the threat model: statement/OFX files, memos, the review file, paperless documents or metadata, model responses, rules files, or the ledger.

What I checked:

- **The threat model's own text** (`.oss-scanner/threat_model.md:9`): the only change is the link target `draft/0004…` → `accepted/0004…`. The entry points, the "What must hold" properties, the known gaps and the severity scale are all unchanged, so the rubric I review against is the same as before. The target tree has `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md`, so the new link resolves.
- **Proposal 0004 content** (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:4`): this is a 99%-similarity rename. Only the front-matter `status` line changes. No rule-mining, abstention, threshold or priority text changes, so nothing here weakens abstention (no widened threshold, no reordering of tiers).
- **Proposal 0005** (`docs/design/proposals/draft/0005-beancount-ledger.md:24` and the *Documents* bullet at about line 3676): link fix plus a wording change saying 0004 is accepted. It changes no ledger-write, admission, idempotency, privacy or boundary rule.
- **`.github/ISSUE_TEMPLATE/enhancement.yml:28`**: one URL change to a `github.com/Ralphovi/autobook` blob path in the same repository. It adds no new external origin.
- **Privacy**: the diff adds no memo, IBAN, document, correspondent name, credential or real ledger data.
- **The T2 threat-model gate** (`gate-logs/T2-threat-model.log`) says "no security-relevant path touched", which agrees with what I found.

Not a security finding, but recorded so nobody reads it as one: the failed C4 `docs` session (`gate-logs/C4-ci.log:257-268`) reports 11 broken links, all to `accepted/0004…`. In `$PDCA_TARGET` that file exists, so the gate probably ran against a tree where the rename had not been applied (for example, the diff applied without rename support). That is a gate/integration matter for the correctness reviewers. It has no security impact.

No security findings.
<!-- pdca:leaf-complete -->
