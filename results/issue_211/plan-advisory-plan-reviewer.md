# Plan review: issue_211 brief

`v1.md` and `0005` are the files on the target at `3e067b0`. Findings are ordered by weight.

- NEEDS-HUMAN — **The second half of the *Defect* is overstated, so the L4 cases can be written so that they test nothing.** The brief says "Nothing stops the user from marking `u` … on the very entry the row wrote or matched".
  - R5 *Syntax* already stops it on most rows. `u` is legal only on a row with deferring settlement evidence, or on a no-create or evidence-only row, and "Anywhere else, it MUST abort" (`v1.md:1087` ff.). "A row with the offer `no_chosen_match` carries no `u`", and C102 shows that abort.
  - So on E4's `0b1c2d`, `2d4f6a` and the new `5e6f70` (all `no_chosen_match`), `u` already exits 5 on BASE. On `1c3e5a`, E4 states no settlement evidence, so the same applies.
  - (D) items 7 to 10 never say that the row must have an offer and evidence under which R5 allows that `u`. A case built on E4's existing rows would exit 5 without L4, and (D)'s grep would still count it.
  - *Revise:* narrow the Defect to rows where R5 allows `u`. Require items 7 to 10 to use such a row, and to say that the file would be accepted without L4.

- NEEDS-HUMAN — **Resolution 2 leaves a judgement the user can neither see nor withdraw, and the brief does not say so.** Where `held_match` is `chosen`, `review-file` writes `-` on every line and "Such a `-` ends no coverage".
  - On an `approved` row BASE gives a way out: "The user ends such coverage through a review that neither pre-marks the row nor holds its match" (`v1.md:1166-1168`, C34), reached by clearing the `m`.
  - An `unverified` row has no such step. A cleared or omitted `m` is a `no-op` and keeps the match, so every later review names the line again and writes `-` again. A mistaken `u` on another entry stays in force for the closing-balance check, invisible in the file, until the row is rejected or resolved.
  - The reason given ("a `u` would abort beside the `m` the user may type") carries over from the pre-mark design. Without a pre-mark, a written `u` does not make the unchanged file abort.
  - *Revise:* name the way out, or add this to the Open questions and the cases as an accepted limit of v1. The human should confirm that the resolution still holds on the unmarked path.

- NEEDS-HUMAN — **Resolution 4's lost-entry exception breaks the brief's own rule that "the file saved unchanged must not abort".** The exception depends on "the judgement in force", which stage 2 reads at decide time. The `u` was written from the judgement in force at review time.
  - Counterexample: a create row whose judgement covers N. Reviews U and V are both current, and each writes `u` on N. V is saved with that `u` cleared, which ends the coverage (R5; C109). A judgement does not change the row's status or match (R5 *Effect*), and only a re-proposal raises the revision, so U is still current. The user has removed the `autobook-id`, so the entry is lost. U saved unchanged now has a `u` on an uncovered line and exits 5.
  - *Revise:* tie the exception to something fixed when the review is written, or state this as an intended refusal with a case. As it stands, the binding rule and its stated reason contradict each other.

- NEEDS-HUMAN — **Resolutions 2 and 4 disagree about a `-` over a covered entry when `held_match` is `null`.** Resolution 4 has `review-file` always write `-` on the own-entry line, "also where an earlier judgement covers the entry".
  - Resolution 2 protects such a `-` only "Where `held_match` names the row's line with `chosen`". For a create, a shared line, or several lines, `held_match` is `null`. BASE R5 then applies: the judgement covers an entry "exactly where its line is marked `u` in this file".
  - So an unchanged save would silently end that coverage, although resolution 2 is headed "An unchanged save moves no judgement".
  - *Revise:* say which rule wins for a `null` `held_match`, or say that this state cannot arise and drop the clause.

- NEEDS-HUMAN — **The fix leaves out confirmed `search` matches, although the *Defect* includes them.** The Defect speaks of the entry the row "wrote or matched". Resolution 3 says L4 "does not reach" a `search` match, and (D) item 6 requires a case where the row's own shared `search` match is carried through `u`.
  - A match confirmed with `a` is the user's approval as well. The *Invariant* avoids this only by saying "the entry the user chose for it, or the one it wrote".
  - The tracker's resolution 3 ratifies the scoping, so this need not reverse it.
  - *Revise:* state the exclusion in the Defect and Invariant, and list it as an Open question. Otherwise a reader will take the invariant as covering every approved match.

