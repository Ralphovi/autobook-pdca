# Build notes: issue_239 `reader-existing-core`, iteration 5

Target: Ralphovi/autobook. The worktree is off stack base
`pdca-integration/main-rd25cefd884af` at `2ec2ca9`. `patch.diff` changes 6 files
(+2195/−30) and applies cleanly to `2ec2ca9`. Line numbers below are in the patched
tree unless marked `HEAD:`.

## What this round changes

This round fixes only the three round-4 clean-load findings in the Iteration 4
carry-forward:

- The slice stays whole.
- No beanquery.
- No other scope changes.

Every regression from rounds 1–4 is kept. The only change to them is one assertion
about how a number is written (finding 2, "How net movements are written").

| Finding | What I did | Where |
|---|---|---|
| 1. Carry plugin values as loaded | An entry's currencies and account components are checked only as non-empty text. The request stays strict. | contracts.py:311, :325, :341, :401-402. Strict: :261-262, :278-279 |
| 2. Bound the exact sum | Sums run in a 100-digit context with Inexact and Rounded trapped. Zeros and numbers that cancel are kept out of it. Only the sums a request needs are computed. | reader.py:763-778, :826-861, :871-891, :905-908 |
| 3. CostSpec on a plugin posting | **Refused on purpose**, documented in ch.5 §5.1. Only a request that would carry the entry is refused. | reader.py:935-946; 05-building-block-view.md:160-164 |

## Finding 1: carry plugin values as Beancount loaded them

### The change

These fields are now checked with `_text(..., non_empty=True)` (contracts.py:606) instead
of `_currency` (:654):

- `ExistingAmount.currency` (contracts.py:311)
- `ExistingCost.currency` (:325)
- `NetMovement.currency` (:402)

These fields now use `_path` (:629, a non-empty tuple of non-empty strings) instead of
`_account` (:646, which also forbids `:`):

- `ExistingPosting.account` (:341)
- `NetMovement.account` (:401)

### The request stays strict

The ruling says the request keeps the strict rules, so `ExistingSearch` (:261-262) and
`ScreenWindow` (:278-279) still use `_account` and `_currency`. The rule matters there:
the reader joins a request's account components with `:` (reader.py:865, :899). The
module docstring (contracts.py:31-38) and ch.5 §5.1 (05-building-block-view.md:126-128,
:155-158) say the same.

### A10 and the ruling

A10 asks parse to refuse "an account component containing `:`".

- Parse still refuses it in the request (test_existing.py:978-979).
- Parse now accepts it in an entry's account (test :1010), because the ruling says
  carried account components are checked only as non-empty text.
- The reader never writes such a component: it splits loaded accounts at `:`
  (reader.py:886, :948). So this only affects documents from elsewhere, such as
  fixtures or `--json`.

### Regressions

- `test_a_plugin_currency_outside_the_window_hides_no_match` (test :504) is the case the
  ruling names. A plugin adds `eur` legs dated outside the window, next to a hand-written
  EUR entry that matches.
  - The hand-written entry is found.
  - The plugin entry is in `ids` with `eur` as Beancount loaded it.
  - The contract round-trips.
  - A request in `eur` is still refused.
- `test_a_candidate_carries_plugin_currencies_as_loaded` (:534) puts `aktie`, `xyz` and
  `eur` in a candidate's units, cost and price, and checks the screen too.

## Finding 2: bound the exact-sum context

### The change

`_SUM_CONTEXT` (reader.py:769-778):

- `prec=100` (v4 had `MAX_PREC`);
- traps Inexact, Rounded, InvalidOperation and Overflow;
- Emin and Emax at their limits.

`_exact_sum` (:839-861) does the summing:

1. It leaves out zeros (:850).
2. It adds together the numbers of each magnitude (`adjusted()`, :853). So a number and
   its negation always meet, however each is written.
3. It adds the non-zero parts from the largest magnitude down. A running total that
   reaches zero is replaced by the next part, not added to (:859-860).

`_units` (:826-836) collects the numbers for each (account, currency).

### Why a plain precision cap is not enough

Summing in posting order at `prec=100` breaks three earlier regressions:

- Round 1's `1E+2000 + 0.01 − 1E+2000`: the first addition needs 2003 digits.
- The 1E-5000 cancellation (rounds 2–3).
- The `±1E-999999999999999999` pair next to the cent.

Mutation M2 (below) turns exactly those three tests red. No larger finite precision
fixes the third case: `-0.01 + 1E-999999999999999999` needs 10^18 digits whatever the
precision.

### Why it never runs out of memory

Every addition happens at `prec=100`. When one operand is far smaller than the
precision can show, libmpdec swaps it for a one-digit stand-in. So no addition allocates
memory in proportion to the gap between exponents.

