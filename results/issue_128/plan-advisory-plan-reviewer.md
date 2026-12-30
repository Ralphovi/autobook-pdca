# Plan review — issue 128 / fx-leg-gate-at-proposal-and-decide

Checked against the target at `d13e147`. The prerequisite bundles are not in it, so where a finding depends on what #232, #297 or #298 will change, it says so. Most severe first.

- NEEDS-HUMAN — **The brief says `decide` already does case 8's second bullet. On the target it does not, for the rows this slice queues.**
  - Brief, *`decide`*: "`decide` already treats every own account typed over this way (`searches_changed`, outcome `typed_over`) … so this must stay true and needs no second path".
  - `searches_changed` also requires `bool(baseline.get("shown"))` (`src/autobook/pipeline/review_parser.py:887-893`). A baseline is recorded only for rows with candidates, screens, or an offer other than `full`/`no_chosen_match` (`review_file.py:739-742`). `_from_staging` supplies none of these (`review_file.py:756-790`). The outcome is therefore `create`, and the row is approved (`decide.py:262-269`).
  - The review-file spec says the same on purpose (`docs/design/specs/review-file/v1.md:688-691`): `a` on a row whose record holds no `shown` "is recorded as usual".
  - The brief contradicts itself: *Motivation* says "nothing at all [stands in the way] when the user types such an account into the review".
  - Do reads only this file and is told not to build the path case 8 needs. Revise: require the gate itself to give the "kept edit, `pending`" outcome whether or not `shown` exists, or cite the prerequisite that records `shown` for every such row. Also name the departure from the spec's R3.

- NEEDS-HUMAN — **Case 8's second bullet may create the dead end that Open question 3 calls pre-existing.**
  - OQ3 says a typed-over own account can never be approved, "with or without this gate". By the code path above, on the target such an `a` is approved when the review holds no `shown`.
  - With this slice, a user who corrects a guess to a cash or loan account opened without a currency gets `pending`. The next `propose` ignores the edit, and the row comes back with the old proposal every time.
  - 0005 `:1238-1248` pairs the two halves: queue with the edit preserved, **and** propose the next review with the edited destination. The brief ships only the first half.
  - Correct OQ3, and either make the re-proposal a prerequisite or have the human accept this explicitly as a regression from this slice.

- NEEDS-HUMAN — **"No ambiguity flag" is the wrong test for "decided by a rule". It would queue rows that 0005 puts out of scope.**
  - Case 2 queues when "an ambiguity flag matches", and the design table's first column needs "a rule with `auto: true` and no ambiguity flag".
  - 0005 `:1282-1283` says "not **overridden** by an ambiguity flag". A creditor-ID rule stands above the flag: `rules.classify` passes `flagged=False` for that tier ("Tier 1 stands above the flag", `src/autobook/pipeline/rules.py`, in `classify`).
  - As written, a creditor-ID rule into G on a flagged memo is queued. AGENTS.md:745 lists that as a defect ("*Out-of-scope rows*: silently queued instead of dispositioned `out_of_scope`").
  - Revise: limit the flag to the memo-pattern tier and kNN, and add a creditor-ID-plus-flag case.

- NEEDS-HUMAN — **What happens to a "passed" leg is undefined, and the literal reading breaks case 12.**
  - The gate stores a result per leg, and "passed" is one of the four results. "`_from_staging` passes the stored result on, so the `FX gate:` comment and `reviews.gate_results` are filled", and `may_premark` refuses legs "that show anything but a passed result". That implies passed legs reach the renderer.
  - `_comments` prints every member of `row.fx_legs` (`review_file.py:509-515`), so an ordinary EUR-to-EUR transfer would gain an `FX gate: … passed` line. Case 12 requires the review file to be unchanged.
  - The result is also "part of what #232 compares to decide on a new revision". Rows upgraded from the previous schema hold NULL. If a passing row then stores `[passed]`, every pending transfer gets a new revision on the first `propose`, and open reviews exit 3. Case 12 tests only that the upgrade itself changes no row.
  - Revise: say whether passed legs are stored or shown, state that NULL and "all passed" compare equal, and add "upgrade, then `propose`, revision unchanged" to case 12.

- NEEDS-HUMAN — **An `out_of_scope` row disappears without any message, and no criterion notices.**
  - The issue lists as in scope, not deferred: "**Visibility:** a held-back row is shown for `m` or an evidence-only decision, never for a create." The brief moves this to #299 (OQ1).
  - The interim effect is not stated. `pending_queue` and `status_counts` both exclude the disposition (`src/autobook/staging.py:1215-1239`), and `propose` reports statement outcomes only (`cli.py`, `_propose`/`_describe`). Even after the user books the line by hand, case 7 keeps the row `out_of_scope` with no match.
  - The user therefore never learns that the bank line exists or needs booking by hand. Today the line is at least listed as `?`.
  - Ask the human to choose: make #299 a prerequisite or same-release companion, or add a verifiable minimum here, such as a count of held-back rows on `propose`'s standard error with no account or amount.

- NEEDS-HUMAN — **Case 7 is a second change, and the brief leaves its hard part open.**
  - It turns #36's match into a provisional one, runs classification for matched rows, adds a persisted "held by its early match" fact ("the form is Do's choice"), and adds an exit-5 rule that "#299 replaces". That rule is stricter than spec C129 and than 0005 `:1309-1312`, as the brief admits.
  - The criterion says the row "holds no claim". The design then allows this to fail: "If `match_existing` as built cannot express that, say so in `build-notes.md`". No case checks that another line in the same run can take the released entry, so a reviewer cannot tell a pass from the permitted failure.
  - Either add that case and drop the escape clause, or split early matches out to land with #299. The brief's own cut ("at proposal" / "in `decide`") does not isolate this part. With 13 cases, a schema version and three commands, the size is a convergence risk.

- NEEDS-HUMAN — **The criteria rest on behaviour of unbuilt prerequisites that the brief does not specify.**
  - The ids resolve, but `dependency-state.json` shows #297, #298 and #232 all as `PLANNED`. #36 is required ("The base must hold the accepted patches of #36 …") yet is not declared, so that file does not report its state.
  - Cases 6, 7 and 13 and the *Falsifiability* argument assert #297's "counterpart not bookable" reason, its eligibility input, #232's hold and "the reason the base gives". None of these can be checked on the target, and Do "reads only this file".
  - Declare #36 directly. Re-check the quoted reasons, the eligibility input and the red leg against the accepted patches before Do starts.

Attempted and not faulted: the core problem statement matches the issue and 0005 §7; the repo and branch target resolve; deferring the apply-time gate is sound, because no writer exists; the reading of "counterpart screening" as the other-currency hold only is stated openly for the human (OQ4). The one thread comment is automated triage and holds no constraint the brief missed.

<!-- pdca:leaf-complete -->