- NEEDS-HUMAN — **Part of the "binding" text is new policy, and the given record does not show who ratified it.** The brief calls the resolutions "Ratified with the split and at the iteration-3 sign-off, restated for the unmarked path".
  - The tracker's resolution 4 covers only "`u` on the line of the entry the row itself wrote", identified "by the row's `applied_entry`/own write". The refusal of `u` on **every** line when the entry is lost is not there, and the brief forbids `applied_entry`.
  - The cited support, `0005:1482-1486`, is about hard holds on creates and matches. It says nothing about "unrelated" judgements.
  - The tracker also freezes "R1, R3, R6, *Conventions*", while the brief edits R1, R3 and *Conventions*.
  - *Revise:* mark the lost-entry rule as new and to be ratified. Consider moving it to #302, which the brief already names as the place it will be revised.

- NEEDS-HUMAN — **The brief reverses the tracker's stated goal, and nothing in the tracker says so.** The issue title is "render `unverified` rows: pre-mark, `held_match` and fresh reapproval", and its goal is to "specify *Pre-marking an `unverified` row*". `notes.json` has `"comments":[]`.
  - The brief relies on an "iteration-6 sign-off" that is not among the inputs, and puts "tracker edits" out of scope. A merge that closes #211 would leave its published success criterion ("The pre-mark condition", "E4's U2") unmet without explanation.
  - *Revise:* quote the sign-off decision in the brief, and ask the human to amend or comment on #211 before the pull request.

- NEEDS-HUMAN — **The freeze in (C) has no command, although it could have one.** (C) requires R6 to R13, G1, G3, L1 and C220 to C226 to be "byte-identical to BASE", and "Only the text listed under *Scope*" to change. The only evidence asked for is Do's own list in `build-notes.md`.
  - (R) and (K) check table outcomes only. An edit to R6, to G1's prose or to an unlisted case such as C180 would pass every listed command.
  - *Revise:* add a command that extracts those sections and the unlisted case rows from `B` and `V` and compares them.

- NEEDS-HUMAN — **(N) claims more than it checks.** It is headed "No `unverified` row is pre-marked", but its first command only finds an `m` line inside E4's section. A pre-mark rule in R4, or a pre-mark described in a case row (C13's row `d3f1a8` belongs to E6, outside E4), would pass. It would also fail wrongly if E4 showed a file the user saved with a typed `m`.
  - *Revise:* describe (N) as a check of E4's example only, and list the R4 rule and the case texts under what the reviewer must judge.

- NEEDS-HUMAN — **`5e6f70` is never defined, although frozen text makes claims about all of E4's rows.** The brief gives no account, amount, date or matched entry for it, and does not say how a row with a `chosen` match comes to have the offer `no_chosen_match`. It only allows reuse of v6.
  - C220 must stay byte-identical and says that none of E4's other `unverified` rows has as its source account an account X posted to. E4 (`v1.md:1993`) says the same of the accounts of X's and Y's other postings. C172 depends on which rows hold each other.
  - *Revise:* state the constraints: a source account that is none of those X or Y posted to, no hold in either direction with E4's other rows, and how its offer arises.

- NEEDS-HUMAN — **A shared or duplicated `chosen` match still cannot be reapproved, and the brief does not list this as a limit.** The Defect is that a match "cannot be reapproved in every case". Under (S), when the entry shares its line with an identical one, `m` aborts and `held_match` is `null`. When several lines show the entry, G2 refuses `m` on each (`v1.md:984-1028`, C226).
  - `0005:3465-3470` still requires a fresh reapproval there. BASE tells the user of an `approved` row how to proceed, through the held-match comment, but the brief puts a comment out of scope.
  - *Revise:* have the rule and case 4 state the way out (remove or change the copy, then take a new review), and narrow the Defect to match.

**Tried and could not fault.** The four deferral lines (1032, 2004, 2192, 2803) are as stated. On BASE, (P)'s first two counts are 4 and 3, and (N)'s second is 0. The missing reapproval of a `no_chosen_match` row is a real gap (R1, `v1.md:335-341`). The `0005` quotes at `:1482-1486`, `:1742-1765`, `:3465-3470` and `:3598-3599` match. Open question 33 is unused, and 51 is the next free number. The branch target resolves, and no prerequisite is declared.

**Not checked.** The scripts and the v6 patch under `results/` are not among my inputs. The claims that (T), (K), (R) and (8) pass on BASE and that the v6 patch applies are the brief's own.

<!-- pdca:leaf-complete -->
