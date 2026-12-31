**Attacker-reachable inputs touched: none by code.** The patch changes three documents under `docs/`. It does state how two untrusted inputs are handled (echoed memo, account and correspondent text, and the saved review file), so I checked its security claims against the source and the threat model.

No new security finding rated on the threat model's scale.

What I checked, by reading the code (nothing was executed):

- **R7 framing and limits** (`docs/design/specs/review-file/v1.md:1326`) against `src/autobook/pipeline/review_parser.py:228-253` and the threat model's *Review file* bullet: size, line length, BOM, barred Unicode categories and final LF agree.
- **R11 escaping** (`v1.md:1531`, *Echoed text*) against `_shown` and `_column` in `review_file.py`: a memo cannot add a line, row, ID or status. The "no `a` on what is not shown as it is" list matches `may_premark` (`review_file.py:286-340`).
- **R11 reading an account back** against `_typed`, `_written_split` and `_split_postings` in `review_parser.py`: the staged-account rule and its exception for a user-written split match the code.
- **Document hint** (R12): document content is excluded. Correspondent names and tags are barred from staging, logs, error messages and model backends, which matches `AGENTS.md`, *Documents*. The unbounded length of the hint line, which one document's author could use to block a review, is recorded as open question 43. The line is not built.
- **R13 messages** against `Refusal` in `review_parser.py:96-116` and `_review_file` / `_decide_handed` in `src/autobook/cli.py`: refusals carry a line number, row ID and fixed reason, with nothing of the file.
- **Examples and cases:** the names and account paths I saw in E7 and C300 to C337 are visibly synthetic.

One item for the human, about behaviour that predates this patch:

- NEEDS-HUMAN [human] — Unrated, documentation accuracy. `.oss-scanner/threat_model.md:577` says without exception that "a column left as written is the staged account, never the shown text read back". The new R11 and open question 38 (`docs/design/specs/review-file/v1.md:1557`, `:2831`) say correctly that this does not hold for a split the user writes (`_written_split`, `src/autobook/pipeline/review_parser.py:564-571`). Input: a proposed split whose part account changes under escaping (a ledger account holding U+200B), with the user editing only the two part amounts. The file then aborts. If the ledger also has an account spelled with U+FFFD, the part books to that one. That needs an odd account name in the user's own ledger, not counterparty text, and the file shows the account that gets booked. The brief told Do to leave the threat model alone and to check that R11 does not contradict it, and R11 does contradict it in this one corner. Decide whether to narrow the threat model's sentence or change the parser, in a follow-up.

<!-- pdca:leaf-complete -->
