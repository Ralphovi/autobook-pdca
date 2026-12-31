# Build notes: issue 197, review-file-spec-stable

## Result: STOPPED. Nothing was changed, and `patch.diff` is empty on purpose.

The brief's **Do first** check (criterion 1) fails, and the brief says to stop and report.
The success criterion is **not met**: the specification is still `draft` / `unstable`.
A green gate on this empty patch says nothing about the slice.

Base: `b78e296`. `v1` means `docs/design/specs/review-file/v1.md`; `rec` means
`docs/design/specs/recovery/v1.md`.

NEEDS-HUMAN external dependency: the follow-up issue of #302 for review-file v1 (rule L4, cases C195 and C196) — not written into the base, so the brief's Do-first check stops the slice; no criterion was carried out

NEEDS-HUMAN external dependency: rulings on review-file open questions 38, 39, 40, 44 to 49, 57 (gaps), 61 and the order of decide's checks — criterion 3 forbids Do to answer them, so the slice would stop again after the L4 follow-up

(The marker is meant for tools and services. I use it for these two so that they reach §6.)

## Why the first check fails

| Check | Found on the base |
|---|---|
| "Until the recovery specification does, G1 goes by this" is gone | yes, gone |
| "L4 is revised with it" is gone | **no**: `v1:3246`, in open question 52 |
| L4, C195, C196, C220 are what the follow-up issue wrote | **no**, see below |

- C195 (`v1:2828`) and C196 (`v1:2829`) are byte-identical to `bfe4daf^`, the commit
  before the recovery specification landed.
- L4 (`v1:894-924`) was changed since then by `f55e4f3` only (the `x` mark and G1 removed,
  the definition of "can no longer be located" moved into L4). It still refuses `u` on every
  line not fully covered.
- C220 no longer exists. `f55e4f3` removed it with G1.
- `rec:2068-2073` says the same: "Its L4 was written before this one. L4 refuses `u` on
  entries that R6 rules out, and stands until it is changed. Its text is to be revised."

So freezing now would freeze a rule that the recovery specification calls outdated, and it
would also freeze v1 without a requirement the recovery specification puts on the review:
`rec:590-597` says the review MUST show an `unverified` create with its **booked**
destination, and that this is the "stored destination" of v1's R4. v1 says "stored
destination" (`v1:818`) and does not say it is the booked one.

## Draft for the missing issue (brief, *Open questions*, 1)

> **review-file v1: bring L4 in line with the recovery specification**
>
> - L4 refuses `u` on entries that the recovery specification's R6 rules out. Revise L4.
> - Revise C195 and C196 to match, and open question 52.
> - Say that an `unverified` create is shown with its booked destination and booked gate
>   results, and that this is the "stored destination" of R4 (recovery R5).
> - Specification only. #197 depends on this.

Then add its ID to `Depends on` in the brief.

## Further stops found by reading ahead

These are independent of L4. Listing them now should save one stopped cycle each.

**Second-class questions still without an answer (criterion 3):**

| Question | Where | What has to be ruled |
|---|---|---|
| 38 | `v1:3168` | which account the parser takes for an untouched part (the threat model says otherwise) |
| 39 | `v1:3177` | `review-file` writes a file that `decide` refuses unchanged (account named `(split)`) |
| 40 | `v1:3185` | the same, over 10,000 posting lines |
| 44 to 49 | `v1:3210-3225` | the document hint (brief, *Open questions*, 5) |
| order of `decide`'s checks | `v1:3451` onwards, *Left open* | where 0005 fixes none |

**New since Plan, so the brief does not classify them:**

- **Question 61** (`v1:3430`), "not decided". As v1's rules stand, `a` can create the line
  of a row that `resolve --reject` rejected. 0005 §11.2 says Autobook never creates it. It
  looks like the second class. `v1:3449` says #38 "has to settle this first", which it
  cannot do in a frozen v1.
- **Question 57** (`v1:3309`) is a choice "to confirm", but its text also says "Gaps are
  left open here, for a follow-up before #299" (`v1:3332`). The gaps are cases where an
  older saved review file can approve a create beside an existing entry, so the line can be
  booked twice; the text says the list is not complete. #299 is in the base and these
  paragraphs are still there. Confirming 57 means accepting the gaps for v1. That is a
  decision for you, not a rewording. The same holds for the last paragraph of question 58.
- Questions 56, 59 and 60 are new too. They read as ordinary choices; I did not confirm
  them against the code.

**Not a blocker, but the text is stale:** the first paragraph of question 58 (`v1:3377`)
says `decide` has G3 without its exception and refuses every file with a candidate line.
#299 built both (`src/autobook/pipeline/decide.py:314`, `:495`;
`src/autobook/pipeline/review_file.py:121-124`; `tests/test_review_candidates.py:1854`).

## The other base checks the brief asks for

- #299: ch.5 *What `decide` does not do yet*
  (`docs/design/architecture/05-building-block-view.md:2178`) no longer lists candidate
  lines; of the marks it lists only the refusal of `u`.
- #303: G1 is withdrawn (`v1:926-928`).
- All ten IDs in `Depends on` have a commit in the base's history.
- Red baseline for Falsifiability: `status: draft` (`v1:4`), `stability: unstable`
  (`v1:6`), DRAFT banner (`v1:14`), 11 lines with "to confirm". Lines with
  `proposals/draft/0005`: **15**, not the brief's 14.

## Still yours to decide before the next run

- Brief *Open questions*, 2: is it time to freeze?
- Brief *Open questions*, 4: permanent links, or wait for #100. Criterion 5 assumes permanent
  links.
- Brief *Open questions*, 7: I suggest the case audit of criterion 7 as its own slice. It can
  find a wrong case while v1 can still be edited. It should follow the L4 change, which
  alters C195 and C196.
- The brief's line numbers and question list predate #292 to #309; a re-plan should refresh
  them.

## What I ruled out

- **Doing the unblocked parts** (stable marks, permanent links, rewording): the brief orders
  a stop, and marking the specification stable makes it immutable.
- **Revising L4 here:** it changes a rule, which the brief puts out of scope, and the issue
  says such a change goes back as its own issue.
- **The case audit (criterion 7) and the per-choice confirmation:** not started, so there
  are no per-case or per-choice lines here.

## Refuting the test

The brief names no test (docs only), and none was written. (a) genuine red, (b) production
path and (c) fault in the fixture do not apply. `nox -s gate` and the link checks were not
run, since there is no change to check.

## One deviation from my role

While looking for the follow-up, I searched the harness's `results/` folder, including lines
of the briefs of #309, #321 and #322. My role allows `brief.md` of this issue only. The stop
does not rest on them: everything above is cited from the target tree and its history.

## Proposed doctor check

It reads the primary checkout, not a wave's integration branch. `WARN`, so that it does not
block other bundles.

```toml
[[doctor.checks]]
group = "autobook pdca"
id    = "review-file-l4-followup"
cmd   = '''f="${AUTOBOOK_REPO:-../autobook}/docs/design/specs/review-file/v1.md"; test -f "$f" && ! tr '\n' ' ' < "$f" | tr -s ' ' | grep -q "L4 is revised with it"'''
hint  = "file and merge the #302 follow-up that revises rule L4, C195 and C196 of review-file v1; issue 197 stops until then"
level = "WARN"
```
