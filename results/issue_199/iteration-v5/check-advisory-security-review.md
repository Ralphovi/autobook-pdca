# Security review (advisory) — issue 199, review-file spec R4 / R6-`unverified`

**Untrusted inputs this diff touches:** one only, *the review file as handed back*
(threat model, *Where untrusted input enters*, item 5: the user's marks are trusted intent,
but the file also echoes counterparty memo text, so its structure has to come from the parser).
The patch changes documentation only (`docs/design/specs/review-file/v1.md`). It specifies how
the designed-only review-file parser (#194) and `decide` read a file. No code, no fixture and
no dependency changes. OFX, paperless, model, rule-pack and ledger-write surfaces are not touched.

## Findings

- NEEDS-HUMAN [impl] — **Medium (by analogy; the spec only constrains the design, nothing built)**,
  `docs/design/specs/review-file/v1.md:661-678` (*Precedence*). The new list says "`decide` MUST
  take these steps in this order" and "an exit at any step ends `decide` there". It reads as the
  full ordered pipeline, but it leaves out three guards that must run before any decision is
  recorded:
  - taking the writer lock;
  - the live-journal refusal (exit 4; 0005 §10.3 at `0005-beancount-ledger.md:1679`, and the threat
    model's *What must hold*: "a `decide` that would record a decision refuse[s] (exit 4)" while a
    journal exists);
  - the version-gate check on the classifier and normaliser versions of every row (threat model,
    *A refusal leaves every ledger file byte-identical*: "checked … again at `decide` … before any
    decision is recorded").

  Step 1 names only "the stale-review refusal of §10.3". Stage 2 says "under the writer lock"
  (`:703`), but nothing places taking the lock or the journal check in the order. A #194/#32
  implementer who follows this numbered list literally can record decisions while an unvalidated
  batch journal exists. That is the case the journal refusal is there to prevent: rows decided or
  matched against a batch that was written but never validated. **Concrete test (spec-level):**
  leave a batch journal in the state directory, then run `decide` on a current, valid review file
  (for example E4 saved as written). The required outcome is exit 4 with staging unchanged. The
  precedence list, as written, leads to exit 0 at step 4 and a recorded reapproval. **Fix:** add a
  step 0: lock, live-journal refusal (exit 4), version gate (exit 3), as 0005 §10.3 defines them,
  or say that the list orders only the steps after those guards.

## Checked, no finding

- **Structure comes from the record, not from echoed text.** The new `held_match` (`:544`) is
  written by `review-file`, never changes afterwards, and the parser takes it from the review
  record, never from the file (`:570-571`, `:695`). Memo text that imitates an `m` or a candidate
  line cannot make a line "the pre-marked one" or turn `a` into a confirm. The ID and row
  framing rules that would let it forge a line are unchanged and stay with #32/#194/#196, out of
  this diff's scope.
- **The review shows what is recorded.** Earlier v1 listed under *Left open* that a re-read `a`
  could be decoded as a create where the user meant the match. The diff closes that: `confirm`
  binds to the entry of the `held_match` line, never to the live `matched_entry` (`:695`, `:699`).
  This makes it more likely that what is applied is what the user was shown.
- **No booking without approval.** Pre-marking now writes `m` (`:844`) only on `approved` or
  `unverified` rows whose `chosen` or `rebound` match the user already approved. A match writes
  nothing to the ledger. On an `unverified` row, a saved pre-mark is a staging-only reapproval
  that never joins the write batch (`:791`; 0005 §10.3). It does not add a row to what
  `apply --from FILE` writes, and `a` pre-marking is unchanged.
- **Double-booking and claims.** G2 (`:825`) re-runs the match predicate, checks the claim per
  source account and currency, and checks the review fingerprint under the lock. It counts the
  file's own claims as taken and its own releases as free. Together with R1's stage-1 abort on
  two `m` on one identity, no entry is claimed twice (C25, C138). Moving an `m` to another
  candidate under `no_chosen_match` aborts at stage 1 (C31, C131), so this patch adds no
  "guess between candidates" path.
- **Applied rows.** Any decision other than the recorded one, or the repair under `orphan`, is
  exit 5 (C127–C129). Undo stays the only path that changes an applied create. When a `repaired`
  row is withdrawn, it gets its earlier `applied_entry` back without a new read-back (`:760`).
  Nothing is written to the ledger, and the spec flags this itself as Open question 25 (`:1585`)
  for the maintainer. Not raised again here.
- **Failure granularity.** G1 group rejection and exit 5 are file-level, staging-only and
  all-or-nothing (one staging transaction, `:680`). C135, C137 and C141 cover the cases where a
  group row conflicts.
- **Privacy and fixtures.** The new example E4 and cases C13–C142 use only synthetic names
  (`MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`). They contain no IBAN, real memo or
  correspondent.
- **Gates.** C4-ci passes. C4-verify is "unverifiable" because the patch ships no test, which is
  expected for a docs-only spec. Abuse-case tests for the review-file parser are a known gap in the
  threat model (*Open in chapter 14 §14.5*), and the case table already lists adversarial files
  (moved `m`, cleared `m`, typed-over accounts on `unverified` rows). Missing tests are not a
  finding against this diff.

<!-- pdca:leaf-complete -->
