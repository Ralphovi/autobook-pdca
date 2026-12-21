# Adversarial review — issue 42 / rules-file-and-precedence

Scope: `patch.diff` against `$PDCA_TARGET` (the patch is applied there). How I attacked it: I re-ran the
bundle tests from a sandbox copy of the target. I ran 33 hand-written mutants of
`src/autobook/pipeline/rules.py` against `tests/test_rules.py`. I also ran direct engine probes on split edge cases.

## Evidence (red → green)

- **Red is real but blunt; the mutants make up for it.** `gate-logs/C4-verify.log`: all 159
  `tests/test_rules.py` tests fail in the red leg, every one with `ModuleNotFoundError` (the module does not exist yet). So
  red only proves the tests import the module inside their bodies, as the brief requires. It does not prove any single
  behaviour. To check behaviour I mutated the production engine in place (not a copy). 31 of 33 mutants were killed,
  including all of these:
  - the flag bypass for kNN, memo and trade lines;
  - a flag above tier 1;
  - no priority narrowing, and conflicting rules accepted;
  - a negative remainder, or a fixed-only mismatch, let through;
  - no currency, open-date, close-date or destination-is-source check;
  - `not_auto` ignored;
  - the mode and owner checks dropped;
  - the split sign flipped;
  - the clearing-account reservation dropped;
  - the source and sign filters dropped;
  - the conflict report ignoring creditor IDs;
  - unknown keys echoed in errors.

  I could not show that the green leg passes for the wrong reason.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/rules.py:728`: whether rules disagree is decided on
  `(rule.target, rule.splits)`, but no test pins the `splits` half. The mutant
  `len({rule.target for rule in deciding}) > 1` **survives all 159 tests**. Under that mutant, two creditor-ID split rules at the same priority, `s1`
  (`Expenses:A` fixed 1000 + remainder) and `s2` (`Expenses:A` fixed 2000 + remainder), both have
  `target=None`. They "agree", and `s1` decides with `pre_markable=True`. That breaks criterion (2), "if they disagree on the
  target, the row is queued", for split rules. The current code behaves correctly: my direct probe gets
  `rules-disagree (s1, s2)`. So this is a missing test, not a wrong result. Add a split-vs-split
  disagreement case (and a split-vs-target one) to the criterion (2) tests.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/rules.py:757-773` (pinned by
  `tests/test_rules.py:410`, id "nothing left over"): when the fixed postings use up the whole line, the
  `remainder` posting is booked as **0 cents**, and the row stays `pre_markable=True`. Probe: a 4000-cent debit with
  `{A fixed 4000, B remainder}` gives `[(Giro, -4000), (A, 4000), (B, 0)]`, pre-markable. In practice this is the
  insurer dropping one part of a bundle: the template no longer fits the line, yet a zero-amount posting to
  `Hausrat` is pre-marked `a` instead of reaching a human. Proposal 0005 §6.1
  (`0005-beancount-ledger.md:994-996`) and the brief only require an exact sum, which holds, so this is not a defect
  against the spec. The choice needs a human: keep a zero remainder, drop it, or queue the row (`split-mismatch`)?
  The same path lets a 0-cent line with a remainder-only template produce two 0-cent postings, pre-marked.
- `src/autobook/pipeline/rules.py:495`: `held_out = { coverage = true, correct = true }` is refused
  today (`type(count) is not int`). But the mutant that swaps in `isinstance` survives, so nothing pins the refusal of a
  boolean. It is low value, and the brief's criterion (8) only asks for floats to be refused. I note it but do not raise it.

## Refutation attempts that failed

- **Ambiguity flag (criterion 1).** A flagged row can be pre-marked only by tier 1 (`rules.py:642-651`). A flagged
  trade line is queued (`:793-794`). A flagged kNN-only row proposes with `pre_markable=False`. Every bypass mutant
  was killed.
- **Priority reordering tiers.** `_top` is applied to each tier separately (`rules.py:630-632`), so `priority` can never lift a tier-4
  rule above tier 1. At the default priority, the queue-on-disagreement rule is the same as `mining.apply_candidates`
  (`mining.py:422-424`).
- **Trade lines (criterion 7).**
  - kNN is never consulted, because the trade branch returns before it (`rules.py:635-639`).
  - A conflicting creditor-ID, memo or split rule queues the line, since a split rule's target is `None`, which is not the clearing account.
  - With no clearing account, the line is still marked a trade line and queued.
  - A trade rule's `others` is narrowed by priority, which matches 0005 §6's wording "would decide it otherwise"
    (`0005-beancount-ledger.md:838-840`).
- **Leaking personal data.**
  - TOML errors keep only the line number (`rules.py:298-309`).
  - An unknown key is shown only if it has no digit (`:154`).
  - Flag errors carry the index, not the word.
  - `OSError` messages carry `strerror`, not the path.
  - `repr` hides account, amount, token and creditor ID.
  - `ConflictReport` holds only ids and tiers.
- **Privacy check (criterion 9).** One descriptor plus `fstat` (no time-of-check/time-of-use race). `O_NONBLOCK` stops a FIFO from blocking. The owner and `& 0o077` mode checks
  run before parsing, and both mutants were killed.
- **Money.** `type(...) is int` refuses floats and bools in `cents`. Postings are integer and sum to zero for both
  `out` and `in` (the sign-flip mutant was killed). Fixed postings above the amount are refused.
- **The second creditor-ID extractor the brief bans.** There isn't one. `read_creditor_id` wraps the existing `_read_creditor_id`
  (`mining.py:193-200`), and `mining_rows` now calls it.
- **Removing `classifier.classify`.** Nothing in the target imports or calls it. The edits to `tests/test_knn.py` and
  `tests/test_skeleton.py` are the ones the brief allows.

<!-- pdca:leaf-complete -->
