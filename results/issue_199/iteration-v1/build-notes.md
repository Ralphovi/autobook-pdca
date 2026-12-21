# Build notes — #199, review-file spec: decisions over time

One file changed: `docs/design/specs/review-file/v1.md` (+362/−52). No code, no test
file (as the brief says), no `specs/README.md` edit (the status stays `draft`).
Base: the folded worktree at `2fc4ad5`. Nothing pushed, no PR.

## For sign-off: read these first

1. **Criterion (P)'s grep is not red on the base as written.** #198 landed the
   placeholder capitalised ("Specified in the next revision (#199)."), so
   `grep -n "specified in the next revision"` matches nothing before *or* after.
   With `-i` it matches base `v1.md:639` and `v1.md:747`, and nothing after the patch.
   The brief's fallback applies: the wording-independent reviewer check is binding.
2. **One amendment goes beyond points 5–8: the new `reviews.baselines` member
   `held_match`.** #198 handed it to this issue explicitly (base `v1.md:357-360` and
   the "Left open" bullet at base `v1.md:1300-1311`: "Both halves go to the next
   revision (#199), with R4: the record must say which line was the proposed match").
   The brief was planned before that text existed and does not mention it. Without it
   R4's applied-row no-op cannot be decided for a create over an automatic trade match
   (recording the create clears `matched_entry`). Please confirm.
3. **Choices I made that no source or brief point fixes.** Each is an open question in
   the spec (`v1.md:1559-1595`, `:1613-1617`). The ones most worth a look:
   - Q29: `decide` aborts `a`/`s` on any not-`applied` row that is orphaned *when it
     runs*, even if the review record holds another offer. Without it, a file written
     after a rebind (offer `no_chosen_match`) could withdraw the rebind and create or
     skip in one step, ending the pause with neither `m` nor `x`. The cost: an older
     review that pre-marked such a row `a` now exits 5 as a whole.
   - Q34: withdrawing a chosen match whose entry was edited since keeps the orphaned
     claim. Read literally, 0005 §10.3 "the recorded match is cleared" would let a
     file that merely *omits* the row lift the account pause, which is a
     double-booking path (`67232fc:…0005….md:1302`, `:1364`, `:3141`).
   - Q32: `m` on a different entry under an `unverified` row that holds a match aborts
     (follows point 5's "undone only by `x` or `resolve`"; v3 was silent).
   - Source conflict: §10.3 gives every `unverified` row `a`/`x`/`s`, but orphan and
     no-create rules are narrower. I let the narrower rule hold; so a single-currency
     no-create `unverified` row can only be rejected with `resolve --reject`.
4. Brief: "The human confirms at sign-off that 5–8, as narrowed, are the decisions
   they made."

## Changes (patched `v1.md` line ← base line)

| Patched | Base | Change |
|---|---|---|
| 642-802 | 637-639 | R4, new text |
| 913-934 | 747 | R6 `unverified`, new text |
| 1181-1213 | after 994 | E4 (`unverified`, S2 F1/F2) |
| 1265-1284 | after 1046 | E6 (paused account), added so point 6's cases have a fixture |
| 1303-1304, 1314-1324, 1334-1338 | gaps | C13–C14, C24–C34, C44–C48 (v3's numbers, which #198 left free) |
| 1406-1433 | after 1149 | C116–C143 |
| 1474-1476 | 1190-1197 | open question 12 (v3's Q16) closed; kept as a numbered stub so the references to questions 13–23 do not shift |
| 1559-1595, 1613-1617 | — | open questions 24–34 and one source conflict |
| links at end | 1333 | `[s104]`, `[s182]` added; `[i199]` removed (no uses left) |

### Amendments to child-1 text (the brief asks for each to be listed)

| Patched | Base | Amendment | Required by |
|---|---|---|---|
| ~40 | 41-42 | Scope: "This revision does not yet specify R4…" removed | (P) |
| 131-133 | 134-135 | Conventions item 5: "unless R4 pre-marked it" | point 5 |
| 235 | 237 | R1 status column may also be a pre-written `m` | point 5 |
| 318-322 | 320 | R1: a pre-marked line takes `m` whatever `fx_confirmation` / `no_chosen_match` say. Without this the unedited regenerated file exits 5 (e.g. rebound `4b7a10`, offer `no_chosen_match`, C120). 0005 §8.2 `:1339-1346` allows it | point 5 |
| 326-333 | 325-331 | the two matching abort bullets | point 5 |
| 343-345 | 341-342 | R1 abort bullet limited to rows "not orphaned". As written it forbade the applied-orphan repair and a second rebind (C133 is an applied, rebound row choosing another entry) | point 7 |
| 360-361 | 357-360 | R1: deferral to #199 replaced by a pointer to `held_match` / R4 | hand-off (item 2) |
| 527, 539, 564-565, 582-584 | 525-581 | R3: `held_match` in the shape, the table, the immutability sentence; `fx_offered` sentence mentions pre-marked | point 5 + hand-off |
| 866-869 | 703 | R5: under a pre-marked row `review-file` writes no `u` (`m` + `u` aborts), and a file with no `u` there keeps the judgement | point 5 |
| 996 | 809-811 | Conformance intro: "come with the next revision" removed | (P) |
| — | 1300-1311 | "Left open: proposed automatic trade match" bullet removed (now settled) | hand-off |

R2, R6-FX and every existing case row (C1–C115) are byte-identical.

## Brief cases → table

- Point 5: F1→F2 unchanged C116/C117; rebound C119/C120; `m` removed on `approved`
  C118; on `unverified` C125; row line `?` C116, C119.
- Point 6: orphan + multi-currency `m` C128; orphan + `a` C129; two orphans C130;
  pause comment C131; plain single-currency row still aborts C132.
- Point 7: `m` C133; `x` C134.
- Point 8: C140.
- Kept from v3: orphaned `a`/`s`/`u` C13, C14, C137 (all mapped R4; #198's C15 maps
  to R5, so I added C137); `x`→`a` C30, C31; applied no-op / abort C32–C34;
  `unverified` `a`/`x`/`s` C44–C46.

## Sources

- Orphans, rebind, regenerated file, same choice seen again:
  `67232fc:docs/design/proposals/draft/0005-beancount-ledger.md:1302-1372`.
- Implicit withdrawal, withdrawn rebind, `unverified` staging-only, group `x`:
  same file `:1515-1556` (`x` at `:1532`).
- Pre-marking: `:2518`. Rebound row as step-2 exception: `:1594`.
- `unverified` create / `m` "verifiably gone": `:2978`. Resolved together: `:2116`, `:3360`.
- *One decision per row*: `:3235-3242`. List to settle: `:3268-3281`.
- #33 "applies only to `approved` rows": `sources/issue-33.md:32-33`.
- v3 R4/R6/E4: `sources/v1-draft-iteration-v3.md:398-490`, `:554-566`, `:700-713`.

## Ruled out

- **Leaving the proposed-match question open.** Cheaper (R3 untouched: about 6 lines
  saved), but R1 would still say "is R4's" with no R4 answer, and a re-read
  (`decide` then `apply --from`) could turn a match into a create.
- **Two record members** (`proposed_match` and `premarked`). One `held_match` with
  `match_source` carries both; two would add a second table row and JSON line.
- **v3 R4 verbatim.** It says `x`→`a` re-claims `matched_entry` for chosen matches
  too, which contradicts point 5 ("a chosen match's decision is the `m`, not `a`");
  now a replaced chosen match is cleared and only `m` takes it again.
- **v3's E4 trade line + "settlement fee row".** That pair would show settlement
  evidence lines the example omits; E4 now just says the two rows hold each other
  and have no candidates.
- **S2 row layout.** 0005 §18.2 leaves it to the S2 proposal; E4 says its two S2 row
  lines are illustrative.
- **Restating `x` on a no-create `unverified` row as allowed.** Would have amended
  R6-FX, which no point asks for.

## Checks run

- `./engine/nox.sh gate` on the worktree: success (2141 passed, 1 skipped: no
  `gnucash` module; 15 deselected; docs, typos, licences, lint, types). Two small
  spec-text edits followed (C143 / Q34, one sentence in R6's `x` cell); `nox -s docs`
  and `nox -s typos` re-run after them: success, 178 links, 0 broken.
- `check-0005-anchors.py`: 13 fragments, 0 unresolved.
- No line-number citation of 0005 in the spec. `git diff --check` clean.
- Case table: C1–C143 contiguous, no duplicates, no reference to an undefined case,
  no undefined or unused link label.
- Fixtures: only `MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`, generic accounts.
- The target's commit hooks are a machine-local-file guard and gitleaks; there is no
  Markdown formatter. I did not make a commit, so the hooks themselves did not run.

## Refuting the evidence (the three questions)

- **(a) Genuine red?** Only for the placeholder grep, and only case-insensitively
  (see item 1). Nothing executable binds the *content* of R4/R6: C4-verify is
  UNVERIFIABLE for a docs patch.
- **(b) Production path?** No. There is no code; #32 and #194 do not exist yet. The
  C-cases are the tests those slices will have to write.
- **(c) Fixture includes the fault?** Not applicable to execution. By reading: the
  fixtures include the hard states (two orphans in a paused account, an applied row
  with an edited entry, an S2 group with the sibling omitted).

So whether R4 and R6-`unverified` are settled implementably rests on review and your
sign-off. I checked them by reading against the sources; that pass found two
contradictions in my own draft (the R1 bullet against the orphan repair, and the
withdrawal that dropped an orphaned claim), both fixed above, so an independent
adversarial read is worth it.
