# Build notes: issue 35, the reader's `existing` contract (iteration 2)

Base: `main` @ 642945d. Worktree `autobook.pdca-wt-l1`. Line numbers are on the patched tree
unless marked "base".

This iteration starts from the iteration-1 patch (`iteration-v1/patch.diff`). Everything
the round-1 review passed is unchanged. The changes below address the five findings in the
carry-forward block.

## For sign-off: read these first

1. **Contract change** (INTEGRATION §4): this adds `existing` version 1. It is NEEDS-HUMAN whatever the gates say.
2. **Bookmarks** are not in version 1 (brief, open question 2). No issue owns them. File one and link it from #36 and #38. It must land before the first bookmark can be written.
3. **The C4 wrapper's `applier` marker.** In iteration 1, `engine/scripts/run-verify.sh` passed `-m "not applier ..."`. This target registers only `live_paperless` and runs with `--strict-markers`, so the wrapper ran 0 tests and reported UNVERIFIABLE. I did not touch the harness. If that has not been fixed since:

   NEEDS-HUMAN external dependency: verify-markers — C4-verify's pytest selector names a marker this target does not register, so C4 ran 0 tests; the red→green evidence below comes from the target's own nox runner

   ```toml
   [[doctor.checks]]
   id    = "verify-markers"
   cmd   = "! grep -q 'not applier' engine/scripts/run-verify.sh"
   hint  = "Drop the retired `applier` marker from engine/scripts/run-verify.sh"
   level = "WARN"
   ```

4. **`sign` convention, and eligibility is exactly `*`/`!`.** Both are unchanged from iteration 1 and still need a human's eye. `debit` means money leaving the account; it is documented at `contracts.py:114-117` and in ch.5 §5.1. Under the eligibility rule, an Autobook entry the user re-flags to `#` drops out of `ids`.

## Carry-forward: each finding and what changed

### C5: the clearing branch now requires a movement
`src/autobook/book/reader.py:876-878` and `_moves` at `:892`. The branch is set only when a posting on a clearing account has non-zero units. A €0.00 clearing leg on an ordinary payment no longer marks it as trade evidence.

The brief says "a posting moves a passed-in clearing account", so I chose a check per posting rather than the entry's *net* in the clearing account. The two differ only for an entry that sends +X and −X through the clearing account. The per-posting check flags that entry; a net check would not. Flagging is the safe direction, because it queues the row and never lets a wrong line take the entry.

The other branches are unchanged. A zero posting held at cost, or a three-posting entry on a settlement account, still sets the flag.

New test: `test_the_trade_evidence_flag[clearing-leg-of-zero]`, which pays €42.90 with a `0.00 EUR` posting on `Aktiva:Broker:Clearing` and expects the flag to be clear.

### T5: the fingerprint invariant, and cents that survive JSON
- **Fingerprint.** `LedgerEntry.__post_init__` refuses `review_fingerprint != content_hash` (`contracts.py:445-446`), and the comment at `:430-431` records that the two are the same value in version 1. A parsed document can no longer carry an approval fingerprint the reader never computed. Test: `test_parse_refuses[fingerprint-not-the-hash]`.
- **Cents that JSON can carry.** I replaced `whole_cents` with `contracts.line_cents` (`:666-684`). It returns the cents only if they are whole **and** in a statement line's range: signed 64-bit, the same bound the statement source enforces (`pipeline/statement_source.py:197-198`). Any other sum gets `amount_cents = null`, and its exact `number` text is still carried.
  - No line can equal such a value, so matching does not change.
  - Every int in the contract now fits in about 20 digits. `existing_to_json` can therefore no longer hit Python's 4300-digit limit for converting an int to a string.
  - It works on Decimals in an exact context (`_EXACT`, `:126-136`) and never turns the digits into a string. It returns early for `adjusted() > 18` (`:677`), before any arithmetic on a huge number. Parsing a 4301-digit coefficient therefore no longer leaks `ValueError`.
  - The two error messages that formatted the int itself (`:278-279`, `:414-416`) no longer do, because `repr` of a huge int also raises `ValueError`.
- Tests:
  - `test_a_movement_no_line_can_have_is_carried_and_round_trips` loads a real ledger. Beancount computes the amount 10⁴⁴⁰⁰ as a product of 44 factors of 10¹⁰⁰, because its parser rejects a literal that long. The test checks that the contract round-trips through `existing_to_json`/`existing_from_json` and that `amount_cents` is null both for that amount and for −2⁶³−1 cents.
  - `test_the_largest_line_amount_is_a_candidate` pins the inclusive bound at −2⁶³.
  - `test_parse_refuses[4301-digit-net-in-cents]` and `[4401-digit-search]` check that these give `ContractError`, not `ValueError`.
