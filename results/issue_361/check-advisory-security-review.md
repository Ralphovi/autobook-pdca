**Attacker-reachable inputs this diff touches: none.** No attacker-reachable input touched. The only input whose handling changes is the user's own rules file, which the threat model lists as trusted. The patch changes when it is read, not how it is parsed or what it may do.

No findings.

What I checked, by reading the source. I did not re-run the tests; the results cited are those in `gate-logs/C4-verify.log`.

- **Unaccepted mined rule deciding a row.** This is the one indirect route for counterparty text: memo token, then mined rule, then rules file. The patch narrows it. `src/autobook/cli.py:564` rereads the file as the first statement inside `store.transaction()`, after `BEGIN IMMEDIATE` (`src/autobook/staging.py:836`). `rules accept` appends and takes back inside the same kind of transaction (`src/autobook/pipeline/rule_accept.py`, `_commit`). The local `inputs` is rebound before `claims_before`, `passed_over` and `disposition_rows` receive it, so none of them uses the early rules.
- **Rules and version from different reads.** `_load_rules` (`src/autobook/pipeline/disposition.py:314`) parses and digests the same bytes, so `classifier_version` names the content that decided.
- **Refusal under the lock.** `InputError` is raised before `bind_owned_file` and the ledger load. The transaction rolls back, and `_propose` now catches it and exits 2. The store may already have been made or upgraded, which the brief accepts and the documents state.
- **Hang or weaker file checks while holding the lock.** The second read uses the same `rules.read` as the first: `O_NONBLOCK`, so a FIFO cannot block it, then the regular-file, owner and mode checks on the open descriptor (`src/autobook/pipeline/rules.py:314-330`). It adds one local read and parse.
- **Leak through the new error path.** The messages are the existing `RulesError` texts. They quote no pattern, creditor ID or file text, and the `InputError` is raised `from None`.
- **Residual windows.** The full-disk gap, a block left by a kill, and editor saves are named in the threat model and chapters 5 and 14, and are out of scope in the brief. The patch does not widen them, and every staged row still needs the user's approval.
- **Test coverage.** The tests change the file after the lock is taken. They cover a lost rule, a gained rule, and four kinds of refused file, each with and without a loadable ledger. They compare the store before and after a refusal. C4-verify records 10 failures without the fix and a pass with it.

<!-- pdca:leaf-complete -->
