# Result — issue 208 / held-match-exception-at-decide

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Proposal 0005 does not know the "held match", though the review-file specification already relies on it. After the user has chosen a match, an identical copy of the entry can appear. The next review shows both on one line, so no line can carry the row's `m`. The specification then keeps the match without marking it (`v1.md:1008-1013`, `:1036-1064`), and says that this departs from 0005 (its open question 31). Three sections of 0005 say the opposite at `decide`:
  - §8.2 requires the identity to resolve "to exactly one entry … at `decide`, at apply, in the read-back, in recovery and in `autobook resolve`" (`0005:1560-1564`);
  - §10.3 makes the batch "exactly the rows marked `a` in this file" plus "every chosen match … marked `m` in it" (`0005:1742-1757`), and withdraws an `approved` row "that this file omits or no longer marks `a`" and "a match an earlier `decide` recorded from an `m` that this file no longer carries" (`0005:1758-1762`). A held match's file carries neither mark and may leave the row out;
  - §18.1 requires the chosen entry to "be the only entry with that identity (an identical second entry makes the choice ambiguous and queues the row)" at apply, in the read-back and in recovery (`0005:3627-3632`), and then has `decide` run "the same check under the writer lock" (`:3634-3635`) and adds that "a chosen identity must still resolve to exactly one entry (§8.2)" for every leg (`:3640-3641`). These last two contradict a held match.

  Read strictly, an unchanged re-review either withdraws the user's match or is refused whole, for a copy that review showed. Both were rejected.