- **Restored the corpus helper.** `reader._whole_cents` is back as it is on base (`reader.py:708-720`). Iteration 1 had moved it to `contracts`; leaving it alone keeps the corpus path byte-identical to base, and `coa`/`corpus` are out of scope. The corpus probably has the same latent problem with large ints and the 4300-digit limit, which is out of scope here. It is worth an issue.

### Zero-amount search refused
`Search.__post_init__` refuses `amount_cents == 0` and any value outside the line range (`contracts.py:262-281`). The comment says why: an entry that cancels out in the account is unevidenced, not a match, so a 0.00 line has no search.

Iteration 1 accepted 0 because refusing it would turn one odd line into a batch failure. That trade-off now falls to #36: the pipeline must not *ask* for a zero line, and the reader refuses the request if it does. This fails closed.

Tests:
- `test_a_request_is_checked[zero-amount|above-a-line|below-a-line]`
- `test_parse_refuses[zero-search|search-beyond-a-line]`
- `test_a_line_of_zero_cannot_claim_an_entry_that_cancels_out`. It uses a ledger with an entry of −100/+100 on the account, shows that no zero search can be made against it, and shows the entry nets to 0 there.

### T2: the scanner threat model
`.oss-scanner/threat_model.md:458-467` gains an `existing` bullet under the reader. It says what the contract carries (payee, narration, postings, content hash, and `autobook-id` with file and line), that it stays in the process and no command prints it, the `*`/`!` eligibility rule, and that a non-proposal `autobook-id` is the user's. The chapter-14 row from iteration 1 is kept.

Ch.5 §5.1 (`05-building-block-view.md`) now states:
- the search bound and the non-zero rule;
- null `amount_cents` outside the line range;
- that version 1 refuses a fingerprint that is not the content hash;
- the zero-posting rule for clearing accounts.

## Choices kept from iteration 1 (rationale unchanged)
- The request types live in `contracts.py`, so the pipeline can build a request without Beancount.
- No request field has a default.
- Posting sums use an exact Decimal context.
- Parse cross-checks the counts.
- `Reading._entries` is declared like `_loaded` (`reader.py:211`).
- The entry carries no tags or links. Adding them would need version 2.

`_EXACT` now exists in both `reader.py` and `contracts.py`: 11 identical lines. Importing the private name across modules would avoid that, but I kept each module self-contained, which is what the reader does today with `_LOAD_CONTEXT`.

## Refuting my own test

**(a) Genuine red?** Yes, checked by reverting, with three runs of `nox -s test-3.14 -- tests/ledger/test_existing.py`:
- **Base production code** (`git checkout -- src`, with the test file kept): **76 failed**, all with `AttributeError`, because the API is missing. The test module imports only `autobook.contracts` and `autobook.book.{identity,reader}`, which exist on base, so collection succeeds and the red is a real red rather than UNVERIFIABLE.
- **Iteration-1 production code** (`git apply --include='src/*' iteration-v1/patch.diff`): **11 failed, 65 passed**. The 11 failures are exactly the new tests for this round's findings. The one new test that passes there is `test_the_largest_line_amount_is_a_candidate`. It checks that the new bound is inclusive and is not off by one, and iteration 1 had no bound to get wrong.
- **This patch: 76 passed.**

**(b) Production path?** Yes. Every ledger test goes through `reader.read(...)` and `Reading.existing(...)` using Beancount's real loader. The parse tests go through the real `parse_existing`/`existing_from_json`. There are no mocks or stand-ins.

**(c) Fixture includes the fault?** Yes. Each fault is present in a real ledger or document:
- a real `0.00 EUR` posting on the clearing account;
- a real entry of 10⁴⁴⁰⁰ that the loader computed;
- a real entry that cancels out in the account;
- a real document with a divergent fingerprint.

The faults from iteration 1 are still there too: the `pad`/`P` entry, copied IDs, malformed IDs and a load error.

## Gate and commit-readiness
- `nox -s gate` on the final tree: fmt, lint, types, test-3.14 (2408 passed, 15 `live_paperless` deselected), licences, typos and docs all passed.
- `ruff format`/`ruff check --fix` were applied through `nox -s fmt -- --fix`.
- The target's pre-commit hooks are the forbidden-file check and gitleaks. None of the touched files matches the forbidden-file pattern, and `gitleaks stdin` over `patch.diff` found no leaks.
- Python 3.11 to 3.13 were not run locally; CI's matrix covers them.
