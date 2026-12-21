# Result — issue 35 / reader-existing-contract

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Goal, not a defect. The pipeline may not import `beancount` (AGENTS.md;
  `tests/test_import_boundary.py`), so it cannot see what is already in the ledger. It
  needs the versioned `existing` contract (§4.4) to match a statement line to an entry
  instead of creating a second one. That contract is built from one load of the ledger. The
  reader decides no claims and no origins. Neither `contracts.py` nor `reader.py` on main
  has it (`src/autobook/book/reader.py:5`, `src/autobook/contracts.py:6`: it "arrives
  with" a later step).
- Success criterion: Part A's criteria A1–A10 and Part B's criteria B1–B6 (below) all
  hold, proven through the reader's public API by tests that build synthetic ledgers in
  `tmp_path`.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 
  - The `existing` contract in `src/autobook/contracts.py`: dataclasses,
    `parse_existing`/`serialise_existing` and the JSON helpers, under the same rules as
    `coa`/`corpus`: no float, no bool for a number, no missing or unknown field, and a
    version constant.
  - The reader in `src/autobook/book/reader.py` builds it from the single load `read()`
    performs, for a typed request passed in after the load.
  - Docstrings that say `existing` "arrives with the matcher" are updated.
  - The threat model gains a line: `existing` carries ledger payee and narration to the
    pipeline, in process (`.oss-scanner/threat_model.md:451-452`, whose rule is that every
    change that lands code updates it; `docs/design/architecture/14-threat-model.md`).

  / out of scope:
  - Any pipeline use of the contract: #36 (`match_existing`), #7 (correlation), #127
    (trade and settlement screens).
  - Bookmarks (#238).
  - `autobook export --contract existing` (export has no source of search windows).
  - Staging, and any write.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — N/A — close disposition (no patch to verify)
- C3 Change: none — patch.diff
- C4 Verification (red→green): none — N/A — close disposition (no patch to verify)
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — N/A — close disposition (no patch to verify)
- T2 Shape: none — N/A — close disposition (no patch to verify)
- T3 Runtime: none — N/A — close disposition (no patch to verify)
- T4 Contribution: none — N/A — close disposition (no patch to verify)
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

# Advisory review — SKIPPED (close disposition)

The reviewer leaf was skipped: this bundle's Plan concluded a close / no-fix disposition (split), so there is no patch to review.

- NEEDS-HUMAN — Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.


## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.
- [x] **A transaction the user wrote with a flag other than `*` or `!` is silently left out of every section, so its movement can be booked twice.** The cause is the allowlist at `src/autobook/book/reader.py:769`, together with `src/autobook/contracts.py:111-112`. Beancount's lexer accepts any of `! & # ? % P S T C U R M` as a transaction flag. I probed the reader with a ledger holding `2026-03-02 # "x"` (and in turn `?`, `%`, `&`, `M`, `R`), moving `Aktiva:Girokonto` by `-42.90 EUR`:
- [x] **High once #36 consumes it (double-booking); latent today.** `src/autobook/contracts.py:112` (`ENTRY_FLAGS = ("*", "!")`), used at `src/autobook/book/reader.py:770-774`. The rule decides "someone wrote this" by the entry's flag, and a hand-written flag can say otherwise. The ledger's other writers (the user, an editor, Fava) control the flag. Beancount 3.2.3 loads hand-written transactions with flags such as `#`, `?` and `P` without error. I checked this with a synthetic ledger: `2024-01-05 # "Shop" "x"` / `Assets:Bank -10.00 EUR` / `Expenses:Food 10.00 EUR`. That load succeeds, and the entry is then missing from `ids`, `candidates`, `screen` and `settlement`. Once #36 runs `match_existing` on this contract, a statement line for that movement finds no candidate and is created again: the movement is booked twice. The same goes for an Autobook-created entry the user re-flags `#` or `?` (Fava lets users flag entries freely): it drops out of `ids`, which the idempotency and read-back steps will look up by ID. Going the other way, a pad's `P` entry carries the pad directive's own `filename`/`lineno` (checked), so the flag is the only marker. A hand-written `P` therefore cannot be told apart from a loader entry. A transaction a plugin generates with flag `*` (forecast-style) is eligible, although nobody wrote it. The brief settles eligibility as `*`/`!`, so this needs a human decision. Options:
- [x] external dependency: a C4 verify script that runs against this target's pytest config. `engine/scripts/run-verify.sh:209` passes `-m "not applier and not live_paperless"`. The target registers only `live_paperless` and sets `--strict-markers` (`pyproject.toml`, `[tool.pytest.ini_options]`). So pytest stops with `Unknown marker(s) in '-m' expression: applier`, and the gate reports `PDCA-UNVERIFIABLE: 0 tests ran`. **C4 gave no evidence for this bundle.** It would fail the same way for any bundle on this base.
- [x] **Criterion (2) cannot be tested against the contract as designed.** It says "Adding unrelated lines above the hand-written entry changes its reported line". The design gives file and line only to `ids` entries, which are Autobook entries carrying a valid `autobook-id`. The candidate field list (brief, Design, `candidates`: claim key, content hash, fingerprint, date, flag, payee, narration, postings, net movement, trade flag) has no file or line. So the hand-written entry has no "reported line" anywhere in the contract. Do will either invent a line field on candidates, which is unplanned contract surface, or weaken the assertion. The planner should pick one: add `file`/`line` to candidates, or rewrite (2) as "content hash and claim key unchanged", which is what the issue's *Done when* asks for.
- [x] **No criterion covers the `screen` section, and its request cannot express "own sign".** Criteria (1)–(9) cover `ids`, `candidates`, `settlement`, the round trip and load errors. None of them checks `screen`. That is the whole §7 amount-independent payload, which the issue's update calls out ("the raw movements per searched account, in that account's sign and currency, as a list of occurrences with each ID's ledger-wide count"). Also, the screen request is `(account, currency, date_from, date_to)`, with no sign. Yet the contract promises "every movement in that account's own sign" (brief, Design `screen`; 0005 §4.4 at `sources/0005-beancount-ledger.md:303`, "in each searched account's own sign and currency … a credit in the destination of a debit line"). The reader cannot filter by a sign it is never given. The brief should either add a sign (or the line's direction) to the screen request, or state that the reader returns both signs. It should also add a criterion with red→green coverage: two occurrences of one copied ID are not collapsed, a wrong-sign or non-Autobook entry is excluded, and the ledger-wide count is right. As written, a Do that ships an empty or wrong `screen` passes every gate.
- [x] **The trade-evidence flag is promised "exactly as §18.1 defines it", but the stated inputs cannot compute §18.1, and criterion (6) tests only 2 of its 5 branches.** §18.1 *What other lines may not take* (`sources/0005-beancount-ledger.md:3556-3567`) also needs:
- [x] **The brief never says which transactions are eligible to be candidates.** It says "every transaction whose net movement … equals the amount" and never defines the flag scope. Beancount's loader produces transactions nobody booked: padding `P`, summarisation `S`, transfers `T`, conversions `C` and unrealised `U` (the reader's own comment at `reader.py:101-104`). There are also unconfirmed `!` entries. A pad-generated `P` transaction moving the source account by exactly the line amount would become a match candidate. Matching against it would leave the bank movement booked nowhere. The brief should either state the rule (for example, exclude loader-generated flags, and decide on `!`) or record it as an Open question. A criterion should pin whichever choice is made.
- [x] **The brief freezes v1 of the contract without the bookmark rule that §8.2 makes part of candidate eligibility.** §8.2 says candidates are "dated after the source account's **bookmark** in that currency … An entry on or before the bookmark … is never a new candidate" (`sources/0005-beancount-ledger.md:1430-1432`; also AGENTS.md *Ledger leads*). The brief puts bookmarks out of scope. That is fine today, because only the writer (step 5) creates them. But it also records "the request shape above … is version 1" as *Settled at Plan*. That leaves #36 with no way to apply the bookmark rule: neither the reader nor the contract carries bookmarks. The brief should either list a follow-up, with an issue id, that adds bookmarks to `existing` (with the version bump it implies), or say explicitly that #36 must not ship without it. Otherwise #36, which depends on this bundle, inherits the gap silently.
- [x] **A small hidden change to the shape of the `Reading` type.** The design keeps the loaded entries privately on `Reading`, which is `@dataclass(frozen=True)` at `reader.py:163`, "the way it keeps `_loaded`". The brief says the shape of `read()` is unchanged. That holds only if the new field has a default, `repr=False` and `compare=False` like `_loaded` (`reader.py:183`). Otherwise `Reading` equality and repr start covering the whole entry list. Today only `read()` builds `Reading` (`reader.py:214`), so the risk is low. It is still worth naming in the brief, so that Check can confirm the field is not a positional field without a default.
- [x] C1 Spec — Confirm the merged and closed/rejected history for the changed documentation and new test path so earlier decisions carry forward. The brief records the reader and contract path search, and the supplied target has one base commit (`brief.md:21`).
- [x] C3 Change — Approve the version 1 contract for its downstream consumers and decide whether the ID entry projection is sufficient for idempotency. Tags, links, and posting flags affect the fingerprint but are unavailable as fields in the projected entry (`src/autobook/book/reader.py:898`, `src/autobook/book/identity.py:70`, `src/autobook/book/identity.py:85`).
- [x] A user-written transaction with a flag other than `*` or `!` is invisible to every section (`src/autobook/book/reader.py:783`, `src/autobook/contracts.py:112`). Beancount accepts `?`, `#`, `%` and `&` as transaction flags, and its loader never generates any of them (`beancount/core/flags.py` lists only P/S/T/C/M plus `*`/`!`).
- [x] **High once consumed (double-booking / identity uniqueness); accident, not attacker; unconfirmed, because Beancount is not installed in this sandbox.**
- [x] external dependency: verify-markers — C4-verify's pytest selector names a marker this target does not register, so C4 ran 0 tests; the red→green evidence below comes from the target's own nox runner

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
