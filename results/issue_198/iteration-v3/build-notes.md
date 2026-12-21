# Build notes — #198, review-file spec (review part, child A), iteration 3

## Base and files

Base: the lane worktree at `eb0a431` (`67232fc` with #186 folded). Source pins are
`67232fc:path:line`, or `eb0a431:path:line` for the folded 0005. `v1.md:N` means the
patched `docs/design/specs/review-file/v1.md`.

`patch.diff` touches the same three files as before:

| File | Change |
|---|---|
| `docs/design/specs/review-file/v1.md` | new, 967 lines (891 in iteration 2) |
| `docs/design/specs/README.md` | new, unchanged since iteration 1 |
| `docs/design/README.md:23-31` | replaces `67232fc:docs/design/README.md:23-28`, unchanged since iteration 1 |

There is no test file, as the brief says. The patch is docs only, so C4-verify reports
UNVERIFIABLE.

Approach: I applied iteration 2's `patch.diff` (`git apply --check`, then a clean apply on
`eb0a431`) and made targeted edits for the carry-forward's implementation findings. I did
not rewrite anything else. `v1.md:1-146` is byte-identical to iteration 2; the first edit
is at `:147`.

## Carry-forward: what changed and why

### 1. C5 / adversary: R2 and R5 disagree on an entry that is both a destination-search candidate and settlement evidence

**The finding.** Take a transfer from a settlement account and an entry the source's exact
search misses but the destination search finds. The settlement screen also holds that
entry, because it moves the settlement account in the window. For such an entry:

- R2 called it destination-only, so `u` aborts, and the amount column shows the movement
  in the destination account (+200).
- R5 and R1's settlement rule made `u` legal and showed the movement in the source account
  (−203).

The renderer and the parser could therefore disagree on the amount, and on whether `u` is
accepted.

**The fix removes the cause.** It defines one searched account and makes the source
account win, so no tie-break is bolted on:

- **R1 *One line per entry*** (`v1.md:166-170`): the searched account is decided once,
  together with the kind. It is the source account wherever a screen found the entry
  there (the exact search, the settlement screen or §7's amount-independent screen), and
  otherwise the destination account.
- **R2 *Destination-only*** (`v1.md:348-351`): "destination-only" now means found by no
  screen of the source account. Before, it meant "not by searching the source account",
  which ignored the settlement screen. R2's `u`-abort and its reason, that the entry is
  not in this line's closing-balance check, are now true for every entry they cover.
- **R2 *An entry that is also settlement evidence*** (`v1.md:364-381`, new) pins all four
  ambiguous points:
  - one line, kind `m`/`e` by the source predicate, with no destination comment;
  - the amount column uses the source account, per R1's settlement rule;
  - the entry is recorded in `shown.settlement` (source) **and** in `shown.exact`
    (destination), so `a` covers both;
  - `u` is R5's judgement, recorded under `unrelated` under the source account.
- **Example:** E2 gains row `b1c2d3` (`v1.md:683-689` prose, `:710-714` lines). It is the
  adversary's own counterexample: Verrechnung −203,00 / Girokonto +200,00 / Gebuehren
  +3,00.
- **Cases:** C82 (`:849`, what is written and recorded) and C83 (`:850`, `u` accepted and
  recorded under the source account). The R2 *Observable* (`:383-386`) also names it.
- **Evidence:**
  - the settlement screen holds "every entry in that account within the match window …
    at any amount" (`eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md:3200-3207`);
  - the match window is ±5 days (`eb0a431:…/0005:1360`).

I ruled out the opposite precedence, where the destination wins and `u` aborts. Under it,
the user cannot judge settlement evidence unrelated, although 0005 §18.1 offers exactly
that decision for every entry of the settlement screen. The closing balance would stay
deferred, which is the failure the reviewer named.

### 2. T5: E2 and C21 disagreed with the duplicate screen

**The finding.** `c5d6e7`'s two July 31 entries (Girokonto +200) sat inside `6f2e88`'s ±5
day destination window (July 30). The reverse also held: `c5d6e7`'s destination search
reached `6f2e88.e17c3a9d05b28`. An independent renderer could not produce E2 as printed.

**The fix.**

- `c5d6e7` moves to 2026-08-20 (`v1.md:715-717`): its row line and its candidate line,
  with IDs unchanged. The prose (`:689-692`) says why.
- The windows now separate every E2 row:
  - `a07c31` 07-22, window 07-17..07-27;
  - `6f2e88` 07-30, window 07-25..08-04, with its fee entry on 07-29;
  - `b1c2d3` 08-12, window 08-07..08-17;
  - `c5d6e7` 08-20, window 08-15..08-25.

  No row's destination search, settlement screen (one-hop rule included:
  `eb0a431:…/0005:3208-3211`) or amount-independent screen reaches an entry shown under
  another row.