Probe: `1 + 1E-999999999999999999` raises Inexact in about 0 ms at `prec=100`. Under
`MAX_PREC` the same addition raises MemoryError (mutation M1).

### Only the sums a request needs

This is the same class as the round-3/4 ruling: a pathological sum in an account the
request does not need must not abort the request.

- `_candidates` sums the searched account first (:873). It sums the entry's other
  accounts only for a candidate, which carries them (:884-891).
- `_screen` sums only the searched account (:905-908).

`test_a_sum_beyond_the_precision_fails_only_a_request_that_needs_it` (test :770) pins
this:

- An entry has a Depot sum that needs 10^18 digits.
- A request whose candidate carries that sum fails with Inexact or Rounded.
- A request where the entry is not a candidate is answered, and so is the debit screen
  over the Girokonto.

Mutation M3 (sum every account up front) turns it red.

### The regression the ruling names

`test_a_fine_scale_number_beside_cash_is_summed_exactly` (test :747) goes through the
public API. It puts `0E-10000000000` in the searched account next to cash. Two more
cases do the same with `0E-999999999999999999` and with the cancelling pair
`±1E-999999999999999999`.

For each case:

- the net is exactly one cent;
- the postings are carried as loaded;
- the screen lists the entry;
- the contract round-trips.

Each fine leg carries Beancount's own `__automatic__` mark (test :352-354), which keeps
the load clean. Without the mark, `0E-10000000000` makes `read()` itself raise
InvalidOperation during tolerance inference. That is a load failure, outside this slice.

### How net movements are written

The value is always exact. The written exponent can differ from v4's:

- The 1E-5000 cancellation now nets to `-0.01`. v4 wrote `-0.0100…` with 4999 zeros. I
  updated that assertion (test :729).
- A net of zero is written `0`.
- The text does not depend on posting order. Within one magnitude, the exponent is the
  smallest in that group. Across magnitudes, it is the smallest of the non-zero parts.

ch.5 promises exact decimal text, not a particular exponent.

### Added to an existing test this round

`test_a_number_of_any_exponent_is_exact_and_round_trips` gains two legs,
`Zweitkonto 1E+2000` and `Eigenkapital -1E+2000` (test :718-721, :732-733).

They pin the rule that a zero running total is replaced, not added to. `Decimal(0) +
1E+2000` needs 2001 digits and raises Rounded (probe). Summed on its own, `1E+2000` is
just `1E+2000`. Mutation testing showed that no test pinned this rule (M6).

### Known limits

Each of these fails only the one request that needs the sum, with a clean error. The
sum is never rounded, and memory never runs out.

- The non-cancelling rest of a sum needs more than 100 digits, such as `1E+200 + 0.01`
  in one account. This raises Inexact.
- Within one magnitude, numbers that cancel leave a zero at the finest exponent among
  them. That zero can pad the rest of that magnitude past 100 digits. It only happens
  when a number is written with more than 99 digits.

ch.5 §5.1 (05-building-block-view.md:170-175) and the `existing` docstring
(reader.py:226-229) document both.

### Alternatives I rejected, with their cost

- **`prec=100` and sum in posting order.** A one-line diff, but three regressions go red
  (M2).
- **A larger finite precision, still in posting order.** The `±1E-999999999999999999`
  case (`fine2`) still fails, because `-0.01 + 1E-999999999999999999` needs 10^18
  digits at any precision.
- **Integer scaling to the smallest exponent, or `fractions.Fraction`.** Memory grows
  with the exponent gap, 10^10 to 10^18 digits here. That is the MemoryError this
  finding removes.
- **beanquery.** The human ruled it out.

## Finding 3: CostSpec on a plugin posting, refused on purpose

### The choice

I refuse it deliberately and document that in ch.5 §5.1
(05-building-block-view.md:160-164). I neither carry the unbooked cost nor leave it
out.

### The change

`_existing_posting` (reader.py:935-946) raises:

```
TypeError("<file>:<line>: a posting has an unbooked cost (CostSpec), which existing does not carry")
```

The message contains no amount, payee or narration.

### When it fires

The check runs only when the contract carries the entry. It runs through
`_existing_entry` (:918):

- for `ids` (:252), which is evaluated first (:246, before :257 and :261);
- for a candidate (:877).

In `_candidates`, the entry is carried before it is hashed (:877-878). So the error gives
the reader's reason, not the hash's (mutation M8).

The screen carries no entry. Any entry it would list has an ID, so `ids` refuses it
first.

### R2, not R1

- **R2 (chosen):** refuse only a request that would carry the entry. An unbooked cost on
  an entry that no section lists (no ID, outside the window) refuses nothing (test
  :610).
- **R1 (rejected):** refuse every request while the load holds one anywhere (mutation
  M9). That would abort requests that don't need the entry, which is exactly the class
  the round-3/4 ruling forbids.

### Why not carry the cost

