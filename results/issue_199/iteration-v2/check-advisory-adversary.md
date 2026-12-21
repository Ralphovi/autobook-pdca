# Adversarial review: issue_199 (review-file v1, R4 and R6 `unverified`)

Scope: `patch.diff`, a docs-only change to `docs/design/specs/review-file/v1.md`. All line references are to the patched tree at `$PDCA_TARGET`.

## Refutation attempts that landed

- NEEDS-HUMAN [impl] — **An implicit withdrawal of a "create over an automatic trade match" has no defined effect on the claim, and the literal rule can double-claim an entry.**
  - The create clears `matched_entry` and releases the claim (`v1.md:366-367`).
  - *Implicit withdrawal* then says "an automatic match stays proposed" (`v1.md:744`). It does not say whether the withdrawn row gets `matched_entry` back.
  - The rule that re-checks a claim covers only an `a` confirming an automatic match, or an `m` on a `rejected` or `skipped` row (`v1.md:681-696`). It does not cover a withdrawal back to `pending`.
  - **Failing case.** Run C7 (`v1.md:1359`), which records a create over E. A later `propose` stages `r2`, which claims E while `pending`, as in C31 (`v1.md:1383`). Then a `decide` of any current file omits the row, or lists it `?`. The literal reading restores E as the proposed match, so two pending rows claim E. AGENTS.md forbids exactly this ("two pending rows can never select the same entry"). The other reading leaves a `pending` row proposed as an automatic match with no `matched_entry`, and no rule says what `apply` or the next review does with it.
  - **The regenerated review has the same gap.** `review-file` must write `-` on the proposed match's line (`v1.md:391-392`), and it never pre-marks a `search` match (`v1.md:785`). So the next review cannot show the user's create:
    - saved with the row `?`, it withdraws the create;
    - saved `a`, it silently turns the create into a match on E.
  - **Coverage.** C138 and C139 (`v1.md:1490-1491`) cover only the *same* file read again.
  - **Fix.** State what withdrawal does to the cleared claim, add a case for it, and say what the next review writes for an approved create-over.

- NEEDS-HUMAN [impl] — **The new `m` exception for an `applied` row reads the row's state at parse time, which *Conventions* forbids, and no clause names the exception.**
  - *Conventions* says "The parser judges a file against the offer the review record holds, not against the row's state when the file is parsed" (`v1.md:140-143`).
  - R1 now lets `m` stand "under an `applied` row …, the line that stands for its recorded `matched_entry` alone", whatever `no_chosen_match` or `fx_confirmation` says (`v1.md:324-326`, `332-339`). That exception depends on the row's status at parse time.
  - **Case.** C144 (`v1.md:1496`): exit 0 under `no_chosen_match` because the row is now `applied`. The same file before apply would exit 5.
  - **Fix.** Either amend *Conventions* to name this exception, or move the exception out of the parser into the *Applied rows* step of `decide` (`v1.md:716-727`).

- NEEDS-HUMAN [impl] — **On an `unverified` rebound row, saving the pre-marked `m` unchanged has two conflicting outcomes, and no case covers it.**
  - R6 says replacement does not apply to `unverified` rows (`v1.md:965-966`), and gives `m` as "The chosen match is recorded (R1)" (`v1.md:971`).
  - R1 records `match_source` `rebound` only "for an orphaned row; otherwise `chosen`" (`v1.md:356-357`).
  - R4's pre-marking bullet says `match_source` and `human_correction` "stay as they are" (`v1.md:788-792`).
  - **Failing case.** An `unverified` row with `match_source` `rebound` that is no longer orphaned, pre-marked and saved unchanged:
    - read through R6 and R1, it becomes `chosen`;
    - read through R4, it stays `rebound`.
  - C126 (`v1.md:1478`) covers only an `unverified` row with a chosen match.
  - **Fix.** Pin the precedence in R6's `m` cell and add a rebound variant of C126.

- NEEDS-HUMAN [impl] — **C144's premise is never established: no rule says a review written after apply lists a non-orphaned `applied` row.**
  - *Applied rows* justifies listing an applied row only through an *older* current file, such as an `apply --from` retry (`v1.md:709-711`).
  - *Repairing an applied row* lists one only when it is orphaned (`v1.md:816-818`).
  - C144 (`v1.md:1496`) and question 24 (`v1.md:1628-1632`) both assume that "a later review … lists `4b7a10`, now `applied`, with the offer `no_chosen_match`".
  - **Consequence.** If `review-file` does not list such rows, C144 cannot be built for #32. In that case the parser exception above serves no reachable file, because a retried old file is covered by the pre-marked-line exception or the `orphan` offer.
  - **Fix.** State which `applied` rows `review-file` lists, or drop the exception and C144.

## Evidence

- **Criterion (P): the brief's stated red is false, but the binding check passes.** The brief's grep, `grep -n "specified in the next revision"`, is case-sensitive. On the base (`git show HEAD:…/v1.md`) it **exits 1**, because both placeholders start with a capital S: "**S**pecified in the next revision (#199)" at base `:639` and `:747`. So the literal grep is not red before the fix, and the brief's red→green claim for it is unwarranted. The wording-independent check is binding, and it holds:
  - `grep -in "next revision|later revision|not yet specif|TBD"` finds nothing in the patched file;
  - base `:42`, `:810` and `:1196` were removed (`v1.md:38-40`, `:1053`, `:1543-1545`).

  This needs no rebuild.
- **C4-verify is UNVERIFIABLE (exit 77).** The patch ships no test, and the brief expects this for a docs-only change. `gate-logs/C4-ci.log` shows `docs_links: … 0 broken` and every `nox` session passing. The new anchors are valid slugs of headings in 0005:
  - `s104` → `#104-idempotency` (0005:2076);
  - `s182` → `#182-s2-the-units-side` (0005:3402).

  No `0005…:NNN` line reference appears in `v1.md` (criterion 8). I could not run `check-0005-anchors.py` here because it lives in autobook-pdca. It is a deterministic check, so I am not counting it as a refutation.

## Attempted to refute, could not

- **Point 6 (paused account).** E6 (`v1.md:1327-1345`) is on a multi-currency source, so `m` on `c3d5e7` is legal. C128–C132 cover the brief's four cases, plus the single-currency abort (C132). The pause-comment exclusions are consistent with C119.
- **Point 7 (applied-orphan repair).** C133 and C134 match the brief's fields. C147 now returns the row to `applied`, not `pending`, which closes the previous round's finding. *Applied rows* item 1 comes before item 2. Since an orphaned hand-written entry has no line for its old hash in an `orphan` review, I found no file where the two items conflict.
- **Point 8 (S2 group).** C140 matches the brief. F2 exits 3 because `x` gives each group member a new revision, which agrees with 0005 §10.3 (0005:1652-1656).
- **Earlier-round findings.** Each is now addressed by a rule and a case:
  - `held_match` limited to `search` (`v1.md:371-376`, C146);
  - an account typed over on an `unverified` row (C150);
  - the edited entry retried through `apply --from` (C145);
  - a pre-marked row's `u` and judgement coverage (C127, C149).
- **Rubric classes** (money, ledger writes, privacy, licence). The fixtures are synthetic (Mustermarkt, Zeta Markt), there is no float, and no ledger write is introduced. Nothing was raised.
<!-- pdca:leaf-complete -->
