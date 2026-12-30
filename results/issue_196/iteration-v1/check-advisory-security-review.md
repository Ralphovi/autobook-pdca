# Security review: issue 196 (advisory)

**Attacker-reachable inputs:** no code changes, so no input reaches new behaviour. The patch is docs only, but it turns the handling of counterparty text (OFX `NAME`), the saved review file and (from D3) paperless correspondent and tag text into normative requirements, so I checked R7–R13 as a security contract.

- NEEDS-HUMAN [impl] — **Low** (specification wording; no code leaks today), `docs/design/specs/review-file/v1.md:1564-1566`. Input: correspondent names and tags, written by document authors or by paperless's model. R12 says they "MUST NOT reach staging, a log or an error message" and leaves out the **model backend**. `AGENTS.md:615-616` says they "never reach staging, logs or a model backend", and the threat model's "Nothing personal leaves the machine" says the same. An implementation that follows only this specification could read them back from the review file or the renderer and send them to a backend without breaking R12. The brief's wording ("never in staging, a log or an error message") has the same gap. Fix: add "or a model backend" (a shared pack and a fixture could be named too).

- NEEDS-HUMAN [impl] — **Low** (availability; reachable only once D3 builds the hint line), `docs/design/specs/review-file/v1.md:1330` and `:1336-1337`, with the hint line at `:1544`. Input: the number and length of a linked document's tags and the correspondent name, set by a document author or a model. R7 forbids cutting any `#` comment line, R12 puts no bound on the hint line, and a line over 8192 bytes makes `review-file` write nothing and exit 2. Example: one synthetic pending row whose document has 100 tags of 100 characters each blocks the review of **every** pending row. None of open questions 38–42 covers the length. Fix: add it as one more "Not decided" question for D3, without choosing an answer.

- **Low** (conformance coverage, optional), `docs/design/specs/review-file/v1.md:2257` and `:2271`. No case names U+0085, U+2028 or U+2029, the characters that some editors show as a line break. C300 and C314 would pass an implementation that rejects only ASCII controls and bidi controls, against R7's Cc/Cf/Cs/Zl/Zp rule. The code is correct (`src/autobook/pipeline/review_file.py`, `_UNSHOWABLE`; `review_parser.py`, `_decode`). Adding U+2028 to C300 and naming it in C314 would pin it.

**Checked against the code, no finding:**
- R7: limits, forbidden categories and cutting match `_decode`, `_fitted` and `write_review_file`. The posting-line cut is recorded as #231.
- R8 and R9: header, ID forms and the exit 3 / exit 5 split match `_HEADER`, `_ID` and `_proposal`.
- R10: accepted spacing, comment skipping and strict amount and date comparison match the parser.
- R11: account and currency escaping covers columns and comments (`_comments`), and the description is never parsed. An unchanged escaped column means the staged account, which the threat model already states.
- R13: the no-quoting rule matches `Refusal`, `UnshowableRowError`, `ReviewTooLargeError` and `_review_file`.
- R7 and R11 do not contradict the threat model's review-file paragraph.
- E7 and the new cases use synthetic names.

I ran no tests or reproducers. These results come from reading the source and the diff.

<!-- pdca:leaf-complete -->