- **New text** (`v1.md:638-641`): each example is its own ledger. Within an example, every
  entry a row's screens find is shown under that row.
  - I first wrote "no row's screens find an entry shown under another row". That is false
    for E1, where two rows deliberately see one conversion entry (C2, C55). I reworded it
    before running the checks.
  - The "own ledger" clause also closes a cross-example overlap. If E2 and E3 shared a
    ledger, E3's combined entry on Verrechnung (07-24) would fall inside `a07c31`'s window.

### 3. E3 did not name `77b3c5`'s source account

**The fix** (`v1.md:724-727`): "`77b3c5`, a line of `Aktiva:Bank:Girokonto`, a
single-currency source account, so its offer is `no_create`, not `no_create_multi`". C49
can now be derived from E3 alone.

I did not name `3e4f5a`'s source account. Its offer is `evidence_only` either way, and
naming it would add a fact that no case needs.

### 4. Security (High): an approval could bind to an entry the file never showed

**The fix removes the cause, and adds a fail-closed guard.**

- **Cause**, in R3 *Every shown entry is on a line* (`v1.md:472-477`, new):
  - every entry in any `shown` member MUST be on exactly one of the row's `lines`;
  - `review-file` MUST NOT record in `shown` an entry it writes no line for.
- **R1's table** gains a last row (`v1.md:147`): "Any other row whose screens found an
  entry: an exact candidate, a destination-search candidate, or an entry of §7's
  amount-independent transfer screen". A one-sentence note (`:149-151`) makes the table
  exhaustive. This covers the reviewer's "transfer amounts disagree" row (0005 §7,
  `eb0a431:…/0005:1293-1311`).
- **Guard:** `decide` MUST abort on `a`/`m` on a row whose record breaks the invariant
  (`:475-477`). It costs one sentence. If the record is wrong, the approval still never
  binds to an unseen entry.
- **Cases:**
  - C84 (`:851`): the reviewer's `f1a2b3` scenario. `review-file` writes the line and
    records the entry in both `lines` and `shown.transfer`.
  - C85 (`:852`): a nonconforming record with `a` → exit 5.
- **Left open:** this answers iteration 2's left-open bullet, "whether an ordinary
  transfer row … shows candidate lines …; v1 does not require it". I removed that bullet
  and recorded the choice as open question 16 (`:914-919`), to confirm.

### 5. Security (Low): the canonical `units` form of a line amount

The reviewer said to fold this in if the patch was rebuilt, and it was.

- **R3 *The amount of a line*** (`v1.md:461-467`): a line amount is the exact decimal sum
  of the postings, with as many decimal places as the summed amount that states the most,
  never in exponent form and never computed through a float.
- **Example:** `0.125 + 0.0010` → `"0.1260"`.
- **Case:** C86 (`:853`).
- **Open question 18:** `:924-926`.

I chose the example so that the sum is not a whole number of cents. `10.005 + 0.0050`, for
instance, gives 10.01, which `amount_cents` would hold instead.

### 6. C4-ci red (`nox -s docs`) is environmental, and I did not work around it

- **Which links fail.** Both earlier frozen attempts failed only on the two links from
  `docs/design/README.md:23-24` into the new, untracked `docs/design/specs/`.
- **Why.** The harness rebuilds the gate tree with a plain `git apply` (autobook-pdca
  `src/pdca_harness/worktree.py:280`), and `docs_links.py` resolves links only against
  `git ls-files` (`eb0a431:.github/docs-check/docs_links.py:291,306`).
- **It will recur** in this iteration's C4-ci. The patch cannot fix it without dropping the
  links criterion (2) requires, or turning them into inline code, which criterion (6)
  forbids.
- **My run with the files staged is green** (below), including the full `nox -s gate`.

NEEDS-HUMAN: C4-ci `docs` is red only on the two links into the untracked
`docs/design/specs/`. Re-run the gate with the new files tracked (`git add -N
docs/design/specs` after the apply), or override it at sign-off.

### Not addressed (deferred to the human by the driver; not build work)

These are the items in `deferred-findings.json` and the iteration-2 adversary's [human]
items:

- prior art (C1/T5);
- the #186 fold provenance (this build ran on `eb0a431`, which contains the
  `pdca-integrate: issue_186` commit);
