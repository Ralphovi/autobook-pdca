# Security review (advisory): issue 35 / reader-existing-contract

**Untrusted inputs this diff touches:** the ledger's entries as loaded, which threat model *Where untrusted input enters* item 4 covers (the ledger's other writers: editors, Fava, plugins). These are flags, `autobook-id` metadata, payee and narration, and postings. The request (`ExistingRequest`) is typed and comes from the pipeline, so it is trusted. No command emits or parses the contract yet: `Reading.existing` (`src/autobook/book/reader.py:223`) is its only caller. So nothing below can reach the ledger today. Every finding is **latent until #36 consumes the contract**, and I rated each one by the harm it causes once #36 does.

## Findings

- NEEDS-HUMAN [human] — **High once #36 consumes it (double-booking); latent today.** `src/autobook/contracts.py:112` (`ENTRY_FLAGS = ("*", "!")`), used at `src/autobook/book/reader.py:770-774`. The rule decides "someone wrote this" by the entry's flag, and a hand-written flag can say otherwise. The ledger's other writers (the user, an editor, Fava) control the flag. Beancount 3.2.3 loads hand-written transactions with flags such as `#`, `?` and `P` without error. I checked this with a synthetic ledger:
  `2024-01-05 # "Shop" "x"` / `Assets:Bank -10.00 EUR` / `Expenses:Food 10.00 EUR`.
  That load succeeds, and the entry is then missing from `ids`, `candidates`, `screen` and `settlement`. Once #36 runs `match_existing` on this contract, a statement line for that movement finds no candidate and is created again: the movement is booked twice. The same goes for an Autobook-created entry the user re-flags `#` or `?` (Fava lets users flag entries freely): it drops out of `ids`, which the idempotency and read-back steps will look up by ID.
  Going the other way, a pad's `P` entry carries the pad directive's own `filename`/`lineno` (checked), so the flag is the only marker. A hand-written `P` therefore cannot be told apart from a loader entry. A transaction a plugin generates with flag `*` (forecast-style) is eligible, although nobody wrote it.
  The brief settles eligibility as `*`/`!`, so this needs a human decision. Options:
  - an allowlist of the loader's flags (`P S T C U`), excluding those and keeping every other flag;
  - refusing or reporting an entry whose flag is neither `*` nor `!`, never dropping it silently.

  Either way, test it: today `tests/ledger/test_existing.py` covers only `*`, `!` and the pad's `P`.
- NEEDS-HUMAN [impl] — **Low/Medium once consumed; accident, not attacker.** `src/autobook/book/reader.py:803-805` with `src/autobook/contracts.py:251` (`Search.amount_cents` accepts `0`). A `Search` with `amount_cents=0` returns every eligible entry in the window that touches the account and nets to zero there. An example is an entry with postings `Assets:Bank -100.00 EUR` and `Assets:Bank 100.00 EUR`, plus an offset elsewhere. AGENTS.md calls such entries *unevidenced*, and they must defer completion rather than be claimed. Admission does not reject a 0.00 OFX line (`pipeline/admission.py` has no zero check), so a zero-amount fee notice could match and claim one. The fix is cheap: refuse `amount_cents == 0` in `Search.__post_init__`, or never yield a zero net as a candidate. Add a test with a 0.00 search over a self-cancelling entry.
- NEEDS-HUMAN [impl] — **Threat-model currency (T2 gate, unverifiable).** `.oss-scanner/threat_model.md:451-457`. The *Ledger package → reader* bullet still says the reader "emits the chart of accounts and the corpus". The patch updates chapter 14 (`docs/design/architecture/14-threat-model.md`, new row on payee/narration in `existing`) but not this file, and the file's own rule (`:16-18`) says each change that lands code updates it. Add `existing`: what it carries (payee, narration, postings, `autobook-id`, file and line), that it stays in process, and the flag-based eligibility rule from the first finding.

## Checked, no finding

- **Money:** sums are exact under `_EXACT` (MAX_PREC, traps on `Inexact`) at `reader.py:715-726`. Cents come from integer arithmetic (`contracts.py:640-655`, now signed; `_cents` keeps `abs` at `reader.py:705-706`). Units, cost and price travel as exact decimal text. `parse_existing` refuses floats, bools, NaN or Infinity, huge exponents and non-canonical text (`contracts.py:617-637`). No float on any path.
- **Proposal-ID pattern:** `autobook-id` counts only when it is a `str` and passes `PROPOSAL_ID.fullmatch` (`reader.py:753`), so a non-string, lower-case or trailing-newline value is the user's. The test covers an invalid value (criterion 4).
- **Identity:** claim keys and fingerprints use `identity.content_hash`, never `hash_entry`, file or line. Candidates carry no position; only `ids` carries file and line.
- **Currency in matching:** candidate and screen keys are `(account, currency)` (`reader.py:802`, `:810`). The screen-sign convention is defined at `contracts.py:114-117` and matches `(number < 0) == (sign == "debit")`.
- **Load-error gate:** `existing()` refuses on any error, like `coa()`/`corpus()` (`reader.py:223-227`), and `_entries` is `None` unless the load is clean (`:263`). The `errors` field in the contract is therefore always empty.
- **Privacy:** payee and narration from the ledger were already in `corpus`. Nothing prints, logs or sends the new contract, and no error message quotes an entry.
- **Boundary:** the new `beancount` imports are all inside `book/`.
- **Writes:** none. The reader still only reads.
- **Gate note (not a security finding):** C4-verify is `unverifiable` because of a harness marker error (`Unknown marker(s) ... applier`, `gate-logs/C4-verify.log`), not because of the patch. The red/green check on the new tests was therefore not observed.
<!-- pdca:leaf-complete -->
