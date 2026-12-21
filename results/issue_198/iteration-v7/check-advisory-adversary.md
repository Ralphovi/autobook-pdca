# Adversarial review: review-file spec v1 (#198, iteration 7 build)

I re-ran the evidence. With the patch applied in a scratch clone of `$PDCA_TARGET` (`8897587`, pre-fix base `eb0a431`) and the new files tracked (`git add -N docs/design/specs`):

- `docs_links.py` reported "176 relative links in 44 Markdown files, 0 broken" and exited 0.
- `lint_docs.py` reported OK.
- `check-0005-anchors.py` against `eb0a431`'s 0005 reported "11 fragments, 0 unresolved". I could not run it against `67232fc`'s 0005, because that commit is not in the target.

The C4-ci red (`gate-logs/C4-ci.log:125-126`, `:254-255`) is only the two README links into the untracked `docs/design/specs/`. All other gate sessions passed (`:130-138`). That red is the harness gap the brief accepts, not a defect. C4-verify UNVERIFIABLE (77) is expected for a docs-only patch.

I tried to refute four points and could not:

- **A's per-candidate `m`.** R1 `m` list, `docs/design/specs/review-file/v1.md:310-331`; R3 `fx_offered`, `:554-562`; C103–C106, `:1135-1138`.
- **B's judgement-line replacement.** `:705-717`; C108/C109, `:1140-1141`. It closes the C9+F hole, and the carry-forward's ambiguous "Such a line" is gone.
- **D's pinned abort.** `:699-703`; C111/C112, `:1143-1144`.
- **The settled-point cases.** C58, C67, C69 and C70–C72 are present.

## Findings

- NEEDS-HUMAN [impl] — E2's `c5d6e7` is said to be a no-create row, but nothing in E2 makes it one. `docs/design/specs/review-file/v1.md:875-877` says "A transfer that touches a multi-currency account is `out_of_scope` in v1 ([§7]), so `c5d6e7` is a no-create row, with the offer `no_create_multi`". The spec's own rules make that depend on what proposed the row's destination:
  - Item 5 (`:126-129`) and C107 (`:1139`) apply 0005 §7: "Only a **rule that decides the row** … can put a row out of scope through its postings; a rule that only proposes is treated like a model guess", which is queued as "possible FX leg" (`docs/design/proposals/draft/0005-beancount-ledger.md`, §7, in the passage beginning "Only a **rule that decides the row**").
  - Under the R1 table's multi-currency row (`:174`), such a row gets `full`, not `no_create_multi`.
  - E2's prose (`:865-888`) never says a deciding rule books `c5d6e7` to `Aktiva:Bank:Girokonto`. Every other no-create fixture states it: E3 `:964`, E5 `:996-998` and `:1001`.

  **Failing case:** a #32 implementer builds E2 with `Aktiva:Bank:Girokonto` coming from the kNN. By the spec's own C107 logic, `review-file` then records `full` and writes no no-create comment, so C18 (`:1066`) fails. C110 (`:1142`) still exits 5, but for §7's "`a` … with the account unchanged aborts" rule rather than R6, so it cannot tell the two readings apart.

  **Fix:** one clause in E2, for example "a deciding rule books it to `Aktiva:Bank:Girokonto`". This also makes point C's out-of-scope claim follow from the fixture rather than from a paraphrase of §7.

- NEEDS-HUMAN [human] — The patch takes a decision beyond what the human settled in A. The brief's A says the row half "holds the row itself back. Such a row is an FX-held, no-create row … `fx_confirmation` never covers it", and that the §7-FX ground "moves **out of** item 4's `full`". The patch finds that premise incomplete: a model's guess, or the postings of a rule that only proposes, is only queued. So the patch keeps a "§7 FX confirmation on the row's own ground" inside `full` (`:108-112`, `:126-129`, table `:173`), gives `m` on **every** kind-`m` line, and adds C107 (`:1139`).
  - This is defensible under 0005 §7 ("if either would hold the row back, the match becomes a chosen match that needs `m`"), and OQ 23 records it (`:1268-1272`). That is how the brief says a conflict between source and brief is to be handled.
  - It is still a per-row `m` grant that the human did not settle. It is also the one place where a single-currency candidate becomes choosable because of an FX signal: here the signal is the proposal, not a neighbouring candidate.
  - The human should confirm it at sign-off together with A's per-candidate reading.

- NEEDS-HUMAN [impl] — C112 (`:1144`) cannot catch a wrong implementation of B's rule on `a` rows. The rule at `:705-717` applies to every listed row, so clearing the `u` that `review-file` wrote on the judgement line `6f2e88.e40d6b1f8c357` must also end the judgement: it becomes `null` in this record and in the earlier one. C112's outcome only says "an approved create, as in C21". An implementation that keeps the old judgement on a create, because it replaces judgements only when the row line is `?`, `s` or `x`, passes C112 and C108/C109 alike.

  **Fix:** add "the judgement no longer covers that entry; `unrelated` is `null` in both records" to C112's outcome.

- Note, not a defect of this patch: C107's row is a §7 "possible FX leg", where "`a` on it with the account unchanged aborts the parse (exit 5)". *Conventions* item 4 says `full` "offers `a`" with no caveat. The spec defers to §7's gate checks and does not restate them, so this is consistent with the "reference, never restate" decision. A one-line pointer in C107 would stop #194 from reading `full` as "`a` always accepted" there. Optional.

Within this diff, I found no defects under the rubric's Money, Privacy or Boundary classes:

- Every fixture amount is integer cents or a `units` string.
- Every name is synthetic, and there is no IBAN.
- There is no code.
- Every 0005 citation is by anchor only. The grep for `0005…:NNN` is empty.
<!-- pdca:leaf-complete -->
