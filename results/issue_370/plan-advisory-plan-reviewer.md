# Plan advisory — issue 370

The core defect is real. A probe on the target (`7d10819`) with the brief's repro shows the stale `FX gate:` comment and `m` offered after `world.open(LOOSE, "EUR")`. The cause at `review_file.py:1403` matches the thread. The faults below are cases the brief leaves undecided or decides against itself.

- NEEDS-HUMAN — **The computation the brief points Do to breaks criterion 6 on rows whose destination was discarded.** The brief says `_confirming` "already computes the current result". It computes it from `row.splits` / `row.destination` only (`review_file.py:1340-1344`).
  - Where validation discards a guess's destination (e.g. `Assets:Pound`, whose `open` names GBP only), staging holds the gate's legs but no proposed account (`disposition.py:592-593`; ch.5, *A discarded destination*: "the review file names the account only in the gate's comment").
  - Probe with an `auto = false` rule into `Assets:Pound`, two ordinary entries and **no change since `propose`**: the account is `(none)`, the stored leg is `Assets:Pound EUR: FX leg`, the offer is `full`, and `_confirming` already returns `stale=True`, because its own result is empty.
  - Using that result would drop the comment and turn `full` into `no_chosen_match` with nothing changed. `test_a_guess_whose_destination_validation_discards_is_gated_too` (`tests/test_fx_gate.py`) pins the comment, but no criterion or note names this state.
  - The brief should say what "the current result" is for a row with legs and no proposed posting: the stored legs stand, as `_kept` does (`disposition.py:668-671`), or the legs' accounts are gated again. It should also say what such a row shows once that account's `open` gains the currency.

- NEEDS-HUMAN — **Direction 1 with ONE ordinary candidate is not covered, and there the fix leaves neither `a` nor `m`.** Every criterion uses two candidates. With one, `propose` stores `match_held = 1` (probe: "destination currency unknown", `match_held` 1), and `decide` refuses any create on such a row whatever the gate says (`review_parser.py:997-998`).
  - I simulated the brief's outcome by emptying the row's legs, and with them `may_be_in_ledger` (`review_file.py:1190-1192`). The offer became `no_chosen_match`. `a` gave exit 5 ("the entry in the ledger has to be confirmed first") and `m` gave exit 5 ("`m` is not offered on this line"). On `main` the review offers that `m`.
  - The comment also changed from "`a` is refused" to "creating the row books it again: run `autobook propose`", although `a` is still refused.
  - The note that `may_be_in_ledger` "also read[s] the legs" does not decide this. "`a` is then an ordinary create" (*Decided at Plan*) is true only of the ambiguous row. The brief needs a decision and a criterion for this row.

- NEEDS-HUMAN — **The first defect bullet names a symptom that the scope then keeps.** The defect is that the review "still says 'destination currency unknown'". Scope puts "the queue reason in the review, which stays staging's" out of scope.
  - In the case 1 probe that text appears twice: in `FX gate: ...` and in `queued: destination currency unknown; ambiguous match`. After the fix the second one stays, above a row that records an empty gate result.
  - The queue reason is the gate's own verdict text (`fx_gate.verdict`, `disposition.py:618,636-637`), so the invariant "What a review shows ... of the FX-leg gate [is] one result" fails as worded. The reverse holds in case 2: a gate comment, and no gate reason in the queue line.
  - Either narrow the defect and the invariant to the `FX gate:` comment, the offer and the record, and state the leftover line in case 1's expected output, or bring the reason into scope.

- NEEDS-HUMAN — **Criterion 5 cannot be met by the route the criterion prescribes.** The header requires all cases "Through `autobook propose`, a change of the chart or the configuration, `review-file` and `decide`".
  - The four C231 parts are about a row that is `search`-matched **and** has a proposed account or split (`v1.md:3073`). `propose` writes no proposal on a matched row (`disposition.py:510-519`), and the existing test says so: "where the row has one it is set with SQL" (`tests/test_review_candidates.py:1884-1885`).
  - Exempt criterion 5 from the route and allow the SQL set-up. Otherwise Check can fail a correct patch, or Do can mark the parts covered by tests of a different (unmatched) row.

Tried and could not fault: the two directions share one cause and are not a hidden second change (#350's item is declared, and the human's confirmation is recorded); the only thread comment is automated triage and holds no missed constraint; `main` is at the cited commit. No `Depends on` is declared. I could not check the `Conflicts with` ids, because no `dependency-state.json` was supplied.

<!-- pdca:leaf-complete -->
