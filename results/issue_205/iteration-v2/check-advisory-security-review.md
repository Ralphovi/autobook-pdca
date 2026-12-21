# Advisory security review — issue 205 (`unverified` rows, G1, E4, pre-marking)

**Attacker-reachable inputs this diff touches:** the patch changes no code. It only
changes the design spec `docs/design/specs/review-file/v1.md` for a component that is
only designed so far (threat model, *Review file*: "designed only"). Read against that
design, it touches two kinds of untrusted input: the **review file as handed back**
(threat model, *Where untrusted input enters*, item 5: the user's edits are trusted
intent, but the file's structure has to come from the parser) and **ledger edits by
other writers** (item 4: the user editing entry X, M or Y, which orphans or edits a
claim). OFX memo text shows up only as synthetic fixture text in E4.

## Findings

No finding. The threat model's ratings would put nothing here at Low or above.

## What I checked

- **A booking without approval, or a write from a staging-only decision (Critical/High).**
  Every outcome in the new `unverified` table rows (`v1.md:840-858`) is one of four
  kinds: `no-op`, `exit 5`, `unreachable`, or a `record` that says "nothing is written
  to the ledger" and keeps the row `unverified`. G1 (`v1.md:927`) also records
  rejections only, and its cases (C13, C47, C173) each say the ledger is byte-identical.
  This matches 0005 §10.3 (`0005:1648-1656`). I found no cell that puts an `unverified`
  row into the write batch.
- **A reapproval the user did not make (the fresh-consent invariant, 0005 §18.1
  `:3093-3098`).** The pre-mark rule (`v1.md:1069-1102`) allows an `m` pre-mark only when
  a review record already holds the row's approval at the row's *current* revision. Any
  new revision rules the pre-mark out: a new memo, a changed gate result, or the
  increment from `resolve`. So a pre-mark can only repeat an approval the user already
  gave at this revision. It can never stand in for the fresh reapproval that a
  re-proposal requires. I checked the decoding path for the held but unmarked line, where
  the line is in `held_match` with `-` on it:
  - The `keep` and `omitted` decodings (`v1.md:730-731`) produce a `match` only for R3's
    *held* form (`line: null`).
  - The new text keeps an `unverified` row out of the held form (`v1.md:1099-1102`, C191).
  - So U1 saved as written decodes as `keep` and records nothing (C44, C189). It does not
    produce a silent reapproval.
  - An `a` on the row line of a `chosen` or `rebound` row decodes as `create`
    (`v1.md:732`), which has Same `no`, so the file exits 5 (C178's cell).
- **Rows refused or recorded on rows nobody showed the user (G1).** G1 rejects rows that
  the file omits, including rows its review does not list. This is the group-aware `x`
  that 0005 §10.3 requires ("never one alone"). Each of those rows gets a new revision,
  so an `a` saved for it in another review fails with exit 3 (C48). Nothing is removed
  from the ledger. G1 never lifts an `exit 5` (C171). A `create`, `confirm` or `match`
  on a member of the group in the same file refuses the file (C170). No ledger-write
  property is broken.
- **An entry edited after the review (orphan, rebind, fingerprint).** These cells
  refuse:
  - a claim orphaned after the review (C180);
  - an edited rebound entry (C183);
  - a different candidate (C177, C184, C185).

  G2 now accepts a re-asserted match on an `unverified` row only where the row still
  holds the match the review held (`v1.md:951-955`). So the chosen-match rule from the
  threat model's *What must hold* (same identity, same fingerprint, unclaimed) still
  applies to every recorded reapproval or rebind.
- **Edits on an `unverified` row.** The patch widens *Edited* (`v1.md:784-788`) so that
  any typed-over account on an `unverified` row counts as an edit. That row then exits 5
  unless the decision is `x` (`v1.md:844`, C174-C176). This is stricter than before, so
  no edit can ride along with a reapproval.
- **Memo text forging structure.** The new `#` comment is written by the renderer. The
  spec says "the parser takes nothing from it" (`v1.md:1086-1088`). The diff does not
  touch how R1 escapes memo text.
- **C179's search→chosen reapproval (`v1.md:847`).** An `m` that the user types on the
  line of a `search` match records `match_source` `chosen`. `resolve` then validates the
  row with chosen-match rules: the fingerprint and unique identity must hold, but the
  match need not be the only candidate. The user makes this choice explicitly, which is
  trusted intent, R1 already behaves this way on `approved` rows, and G2 checks the
  claim. **Not a finding.** I note it only because it changes how the row stands. The
  table's "reapproved only as it stands" refusals (`v1.md:852`) do not cover this case.
- **Privacy and fixtures.** The E4 rows and cases C44-C48 and C170-C191 contain only
  synthetic data: `MUSTERMARKT`, `ZETA MARKT`, `Muster ETF` and made-up ULIDs and IDs.
  They contain no IBAN, real memo or correspondent. Nothing in the patch involves a
  model, a log or paperless.
- **Patch test coverage.** Not applicable: the patch changes docs only, and C4-verify
  reports it as UNVERIFIABLE by design. `gate-logs/C4-ci.log` shows `nox -s gate`
  passing, `docs` included. The spec's own cases cover the hostile paths:
  - the file saved unchanged (C44, C189);
  - a moved `m` (C177);
  - an entry edited after the review (C180, C183);
  - an edit carried with a decision (C174, C175);
  - a group split inside one file (C170, C171).
<!-- pdca:leaf-complete -->
