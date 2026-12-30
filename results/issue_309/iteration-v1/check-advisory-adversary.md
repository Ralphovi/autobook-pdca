# Adversarial review: issue 309, own-entry-dash-keeps-judgement

The core rule in R5 held up: I found no input that breaks it. I found one gap in a new case, and two points for sign-off.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:2836` (C213, the `autobook-id` variant): the stated route to the variant does not always lead there. The case says `resolve --reject` released the other purchase line's claim on T, "so that `3b5d7f` found T as its `search` match". But `propose` searches again for a `rejected` row too, and where it finds exactly one candidate it brings the row back with that entry as its match (`docs/design/proposals/draft/0005-beancount-ledger.md:2877-2880`, `:2920-2924`). Lines are searched by post date, then proposal ID, and the first match claims the entry (`src/autobook/pipeline/correlator.py:158-162`, `:169`). **Failing case:** the rejected line has the same date as `3b5d7f` (2026-09-08, T's date in E4) and a proposal ID that sorts before it. The next `propose` gives T back to the rejected line, and `3b5d7f` never holds T, so the variant's setup does not exist. One clause fixes it, for example that the rejected line's proposal ID sorts after `3b5d7f`'s, so `3b5d7f` is searched first. The rule itself is not affected.
- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:2836`, `:859`: the patch departs from criteria 4 and 6 of the brief, and the brief looks out of date rather than the patch wrong. The brief wants C213 to save `x` on `3b5d7f`, get `rejected`, and then show `u` on the line in the next review. On this base no review file can reject a row (`v1.md:856`), so C213 uses `s` instead, and C213 is listed in the `skip` row of the decide table. The `s` outcome agrees with C191 (`v1.md:2819`). Two things follow. The case no longer shows a visible `u`, only the content of the review record. And check (c), the freeze, is not empty as the brief requires: it prints the changed `skip` row, and nothing else. Please confirm the substitution.
- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1502-1503`: two limits that the brief leaves to sign-off. (1) A user who clears a `u` on the own entry's line gets exit 0 and the judgement stays, with nothing in the specification telling them so. R5 still says "v1 accepts **one** limit here" (`v1.md:1514`), and question 54 (`v1.md:3246-3251`) covers only a `held_match` with `chosen`, so this second limit is not listed as one. (2) The rule also covers a create through its proposal ID (`v1.md:1500-1501`), but no case shows that branch. Accept both, or ask for an open question and a case.

## Evidence

- Re-run here: check (a) gives 0 on the base and 2 on the patched file. Check (d) prints nothing, and L4 is word for word unchanged. Every row of the decide table is the same apart from its case list.
- Not re-run: check (b), because its two scripts under `results/issue_199/` are not in my inputs. My own comparison of the table rows covers the same claim that no outcome changed, but not the scripts' other checks.
- `C4-ci` is green (`gate-logs/C4-ci.log`), but for a change to one Markdown file that says nothing about whether the rule is right. `C4-verify` is unverifiable, as the brief expects. There is no executable red→green proof: the "red" is a reading of the old R5 text, and I agree with that reading.

## Attempted to refute, could not

- **Own entry deleted, edited, or its `autobook-id` removed:** the rule compares staging with the recorded `entries` (`v1.md:1495-1502`). Neither depends on the loaded ledger, so the loss changes nothing.
- **Protecting too much:** C195's U7, and C214 with the fee's `u` cleared, still end the coverage of the other line (`v1.md:1504-1511`, `:2823`, `:2837`).
- **C214 against L4:** the first `u` on the fee is allowed, since the own entry is still in the ledger and on another line. After the deletion, L4 leaves out the fee's line because the judgement covers it (`v1.md:902-911`).
- **C214's fee as evidence:** it is in the row's settlement account and one day from the row, so it is settlement evidence at any amount (0005 §18.1, *The settlement screen*).
- **C213 with C192's last file:** a reapproval gives the row no new revision (C179), so that file is still current and is not refused with exit 3.

<!-- pdca:leaf-complete -->