- The contract and `identity`'s content-hash encoding would need a form for an unbooked
  cost. That means a new dataclass with parse and serialise, and a new encoding tag.
- Bumping `identity.ENCODING` would change content hashes that already exist.
- v4's notes put the cost at about 110 lines.
- The lot is unknown anyway. Beancount books every cost a ledger file writes before any
  plugin runs, so a CostSpec after booking is a plugin's output that Beancount never
  booked.

### Why not leave the cost out

The contract would then misstate the entry. The content hash would also stop covering
the posting as loaded: two entries that differ only in that cost would hash the same.
Both break "never guess" (proposal 0005 §8.2).

Refusing costs about 10 lines in reader.py and keeps the section honest.

### Regressions

Both tests run on a clean load: `with_plugin` calls `clean()`, which asserts
`errors == ()` (test :79). The helper also asserts that the load holds exactly one
`CostSpec` (test :586-588).

- `test_an_unbooked_cost_refuses_a_request_that_carries_the_entry` (:601) covers two
  cases: the entry is in `ids`, and the entry is a candidate.
- `test_an_unbooked_cost_the_contract_does_not_carry_refuses_nothing` (:610).

## Probe evidence

Beancount 3.2.3, with memory limited by `ulimit -v`. Every input below is on a clean
load unless the row says otherwise.

| Input | v4 | v5 |
|---|---|---|
| Plugin currency `eur` or `aktie` | `ContractError`; the whole request fails | Carried as loaded |
| Plugin currency `""` | `ContractError` | Still `ContractError`: non-empty is kept (decision 1) |
| Plugin account with an empty component | `read()` itself refuses it (coa: `path[1]: must not be empty`). Without an `open`, the load reports an unknown account. | Same |
| CostSpec posting | `TypeError` from the hash ("expected a booked Cost") | Deliberate `TypeError`, only when the entry is carried |
| Automatic `0E-10000000000` in the searched account | MemoryError | Exact (`-0.01`) |
| Automatic `0E-999999999999999999`, or `±1E-999999999999999999` | MemoryError | Exact |
| `1E-999999999999999999` with nothing to cancel, in a sum the request needs | MemoryError | `Inexact` in about 0 ms |
| `0E-10000000000` without the automatic mark | `read()` raises InvalidOperation: the load fails, outside this slice | Same |

libmpdec at `prec=100`, run directly:

- `-0.01 + 0E-10000000000` raises Rounded.
- `0 + 1E+2000` raises Rounded.
- `0E+2000 + 0.01` is `0.01`.
- `1E+200 + 0.01` raises Inexact, and so does adding two 150-digit numbers.
- A single 150-digit number comes back unchanged, because a part with nothing to add to
  never goes through the context.

## Red → green evidence

### C4-verify on the final patch

This is the project's own runner, `engine/scripts/run-verify.sh`.

| Leg | Ran | Failed | Collection errors |
|---|---|---|---|
| Green (fix applied) | 86 | 0 | 0 |
| Red (production hunks reverted) | 86 | 86 | 0 |

Verdict: `PDCA-EVIDENCE: C4 PASS`.

### The final test against v4's production code

I rebuilt v4's source from `iteration-v4/patch.diff` and ran this round's test against
it: 12 failed, 74 passed. Each failure has the reason the carry-forward names:

- `eur` and `aktie`: ContractError.
- Both unbooked-cost refusal cases: v4's message comes from the hash.
- The exponent test: `-0.0100…`.
- The three fine-scale cases and the beyond-precision case: MemoryError.
- The two `""` parse rows: v4 says "not a currency name".
- The parse acceptance test: ContractError on `eur`.

The test that an unbooked cost the contract does not carry refuses nothing passes on v4
too, because v4 also refused only when it carried the entry. Mutation M9 shows that this
test pins R2.

### Mutation table

Each mutation ran through the nox test session with its own bytecode cache.

A first batch without separate caches wrongly reported a pass for M5. The M4 and M5
files are the same size and were written in the same second, so Python reused the M4
`.pyc`. Every mutation was rerun with separate caches; the results below are from that
rerun.

| Mutation | Result |
|---|---|
| M0: none (control) | 86 passed |
| M1: `prec=MAX_PREC` | Red: beyond-precision test (MemoryError) |
| M2: posting order, no grouping | Red: round 1's 2003-digit case, 1E-5000, and `±1E-10^18` (Inexact) |
| M3: sum every account up front | Red: the "fails only a request that needs it" test (Inexact) |
| M4: no skip for input zeros | Survives: the zero-part check (:859) also drops a zero group, so the skip is a second guard |
| M5: no zero checks at all | Red: the exponent test and all three fine-scale cases (Rounded) |
| M6: add to a zero total instead of replacing it | Red: the exponent test (`0 + 1E+2000` raises Rounded) |
| M7: group by exponent, not `adjusted()` | Survives (decision 6) |
| M8: hash before carry | Red: the candidate unbooked-cost case (message) |
| M9: R1, refuse any unbooked cost in the load | Red: the "does not carry, refuses nothing" test |
| M10: strict currency on carried values | Red: `eur`, `aktie`, the two `""` parse rows, parse acceptance |
| M11: strict account on carried values | Red: parse acceptance (`Lebens:mittel`) |