- Success criterion: In the patched tree:
  1. §8.2, right after "at `decide`, at apply, in the read-back, in recovery and in `autobook resolve`; other candidates may remain", names one exception, at `decide` only: a chosen match that the review recorded as **held**, because it shows the entry on one line with an identical copy. The text says that:
     - the row must still be `approved` with that match when `decide` reads the file. Where a later decision has changed the row, the file is refused (exit 5): a held match is kept, never chosen again;
     - the file saved unchanged, or without the row, then keeps the match, as the same choice seen again;
     - the held identity may resolve to the entry and the identical copies of it that the review showed, at least one and no more than shown, and **each of them must still have the review fingerprint the review showed**;
     - so a further copy, an edit of any of them (also one that keeps its `autobook-id`), or a deletion that leaves none refuses the file (exit 5), and nothing is recorded;
     - at apply, in the read-back, in recovery and in `autobook resolve` exactly one entry is still required.
  2. §10.3's paragraph on the batch (`0005:1742-1766`) agrees with criterion 1, by a reference to §8.2. A held match that the file keeps, unchanged or by leaving the row out, **is in the batch**: `apply` queues it while the copy exists and accepts the match once the copy is gone. Three places need it: the sentence that says what the batch is, and both clauses of the withdrawal (a row the file "omits or no longer marks `a`", and an `m` it "no longer carries"). "A stored approval is never a substitute for the file being applied" stays as it is and still holds, because the file names the review that recorded the match as held; the text must not read as an exception to it.
  3. §18.1 (`0005:3627-3641`) agrees in all three sentences. The identical second entry queues the row **at apply** while the copy exists, and the row stays `approved`. "`decide` runs the same check" and "a chosen identity must still resolve to exactly one entry (§8.2)" each allow the held match at `decide` by a reference to §8.2.
  4. `.oss-scanner/threat_model.md:864-868`, which repeats the rule with "at `decide`", carries the same exception in a short clause, so the threat model and the proposal agree.
  5. `git diff --name-only` lists 0005 and `.oss-scanner/threat_model.md` only, and the hunks in 0005 are inside §8.2, §10.3's paragraph on the batch, and §18.1's *How a queued row is decided*.
  6. No other passage of 0005 contradicts the exception. Do searches 0005 for `exactly one entry`, `only entry`, `chosen match`, `no longer carries`, `same check`, `batch is exactly` and `identical`, also where a term is split over two lines, and lists each hit in `build-notes.md` with "agrees" or the reason it was changed.
  7. `nox -s gate` passes.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: the held-match exception at `decide`, as decided in the issue on 2026-12-13, wherever 0005 or the threat model states the opposite. / out of scope: `v1.md` (its open question 31 is closed at #197, and #211 edits the file in this batch); any relaxation at apply, in the read-back, in recovery or in `autobook resolve`; `search` matches, which are never held (`v1.md`, open question 31); the per-candidate `m` (#206); code; other stale words in the threat model, such as "an orphan rebind" in the same item.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md docs/design/proposals/draft/0005-beancount-ledger.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #208, which aligns proposal 0005 and the threat model with the review-file rule for keeping a held chosen match at `decide`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a decision that can be checked against the existing spec: preserve the user's recorded choice, bound the allowance to the copies shown, and require a unique identity before a match can be accepted at apply (`brief.md:15`, `docs/design/specs/review-file/v1.md:934`, `docs/design/specs/review-file/v1.md:953`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the conflict: the base had zero occurrences of `identical copies`, required a single entry at `decide`, and would withdraw an unmarked chosen approval even though the spec keeps it (`docs/design/proposals/draft/0005-beancount-ledger.md:1562`, `docs/design/specs/review-file/v1.md:1008`). |
| C3 Change | PASS | The restored diff matches the bundle byte for byte and is confined to §8.2, the §10.3 batch paragraph, §18.1's queued-row rule, and the threat model, the four places needed to express the same decision (`patch.diff:1`, `docs/design/proposals/draft/0005-beancount-ledger.md:1574`, `docs/design/proposals/draft/0005-beancount-ledger.md:1776`, `docs/design/proposals/draft/0005-beancount-ledger.md:3660`, `.oss-scanner/threat_model.md:870`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the reproduced wording check and case comparison are sufficient for this docs-only change — the count moved from 0 to 1, local spelling and docs passed, and the frozen general gate passed all eight sessions, while the bundle's pytest verification had no test to run (`docs/design/proposals/draft/0005-beancount-ledger.md:1583`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify §10.3's queue condition by canonical identity — a different-identity entry with the same fingerprint can trigger a held review while leaving the held identity unique, so it must not by itself cause apply to queue the match (`docs/design/proposals/draft/0005-beancount-ledger.md:1781`, `docs/design/proposals/draft/0005-beancount-ledger.md:3660`, `docs/design/specs/review-file/v1.md:1055`, `docs/design/specs/review-file/v1.md:2327`). |
| T1 Structure | PASS | The rule belongs in the editable ledger proposal and the threat model points to the same decision, so readers can trace the exception to §8.2 (`AGENTS.md:664`, `AGENTS.md:675`, `.oss-scanner/threat_model.md:871`). |
| T2 Shape | PASS | The patch distinguishes a shared display line from the count of entries with the held identity, and the threat model preserves the fingerprint condition. The frozen path check found no security-relevant path trigger (`docs/design/proposals/draft/0005-beancount-ledger.md:1540`, `docs/design/proposals/draft/0005-beancount-ledger.md:1584`, `.oss-scanner/threat_model.md:873`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Both changes are Markdown, so there is no executable or test-environment change to exercise. The collection gate also reported no dependency, test module, or testenv changes (`patch.diff:1`, `patch.diff:17`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | The prior-art search covered both affected paths, merged PR file lists and patches, and closed or rejected work. It confirmed the spec-side precedent in PR #209 and surfaced no duplicate amendment to either affected file (`brief.md:38`, `docs/design/specs/review-file/v1.md:1036`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm this design is the workflow users should get — leaving the re-review unchanged or omitting its held row preserves the chosen approval, while only a uniquely resolved identity can pass the match check at apply (`docs/design/specs/review-file/v1.md:1050`, `docs/design/specs/review-file/v1.md:960`). |

## Review evidence

- The target's base identifies the brief's `3e067b0` snapshot. I ran the brief's phrase count with the patch stashed and again after restoring it. The restored diff exactly matched `patch.diff` and passed `git diff --check`. The current §8.2 gives the identity-scoped count and fingerprint the spec requires, the same-choice no-op for an applied row, and ordinary handling for a different mark. The stale omitted `unverified` row also agrees with R9, which leaves it undecided (`docs/design/proposals/draft/0005-beancount-ledger.md:1568`, `docs/design/proposals/draft/0005-beancount-ledger.md:1574`, `docs/design/proposals/draft/0005-beancount-ledger.md:1790`, `docs/design/specs/review-file/v1.md:950`, `docs/design/specs/review-file/v1.md:1378`).
- In case C209, A and B have equal review fingerprints and different identities, so their shared line holds A with a count of one. In that ledger, A is already unique. §10.3's wording can imply that B alone queues the match. §18.1 ties that queue reason to a second entry with A's identity. Other apply screens still decide whether the unique match can be accepted (`docs/design/specs/review-file/v1.md:2327`, `docs/design/proposals/draft/0005-beancount-ledger.md:1781`, `docs/design/proposals/draft/0005-beancount-ledger.md:3660`).
- The local `nox -s gate` ran with real `nox` and `typos`. Spelling, docs, and 52 licence unit tests passed. Local package installation blocked formatting, lint, types, pytest, and the installed-distribution licence scan. The frozen gate shows 3,196 passing tests, a clean installed-distribution scan, and all eight sessions passing (`gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:129`, `gate-logs/C4-ci.log:148`). The frozen testenv and threat-model logs report their respective path-based skips.
- GitHub searches used both full file paths and held-match terms. I checked the exact changed filenames and relevant merged patches, including PRs #164, #213, #267, and #296 on the threat model and #166, #200, #251, and #267 on 0005. The closed-unmerged search returned no matches. Full path-filtered commit history was unavailable from the single-commit target and the direct GitHub history endpoint. [Tracked decision](https://github.com/Ralphovi/autobook/issues/208) · [Merged spec precedent](https://github.com/Ralphovi/autobook/pull/209) · [Removal of rebinding](https://github.com/Ralphovi/autobook/pull/291)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 208, held-match-exception-at-decide

`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md` and `v1.md` is `docs/design/specs/review-file/v1.md`, both in the patched target.

**Result:** one refutation, of low severity. The decisions raised in the earlier rounds hold up.

## Finding

- NEEDS-HUMAN [impl] — **§8.2 does not cover a held row left at `?` with its account typed over, so §10.3 withdraws a match that the specification keeps** (`0005:1577-1580`, `0005:1785-1789`). Low severity. §8.2 keeps the match for "a file that leaves the row **as written**, or leaves it out", and names `a`, `s`, `x` and an `m` on another line as the other decisions. **Failing case:** a review holds the match on Q. The user types another account over the row's account column, leaves the row line at `?` and adds no `m`. The row is then neither "as written" nor left out, and it carries none of the four marks. By 0005 the file does not keep the match, so §10.3's withdrawal applies ("an `m` that this file no longer carries"): the row returns to `pending` and Q is released. The specification decides on the marks alone: under a held match "the row line `?` with no `m`" decodes to `match` (`v1.md:746`, `v1.md:752-760`), and the decide table records that `match` with Edited `any` (`v1.md:814`), so the match stays `approved`. The brief's criterion 1 has the same gap ("saved unchanged, or without the row"). **Fix:** replace "leaves the row as written" with the specification's condition, for example "a file that leaves the row at `?` with no `m` under it, or leaves it out".

## Evidence

- The text check goes from red to green: `grep -c 'identical copies'` on 0005 prints `0` at the base commit and `1` on the patched tree (`0005:1583`). It proves only that the phrase is there, not that the rule is right. C4-verify is UNVERIFIABLE, as the brief expected, and C4-ci checks spelling, links and code, not this wording. No row in `check-gates.json` claims more than that.
- I re-ran `lint_docs.py`, `docs_links.py`, `adr_index.py` and `typos` on the two changed files, and all passed. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log` (exit 0).
- Scope matches criterion 5: only the two named files change, and every hunk in 0005 is inside §8.2, §10.3's batch paragraph or §18.1's *How a queued row is decided*.

## Attempted, could not refute

- **Retry on an `applied` row:** `0005:1580-1581` limits the refusal to a row not yet applied, which agrees with `v1.md:948-952` and C206.
- **`x`, `s`, `a` or another `m` after the entry changed:** the refusal now covers only "a file that keeps the match" (`0005:1579-1582`), which agrees with C122.
- **A changed copy with the same `autobook-id` on its own line:** "exactly one line" (`0005:1575`) means the match is not held, as in `v1.md:1014-1029` and C226.
- **An entry of another identity on the shared line:** it is not counted (`0005:1585`), as in C209.
- **An `unverified` row the file leaves out:** the claim that it has a new revision (`0005:1792-1794`) is supported by §10.4, which increments the revision when `resolve` leaves a row `unverified` (`0005:2377`).
- **A settlement row once the copy is gone:** `0005:1781-1783` now says the match is checked with §18.1's screens and no longer promises that it is accepted.
- **Predicate and claim checks:** `0005:1580-1585` does not repeat them, but `0005:1566` excepts only the count, so both still apply at `decide`.
- **Threat model:** the added clause (`.oss-scanner/threat_model.md:870-873`) agrees with §8.2. It leaves out that the row must still be `approved` with the match, which fits the "short clause" that criterion 4 asks for.

## Notes, no action required

- Criterion 1 read literally refuses "an edit of any of them". The patch does not: if the user edits only one of two identical hand-written entries, the edited one gets a new identity, one entry of the match's identity remains, and the file is accepted. The patch follows `v1.md:952-960`, and criterion 1 itself allows "at least one and no more than shown", so I do not count this as a defect.
- *A held match* (`0005:1574-1590`) is much longer than the "sentence or two" the brief's notes ask for. Its length comes from the cases earlier rounds asked for.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none in code, since the patch changes only design text and the threat model. It does change the rule for two untrusted inputs: the review file as handed back (threat model, *Where untrusted input enters*, item 5) and ledger entries that another writer adds, edits or deletes between review and `decide` (item 4).

**Result: no finding.** I read the new rule as an attacker, or an unlucky ledger edit, would meet it. Paths are relative to the target; `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`. Nothing was executed, because the design is the only thing that changed.

What I checked:

- **Can the exception apply a match on an ambiguous identity (High on the threat model's scale)?** No. The relaxation covers the count only, and only at `decide` (`0005:1566-1567`). Apply, the read-back, recovery and `autobook resolve` still need exactly one entry (`0005:1589-1590`). §10.3 queues the row at apply while an identical copy exists (`0005:1781-1782`). Example: entry Q plus a verbatim copy, file saved unchanged. `decide` keeps the match, `apply` queues it, nothing is reported applied.
- **Can another entry take the match's place, or an edited one pass?** No. Each entry of the identity must have the fingerprint shown, with at least one and no more than shown. Three edits are refused with exit 5: a further copy, a narration edit that keeps the `autobook-id`, and an edit or deletion that leaves no entry of the identity (`0005:1581-1588`). An entry of another identity on the shared line does not count (`0005:1585`), so it can neither replace the match nor hide an extra copy.
- **Can an old review file bring back a match the user has since dropped?** No. While the row is not yet applied, a file that keeps the match is refused unless the row is still `approved` with that match (`0005:1580-1589`). Marking `x`, `s`, `a` or another `m` is still decided as usual, so the user is not locked out (`0005:1579-1580`).
- **Does leaving the row out bypass an approval?** It keeps an approval already recorded and never creates one. A row with a new revision is not decided by the old file (`0005:1577-1579`). That includes an `unverified` row (`0005:1791-1794`), whose revision §10.4 does increment (`0005:2375-2377`).
- **Are the settlement screens skipped once the copy is gone?** No. The match is then checked like any other chosen match, §18.1's screens included (`0005:1782-1783`).
- **Can lookalike entries make a line ambiguous?** Entries with the same review fingerprint share one line, and `m` on it aborts with exit 5 (`0005:1540-1542`). The user cannot approve one of several entries that look the same.
- **Is the threat model weakened?** No. The new clause (`.oss-scanner/threat_model.md:870-873`) is limited to `decide`, keeps the count and fingerprint limits, and points to §8.2. The High severity line for a matched row applied on a non-unique identity is unchanged.
- **Privacy, money and model output:** no changed line affects what reaches a model backend, a log, staging or a fixture, or how an amount is handled.

**Test coverage:** the patch ships no test, as the brief expects for a docs-only change (`gate-logs/C4-verify.log`, UNVERIFIABLE). The specification already lists the hostile cases for the code: C32, C136, C200, C205, C209 and C226 in `docs/design/specs/review-file/v1.md`. I did not check whether tests implement them, since this diff changes no code.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Decide whether the reproduced wording check and case comparison are sufficient for this docs-only change — the count moved from 0 to 1, local spelling and docs passed, and the frozen general gate passed all eight sessions, while the bundle's pytest verification had no test to run (`docs/design/proposals/draft/0005-beancount-ledger.md:1583`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`).
- [x] C5 Causal adequacy — Qualify §10.3's queue condition by canonical identity — a different-identity entry with the same fingerprint can trigger a held review while leaving the held identity unique, so it must not by itself cause apply to queue the match (`docs/design/proposals/draft/0005-beancount-ledger.md:1781`, `docs/design/proposals/draft/0005-beancount-ledger.md:3660`, `docs/design/specs/review-file/v1.md:1055`, `docs/design/specs/review-file/v1.md:2327`).
- [x] Validation — fitness-to-purpose — Confirm this design is the workflow users should get — leaving the re-review unchanged or omitting its held row preserves the chosen approval, while only a uniquely resolved identity can pass the match check at apply (`docs/design/specs/review-file/v1.md:1050`, `docs/design/specs/review-file/v1.md:960`).
- [x] **§8.2 does not cover a held row left at `?` with its account typed over, so §10.3 withdraws a match that the specification keeps** (`0005:1577-1580`, `0005:1785-1789`). Low severity. §8.2 keeps the match for "a file that leaves the row **as written**, or leaves it out", and names `a`, `s`, `x` and an `m` on another line as the other decisions. **Failing case:** a review holds the match on Q. The user types another account over the row's account column, leaves the row line at `?` and adds no `m`. The row is then neither "as written" nor left out, and it carries none of the four marks. By 0005 the file does not keep the match, so §10.3's withdrawal applies ("an `m` that this file no longer carries"): the row returns to `pending` and Q is released. The specification decides on the marks alone: under a held match "the row line `?` with no `m`" decodes to `match` (`v1.md:746`, `v1.md:752-760`), and the decide table records that `match` with Edited `any` (`v1.md:814`), so the match stays `approved`. The brief's criterion 1 has the same gap ("saved unchanged, or without the row"). **Fix:** replace "leaves the row as written" with the specification's condition, for example "a file that leaves the row at `?` with no `m` under it, or leaves it out".
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md docs/design/proposals/draft/0005-beancount-ledger.md)
- [x] **The batch sentence in the same §10.3 paragraph also contradicts a held match, and no criterion covers it.** `0005:1742-1757` says "**The batch is exactly the rows marked `a` in this file** … plus every **chosen match** (§8.2) marked `m` in it", and that `apply --from FILE` validates a choice from the same file. A held match's file carries neither `a` nor `m`, and may omit the row. `v1.md:1051-1054` still decodes it as `match` and approves it again, and C32 (`v1.md:2207`) says "`apply` queues it while the copy exists". Read as written, `apply --from` leaves the row out of the batch, for instance after the user has removed the copy. Criterion 2 excepts only the withdrawal rule, whose first clause (`0005:1758-1760`, "omits or no longer marks `a`") also catches this row. `0005:1765-1766`, "A stored approval is never a substitute for the file being applied", is in the same place. Revise criterion 2 to say whether a held match the file keeps (unchanged or omitted) is in the batch, and to cover the batch sentence and both withdrawal clauses.
- [x] **Criterion 1 loses a refusal case, so it would loosen the rule beyond the issue.** It refuses "a further copy, an edit or a deletion that leaves no entry of it". Editing one of the two copies while keeping its `autobook-id` leaves entries of that identity, no more than the review showed, so the criterion's wording does not refuse it. `v1.md:957-959` refuses it: "… or an entry of it with another fingerprint refuses the file". The issue says "A further copy, or an edit, refuses the file as today", and C136 (`v1.md:2303`) is the case of an edit under an unchanged `autobook-id`. Require that every entry of the held identity still has the review fingerprint the review showed, and refuse otherwise. The Notes' definition of "identical" does not put that condition into the required text.
- [x] **The §18.1 diagnosis is wrong, and criterion 3 misses the sentences that actually contradict at `decide`.** The brief says `0005:3630-3632` speaks of a second entry "without saying when". The same sentence starts at `0005:3627-3629` with "validated as §8.2 says, at apply, in the read-back and in recovery". The conflict is what follows:
- [x] **Criterion 1's first bullet drops the "row still holds it" condition.** "The file saved unchanged, or without the row, keeps the match" is unconditional. `v1.md:941-944` and `:1060-1064` refuse the file (exit 5) where a later decision has changed the row (C205). That condition appears only under *Notes for Do* ("The exception never makes a new choice…"), not among the things criterion 1 says the text must state. The lead-in "that an `approved` row already holds" can be read as describing the row at review time. Add it to criterion 1's bullets so a reviewer can check for it.
- [x] C1 Spec — Confirm which rule governs a retry after the held match was applied and an edit that leaves one valid entry of the held identity — the brief can require exit 5 where v1 specifies a no-op or accepts the surviving entry (`brief.md:17`, `brief.md:20`, `docs/design/specs/review-file/v1.md:832`, `docs/design/specs/review-file/v1.md:952`).
- [x] T5 Judgment — Confirm merged and closed or rejected work by both affected paths — the brief records a path search and names prior PRs, but the supplied target has one synthetic commit and no remote, so the search results cannot be corroborated from the supplied evidence (`brief.md:38`, `docs/design/proposals/draft/0005-beancount-ledger.md:1566`, `.oss-scanner/threat_model.md:873`).
- [x] `0005:1576-1578` does not meet criterion 1 as written, and the brief looks like the one that is wrong. The brief says "an edit of any of them (also one that keeps its `autobook-id`)" refuses the file. The patch refuses only an edit that keeps the `autobook-id`, or one that leaves no entry of the identity. **Case that differs:** two identical hand-written entries are shown (`count` 2), and the user edits one. Its content hash changes (`0005:1463-1467`), so the held identity resolves to the other entry alone, unedited. The brief's wording refuses this file; the patch's list does not. `v1.md:952-960` requires one to `count` entries of that identity, each with the held fingerprint, so it accepts the file, as the patch does. I would keep the patch's wording. Sign-off should accept the departure knowingly instead of recording criterion 1 as met to the letter.
- [x] T5 Judgment — Confirm the merged and closed/rejected work search covered both changed paths — Plan reports a path search and names the merged spec work, but the target's single base commit and lack of a remote leave that search unauditable here (`brief.md:38`, `docs/design/specs/review-file/v1.md:2580`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (0005 §8.2, *A held match*): keep the match when the row is left at `?` with no `m` under it, also with its account typed over, as `v1.md:746`, `:752-760` and `:814` do; "leaves the row as written" is too narrow.
- Follow-up (0005 §10.3, batch paragraph): say a held match is queued at apply only by an identical copy of the same identity.
