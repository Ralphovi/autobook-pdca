# Adversarial review: issue 204 (v4), applied/repaired cells, pre-marking and held matches

## The red→green evidence, re-run

I re-ran the four binding checkers, the harness's own `results/issue_19{8,9}` and
`issue_203` scripts. I ran them read-only, with `python3 -I`, against the patched
`target/docs/design/specs/review-file/v1.md` and against BASE (`git show HEAD:` of the same
path, the folded pre-fix base).

- (T) patched: exit 0. 61 rows, 3360 cells, 0 uncovered, 0 with more than one outcome.
- (R) `--diff BASE patched --own Status=applied --own Match=repaired`: exit 0. 1120 owned cells,
  1120 changed, 0 problems. BASE against BASE: exit 1, "owned cell still interim … and 1095
  more", so the red is real. The precondition `--interim` on BASE: 1568 deferred, 0 problems.
- (K) patched: 19 pins, 0 failing. BASE: 19 pins, 9 failing. The red is real.
- (8) anchors: 13 fragments, 0 unresolved. (P) grep: `0`.
- The extra §10.3 citation for the pause ("a rebind that `apply` has not validated",
  v1.md:979ff) is grounded: 0005 `:1674-1675`.

I could not refute the mechanical evidence. One weakness, which is not this patch's: the pin
`Status=pending,skipped,rejected,unverified,applied; Match=repaired => unreachable` already
passes on BASE, because BASE's text "unreachable — interim" starts with `unreachable`. That pin
cannot go red, and only (R) guards those 560 cells. That is enough here.

## Refutation attempts on the design text

- NEEDS-HUMAN [human] — **Omitting a held row brings back a decision that another file has
  since reversed.** The decoding is at `docs/design/specs/review-file/v1.md:728` and `:740-748`,
  and is restated at `:967`. Stage 1 decodes "the file does not list the row" as `match` on the
  held entry, whatever the row's state is under the lock. E6 keeps several reviews current at
  once (C25, C141).
  - The concrete case: F10 is written while `c9e2d5` is `approved` with its match held. F1 is
    then saved with `x` on `c9e2d5`, so the row is `rejected` and Q is released. The row still
    records `chosen`, since `:802` lists `rejected` with `chosen`. F10 is then saved **without**
    `c9e2d5`. That decodes `match` on Q, and `:813` (`rejected`/`chosen`/`match`) records the
    chosen match: the row is `approved` again, and Q's claim is taken again. G2's relaxation by
    `count` (`:906-916`) accepts this, because Q and its copy number 2.
  - The same happens after F1 is saved with `?`. That withdrawal (`:804`) leaves the row
    `pending` with Match `none`. F10 without the row then re-approves the match through `:813`.
  - For a pre-marked row, omission decodes `omitted`, and `:802` holds the row as it is ("a
    `rejected` row stays rejected"). So `:967`'s statement that this is "the decision the
    unchanged file of a pre-marked row gives" is true for `?`, but false for "without the row".
  - The brief mandates "omitted keeps the match" (decision 1). It only considered an `approved`
    row, and its pins cover only `Status=approved`. The builder cannot narrow this without
    making the decoding depend on live state or adding an axis, and the brief forbids both. So a
    human has to choose: accept the revival, or limit held `omitted`→`match` to a row that is
    still `approved` with that match.
- NEEDS-HUMAN [human] — **The held-match comment says `x` "withdraws" the match, but `x`
  rejects the row.** The comment's content is set at `v1.md:956-966`, with F10's comment line in
  E6. C32 (`v1.md:1554`) states the outcome of `x`: `rejected`, no approval. A withdrawal under
  §10.3 and `:804` returns the row to `pending`, so the two differ.
  - Under a held row, `?` and omission both decode `match`. So no edit of the held review gives
    the plain §10.3 withdrawal that clearing a pre-marked `m` gives (C26). The user can only
    reject (`x`), skip (`s`), create (`a`) or pick another line (`m`).
  - A user who follows the comment to "withdraw" ends up rejecting the bank line instead.
  - The brief wrote this wording, so the patch conforms to the brief. Whether the comment should
    name `s`, or say "reject", is a product decision.
- I tried to show a stale review deciding a `repaired` orphan through decision 2's no-op
  (`v1.md:853`). C159 accepts F8, which showed the orphan on Q, saved `?` while the current
  orphan is on Q'. That departs from the brief's wording "a review that showed the current
  orphan". The outcome is a `no-op`, though, and it keeps the claim and the approval, so the
  invariant ("may only refuse … never withdraws") holds. I found no failing case.
- I tried to get past L3 (`v1.md:881-892`) by restoring and then re-editing the same Q, so that
  `orphaned_claim` equals `matched_entry` and a stale F8 passes. The claim really is the same
  identity, and an `m` on F8's out-of-date Q' line would still fail G2's fingerprint check. I
  found no failing case.
- I tried to make G2 refuse an `applied` Same=`yes` retry while the claim is orphaned (`:840`,
  `:841`). G2 (`:896`) reaches only outcomes that record a `match` or `confirm`, and those cells
  are no-ops. That is consistent, so I could not refute it.
- I tried pin (a) and C150 (`applied`/`search` with `a` under `held_match` `null`). Under the
  *Same* definition at `:769-775`, a create on a row recorded as a confirm is Same `no`, so the
  file exits 5 at `:843`. I could not refute it.
- I tried the cells that are reachable only in theory, `applied`/`none` with
  `confirm`/`match`/Same `yes`, and `applied`/`search` with `create`/Same `yes`. Both are now
  `no-op` (`:840`), where BASE had `exit 5`. Neither can be reached under `:769-775`, and a no-op
  records nothing, so I found no harm.

Apart from the two design findings above, I found no input that breaks the patch. The
reviewer's (T)/(R)/(K)/(8)/(P) pass reproduces.

<!-- pdca:leaf-complete -->