## Gates

The target's own gates, run through `./engine/nox.sh` with `PDCA_WORKTREE` set:

- **`nox -s gate`:** all 8 sessions pass:
  - `gate` itself;
  - fmt;
  - lint;
  - types (mypy, 74 files);
  - test-3.14 (2478 passed, 15 deselected);
  - licences;
  - typos;
  - docs.
- **`check-testenv-collect.sh`:** PASS, 2490 tests collected in the book image.
- **`fmt -- --fix`:** no changes.
- **gitleaks:** run as the pre-commit hook does (`gitleaks stdin --no-banner --redact
  --ignore-gitleaks-allow`), it is clean over all six touched files and `patch.diff`.
- **Machine-local files:** no touched path matches the hook's
  `forbid-machine-local-files` pattern.
- **typos:** it flagged `entrys` in a test name. I renamed the test
  `test_parse_takes_entry_accounts_and_currencies_as_loaded`.

## Refuting my own test

**(a) Genuine red? Yes.**

- C4's red leg fails 86 of 86 with the production hunks reverted.
- The 12 regressions added this round fail against v4's production code, each for the
  reason the carry-forward names.
- Every design choice in the fix, except M4 and M7, turns a test red when mutated.

**(b) Production path? Yes.**

- Every reader regression goes through the public API: `reader.read()`, then
  `Reading.existing(request)`.
- Beancount 3.2.3 loads real files from `tmp_path`.
- The plugin is a real module, loaded the way `tests/ledger/test_export.py:300-311`
  does it.
- The parse tests go through `contracts.parse_existing` and `serialise_existing`.
- There is no mock, stand-in or copy of production code.

**(c) Fixture includes the fault? Yes.** Each fixture holds the exact failing element
from the carry-forward, on a clean load (`clean()` asserts `errors == ()`, test :79):

- plugin `eur` legs next to the hand-written match;
- `0E-10000000000` in the searched account next to cash;
- a real `CostSpec` posting added by a plugin, with the helper asserting the load holds
  exactly one (test :586-588);
- a sum that needs 10^18 digits, in a candidate.

## Decisions for the human

1. **Empty plugin currency.**
   - What happens: `""` loads clean, but a request that carries the entry still fails
     with `ContractError`. I kept the carry-forward's wording, "non-empty text".
   - To carry it as well: drop `non_empty=True` at contracts.py:311, :325 and :402, and
     the two `""` parse rows (test :984, :986).
2. **A `:` inside a carried account component.**
   - Parse now accepts it, following the ruling.
   - A10's refusal still holds for the request (test :978-979).
   - The reader never writes one.
3. **`TypeError` for the unbooked-cost refusal.**
   - It matches the reader's other errors for a loaded value the contract can't carry
     (reader.py:832, :834, :965).
   - The alternative is a dedicated exception class.
4. **How net movements are written.**
   - The value is always exact, but the written exponent can differ from v4's.
   - For example, `-0.01` instead of `-0.0100…`, and `0` for a zero net.
5. **100 digits of precision.**
   - This is the ruling's example value.
   - A statement amount needs at most 21 digits.
6. **M7 survives.**
   - Grouping by `adjusted()` instead of by exponent only matters when numbers that
     cancel are written with different exponents and one of them is longer than 100
     digits.
   - Pinning it would need a literal of 200 or more digits in a test, so I left it
     unpinned.
   - The comment at reader.py:851-852 says why the code uses `adjusted()`.

## Housekeeping

- Scratch probes, logs and mutation scripts are in the worktree's `.pdca-tmp/`. They
  are untracked and not in `patch.diff`.
- `tests/ledger/test_existing.py` is marked intent-to-add (`git add -N`) so that
  `git diff` includes it.
- Nothing is committed or pushed, and no PR is open.
- The bundle has two copies of the test, `tests/ledger/test_existing.py` and the flat
  `test_existing.py`, which was stale from an earlier round. Both are identical to the
  test in `patch.diff`.
- Beyond `brief.md`, I read `iteration-v4/` (the patch, notes, SUMMARY and check-*
  files) and searched the v1–v3 SUMMARY and check files. The carry-forward points to
  them ("Full previous attempt preserved in iteration-v4/"), and its findings cite v4
  line numbers.
- No NEEDS-HUMAN external dependency. Beancount 3.2.3 is in the target's environment,
  and Docker was available for testenv-collect.
