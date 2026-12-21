# Adversarial review — review-file spec v1 (#198, iteration 6)

I tried to refute the evidence and settled points A–D. The patch is docs-only, so there is no red→green to re-run. C4-verify is UNVERIFIABLE (exit 77, `gate-logs/C4-verify.log`), and that is expected for a `docs/*` patch. I re-ran the deterministic checks myself. One substantive finding (the first bullet) and one wording defect remain.

## Evidence

- **C4-ci red is environmental. I confirmed this, so it is not a refutation.** `gate-logs/C4-ci.log` fails only on `docs/design/README.md:23` and `docs/design/README.md:24` (links into the untracked `docs/design/specs/`). I copied the target into my scratch directory, ran `git add -N docs/design/specs` and re-ran `.github/docs-check/docs_links.py`. Result: `176 relative links in 44 Markdown files, 0 broken`, with `v1.md`'s own links now included. So criterion (6) holds for `v1.md`, and links were not turned into inline code to get there (`docs/design/specs/review-file/v1.md:1304-1324` are all real links).
- **Criterion (8) on `eb0a431`: reproduced.** `check-0005-anchors.py v1.md <eb0a431 0005>` gives `11 fragments, 0 unresolved`, exit 0. A grep for `0005…:NNN` line citations in `v1.md` finds nothing.
- NEEDS-HUMAN [human] — I could not reproduce the second anchor run, against `67232fc`'s 0005. That commit is not in the target checkout: `git cat-file` reports "Not a valid object name 67232fc". This is a missing environment input, not a refutation. That half of criterion (8) rests on build-notes alone, which I was not given. The verdict on that half is provisional.
- Criterion (2) greps hold. `docs/design/README.md:23-31` no longer says "no specification yet" or "the second candidate", links `specs/README.md`, names the review-file spec as the first, and keeps "specified when the ledger writer is built".

## The fix (points A–D)

- NEEDS-HUMAN [human] — **Point A is only partly carried out. The spec keeps a row-level `m` ground inside `full`, even though A says that ground moves out of item 4.**
  - Brief A says: "the §7-FX-confirmation ground moves **out of** item 4's `full` into this new item".
  - `docs/design/specs/review-file/v1.md:108-112` (item 4) still gives `full` to "a §7 FX confirmation on the row's own ground (item 5)".
  - `v1.md:123-129`, the new case C107 (`v1.md:1135`) and question 23 (`v1.md:1263-1268`) add a third sub-case that A does not contain: a kNN/LLM guess, or a rule that only proposes, which the gate "only queues" as a possible FX leg. That row gets `full`, with `m` on every line of kind `m`.
  - **Concrete case:** E1's third file (`v1.md:847-852`), with a model proposing `Aktiva:Bank:Waehrungskonto` for `6a7b8c` instead of `Ausgaben:Lebensmittel`. The offer becomes `full`, so `m` on either of the two ambiguous single-currency candidates is accepted as a chosen match. Without the model's guess, the same row is `no_chosen_match` and C88 aborts.
  - So whether `m` is legal on an ordinary ambiguous row now depends on a low-trust model guess about the destination. A's per-candidate decision was meant to rule out exactly this kind of thing ("does not let a single-currency candidate become a chosen match just by standing next to an FX one").
  - 0005 §7 ("if either would hold the row back, the match becomes a chosen match", `0005:1229-1234`) arguably supports the builder's reading. But this is a new contract rule that #32 and #194 will build against, and the brief neither asked for it nor lists it as a forced edit.
  - The human should confirm at sign-off whether a "possible FX leg" row is `full`, or `no_chosen_match` with `m` only where 0005's "early `match_existing` result" applies. It is tagged `[human]` because it sets the scope of a binding interpretive decision.
- NEEDS-HUMAN [impl] — **R5's replacement rule has an ambiguous pronoun that can be implemented wrongly.**
  - `v1.md:712-713` says: "Where the row has such a line, `decide` records the result in this review's record (nothing covered: no judgement)."
  - The nearest antecedent of "such a line" is the line just described in `v1.md:709-711`: the proposed match's line of an automatic trade match, "whose line allows only the `u` of R1's create". It is meant to be "a line on which *Syntax* allows `u` as a judgement".
  - **Failing reading:** an implementer who follows the grammar records nothing for the C99 row (`no_create`, `u`-allowed lines, no trade match). That contradicts C99 (`v1.md:1127`). It also makes C100's "the new record's `unrelated` is `null`" (`v1.md:1128`) hold for the wrong reason.
  - Also, unlike `approved` (`v1.md:590-592`), nothing in R5 says `decide` sets the previous record's `unrelated` to `null` when it re-records kept coverage, such as P in C108, into this review's record. Only the invariant "at most one" at `v1.md:714-716` covers it.
  - Fix: name the antecedent, and state the nulling explicitly.
- I tried to break B (C108/C109, `v1.md:1136-1137`): an unedited save that keeps P; F cleared, which drops only F; a count increase on a partly covered line; an offer change through C99–C102. All come out consistent with R5 (`v1.md:694-733`). **Could not refute.**
- I tried to break C:
  - `c5d6e7` is now `no_create_multi` with the comment (`v1.md:871-884`, `:910-913`).
  - C19's condition (`v1.md:1063`) correctly isolates R2 as the cause of the abort, since `no_create_multi` allows `m` and both identities are unclaimed in `Waehrungskonto` EUR.
  - C110 (`v1.md:1138`) adds the `a` → exit 5 case.
  - The account history is plausible under 0005 §7's "or the entry Autobook created for its first side" (`0005:1133-1135`). The human still has to confirm it, as the brief says.
  - **Could not refute.**
- I tried to break D:
  - The sentence at `v1.md:699-703` is there.
  - C111/C112 (`v1.md:1139-1140`) use `6f2e88`, which is `full` and is not an automatic trade match, so R1's exception cannot rescue `a` plus `u`.
  - **Could not refute.**
- I tried to break A's fixtures:
  - The C103 variant (`v1.md:1131`) has `-12,00 EUR` plus `10,20 GBP @@ 12,00 EUR`, which balances by weight.
  - The ID `m4c6e8a0b2d39` is 12 hex digits and distinct from `3a4b5c`'s.
  - C104/C105/C106 match the brief.
  - C97 (`v1.md:1125`) now records `fx_confirmation` and `fx_offered` `true`, and E5's prose for `3a4b5c` has the `@@ 80,00 EUR` price (`v1.md:1026-1028`).
  - The R3 member table (`v1.md:534-535`) and the JSON example (`v1.md:499`) carry `fx_offered`.
  - **Could not refute.**
- Observation only, outside this round's edit scope: two FX candidate fixtures carried over from v5 are still shown without a price, and the brief froze them:
  - E5's `2c3d4e` candidate (`v1.md:1010-1012`: −80,00 EUR / 68,40 GBP);
  - E1's `8c01d2` / `e93f05` entry (`v1.md:821-827`).
  
  Whoever writes the #32 and #194 conformance fixtures will need to add a price or trading-account postings, as the brief did for `3a4b5c`. I'm not raising this as a defect of this patch.

## The verdict

- I found nothing in `check-gates.json` that overstates the result. It reports `overall: fail` (the C4-ci docs red, explained above) and C4-verify `unverifiable`, and it does not claim red→green.

<!-- pdca:leaf-complete -->
