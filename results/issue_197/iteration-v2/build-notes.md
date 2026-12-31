# Build notes: issue 197, review-file-spec-stable (round 2)

## Result: STOPPED again. `patch.diff` is empty on purpose.

The success criterion is **not met**. The specification is still `draft` / `unstable`.
Rebuilding will not change this: what is missing is decisions and an issue that only a human
can supply. The base is the same commit as in round 1, `b78e296`, so the same check fails.

`v1` = `docs/design/specs/review-file/v1.md`; `rec` = `docs/design/specs/recovery/v1.md`.

NEEDS-HUMAN external dependency: the follow-up issue of #302 for review-file v1 (rule L4, cases C195 and C196) — not in the base, so the brief's do-first check in criterion 1 stops the slice; none of criteria 1 to 8 is met

NEEDS-HUMAN external dependency: rulings on review-file open questions 38, 39, 40, 44 to 49, 57 (its gaps), 61 and the order of `decide`'s checks — Do may not answer them (criterion 3, *Scope*), so the slice stops again after the L4 follow-up without them

(The marker is meant for tools and services. I use it so that both reach §6.)

## The carry-forward finding

It asks for "a candidate that satisfies the documentation criteria". None can be built on
this base within the brief:

- Criterion 1: if one of the do-first checks fails, "Do stops and reports it".
- The success criterion is "in one change", so a partial patch does not meet it either.
- The missing part is a rule change, which *Scope* excludes. The deferred findings of round 1
  give the L4 revision to the human as well.

I therefore did not produce a patch just to give the verifier something to read. A
partial one that is accepted would close #197 with the specification still open. One that
says `stable` would freeze the outdated L4 for good.

## The do-first checks, run again

| Check | On `b78e296` |
|---|---|
| "Until the recovery specification does, G1 goes by this" is gone | yes; G1 is withdrawn (`v1:926`) |
| "L4 is revised with it" is gone | **no**, `v1:3246` (question 52) |
| L4, C195, C196, C220 are what the follow-up issue wrote | **no** |

- C195 and C196 (`v1:2828-2829`) have the same hash at `57a9443`, before the recovery
  specification (`0732923^`) and now.
- C220 is withdrawn (`v1:2233-2237`), so the brief's check of it no longer applies.
- `rec:2068-2074` confirms it: L4 "refuses `u` on entries that R6 rules out, and stands until
  it is changed. Its text is to be revised."

## What you need to do, in this order

**1. File this issue and add its ID to `Depends on`.**

> **review-file v1: bring L4 in line with the recovery specification**
>
> - L4 (`v1:894-921`) refuses `u` on every uncovered line once the row's own entry can no
>   longer be located. Recovery R6 (`rec:702` onwards) says which entries cannot be that
>   entry. Decide whether L4 lets `u` pass on a line whose entries are all ruled out.
> - Revise C195, C196 and question 52 to match. The two may come out differently: R6's file
>   rule rules entries out for a create only (C195), not for a match (C196).
> - Say that a review shows an `unverified` create with its booked destination and the gate
>   results of the booked postings, and that this is the "stored destination" of R4
>   (`v1:818`; `rec:590-597`).
> - Specification only. #197 depends on it.

**2. Rule on these.** The rulings can go into the same issue or one of their own.

| Question | Where | What is to be decided |
|---|---|---|
| 38 | `v1:3168` | the account of an untouched part when another part of the split was edited; the threat model disagrees with the parser |
| 39 | `v1:3177` | a staged account named `(split)`: `review-file` writes a file that the parser refuses unchanged |
| 40 | `v1:3185` | the same with more than 10,000 posting lines |
| 44 to 49 | `v1:3210-3225` | the document hint; the brief recommends leaving its form free |
| Order of checks | `v1:3465-3477` | which exit code wins when a file fails several checks of `decide` |
| **57** | `v1:3332-3372` | **accept or close the known double-booking gaps**; see below |
| **61** | `v1:3428-3449` | how the file keeps `a` from creating a line that `resolve --reject` rejected; the text says #38 must settle it "first", which it cannot do in a frozen v1 |

57 and 61 are newer than the brief, so its classes do not cover them. Neither do they cover
56, 59 and 60, which read as ordinary choices to confirm; I have not checked those three.

**On 57.** The text calls the gaps "for a follow-up before #299", but #299 is in the base and
the gaps are still open. The first one is visible in the code: at
`src/autobook/pipeline/decide.py:494-498` the refusal applies only where the account was
*not* typed over. So an older review, saved with `a` and a typed account that changes no
search, is recorded as a create even when the entry is no longer merely offered. By the
specification `apply` can then book the line beside the existing entry. I read this in the
code and did not run it. I suggest closing it before the freeze.

**3. Re-plan the brief.** Its line numbers, its question list and some counts are old: v1 has
232 case rows (not 216), 15 lines with a link into the 0005 draft (not 14), and 11 lines with
"to confirm". Two questions of the brief are also still yours: whether to freeze now
(*Open questions*, 2) and permanent links against waiting for #100 (4).

**4. Consider making the case audit (criterion 7) its own slice**, after the L4 change and
before the freeze. It can find a wrong case while v1 can still be edited.

## Already false in v1 (more than rewording)

#299 built these, and v1 still says they are missing. The L4 issue could correct them too.

| v1 says | The code |
|---|---|
| `decide` "does not have the exception yet" (`v1:1084-1085`, `v1:3377`) | it does: `decide.py:311-333`, used at `:495` and `:889` |
| the offered match's comment "is not written yet" (`v1:2080`, `v1:3377` onwards) | the renderer writes it: `review_file.py:124`, `:673-675`; test at `tests/test_review_candidates.py:1675` |

(`decide.py` and `review_file.py` are in `src/autobook/pipeline/`.)

## What I ruled out

- **Revising L4 or answering a question here.** Both are new semantics, out of scope.
- **Shipping only the safe edits** (stale sentences, permanent links, other documents). See
  *The carry-forward finding*.
- **The per-choice list, the case list, the search list and the link list** of criteria 1, 4,
  5 and 7: not started. The L4 change and the rulings alter what they would cover.

## Refuting the test

The brief names no test (docs only), and I wrote none, so (a) genuine red, (b) production
path and (c) fault in the fixture have no "yes" to record. I did not run `nox -s gate` or any
link check, since nothing changed. A green gate on this bundle describes the base only.

## Sources beyond the brief

I also read round 1's notes and reviews, `deferred-findings.json` and the issue text in
`notes.json`. The stop rests on the target tree alone.

## Proposed doctor check

It reads the primary checkout, not a wave's integration branch, hence `WARN`. I have not
run it.

```toml
[[doctor.checks]]
id    = "review-file-l4-followup"
cmd   = '''f="${AUTOBOOK_REPO:-../autobook}/docs/design/specs/review-file/v1.md"; test -f "$f" && ! tr '\n' ' ' < "$f" | tr -s ' ' | grep -q "L4 is revised with it"'''
hint  = "file and merge the #302 follow-up that revises rule L4, C195 and C196 of review-file v1; issue 197 stops until then"
level = "WARN"
```