- the "trade booked twice / no record of the proposed automatic match" design gap: it
  changes the *Kept from v3* `baselines` shape, which Plan binds;
- the UX question "a file `review-file` itself wrote aborts after `a` because of a `u` it
  wrote" (adversary, tagged [human]).

## Please decide at sign-off

Still open from iterations 1 and 2:

1. **E3 `3e4f5a`'s history** (`v1.md:727-731`): rejected under the offer `full`, and only
   later held back by the FX-leg gate. Is that sequence possible?
2. **Stored shape for other-currency evidence** (open question 13), with the `(split)`
   compare rule.
3. **`units` for a shown line amount that is not whole cents.** This iteration adds its
   canonical form (item 5 and open question 18).
4. **The offer name `no_create_multi`** (open question 15).
5. **Orphan rules are absent until #199.** v3's *Orphaned rows* text goes to #199.
6. **v3 question 16** (does `review-file` write `m` again?) is now open question 12, for
   #199.
7. **The widened point-1 wording for `full` rows** (C80), from iteration 2.

New in this iteration:

8. **Open question 16:** every `shown` entry is on a line, so a row queued only by a
   destination or amount-independent screen shows candidate lines. Does this answer agree
   with yours?
9. **Open question 17:** the source account wins when the destination search and the
   settlement screen find the same entry.

## Amendments to v3 (`v3:<line>` → `v1.md:<line>`)

The iteration-2 table still holds for every row up to `v1.md:146`, which is unchanged.
Rows past `:146` moved:

| v3 | v1.md now | What |
|---|---|---|
| 95-96, 101 | 101-113 | Point 1: the offer enumeration |
| 116-117 | 129-135 | Precedence preamble (iteration 2) |
| 120-129 | 137-147 | Point 1: the R1 offer table. **Iteration 3:** last row `:147` and exhaustiveness note `:149-151` |
| 132 | 153 | Point 1: the no-create comment |
| 166-170, 898 | 185-188, (gone) | The `identity.py` link and clause are dropped |
| 178, 185-191 | 196-248 | Point 4: amount rules, `(split)` form (`:224-242`) |
| (after 241) | 300-303 | Point 2: exactly one `u` |
| 243 / (after 256) | 305 / 319-323 | Point 3 |
| 360, 361 | 449, 450, 455-467 | Points 1 and 4: R3 `offer` and `lines`, line amount. **Iteration 3:** `units` form `:461-467` |
| 504-506 | 520-526 | Point 3: the R5 abort clause is limited to `full` |
| 508-510 | 528-535 | Point 1: `s`/`x` "where the row's offer allows them" |
| 539-540 | 562-565 | Point 3: `review-file` writes `-` only under `full` |
| 572-577 | 581-602 | Point 1: the R6 no-create paragraph and the §1 / §18.1 reading |
| 593-594 | 618-620 | Point 1: the R6 observable |
| 610-611 | 636-637 | The parser's tests are owned by #194 |
| 679-682 | 727-731 | Point 1 + E3: backstory only |
| 805-807 | 862-865 | Open question 2 no longer rests on `identity.py` |

New in iteration 3, not v3 amendments but additions answering review:

| v1.md | Addition |
|---|---|
| 166-170 | R1: the searched account is decided once |
| 348-351, 364-386 | R2: the destination-only definition; the settlement-evidence overlap |
| 472-477 | R3: every shown entry is on a line |
| 638-641 | Conformance: each example is its own ledger |
| 683-692, 710-717 | E2: `b1c2d3` added; `c5d6e7` moved |
| 724-727 | E3: `77b3c5`'s source account |
| 849-853 | C82-C86 |
| 914-926 | Open questions 16-18 |

I also removed the left-open bullet about ordinary transfer rows (iteration 2's
`v1.md:865-867`).

## Case coverage (criterion 4)

| Brief item | Cases |
|---|---|
| Point 1: `x` / `s` on `2c3d4e` | C56 / C57 |
| Point 1: `x` on a Waehrungskonto no-create line | C58 (also C59, C60) |
| Point 2: `a` + two `u` | C67 (also C68) |
| Point 3: rejected automatic match, `?` + `u` | C69 |
| Point 4: GBP entry shown as kind `e`, in `shown.settlement`; `m` aborts | C70, C71 |
| Point 4: recording case | C72 (also C73, C81) |
| Offers and precedence | C12, C40, C49, C61, C62, C77 |
| The parser ignores the comment and the account column | C51, C52, C60 |
| Candidate ID, kinds `m` / `e` | C63 |
| One line per entry, `m` wins | C10, **C82** |
| Amount column; `(split)` | C11, C64, C73, C81, **C82** |
| Read-only fields compared | C5, C66, C81 |
| Description not compared | C65 |
| Unknown candidate ID, real line kept | C4 |
| Indistinguishable candidates: one line, a count, `m` aborts | C16-C19 |
| `baselines` shape | C74, **C84** |
| Empty vs none | C22, C23, C75 |
| No float | C76, **C86** |
| Rejected FX-held row is `evidence_only` | C40 |
| Rule-excluded row is no-create | C49, C51, C56, C77, C78 |
| **Carry-forward:** destination/settlement overlap | **C82, C83** |
| **Carry-forward:** every shown entry on a line | **C84, C85** |

