## Summary
**User impact:** A transaction from a merchant the books have never seen could be pre-marked as accepted, with a confident category, just because its description repeated a known merchant's name several times. Users reviewing the file would see a wrong suggestion that looks as trustworthy as a real match, instead of the "unknown, please review" result they should get.

This PR makes a word that is repeated within a description count once when measuring how close it is to past bookings, so repeating a known name no longer hides the unfamiliar part.

Reported in [#140](https://github.com/Ralphovi/autobook/issues/140).

## What to look at
The change is one small helper that collapses repeated words before the closeness measure is computed, applied the same way to the stored history and to the new description. To try it: index one booking `BEISPIELMARKT` with a maximum distance of 0.3, then look up `NEUERLADEN STROMANBIETER` followed by `BEISPIELMARKT` written 1, 3, 5 and 10 times. Before, the distance fell from 0.592 to 0.172 and the last two were accepted. Now it stays at 0.592 and all are refused. Descriptions with no repeated word score exactly as before.

This changes what can be pre-marked as accepted. The distance of any description that contains a repeated word moves, so a maximum distance calibrated earlier on real history may be worth re-checking.

## Root cause
The distance weights each n-gram of the query by `(1 + ln count) * idf`, and the normaliser does not collapse repeated words. Writing a known word N times therefore raised the weight of its n-grams and diluted the n-grams history has never seen. The margin gate does not help when every neighbour votes for one account.

## Fix
- `_distinct_words` keeps each repeated word once, at its first position. A word is a whitespace-separated token after lowercasing, which is how the character n-gram analyser splits.
- It is applied to the fitted rows and to the query, so an identical token stays at distance 0.
- Repeats of an n-gram inside one word, or shared by two different words, keep their present `(1 + ln c)` weight, so text with no repeated word is unchanged.
- The `exclude` path needs no change: it works on a set of n-grams, so a repeated word there already counts once. The docstring says so and a test pins it.
- The kNN bullet of the threat model and the *Distance* paragraph of the architecture chapter now describe the weighting as shipped, including repeated words.
- Not addressed: a near-duplicate word (a known word with a suffix or attached punctuation) is a different word and still counts.

## Verification
- **Claim:** Repeating a word the query already contains leaves the distance exactly unchanged, so the N=5 query is refused.
- **Checked:** `src/autobook/pipeline/classifier.py:268` (query side) and `:196` (fitted rows) both route text through `_distinct_words` (`:281-289`) before the n-gram analysis.
- **Test:** `tests/test_knn.py:602-693`, `test_repeating_a_known_word_does_not_move_the_query_closer` — distances for N=3, 5, 10 equal the N=1 value (`abs=1e-12`) and N=5 fails the distance gate. It fails pre-fix (N=5 gives 0.241, accepted) and passes post-fix.
- **Claim:** Text with no repeated word is measured as before.
- **Checked:** `tests/test_knn.py` `test_text_without_a_repeated_word_is_weighted_as_before` pins 0.592322, 0.617124 and 0.572761. The existing `exclude` test at `:581-600` is unchanged and green.
- **Claim:** An identical token, repeats included, stays at distance 0, and an indexed row is measured like the query.
- **Test:** `test_an_indexed_token_that_repeats_a_word_is_measured_like_the_query` and `test_repeating_a_word_in_an_indexed_token_does_not_move_it_closer`. They fail if only the fitted-row change is reverted (0.02888, 0.00220 and 0.0763 against 0).
- **Gates:** the full gate passes (2919 tests).

Fixes #140
