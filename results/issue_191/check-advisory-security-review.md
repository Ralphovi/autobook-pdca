Attacker-reachable inputs touched: OFX memo text (`raw_memo`, written by the counterparty or payer), read by the creditor-ID extractor and the tier-4 token miner. The user's rules file `match.creditor_id` is also validated more strictly.

**No new security finding from this diff.** No NEEDS-HUMAN items. Each change to the reader or miner makes it abstain more often.

Checked:

- **Non-ASCII refusal** (`src/autobook/pipeline/mining.py:188-197`): the per-character `foreign` flags keep the upper-cased positions aligned with the raw memo, including where `ß` or a ligature expands. I ran a seeded fuzz of 400,000 random memos built from `CRED+`, `SVWZ+`, `EREF+`, expanding and ASCII-folding characters and line breaks. In the 1,810 accepted results, no ID used a non-ASCII character and no `DE` ID had a length other than 18. This ran with scikit-learn stubbed out, since it is not installed here; the reader does not use it.
- **German length rule** (`mining.py:212-219`, `src/autobook/pipeline/rules.py:439-443`): the miner, the rule engine and the rules loader share one predicate. The new refusal message quotes no value. A rules file holding a `DE` ID of another length now refuses the whole file, which fails closed and was confirmed at Plan.
- **Seed minimum** (`mining.py:537-548`): the pattern group contains the seed's own rows, so removing the old `len(group) < MIN_ROWS` check loosens nothing. The kNN gates and the agreement check are unchanged.
- **Tests**: they cover the hostile cases (Unicode folding, trailing text, one own row and five own rows below the seed minimum, non-`DE` lengths). C4-verify records red without the fix (11 of 229 failed) and green with it. I did not re-run the test suite.

Notes, not findings against this patch:

- Low, documentation only, `.oss-scanner/threat_model.md:391-398`: the text says who can remove or supply an ID, but not that untagged text after a bank-written `CRED+` can also alter one. `CRED+AT00ZZZ00000000001 RECHNUNG 4711` still yields `AT00ZZZ00000000001RECHNUNG4711`, and a 17-character `DE` ID followed by `X` still yields 18 characters. The behaviour predates the patch and is recorded as a known limit in chapter 5 and in the tests.
- `mining.py:181-184`: a payer can still supply a creditor ID through `EREF+` or untagged text where the bank wrote no `CRED+`, and so pick a matching tier-1 rule. The patch does not widen this; it now states it correctly. The brief leaves closing it to a separate issue.

<!-- pdca:leaf-complete -->
