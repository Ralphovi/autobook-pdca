# Result — issue 140 / knn-repeated-words-dilute-distance

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The kNN distance gate can be pushed open by repeating a known word. `_Partition._distances` (`src/autobook/pipeline/classifier.py:242-274`) weights each distinct query n-gram `(1 + ln count) * idf` (`:268-269`), and the rows are fitted with `TfidfVectorizer(..., sublinear_tf=True)` (`:204-206`). The normaliser does not collapse repeated words, and `char_wb` n-grams never span two words. So writing a known merchant name N times raises the weight of its n-grams and dilutes the part of the memo that history has never seen. A merchant that was never booked can then pass `max_distance` and be pre-marked `a`. The margin gate does not help when every neighbour votes for one account. Reproduced on `origin/main` 12f1bee. The index holds one row, `BEISPIELMARKT` → `LEBENSMITTEL`, source `GIROKONTO`, sign `out`. The query is `NEUERLADEN STROMANBIETER` plus `BEISPIELMARKT` written N times, at `max_distance=0.3`. The nearest distances are N=1 0.592, N=3 0.316, N=5 0.241 (accepted) and N=10 0.172 (accepted). Second part, also deferred from #22/#24: `.oss-scanner/threat_model.md` does not say how kNN distance is measured. Its kNN bullet is at `:492-496`. The stale "Nothing is built yet" line the issue names at `:11` is already gone (PR #164), so only the missing sentence remains.
- Success criterion: In `tests/test_knn.py`, use an index of the one row `BEISPIELMARKT` → `LEBENSMITTEL` (`GIROKONTO`, `out`), built with `max_distance=0.3` (`min_margin` is free). The query `NEUERLADEN STROMANBIETER` followed by `BEISPIELMARKT` written 5 times is NOT accepted: `"distance" in result.failed_gates`. For N in {3, 5, 10}, the nearest distance EQUALS the N=1 distance: `pytest.approx(d1, abs=1e-12)`, an exact-equality assertion with only a float tolerance. A ">=" or "not below" assertion is not enough. **No re-weighting of text with no repeated word (pinned with the values from 12f1bee, `rel=1e-6`):** the N=1 query has no repeated word, and its distance stays `0.592322`. On an index of `ANANASHAUS` → `LEBENSMITTEL` and `BANANENLAND` → a second account (both `GIROKONTO`, `out`), `ANANAS BANANE` stays at `0.617124` and `ANANASANANAS` stays at `0.572761`. These tokens have n-grams that repeat inside one word (`ana`) or across distinct words, but no repeated word. So a fix that de-duplicates at n-gram level (binary TF), or that changes the fitted rows' weighting for a row with no repeated word, turns these red. An exact token match still sits at distance `0`, including for a token that itself repeats a word: an index row `BEISPIELMARKT BEISPIELMARKT` queried with that same token gives `nearest_distance == 0.0` and passes `max_distance=0`. The existing `tests/test_knn.py` cases stay green with their numeric expectations unchanged (not retuned), in particular `test_exclude_lowers_the_df_of_ngrams_it_shares_with_other_rows` (`:581-600`: `0.000877`, margin `0.4924`). `.oss-scanner/threat_model.md` and the *Distance* paragraph of `docs/design/architecture/05-building-block-view.md` (`:1148-1164`) describe the weighting as shipped, including how a repeated word is counted.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Make kNN distance in `src/autobook/pipeline/classifier.py` invariant to a repeated word, on both the query side and the fitted side, so that exact matches stay at 0. Do chooses the mechanism, within the classifier and applied identically to the fitted rows, the query and `exclude`'s `dropped` set, so that an identical token stays at distance 0. But the unit is fixed: a repeated *word* counts once. The issue's option 1, binary TF at n-gram level, is excluded because it re-weights text with no repeated word, which the pins in the success criterion forbid. "Accept the risk" is excluded because the criterion pins that the N=5 query is refused. `exclude` must keep behaving as today for a row with no repeated word, and its existing test stays unchanged. In the *Distance* paragraph of `docs/design/architecture/05-building-block-view.md` (`:1148-1164`), change only the weighting wording (`:1149-1152`, "Each distinct n-gram, counted `c` times …") and add one sentence on how a repeated word counts. Keep the rest verbatim, including the exact-match and `exclude` caveat at `:1162-1164` ("… passes even `max_distance = 0`. With `exclude`, neither is guaranteed"). Update the `_distances` docstring (`classifier.py:243-255`) to match. Add to the kNN bullet of `.oss-scanner/threat_model.md` (`:492-496`) one sentence on how kNN distance is measured, including the repetition behaviour. / out of scope: the normaliser (its tokens, its `version`, and anything that changes what rules match on); the `max_distance` / `min_margin` values and their defaults; the vote, recency decay and `exclude` semantics; PR #51's description placeholder (`FOLLOW-UP-ISSUE`), which is a tracker edit for the human; running the backtest on real history (human-run, outside the cycle).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: FIX
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (3 of 59 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/classifier.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #140 fixes kNN scoring so repeating a word in a memo or history row cannot dilute unfamiliar text and move a query through the distance gate.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art clearance across the four affected paths — the brief records a classifier-path search and related PRs, and the one-commit target cannot corroborate the full merged and closed/rejected search (`brief.md:20`). |
| C2 Reproduction (red pre-fix) | PASS | With the classifier hunk stashed, the five-repeat query passed the 0.3 cutoff at 0.241198, and three tests failed on distance assertions (`tests/test_knn.py:609`, `gate-logs/C4-verify.log:65`). |
| C3 Change | PASS | The change stays within classifier scoring, its tests and distance documentation, preserving the existing zero-cutoff and leave-one-out contract (`src/autobook/pipeline/classifier.py:256`, `docs/design/architecture/05-building-block-view.md:1164`). |
| C4 Verification (red→green) | PASS | The independent run went from 3 failures to 59 passes and the five-repeat query abstained at 0.592322, corroborated by the frozen verifier, pinned CI and container collection (`tests/test_knn.py:617`, `gate-logs/C4-verify.log:70`, `gate-logs/C4-ci.log:114`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Removing duplicate words before counting n-grams addresses the inflated term frequency on both sides, with the original within-word and shared n-gram weights preserved by the no-repeat pins (`src/autobook/pipeline/classifier.py:196`, `src/autobook/pipeline/classifier.py:268`, `tests/test_knn.py:630`). |
| T1 Structure | PASS | The shared preprocessing sits inside the partition's vectorization path, preserving the original row identity used for leave-one-out (`src/autobook/pipeline/classifier.py:190`, `src/autobook/pipeline/classifier.py:281`). |
| T2 Shape | PASS | The threat model covers TF-IDF cosine distance and repeated words, and the touch check confirms the classifier has a corresponding threat-model update (`.oss-scanner/threat_model.md:497`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The real scikit-learn rerun covers empty queries, zero-cutoff exact matches and leave-one-out scoring with repeated history words (`tests/test_knn.py:276`, `tests/test_knn.py:659`, `tests/test_knn.py:683`). |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check and the substantive contribution audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Approve the change to which suggestions qualify for pre-marking — a saved `a` authorizes booking, so a change in the confidence gate requires sign-off (`AGENTS.md:624`, `brief.md:25`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the current cutoff still gives acceptable precision and coverage on real history — the synthetic results establish distance invariance and the production mix remains unevaluated in this round (`brief.md:25`, `docs/design/architecture/05-building-block-view.md:1888`). |

The independent run used Python 3.13 with cached scikit-learn. Reverting only fitted-row deduplication in memory failed all three targeted cases, including exact-match distances of 0.028883 and 0.002204 at the zero cutoff. The restored patch passed those cases and the existing exclusion pins (`tests/test_knn.py:596`, `tests/test_knn.py:664`, `tests/test_knn.py:676`).

The pinned CI log records 2,919 passing tests plus format, lint, type, licence, spelling and documentation checks. Local documentation, spelling and changed-file Ruff checks passed. The broader local run passed 2,816 tests. The sandbox denied socket creation in all 100 remaining Paperless cases and denied Docker access. The frozen CI run passed the Paperless tests (`tests/test_paperless.py:115`, `tests/test_paperless.py:787`, `gate-logs/C4-ci.log:87`). Host collection found 2,931 tests with the optional Fava module skipped, matching the count in the frozen container run (`tests/ledger/test_fava.py:43`, `gate-logs/C4-ci.log:114`, `gate-logs/C4-ci.log:144`, `gate-logs/C4-testenv-collect.log:40`).

The prior-art investigation queried the supplied Git snapshot by each changed path. It returned only the synthetic base commit. The classifier-path search is documented in the brief, while path-level coverage for `tests/test_knn.py`, `.oss-scanner/threat_model.md` and `docs/design/architecture/05-building-block-view.md` remains unconfirmed. The threat-model edit uses three sentences on the requested topic where the brief asks for one (`brief.md:15`, `brief.md:20`, `.oss-scanner/threat_model.md:497`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 140 (knn-repeated-words-dilute-distance)

Method: I re-ran `tests/test_knn.py` at `$PDCA_TARGET` on the autobook `.venv` (Python 3.13 + scikit-learn), with the system pytest shimmed in. Gotcha: that venv's `autobook` is an editable install of *another* checkout. You must set `PYTHONPATH=<target>/src` or pytest silently tests unpatched code. The C4-verify red leg in `gate-logs/C4-verify.log` shows the expected 0.316 / 0.180 / 0.076 failures, so it did import the right module. I ran four mutants and probed with the real `default` normaliser profile.

- **Red→green evidence holds.** Patched: 59/59 pass. Each production hunk was reverted or mutated on its own, and each is caught:
  - Fitted-side revert (`src/autobook/pipeline/classifier.py:196`): 3 failures, including both parametrized cases at `tests/test_knn.py:659`. This closes the round-1 finding.
  - Query-side revert (`classifier.py:268`): 4 failures.
  - Dedup without `.lower()` (`classifier.py:289`): 1 failure (`test_a_repeated_word_counts_once_whatever_its_case`).
  - N-gram-level binary TF (`Counter(set(...))`): 3 failures, including the no-repeat pins and `test_every_exact_token_match_is_at_distance_zero`.
  
  The tests call the production `KnnIndex.build`/`query` path, not a copy. The N=3/5/10 equality is checked with `abs=1e-12`, not `>=`. I could not make the evidence pass for the wrong reason.
- **Attempted to break word-level equivalence with sklearn's analyser; could not.** Both sides lowercase the same way (`str.lower`), and both split with `str.split()` (`char_wb` collapses `\s\s+` and then calls `.split()`). So `_distinct_words` (`classifier.py:281-289`) removes exactly the words whose `char_wb` n-gram multisets are duplicates. Word order does not matter to `char_wb`. `exclude` uses `set(self._analyse(exclude.token))` (`classifier.py:265`), and that set is the same whether or not the token is de-duplicated. `df` is set-based, so it does not change either. Mixed case, NBSP and `ß`/`SS` (the normaliser upper-cases first) gave no split between the two sides.
- NEEDS-HUMAN [human] — **Near-duplicate words still dilute the distance, and the `default` normaliser lets them through.** Rule 9 (`src/autobook/pipeline/profiles/default.toml:52`) strips only *standalone* punctuation fragments. Rule 8 keeps digits inside a word. So `BEISPIELMARKT.`, `BEISPIELMARKT,`, `BEISPIELMARKT1` … reach the classifier as distinct words. Each one repeats about 90% of `BEISPIELMARKT`'s n-grams and keeps the old `(1 + ln c)` dilution. Concrete case (patched code, index row `BEISPIELMARKT` → `LEBENSMITTEL`, `max_distance=0.3`, raw memo normalised by the shipped `default` profile): `NEUERLADEN STROMANBIETER BEISPIELMARKT` followed by `BEISPIELMARKT` with each of `. , ; : ! ? - / * +` attached gives `nearest_distance=0.293002`, `failed_gates=[]`, `account=('Ausgaben','Lebensmittel')`. A never-booked merchant is pre-marked `a`. With 5 such near-duplicates the distance is 0.320 (refused). With 4 digit-suffixed copies it is 0.320. The patch raises the cost of the attack from 5 exact repeats to about 10 near-duplicates; it does not close the bypass class the issue describes ("text the user does not control"). The brief fixed the unit as the exact *word*, so this is within the brief. The threat model's new sentence admits that near-duplicates "still count" (`.oss-scanner/threat_model.md:501`), but it reads as a closed mitigation. A human must decide whether that residual risk is accepted and recorded as such, or tracked as follow-up work (normaliser punctuation stripping, or a weighting that caps shared-n-gram dilution). It is not a defect the builder can iterate on inside this scope.
- **Non-discriminating test, low severity (no tag needed):** `test_exclude_counts_a_repeated_word_of_the_excluded_row_once` (`tests/test_knn.py:683`) passes on unpatched code and under every mutant above. `df`/`dropped` are set-based, so the repeat in the excluded row never mattered. It documents behaviour but guards nothing this patch introduced. Don't count it as evidence.
- **Reviewer-rationalisation check:** the `check-gates.json` C4-verify claim "red without the fix (3 of 59 failed)" is accurate. Note that the parametrized fitted-side tests (`tests/test_knn.py:659`) are green under a *full* revert, because query and row are then equally undeduplicated. They are red only under the fitted-only mutant, which is the regression they were added to catch. No gate claim looked unwarranted. The sign-off note that `max_distance` may need re-calibration still stands: any historical row with a repeated word now gets a different fitted vector (`classifier.py:196`).

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory review — security-review — NOT COMPLETED

<!-- pdca:leaf-status human-empty -->

Failure class: **substantive — needs a human.** The leaf ran but did not yield a usable verdict; do not assume an infra blip.

- NEEDS-HUMAN — advisory leaf 'security-review' did not produce findings (produced no artifact); re-run it or adjudicate by hand.

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm prior-art clearance across the four affected paths — the brief records a classifier-path search and related PRs, and the one-commit target cannot corroborate the full merged and closed/rejected search (`brief.md:20`).
- [x] T5 Judgment — Approve the change to which suggestions qualify for pre-marking — a saved `a` authorizes booking, so a change in the confidence gate requires sign-off (`AGENTS.md:624`, `brief.md:25`).
- [x] Validation — fitness-to-purpose — Decide whether the current cutoff still gives acceptable precision and coverage on real history — the synthetic results establish distance invariance and the production mix remains unevaluated in this round (`brief.md:25`, `docs/design/architecture/05-building-block-view.md:1888`).
- [x] **Near-duplicate words still dilute the distance, and the `default` normaliser lets them through.** Rule 9 (`src/autobook/pipeline/profiles/default.toml:52`) strips only *standalone* punctuation fragments. Rule 8 keeps digits inside a word. So `BEISPIELMARKT.`, `BEISPIELMARKT,`, `BEISPIELMARKT1` … reach the classifier as distinct words. Each one repeats about 90% of `BEISPIELMARKT`'s n-grams and keeps the old `(1 + ln c)` dilution. Concrete case (patched code, index row `BEISPIELMARKT` → `LEBENSMITTEL`, `max_distance=0.3`, raw memo normalised by the shipped `default` profile): `NEUERLADEN STROMANBIETER BEISPIELMARKT` followed by `BEISPIELMARKT` with each of `. , ; : ! ? - / * +` attached gives `nearest_distance=0.293002`, `failed_gates=[]`, `account=('Ausgaben','Lebensmittel')`. A never-booked merchant is pre-marked `a`. With 5 such near-duplicates the distance is 0.320 (refused). With 4 digit-suffixed copies it is 0.320. The patch raises the cost of the attack from 5 exact repeats to about 10 near-duplicates; it does not close the bypass class the issue describes ("text the user does not control"). The brief fixed the unit as the exact *word*, so this is within the brief. The threat model's new sentence admits that near-duplicates "still count" (`.oss-scanner/threat_model.md:501`), but it reads as a closed mitigation. A human must decide whether that residual risk is accepted and recorded as such, or tracked as follow-up work (normaliser punctuation stripping, or a weighting that caps shared-n-gram dilution). It is not a defect the builder can iterate on inside this scope.
- [x] leaf produced no usable verdict (needs a human) — advisory leaf 'security-review' did not produce findings (produced no artifact); re-run it or adjudicate by hand.
- [x] Attempted to fault the root cause, citations and target. The code cites hold: `classifier.py:204-206` and `:264-269` match the brief. The `threat_model.md:492-496` and `05-building-block-view.md` "Distance" paragraph (~`:1147-1163`) also match. The issue body has no comments to ignore, and "Nothing is built yet" is indeed absent from `threat_model.md`. The root cause is sound. The remaining points are narrower.
- [x] The "invariant to repeating any word" criterion is not testable as written. The success criterion pins only a single-word N-sweep and "never below the N=1 distance". An implementation could pass these and still change distances for texts with no repeated words. Examples are `binary=True` on the fitted side, or n-gram-level binary on the query, which also collapses repeated n-grams inside one word such as `AAAAA`. Add a regression check that a no-repeat query keeps its pre-fix distance, or pin which unit is deduplicated (word vs n-gram). Without that, the "Do chooses how" latitude hides a broader re-weighting of every distance. The brief's own sign-off note already says calibration of `max_distance` may shift.
- [x] The criterion mixes two fixes. Deduplicating whole words before analysis (the issue's option 2) differs from binary TF (option 1). Binary TF changes the idf-weighted fitted vectors, and so changes the `exclude` path. `exclude` reconstructs `df` from `set(self._analyse(exclude.token))` at `:261`, and the other rows keep their fitted idf. Scope says `exclude` semantics are out of scope, but the brief does not require a test that `exclude` still behaves consistently with the fitted-side change. The existing `tests/test_knn.py:590-595` case relies on the current weighting, which is a likely collateral break.
- [x] The "non-decreasing" half of the invariant is weak. A test asserting `distance(N) >= distance(1)` is satisfied by an over-deduplicating fix. Floating-point equality under a dedupe fix may also make `>=` flaky at the 1e-9 clamp level. Say whether the intended assertion is exact equality or a tolerance.
- [x] Scope risk: the brief also asks for edits to three docs plus the classifier docstrings. The 05-building-block *Distance* paragraph edit should be limited to the weighting wording. The "exact match passes `max_distance = 0`" sentence has a nearby `exclude` caveat that must be kept.
- [x] **The defect class still works with a near-duplicate word, and the new threat-model sentence over-claims.** `_distinct_words` (`src/autobook/pipeline/classifier.py:280-288`) only collapses *byte-identical* lowercased words. The default normaliser (`src/autobook/pipeline/profiles/default.toml`) removes only standalone punctuation (`(?<!\S)[^\w\s]+(?!\S)`) and standalone digit runs (`\b\d+\b`). Punctuation attached to a word and letter or digit suffixes survive normalisation. Concrete failing cases on the brief's own index (`BEISPIELMARKT` → `LEBENSMITTEL`, `max_distance=0.3`), patched code:
- [x] As the brief says, this changes what can be pre-marked `a` (a threshold or pre-marking change). Every memo or history row that contains a repeated word now gets a different distance, so the `max_distance` calibration may need a human-run backtest on real history.
- [x] `classifier.py:284` (residual, not fixed by this patch). The dedup unit is the exact word. A memo author can still dilute the unknown part with near-duplicate words that share n-grams with a known merchant, for example `BEISPIELMARKT BEISPIELMARKTA BEISPIELMARKTB ...`. Each is a distinct word, so the shared n-grams keep weight `(1 + ln c) * idf` and grow with c. The brief fixes the unit as the word, and the pins forbid n-gram-level binary TF. The growth is only logarithmic, but I could not measure it because sklearn is not installed in this sandbox, so the effect is unconfirmed. A human should decide whether the gate needs a backtest or a test for this. Suggested input: `NEUERLADEN STROMANBIETER` plus 10 suffixed variants of `BEISPIELMARKT` at `max_distance=0.3`.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (issue_140 sign-off): near-duplicate words (attached punctuation / digit suffix, e.g. `BEISPIELMARKT.`) still dilute kNN distance — ~10 copies pre-mark a never-booked merchant at max_distance=0.3; needs normaliser-side stripping or capped shared-n-gram dilution (new issue).
- Follow-up (issue_140 sign-off): human-run backtest of `max_distance` on real history after the repeated-word dedup changes fitted vectors.
