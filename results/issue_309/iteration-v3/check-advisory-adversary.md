# Adversarial review: issue 309

**Result: attempted to refute the rule, the red→green evidence and both new cases; could not.** No `[impl]` finding: nothing here is worth another rebuild. One point needs sign-off, because the patch departs from the letter of the brief.

`v1.md` below is `docs/design/specs/review-file/v1.md`, `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## For the human

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:2836`, `:859`: criteria 4 and 6 of the brief are not met as written, and cannot be on this base. The brief wants C213 to save `x` on `3b5d7f` (row becomes `rejected`, next review has the offer `evidence_only` and shows `u`) and wants C213 in the table's `reject` row. The base has since withdrawn all of that: `x` is no status of a row line (`v1.md:1725` on the base), `evidence_only` is withdrawn (`v1.md:159`), and a rejected row is in no review. The patch uses `s` instead and lists C213 in the `skip` row. That is a sound replacement, but it loses something: the brief's step made the kept judgement visible in the next file, whereas after `s` it shows only in the review record. It also means check (c), run as the brief gives it, prints one difference (the `skip` row) instead of nothing. Decide whether to accept the departure.

## Attacked, not refuted

- **The red (`v1.md:1251-1262` in the brief's numbering, now replaced by `v1.md:1494-1505`).** The base picks out these lines by the own entry "under the writer lock, as L4 does". L4 defines that as an entry in the ledger (`v1.md:894-899`), so once it is lost no line is picked out and R5's ordinary replacement ends the coverage. The defect is real. The new text compares two recorded values, staging's identity and the review record's `entries`, so the loss changes nothing.
- **The brief's checks.** Re-run here: (a) prints 0 on the base and 2 on the patch; (d) prints nothing; (c) prints only the `skip` row above. The scripts of (b) are not in this bundle. In their place I compared all 27 decide-table rows with the *Cases* column left out: identical, so no outcome moved. This is my own comparison, not a run of the named scripts.
- **C4-verify, exit 77 (`gate-logs/C4-verify.log`).** Expected for a patch that changes `docs/` only; no rebuild can turn it green. The evidence for the rule is the reading above, not a test. `gate-logs/C4-ci.log` shows `nox -s gate` passing.
- **Over-protection (`v1.md:1504-1505`).** Tried U7 of C195 and the second half of C214: clearing a `u` on another line still ends that coverage after the loss. The amended paragraph at `v1.md:1507-1512` agrees with this.
- **Identity edge cases (`v1.md:1495-1502`).** Tried an Autobook entry edited but keeping its `autobook-id`, a line holding entries of two identities, a review written after the edit, and T restored after such a review. In each, the coverage is either protected or on no judgement line, and so kept.
- **C213's `autobook-id` variant (`v1.md:2836`).** The round 1 failing case is closed: `3b5d7f` now sorts first and claims T. One small weakness remains: the case cites §11.2 for this search, but §11.2 does not state the order "by post date and then proposal ID". I found it for this search only in the code (`src/autobook/pipeline/correlator.py:158`). The setup is right today; the citation covers the search, not the order.
- **C214 (`v1.md:2837`).** The fee is in the ±5-day window and is settlement evidence at another amount. L4 leaves its line out because the judgement covers it entirely. The stated results follow, and the case does tell the old rule from the new one.

## Outside this diff

- `docs/design/specs/review-file/v1.md:1495`: the protection stops when the row stops being `unverified`. Concrete case: write C212's last review (`-` on T and its copy, `held_match` `null`), remove the copy, let `autobook resolve` mark the row `applied`, then save that review unchanged. 0005 states no new revision for that step (`0005:2380`), so the file appears to stay current, and its `-` then ends the coverage by the ordinary rule. The harm looks small, since T's claim is validated by then. The brief limits the rule to `unverified` rows, and the base behaves the same, so this belongs in a separate issue if anywhere.

<!-- pdca:leaf-complete -->
