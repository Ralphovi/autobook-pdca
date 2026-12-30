# Build notes — issue 206 / fx-confirmation-per-candidate

`0005` = `docs/design/proposals/draft/0005-beancount-ledger.md`. "Base" is the worktree
HEAD `d4cc6a1` (`main` at `3e067b0` plus #208). "Patched" is base plus `patch.diff`.

**Precondition (#208 first): met.** Base §8.2 has the held-match exception
(`0005:1566-1567`, "a chosen match the review recorded as **held**"). The new text goes
into that paragraph.

## What changed (0005 only, 18 added / 5 removed, two hunks)

| Base | Patched | Change |
|---|---|---|
| `0005:1552-1555` (§8.2) | `0005:1552-1556` | The list of rows that show candidate lines now also names the candidate whose **own postings** the gate would hold back. |
| `0005:1555-1556` (§8.2) | `0005:1557-1569` | The rule itself, right after "`m` on exactly one candidate line is that row's match decision". |
| `0005:3061-3063` (§12 *Status*) | `0005:3074-3076` | "a §7 FX confirmation (there only on the lines §8.2 names)": a reference, not a second statement of the rule. |

Why the opening list changed too: the new text defines "holds the row back" as the verdict
on the postings *proposed for the row*. Without the change, a row whose only ground is a
single-currency candidate the gate would hold back is missing from the list. It would
then be "any other row", where every `m` aborts (base `0005:1570-1571`), and the paragraph
would contradict itself.

Criterion 1, by patched line:

- candidate's ground, that line alone: `0005:1557-1559`; the two grounds: `0005:1559-1561`
- other candidates, new choice aborts (exit 5): `0005:1561-1563`
- same choice seen again, on whichever line: `0005:1563-1565`
- gate holds the row back, any candidate line: `0005:1565-1568`
- what "holds the row back" means: `0005:1568-1569`

## Carry-forward from iteration 1

The finding carried over is that C4-verify exits 77 because the patch has no test. It names
no defect in the wording. The brief says "Test file: none" and expects exit 77, and its
criterion 3 allows only 0005 in the diff. So there is **no test this time either**, and
C4-verify will exit 77 again. No production code reads this paragraph; a test that greps the
proposal for a phrase would only prove that the phrase is there. A human settles this item
by accepting the evidence below. Another rebuild cannot change it.

I built from the brief alone and did not open `iteration-v1/`, so I have not compared this
wording with the previous one.

## Evidence

- Red to green on the brief's measure, `grep -c 'only because'`: base `0`, patched `1`
  (`0005:1558`). This is a proxy; criterion 1 is checked by reading.
- `nox -s gate` through `engine/nox.sh` on the final text: exit 0, all 8 sessions passed
  (3196 tests passed, 15 deselected). A first run failed in `types`, `test` and `licences`
  because the sandbox blocked pypi.org; the passing run had package access.
- Commit hooks: `gitleaks stdin` on the file, as the hook calls it, finds nothing. The other
  hook rejects file names this patch does not touch. I did not run `pre-commit` itself.
- `git diff --numstat` lists 0005 only (18/5). Hunks are in §8.2 (`0005:1441-1604`) and
  §12's *Status* paragraph.

## Criterion 4: every hit in the patched 0005

The search ran over the whole file with any whitespace or markup between words, so terms
split over two lines are included, and ignored case. Line = where the hit starts.

The two deciding passages:

- §7, patched and base `0005:1313-1325`: "the gate is applied both to the matched entry's
  postings and to the postings the row's rule or classifier proposes … and if either would
  hold the row back, the match becomes a chosen match that needs `m`. The same holds for
  **any row the FX-leg gate holds back** that resolves against an existing entry, also one
  that moves a single currency (a EUR transfer into a multi-currency account the user booked
  by hand): it is confirmed with `m` as a chosen match, never matched automatically."
  **Agrees.** It says which *match* needs an `m`, not which lines take one. It uses "hold the
  row back" for both verdicts, which is why §8.2 says what the words mean *here*.
- §8.2, base `0005:1567-1570`, patched `0005:1580-1583` (`0005:1564-1566` in the brief):
  "The same choice seen again is a no-op on an applied row, or that row's approval on one not
  yet applied; a different one on an applied row needs `autobook undo`." **Agrees**,
  unchanged; the new text limits only a *new* choice and points here.

**FX confirmation**

| Line | Verdict |
|---|---|
| 1790 (§10, chosen matches in a batch; split over two lines) | agrees: an `m` the parse accepted is the row's approval; does not say which lines |
| 2736 (staging, `match_source`) | agrees: names the source only |
| 3075 (§12 *Status*) | **changed**: could be read per row; now refers to §8.2 |
| 3333 (invariant, `match_existing`) | agrees: "as §8.2 defines it" |
| 3498 (review revisions) | agrees: which rows are proposed again |

**chosen match**

| Line | Verdict |
|---|---|
| 1306 (§7, multi-currency candidate) | agrees: speaks of the candidate |
| 1317 (§7, provisional match) | agrees: quoted above |
| 1322 (§7, row the gate holds back) | agrees: quoted above |
| 1330 (§7, trade predicate and two currencies) | agrees: about that candidate |
| 1341 (§7, multi-currency source) | agrees: `m` on every line, kept in the new text |
| 1557 (§8.2) | the sentence the new text follows; unchanged |
| 1575, 1580 (§8.2, identity; held exception) | agrees: conditions after the line is accepted |
| 1587 (§8.2, *A held match*) | agrees: a held match is the same choice, not a new one |
| 1788, 1795 (§10, batch; held match at apply) | agrees: no line named |
| 1877, 1995 (§10, apply check; read-back) | agrees: validates the recorded entry |
| 3332 (invariant) | agrees: refers to §8.2 |
| 3498 (review revisions) | agrees |
| 3689 (§18.1, "§7 makes it a chosen match") | agrees: per candidate |

**candidate line**

| Line | Verdict |
|---|---|
| 1556 (§8.2) | unchanged; the new text follows it |
| 1566 (§8.2) | new text |
| 1583 (§8.2, "any other row aborts") | agrees: the new text says "like an `m` on any other row" |
| 3074 (§12 *Status*) | **changed**, as 3075 above |
| 3799 (§18.1, what the specification settles) | agrees: how lines are shown |

**FX-leg gate**

| Line | Verdict |
|---|---|
| 138, 3380 (phases) | agrees: disposition of lines, no `m` |
| 522 (admission) | agrees: the currency list the gate reads |
| 915 (tiers) | agrees: precedence over other tiers |
| 1155 (transfer pairing) | agrees: disposition only |
| 1319 (§7) | agrees: quoted above |
| 1554 (§8.2) | **changed**: the candidate's own postings are now in the list |
| 1560, 1565 (§8.2) | new text |
| 1918, 1922 (apply, transfer sides) | agrees: counterparts of created rows |
| 2694, 2729, 2791 (staging columns) | agrees: what is stored |

**held back**: 138, 3379 and 3946 agree. They are about lines a phase does not book yet, or
an FX purchase out of scope until then.

**holds the row back**: 1555 is the opening list, **changed**; 1565 and 1568 are new text.
No other hits.

**hold the row back**: 1317 agrees, quoted above.

Outside 0005, chapter 6 (`docs/design/architecture/06-runtime-view.md:44`) already words it
per candidate and does not change.

**Known and expected:** open question 23 of the review-file specification
(`docs/design/specs/review-file/v1.md:2519`) still says "this is v1's own decision, not what
0005 states". That is out of date with this patch until #197 closes it. The specification is
out of scope here.

## Ruled out

- **Rewording §7 as well** (`0005:1319`, "any row the FX-leg gate holds back"), so that the
  phrase has one meaning in the whole file. Criterion 3 keeps every hunk in §8.2 or §12, and
  §7 does not contradict the rule. §8.2 defines the phrase for itself instead.
- **A separate paragraph for the rule.** The brief puts it in this paragraph, right after the
  match-decision sentence.

## Refuting my own test

There is no test, so these are answered for the reading check:

- **(a) Genuine red?** Yes for the text: no sentence on base limits `m` to one candidate of a
  §7 FX confirmation, and the brief's grep gives `0`. The gate is green on both sides and
  proves nothing about the rule.
- **(b) Production path?** Not applicable: only a proposal changes, no code.
- **(c) Fixture includes the fault?** Not applicable. The case from the issue (a
  single-currency candidate beside a multi-currency one) is decided by `0005:1561-1563`.