## Criterion 6: link check with the new files staged (in the lane worktree)

```
== untracked
docs/design/README.md:23: broken link: specs/README.md
docs/design/README.md:24: broken link: specs/review-file/v1.md
docs_links: 159 relative links in 42 Markdown files, 2 broken
exit=1
== staged (intent-to-add)
docs/design/specs/README.md
docs/design/specs/review-file/v1.md
docs_links: 176 relative links in 44 Markdown files, 0 broken
exit=0
lint_docs: OK (7 ADR(s) checked)
lint exit=0
```

Red control: I broke one link and one 0005 anchor in the staged `v1.md` with `sed`, then
reverted both with `sed`. The file's sha256 is identical before and after.

```
docs/design/specs/review-file/v1.md:961: broken link: ../../adr/0004-NOPE.md
docs_links: 176 relative links in 44 Markdown files, 1 broken
exit=1
11 fragments, 1 unresolved
  missing: 81-queu
exit=1
restored-identical
docs_links: 176 relative links in 44 Markdown files, 0 broken
exit=0
```

Afterwards I reset the index (`git reset -- docs/design/specs`).

## Criterion 8: anchor check (0005 with #186 folded, `eb0a431`)

```
python3 -I results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md docs/design/proposals/draft/0005-beancount-ledger.md
11 fragments, 0 unresolved
anchors exit=0
```

The grep `0005[^ ]*:[0-9]+` over `v1.md` finds no match (exit 1). The grep for "no
specification yet" in `docs/design/README.md` finds no match either (exit 1).

## Gate and hooks

- **`./engine/nox.sh gate`** (the autobook-pdca runner, `PDCA_WORKTREE` set to the lane
  worktree, new files `git add -N`'d) exited 0 and ran 8 sessions, all successful:
  - gate, fmt, lint, types;
  - test-3.14: 1969 passed, 1 skipped, 15 deselected;
  - licences, typos;
  - docs: 176 links in 44 files, 0 broken.

  The log is `.nox-gate.log` in the worktree. It is untracked and not in the patch.

  After the full gate, I re-wrapped one over-long line in R2 (`v1.md:351-352`), with no
  change to the text and no change to the line count. I then re-ran `./engine/nox.sh docs
  typos`: both sessions succeeded. The anchor check (11 fragments, 0 unresolved) and
  pre-commit also passed again, and `patch.diff` was regenerated from that tree.
- **`pre-commit run --files`** on the three files: both gitleaks hooks passed, and the
  machine-local-files hook had nothing to check.
- **`git apply --check -R`** of `patch.diff` against the patched tree, with the files
  staged, passed. So the diff is exactly the tree's change.
- **Criterion (7):** every new name is synthetic: `b1c2d3`, `f1a2b3`, `Uebertrag mit
  Entgelt`, `Aktiva:Bank:Tagesgeld`, `6c1d8a4f2b97`. There is no IBAN, bank, counterparty
  or employer.

## Refuting my own checks

- **(a) Genuine red?** Yes, as far as a docs change allows:
  - on the base, `docs/design/specs/` is absent and "no specification yet" is present;
  - with the new files untracked, `docs_links` is red;
  - breaking a link or an anchor inside the new `v1.md` turns both checks red (above).

  None of this proves the *rules* are right. That is for review and sign-off. Each
  carry-forward finding is pinned by a conformance case (C82-C86) that #32 and #194 must
  implement; nothing executes them yet.
- **(b) Production path?** Yes. The runs used the target's real `docs_links.py`,
  `lint_docs.py`, nox gate and pre-commit hooks, plus the bundle's anchor script. There is
  no code under test.
- **(c) Fixture includes the fault?** Yes. The faults are in the examples themselves:
  - the overlap entry is E2's `b1c2d3`;
  - the unseen-entry row is C84 and C85;
  - the red control breaks a link inside the staged `v1.md`, the file the harness gap
    would skip.
