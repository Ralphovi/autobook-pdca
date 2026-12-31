Attacker-reachable inputs this diff touches: the review file as handed back (threat model, input 5), and the ledger's other writers (input 4: an edited, copied or deleted entry, a changed `open` directive). OFX text is touched only indirectly. The patch is docs only (`v1.md` and one line of chapter 5), so this is a review of the rule #299 will build; no running code changes.

**No new finding.** No NEEDS-HUMAN item from this lens.

What I checked, by input:

- **The review file cannot forge the exception.** `docs/design/specs/review-file/v1.md:1056-1088`: G3's three conditions use the review record, staging and the loaded ledger; nothing is read from the file. The comment is ignored by the parser (`v1.md:1449`), and C230 (`v1.md:2822`) saves the file with the comments deleted and expects the same outcome.
- **A match the user was not shown is not given up by an `a` with the account unchanged.** At least one line must hold the recorded identity, and every such line of kind `m` must be offered. The hostile cases are there: C232 (hand-written entry edited), C233 (seven kinds of copy, one of them outside the match window) and C235 (entry moved out of the window, another offered entry in its place).
- **A stale review saved with `a`, account unchanged, on a row still `pending` or `approved` with its `search` match.** An edited entry has another fingerprint, so `apply` queues the create (C234). An unchanged entry that §7 no longer only offers is refused by the third condition, without relying on the version gate (`v1.md:1078`; C236, C238).
- **A mistaken `a`.** The row is written `?`, never pre-marked. The comment (`v1.md:1380-1450`) must say that `a` books the line again, or what stands in its way, and must not recommend an edit that `decide` refuses. The variants cover a `u` under the row, a fixed trade line, a possible FX leg, a split and a copy (C231, C233, C239). The example wording (`v1.md:2040`) prints only row, line and posting IDs, so it adds no path for memo text into a comment.
- **Money, privacy, model output, ledger writes.** Not touched: no amount path, log, model request or write path changes.

Known and already settled, recorded here for the severity only, not raised again:

- **High once built** (the scale's "a row is booked twice"), not reachable today. `v1.md:1134` and `v1.md:3345` state three ways in which an older review's `a` can still book a line beside an unchanged entry: an account typed over, an entry confirmed with `m`, and a row marked `s` or `x`. The input is the user's own older review file, with no attacker needed; C238's first review, saved after the `open` directive is changed back, shows each. The text describes them accurately, does not call the list complete, and says the first is the usual route today (`v1.md:3410`). Sign-off sent them to a follow-up before #299. `decide` refuses every decision on a candidate line until then (`src/autobook/pipeline/decide.py:715`). The text names no issue number for that follow-up, so the order "before #299" rests on this prose and the hand-over alone.

Test coverage: the cases cover the hostile paths above, not only the friendly one. None is executable yet. C4-verify exits 77 because the patch ships no test (`gate-logs/C4-verify.log`), which sign-off accepted; I ran no reproducer, since there is no code to run it against.

<!-- pdca:leaf-complete -->
