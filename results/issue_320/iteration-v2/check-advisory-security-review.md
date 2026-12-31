Attacker-reachable inputs this diff touches: **OFX line facts** (amount, date, currency; written by the bank, the converter or, for the memo, a counterparty), the **memo** (only through the rule or kNN result it picks), and **ledger entries as loaded** (other writers and plugins; trusted, but may be wrong). The user's approvals in staging are trusted.

**No Critical, High or Medium finding. Nothing here needs a human decision or a rebuild.** Two notes follow, neither blocking.

## Notes

- **Unrated (the threat model's scale has no resource-exhaustion entry), `src/autobook/pipeline/correlator.py:154` and `:232`, reached for the first time through `src/autobook/pipeline/disposition.py:326` (`_search`).** Input: the number of pending lines, set by whoever hands over statements. For every line, the search copies the whole claim list and scans every search result, so its cost grows with the square of the pending lines, while the call holds the store's write transaction.
  - Measured with one synthetic statement of N lines, each matching its own hand-booked entry: 500 lines 0.15 s, 1000 0.46 s, 2000 1.7 s, 4000 6.4 s. The base takes 0.36 s for 4000. Lines that match nothing cost less: 8000 took 2.4 s, against 0.37 s on the base.
  - Matched rows stay `pending` until #299 and are searched again on every run, so importing several years of already-booked history builds this up.
  - It gives no wrong result, and a normal monthly statement is unaffected. `correlator.py` is out of the brief's scope beyond its docstring, so this suits a follow-up issue (index claims by account and currency, and results by search), not a change here.
- **Documentation only, `.oss-scanner/threat_model.md:55-61`.** The staging-store paragraph still says that `propose` writes only the classification columns of a proposal, that `matched_entry` and `match_source` are written by `decide`, and that the section 11 tables it does not list are empty. `propose` now writes both match columns and `transfers_pending`. The later paragraph at `:632` is correct, so the file contradicts itself. Worth fixing when the file is next edited.

## What I checked

I ran the patched target and the pre-fix base in a scratch environment, on synthetic data only.

- **A transfer booked from both statements (High if broken), including the two double-booking findings of round 1.** I ran 150 random sequences through `cli.main`: two accounts in either configuration order, equal and unequal amounts, plain and split rules, and approvals as proposed, typed over to an expense account, or typed over to the other account. No pending create was left that moves another live row's account by that row's amount within the window, or the reverse. The same check finds 25 such pairs on the base, so it does detect the defect. It does not cover sides with different amounts where only one is proposed into the other's account; the threat model already lists that as a limit of the pairing.
- **Approved rows.** `_pair` and `_behind_approved` (`disposition.py:427`, `:479`) keep an approved row's reservations and queue the pending row behind it. Tests cover the attacker-reachable cases, among them a line approved elsewhere, a split, and an unrelated later line.
- **Approval of a matched row.** Marking `a` with the account left as `(none)` is refused (exit 5). An account typed over it is approved and clears the match, so the row does count in the pairing. That is the behaviour the human settled on 2026-12-24.
- **Extreme values.** Amounts of -2^63 and 2^63-1 cents run cleanly (exit 0). Zero amounts, the calendar's last day and a configured currency no ledger can name are covered by the patch's tests.
- **Review-file forgery.** The new comment (`review_file.py:92`, `:516`) is fixed text on its own comment line and holds nothing from a memo or the ledger.
- **Privacy.** The refusal (`cli.py:109`, `:352`) is fixed text and drops the original exception with `from None`; the test checks that memo, name, account and amount do not appear. Staging gains only a content hash or an `autobook-id`. Nothing new reaches a model backend or a log.
- **Money and boundaries.** Amounts stay integer cents, no float is introduced on a monetary path, and `beancount` is not imported outside the ledger package. The diff writes no ledger file.
- **Atomicity.** The match columns and reservations are written in `propose`'s one transaction. The tests compare staging before and after a failed search and a failed screen, and find it unchanged.

<!-- pdca:leaf-complete -->
