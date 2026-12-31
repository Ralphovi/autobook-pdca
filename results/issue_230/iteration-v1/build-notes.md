# Build notes — issue 230 / written-split-on-possible-fx-leg

Built on the worktree at `18e9f26` (`pdca-integrate: issue_128`). The base check passed:
`tests/test_fx_gate.py` exists and `decide` runs the gate on the saved postings, the parts of a
written split included (`src/autobook/pipeline/review_parser.py:958-965`). No file under `src/`
is changed.

**For the commit and PR first lines:** this settles #230 the other way round from its title. A
split the user writes on a row the FX-leg gate only queued is **allowed**, not rejected
(maintainer's ruling, 2026-12-26), because the gate's guess may be wrong and its parts are
checked by the gate as saved.

## For sign-off

1. **NEEDS-HUMAN (brief, open question 1): the ruling is not on #230.** Record it there and
   link the comment from the PR.
2. **NEEDS-HUMAN: the "second bullet wins" sentence may clash with 0005 §8.2.** I wrote it as
   criterion 1 says (`0005:3048-3050`): a "destination currency unknown" row with a candidate on
   its own ground is FX-gated. But §8.2 (`0005`, *Choosing between candidates*) says that where
   the gate "holds the row back", `m` is accepted on **any** candidate line, and that this means
   the gate's verdict on the proposed postings.
   - `fx_gate.verdict` also gives a verdict for an unknown currency (`fx_gate.py:150`). #128
     treats such a row's one candidate as waiting for `m` (`tests/test_fx_gate.py:1832-1849`).
   - Read that way, such a row never takes `m` *only* because of the candidate, so the sentence
     describes no row.
   - The other reading, which the brief takes: "holds back" there covers excluded legs only.
     `v1.md` *Offer* item 4 and open question 23 name only "possible FX leg" as a queued row's
     own ground.
   - No code turns on it today. The parser goes by the offer, and whether an unknown-currency
     row gets `fx_ground` is for #299 to set.
   - If §8.2's wide reading is meant, drop the sentence "The second of these wins …" and the one
     after it, and have test e's `fx_confirmation` row stand on a row without a gate result.
3. **Brief open question 2 does not match the base, as I read the code.** It says a create typed
   over on a row whose one entry the gate dropped is approved unseen. The base refuses it:
   `match_held` makes any create exit 5 (`review_parser.py:959-960`), and a written split decodes
   to a create. `tests/test_fx_gate.py:1696-1705` shows it for one account; I did not run the
   split variant.
   - So in production today, C342's second outcome (candidate line left `-`) is not reachable
     for such a row. `decide` also refuses any file with a candidate line
     (`decide.py:710-718`). Both wait for #299. C342 is a renderer fixture, and test d asks the
     parser with `match_held` unset.
4. **NEEDS-HUMAN (brief, open question 3):** from #299 on, such a split needs two reviews. Add it
   to #317.

## Changes (line numbers after the patch)

- `docs/design/proposals/draft/0005-beancount-ledger.md:3045-3055` — defines "FX-gated row" for
  a written split, after the §12 sentence (`:3033-3035`) and its example. It says "may write",
  never "is approved". No other rule of 0005 changes.
- `docs/design/specs/review-file/v1.md`
  - `:1582-1587` (R10) — the open clause is replaced by the rule.
  - `:689-692` (R3, no `shown`) — one clause: the gate can still queue the row.
  - `:845`, `:851-858` (L1) — the base did not say it, so a third result that refuses no file is
    added. The "two results" count at `:845` had to follow.
  - `:2547` (C342) — normative for the queued row. The new account is `Aktiva:Bargeld`
    (synthetic). No new case ID.
  - `:2902` — question 50 withdrawn.
- `docs/design/architecture/05-building-block-view.md:1830` — 50 removed from the list. Its
  description of written splits (`full` or `no_chosen_match`) already matches the rule.
- `tests/test_fx_gate.py:2828` onwards — section 14: five tests, six cases.

0005 §7 sentence behind each C342 outcome:

| Outcome | 0005 §7 |
|---|---|
| two expense parts, approved | the guess "stays in review for the user to correct" (`:1293-1297`) |
| candidate shown, not approved | R3 of `v1.md`; §7 *A user's edit survives* |
| part into the guessed account, exit 5 | "An account the user typed over that the gate would put out of scope aborts the parse" (`:1269-1272`) |
| part of unknown currency, pending | "a result the review did not show that only the saved postings produce … queues the row with the edit preserved" (`:1237-1243`) |

`decide` does name a line for the refused part: the **row** line, not the part's posting line
(`review_parser.py:918-919`, `:963-964`). C342 says "at the line of `KHPV4Y`", and test b asserts
that number.

## Choices

- **Fixture:** `_only_queued` also admits one EUR and one GBP statement of `Assets:Multi`, so the
  source has both in staging, not only in the configuration. This also lets the existing `_asked`
  helper be reused.
- **Test e** takes its `no_create` row from a deciding rule (staged `out_of_scope`) and its
  `fx_confirmation` row from a rule into `Assets:Loose` (staged "destination currency unknown").
  So each typed row agrees with staging. The guess row is still asserted first as "possible FX
  leg".
- **No duplicate:** `test_a_split_the_user_writes_is_gated_too` (`tests/test_fx_gate.py:2008`)
  writes a split on an ordinary `create` row, not on a queued one, so none of its outcomes is
  repeated on a queued row elsewhere.
- **Ruled out:** a refusal in the parser (against the ruling); any change under `src/`; adding a
  sentence to ch.5, which criterion 4 does not ask for.

## Evidence

Documents, red on the base:

```
git show HEAD:docs/design/specs/review-file/v1.md | grep -c "question 50"                 -> 2
git show HEAD:docs/design/proposals/draft/0005-beancount-ledger.md | grep -c "FX-gated row" -> 1 (the use only)
grep -rn "question 50" docs/   (after the patch)                                           -> nothing
```

`nox -s gate` passed, all 8 sessions: 4167 passed, 15 deselected. The 15 are `live_paperless`,
which the gate excludes. After a last wording edit to the 0005 paragraph, `nox -s docs typos`
passed again.

`nox -s test-3.14 -- tests/test_fx_gate.py -q` -> 269 passed.

Mutations of `src/autobook/pipeline/review_parser.py`, each restored with `git checkout` after
the run. The command for each was
`nox -s test-3.14 -- tests/test_fx_gate.py -q -k "written_split or written_part"`:

```
M1  _WRITABLE = ()
    FAILED test_a_written_split_of_an_only_queued_row_is_approved            (a)
    FAILED test_a_written_part_into_the_account_the_gate_named_refuses_the_file
    FAILED test_a_written_part_of_unknown_currency_approves_nothing
    FAILED test_a_written_split_beside_a_shown_candidate_approves_nothing
    4 failed, 2 passed

M2  gate skipped: `if postings:` before `_gate(` -> `if False:`
    FAILED test_a_written_part_into_the_account_the_gate_named_refuses_the_file   (b)
    FAILED test_a_written_part_of_unknown_currency_approves_nothing               (c)
    2 failed, 4 passed

M3  searches_changed = False and (...)
    FAILED test_a_written_split_beside_a_shown_candidate_approves_nothing    (d)
    1 failed, 5 passed

M4  _WRITABLE += "no_create", "fx_confirmation"
    FAILED test_a_written_split_is_refused_where_the_review_offered_none[no_create]
    FAILED test_a_written_split_is_refused_where_the_review_offered_none[fx_confirmation]
    2 failed, 4 passed
```

## Refuting the tests

- **(a) Genuine red? No for reverting this patch; yes by mutation.** The patch changes no
  production code. The behaviour arrived with #128, so the tests are green without the document
  change, and C4-verify should report UNVERIFIABLE (exit 77), as the brief expects. M1 to M4
  show that each guard can fail.
- **(b) Production path? Yes.** Tests b and c go through `propose`, `review-file` and `decide`
  (`cli.main`). Test a uses `propose` and `decide`. Tests d and e call the real renderer and
  parser. a, d and e hand the renderer a typed row, because no command records a candidate or a
  §7 ground before #299. No mocks.
- **(c) Fixture includes the fault? Yes.** `Assets:Multi` opens EUR **and** GBP, so no currency
  check refuses the part and only the gate can. Test b asserts the gate's own reason. Every test
  asserts what staging holds before acting.
