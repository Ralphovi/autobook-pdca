# Security review — issue 182 (record D0/D2 and the D3/D4 decision)

Attacker-reachable inputs this diff touches: **none**. The patch changes two Markdown design documents (`docs/design/architecture/09-build-order-and-roadmap.md` and `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md`). It changes no code, config, test or fixture, so none of the threat model's untrusted inputs reach anything it changed (OFX contents, producer string and checksum, FITID, the ledger's other writers, the review file, paperless metadata, model output, rule packs). T2-threat-model agrees: "no security-relevant path touched". C4-ci passed; see `gate-logs/C4-ci.log`.

What I checked:

- **Privacy of the added text** (rubric *Privacy* and *Documents*; threat model "personal data reaches … a committed fixture", High). I read all 89 added lines in 0002 and both ch.9 cells. They contain:
  - no correspondent, payee, merchant, account, bank or user name;
  - no bill or row amount;
  - no IBAN, token or host;
  - no path from the author's machine. The only paths are the two repository-relative `#d2-result` links.

  All figures are aggregate counts or percentages, and the only breakdown is the per-period table. **No finding.**
- **Security posture of the author's instance made public.** 0002 `:668-673` states that the audit log is on, that the history endpoint returns 403 to the restricted user, and that the instance's AI filing "writes through the API with a user's token". This names no host, user or token. The brief already puts the setup wording in front of the human at sign-off (item (c)). It is not a finding under the threat model's scale, and I note it only so the human sees it at that step.
- **The claims the patch changes about the paperless trust boundary.** The patch moves *Tag provenance* from "answered" to **[OPEN]** and *Paperless permissions* from **[OPEN]** to "answered" (0002 `:803-813`). Both match what the added *D2 result* records. The code does not rely on either claim:
  - the client is `GET`-only;
  - bill matching reads no history (threat model `:82`);
  - the linkage report still counts visible documents outside the bill types (`src/autobook/pipeline/trial.py:739`).

  The patch does leave the design-level threat model saying the opposite. That is the one finding below.

## Findings

- NEEDS-HUMAN [human] — **Unrated (docs-only, no runtime effect). `docs/design/architecture/14-threat-model.md:149-153` and `:108` (and `.oss-scanner/threat_model.md:858`) now contradict the D0 result this patch records.**
  - Ch.14 §14.5 still says "Tag provenance through the paperless audit log: **answered** … which D0 confirms".
  - It also says "**[OPEN]** Paperless permissions … checked in D0", and its mitigation table row `:108` still says "**[OPEN]** until D0".
  - The patch's *D2 result* records the reverse. The history endpoint refuses the restricted user, and AI filing is recorded as a user, not `System`, so §5.2's actor test "does not work on this instance". Document ownership was checked and holds.

  **Who controls the input, and what goes wrong:** no attacker is involved. A future D4 author or reviewer who reads ch.14 (the design-level threat model) would take the audit-log actor test as a confirmed mitigation against a model-applied tag steering a document-keyed rule. That is the *Document author* threat row and the *Abstention erosion* class. D0 found that this mitigation does not hold here.

  This breaks the brief's own *Invariant to restore*: "No place that … names D0 as still to come, says 'open' or 'answered' against what D0 found". Ch.14 `:151` and `:153` both name D0 as still to come. Yet the brief lists only ch.9 and 0002 as bound sites, and criterion 5 requires "the patch touches only those two files". So the builder cannot fix this inside the brief. Tagged `[human]` because it is a scope decision. Either widen this bundle to include ch.14 §14.5 and `:108` (and the threat model's *Known gaps* paperless-permissions entry), or open a follow-up issue and record it as a deferral.

  **Reproducer:** on the patched tree, `git grep -n "which D0 confirms\|checked in D0\|until D0" -- docs/design/architecture/14-threat-model.md` returns `:108`, `:151` and `:153`. Compare them with 0002's new *[OPEN] Tag provenance* bullet.

No other findings. The patch's lack of a test is expected for a docs-only record; the brief's *Falsifiability* section covers it, and C4-verify is UNVERIFIABLE by design. It is not a security finding.

<!-- pdca:leaf-complete -->
