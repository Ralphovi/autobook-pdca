# Adversarial review: issue #199 (R4 and R6 `unverified` in `review-file/v1.md`)

Paths and lines are from the patched target, `docs/design/specs/review-file/v1.md` (shortened to `v1.md`), unless named otherwise.

## Evidence

- **The (P) grep does not go red on the base. Only a case-insensitive grep goes from red to green.** `git show HEAD:docs/design/specs/review-file/v1.md | grep -c "specified in the next revision"` gives `0`. Both base placeholders begin with a capital S: "**S**pecified in the next revision (#199)" (base `:639` and `:747`). `grep -ic` gives 2 on the base and 0 after the patch. So the brief is wrong to say that "the grep is red on the folded base". The brief's fallback applies, and the wording-independent reviewer check is the binding one. I ran that check. After the patch, nothing in `v1.md` matches `next revision`, `#199` or `i199`. R4 (`v1.md:666-893`) and R6 `unverified` (`v1.md:1010-1043`) contain no deferral. The one remaining "not defined yet" is at `v1.md:1307`. It is in E4's prose, is about how S2 shows its rows, and is outside the scope of #199. This is not a refutation; it only corrects the evidence claim.
- **C4-verify exited 77 because the patch is docs-only** (`gate-logs/C4-verify.log`). That was expected and is not evidence against the fix. C4-ci passed on the patched tree (`gate-logs/C4-ci.log`, `exit: 0`, `docs: success`). I also ran `docs_links.py` (0 broken out of 178) and `lint_docs.py` (OK) on `$PDCA_TARGET`. The new anchors `[s104]` and `[s182]` resolve to `0005:2076` (§10.4) and `0005:3402` (§18.2). No `0005:<line>` citation appears.

## Refutation attempts that landed

- NEEDS-HUMAN [impl] — **A chosen match whose entry is edited after the review but before `decide`, with the `m` moved to another candidate, has three conflicting outcomes, and no case pins one.** The failing case:
  1. A trade-screen row (offer `full`) is `approved` with a chosen match P.
  2. Its next review pre-marks P and also shows candidate Q.
  3. The user edits P in the ledger, so the claim is orphaned when `decide` runs. The record's offer is still `full`.
  4. The user saves the file with `m` moved from P to Q.

  The spec gives three answers:
  - `v1.md:685-686` (*Replacement*): Q replaces the match, with `match_source` `chosen`, and P is cleared.
  - `v1.md:362-364` (R1): "`rebound` for an orphaned row, with the rest of [§8.2]'s rebind". So the outcome is `rebound`, P goes to `human_correction`, and the pause stays until apply (`0005:1674-1675`).
  - `v1.md:784-788` (*A withdrawn `m`*): a withdrawal "MUST NOT drop" the orphaned claim, and the row "keeps `matched_entry`". That rule covers "given another decision" too.

  It also matters whether `v1.md:687-688` ("an orphaned row only those of *Orphaned rows*") means the row's state or the record's offer. *Orphaned rows* (`v1.md:836`) is keyed on the record's offer `orphan`.

  The difference is not cosmetic. Under the `chosen` reading, the pause ends at `decide`, and a later file that withdraws Q clears it and restores nothing (`v1.md:792-793`). The edited P′ is then unclaimed and unpaused, and a later line can match it. That is the "two payments would become one entry" that §8.2 pauses the account to prevent (`0005:1423-1427`).

  The same gap exists for a `rebound` row whose entry is edited again before `decide`, with `m` on another line. `v1.md:680` covers only "not orphaned". §8.2 says "A different candidate under a rebound row aborts" (`0005:1479`), while the orphan rule says `m` rebinds (`0005:1445`). C143 (`v1.md:1542`) covers only omission and `?`.

  Fix: state which rule wins when the claim is orphaned at `decide` time but the record's offer is not `orphan`, and add a case for `m` and one for `x`.
- NEEDS-HUMAN [impl] — **Two R6 abort rules are given to the parser but need staging state. That contradicts the rule this round added to *Conventions*.** `v1.md:143-148` now says "Whether a mark is legal under a row is decided by the file and its review record alone (R1: the offer, `fx_offered` and `held_match`)". Two R6 rules contradict it:
  - `v1.md:1019`: "The parser MUST abort if the same file marks `a` or `m` on one of them". Group membership is whatever `resolve` would decide together (`0005:2234`). It is not in the review record.
  - `v1.md:1029`: "The parser MUST abort where the file types over the account of an `unverified` row". The record has no status. The offers at `v1.md:100-138` include no `unverified` offer, and R3's record fields (`v1.md:561-566`) hold no status. Under the parse rule as written, C150 (`v1.md:1550`) has record offer `full`, so R3's *A destination typed over* would apply.

  The exit code is 5 either way, so the observable outcome is the same. What differs is which component owns the rule (#194's parser or #32/`decide`), and *Conventions* is now false as stated. Iteration 2 raised this same class of defect for applied rows, and it was fixed there but not here. Fix: write "`decide` MUST abort" at `:1019` and `:1029`, or add the status and group to the record.
- NEEDS-HUMAN [impl] — **An account typed over beside `x` on an `unverified` row aborts, though the stated reason says `x` makes the edit moot (low severity).** `v1.md:1029-1035` aborts "whatever the row line says", which includes `x`. Its own reason then lists "`x` rejects the row" with the outcomes the edit cannot be carried by, yet a rejected row needs no destination. The failing case: E4 with `33bb44`'s account typed over and `x` on its row line. By the rule this exits 5. By the reason, the `x` should be recorded. C150 (`v1.md:1550`) tests `a`, `a` and `?`, not `x`. Fix: either exempt `x` or justify the abort, and add the `x` variant to C150.

## Attempted and could not refute

- **S2 group rejection (point 8, C140 at `v1.md:1534`).** F1's `x` gives each group row a new revision, which matches `0005:1653-1656`. So F2 is refused with exit 3 under §10.3's revision check (`0005:1641-1646`), and nothing is written. This holds.
- **Replay of an applied row with the file it was applied from (C144, C145, C152).** *Applied rows*, item 1 (`v1.md:731-742`), puts the no-op before the repair and before the chosen-match check. The legality of the `m` comes from the file's own record, because its `held_match` names the pre-marked line. That matches §8.2's retry no-op (`0005:1475-1478`). I found no file that is current, lists an `applied` and non-orphaned row, and was written after the apply: apply does not change a row's revision, and `review-file` does not list such a row (`v1.md:719-722`).
- **Withdrawal of an applied-orphan repair, including after a second rebind (C147, C153, C154).** `human_correction` is kept whole across the second rebind (`v1.md:850-857`), so the row's `applied_entry` survives. The row that is restored is orphaned, so the pause holds and no double claim is possible. The case where the C133 file is re-read after C147 goes through *Applied rows*, item 2, as a new repair, which is consistent.
- **Withdrawal of a create over an automatic trade match (C155, C156).** The released claim is not taken back. A later `a` from the old file, whose `held_match` is `search`, re-runs *A claim taken again* (`v1.md:691-706`), so an intervening `r2` keeps its claim.
- **Removing a pre-marked `m` on an `unverified` row (C125).** Nothing is recorded. The R5 change (`v1.md:957-964`) keeps any review record's `unrelated` unchanged. This is consistent with `0005:1668-1670`.

<!-- pdca:leaf-complete -->
