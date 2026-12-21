---
created: 10.12.2026 22:54
type: spec
status: draft
version: v1
stability: unstable
tracking-issue: 126
supersedes:
tags:
  - spec
---
# Spec: Review file, review part -- v1

> Normative specification. **Status: DRAFT (unstable -- will change).** This
> document uses [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) keywords:
> MUST, SHOULD, MAY.

## Motivation

[Proposal 0005 §12][s12] fixes the review file's format and principles, and
[§18.1][s181] lists what it leaves to "the review-file specification": how
candidate entries are shown and decided, how the candidate set the user
approved is stored, how a decision is replaced or withdrawn, and how the user
records that shown evidence is unrelated. The renderer ([#32][i32]) writes
these lines and the parser ([#33][i33]) reads them back and records them, so
both need one definition.

## Scope

v1 is the **review part** of the review-file specification. It covers six
topics:

- candidate lines (R1);
- indistinguishable candidates and candidates found only in a transfer's
  destination account (R2);
- the approved candidate set (R3);
- replacement and withdrawal of a decision (R4);
- the evidence-only "unrelated" decision (R5);
- `m`, `s`, `x` and `a` on `unverified`, FX-held and multi-currency rows (R6).

It builds on the following and does **not** define them:

| Not defined here | Defined in |
|---|---|
| The row format and its columns | [0005 §12][s12] |
| Split posting lines | [0005 §12][s12] |
| The statuses `a`, `?`, `s`, `x` in general | [0005 §12][s12] |
| Pre-marking | [0005 §12][s12] |
| Parse by ID, including unknown and duplicate IDs | [0005 §12][s12], [AGENTS.md, *Review interface rules*][ag-review] |
| The strict parser and its exit code 5 | [0005 §12][s12], [0005 §4.3][s43] |
| The header line (`# autobook-review <ULID>`) | [0005 §10.3][s103], [AGENTS.md, *Review interface rules*][ag-review] |
| The stale-review refusal (exit 3) | [0005 §10.3][s103], [AGENTS.md, *Hard rules*][ag-hard] |
| The privacy check on the file handed back | [0005 §12][s12] |
| The **writer part**: what `apply-in` and the batch journal carry, and how recovery refers to the approved candidate set | written with the writer step, order 8 ([0005 §16][s16], [§18.1][s181]) |
| File framing and encoding limits, the displayed form of a row ID, and the escaping of echoed text | the renderer and parser as built ([architecture chapter 5, *Review file*][arch-review]), not by v1 |

Which entries are candidates or evidence for a row, and which disposition a
row has (queued, `out_of_scope`, matched), is decided by [0005 §1][s1],
[§7][s7], [§8.2][s82], [§10.3][s103] and [§18.1][s181]. This specification
says how the result is shown, decided and recorded.

## Conventions

- **Row** and **row line**: a staged line and the line of the review file that
  shows it, in the row format of [0005 §12][s12].
- **Candidate**: a ledger entry the review shows under a row, as a possible
  match or as evidence. **Candidate line**: the line that shows it (R1).
- **Mark**: the character in the status column of a candidate line: `-` (none),
  `m` (this is the row's match, R1) or `u` (unrelated, R5).
- **Review fingerprint** and **canonical identity**: as defined in
  [0005 §18.1][s181] and [§8.2][s82]. The fingerprint is written as 64
  lowercase hex digits.
- **Review record**: the row of the staging table `reviews`
  ([0005 §11][s11]) that the file's header names.
- **No-create row**: a row the review shows whose disposition is
  `out_of_scope`, whatever put it there ([0005 §1][s1], [§7][s7]): the FX-leg
  gate holding back the row's own postings (an **FX-held** row), the FX-leg
  gate holding back the postings of a rule that decides the row (a
  **rule-excluded** row), or a line held back until its phase's build step.
  [§7][s7] shows such a row only for `m` (on a multi-currency source also for
  `s` and `x`) or for an evidence-only decision: "create always barred". A
  rule-excluded row is held back by the same gate as an FX-held row, so it is
  a no-create row like it, and everything this specification says of
  no-create rows applies to both. A row the gate only queues as "possible FX
  leg" is not a no-create row; [§7][s7] says when `a` is legal on it.
- **Evidence-only row**: a row already `rejected` that the review shows again
  for its evidence alone ([§18.1][s181]: "A row already rejected (`x`) is
  offered again in review for this evidence alone"), whatever its
  disposition: a rejected no-create row is an evidence-only row too.
- **Orphaned row**: a row whose claim is orphaned ([§8.2][s82]), shown with
  `(orphaned match)` in its account column.
- **Offer**: which decisions the review offered for a row, recorded with the
  review (R3). `review-file` MUST give a row the first of these that applies:
  1. `evidence_only`, for an evidence-only row (R5);
  2. `orphan`, for an orphaned row (R1);
  3. `no_create`, for a no-create row (R6);
  4. `full`, for every other row.

  So a rejected FX-held row is `evidence_only`, not `no_create`. The parser
  judges a file against the offer the review record holds, not against the
  row's state when the file is parsed.
- **Abort**: the parse fails as any parse error does under [0005 §12][s12]:
  exit 5, with the line number, and nothing from the file is recorded.
- Examples use synthetic names only. The six-character row IDs in them are
  illustrative (see *Scope*).

## Requirements

### R1. Candidate lines

**Which rows show them.** `review-file` MUST write candidate lines under each
of these rows, where the row has candidates
([0005 §12][s12]; [#32][i32], "a row the FX-leg gate holds back shows its gate
result. On a multi-currency source, and wherever a rule-excluded row has a
candidate, the row is shown for `m`"):

The offer column applies where the row is neither evidence-only nor orphaned;
those two take precedence (*Conventions*, *Offer*).

| Row | Offer | Source |
|---|---|---|
| An orphaned row | `orphan` | [§8.2][s82] |
| A row the trade screens queued, an automatic trade match not yet confirmed included | `full` | [§18.1][s181] |
| A §7 FX confirmation | `no_create` where the FX-leg gate holds the row back, else `full` | [§7][s7] |
| Any line of a multi-currency source account | `no_create` where its disposition is `out_of_scope`, else `full` | [§7][s7] |
| A rule-excluded row with a match candidate or deferring evidence | `no_create` | [§7][s7] |
| Any other no-create row with a match candidate or deferring evidence | `no_create` | [§1][s1], [§7][s7] |
| A row with settlement evidence that defers a closing-balance assertion (R5) | `full` | [§18.1][s181] |
| An evidence-only row (R5) | `evidence_only` | [§18.1][s181] |

`review-file` MUST write a `#` comment line directly above the row line of a
row with the offer `no_create`, which says no create is offered and gives the
gate result ([#32][i32]), and of a row with the offer `evidence_only`, which
says the row is rejected and shown for its evidence only. Its wording is free.
The comment informs the user; the parser takes the offer from the review
record (R3), never from the comment.

**Orphaned rows.** On a row whose review record holds the offer `orphan`, the
row line may be `?` or `x`, and its candidate lines `-` or `m`, under R1's
rules for `m` and [§8.2][s82]'s rebind ([§8.2][s82]: "nothing else is
accepted for an orphaned row, and the strict parser aborts on anything else
(exit 5)"). The parser MUST abort on `a` or `s` on its row line, whatever the
account column says, and on `u` on any of its lines. `?` keeps the orphan and
matching in the account stays paused; `x` releases the claim and rejects the
row ([§8.2][s82]).

**One line per entry.** An entry MUST be shown at most once under a row,
whichever screens found it: the exact-match search of the source account, the
search of a transfer's destination account (R2), the settlement screen, or
§7's amount-independent transfer screen. Its kind is decided once, below.
Entries with equal review fingerprints share one line (R2).

**Identity.** A candidate line is a line in the row format whose ID is the
row's ID, a dot, a kind letter and the first 12 hex digits of the candidate's
review fingerprint: `9de441.m3fa9c2e1b7d0`. The kind letter is:

- `m` for an entry that can be the row's match: it passes the row's match
  predicate in the row's source account, in the row's currency (claims are
  checked when the file is parsed). An entry of kind `m` is shown as kind `m`
  also where another screen found it as well;
- `e` for every other entry: one shown as evidence only (settlement evidence
  at another amount, an entry of the amount-independent transfer screen), or
  found only in a transfer's destination account (R2).

[§8.2][s82] forms the ID of an orphaned row's candidate line from the entry's
**content hash**; this specification uses the **review fingerprint**. The two
are built from the same fields ([§8.2][s82]), and the reader computes them as
one value ([`identity.py`][identity]), so for every entry the ID is the one
§8.2 gives. Should the two ever differ, the ID uses the review fingerprint
(see *Open questions*).

**Fields.** The candidate line's columns MUST show:

| Column | Content |
|---|---|
| status | `-` as written by `review-file`, or `u` for an entry already judged unrelated (R5) |
| date | the entry's date |
| amount | the entry's net movement in the **searched account and currency**, with that currency (below) |
| account | the other account of the entry, or `(split)` (below) |
| description | the entry's narration |

The searched account is the row's source account, or for R2's
destination-only candidate the destination account. The searched currency is
the row's currency in the source account, and in the destination account the
currency its leg is searched in. Every screen finds an entry through a
movement in the searched account and currency ([0005 §4.4][s44], [§7][s7],
[§18.1][s181]), so the column always has a value. The net movement is the sum
of the entry's postings in that account in that currency: an entry that moves
−115,20 EUR and +100,00 GBP in the account of a GBP row shows `100,00 GBP`
under it. An entry with no movement in the searched account and currency is
not a candidate of the row, and `review-file` MUST NOT write a line for it.

Where the entry does not have exactly two postings, or its postings are in
more than one currency, the account column MUST show `(split)`, and every
posting of the entry MUST follow, in the entry's order, on a line in the form
of [§12][s12]'s split posting lines, with the ID `<candidate ID>.<n>` and `n`
counting from 0. The user so sees every movement ([§7][s7]).

**Read-only fields.** The status column is the only one the user edits on a
candidate line. The ID, date, amount, currency and account column, and each
posting line's ID, amount, currency and account, are read-only: the parser
MUST compare them with what the review record holds (R3), and MUST abort on a
difference. The description is not compared. The parser MUST also abort on:

- a candidate ID that the review record does not hold for that row;
- a mark other than `-`, `m` or `u`;
- a row line in the file without all of its candidate lines and their posting
  lines, or a candidate line without its row line.

**`m`.** `m` is legal only as the mark of a candidate line of kind `m`, on
exactly one line under a row, and only when the row carries no other decision:
its row line is `?` and no candidate line under it is marked `u`. The parser
MUST abort on:

- `m` on a row line;
- `m` on a line of kind `e`;
- two `m` under one row, or `m` together with `a`, `s`, `x` or `u` on the same
  row;
- two `m`, under different rows of one source account and currency, on entries
  with the same canonical identity ([#33][i33], "two `m` on one entry in one
  account and currency abort"; [§18.1][s181], which also takes into account the
  releases and replacements the same file makes);
- an `m` whose entry fails the chosen-match conditions of [§8.2][s82] and
  [§18.1][s181] when `decide` checks them under the writer lock (for example,
  the entry was edited since the review);
- an `m` that R4 does not allow on the row: another candidate under a rebound
  row, or a decision other than the recorded one on an `applied` row.

An accepted `m` is recorded on the row as `matched_entry` (the entry's
canonical identity), `match_source` (`rebound` for an orphaned row, with the
rest of [§8.2][s82]'s rebind; otherwise `chosen`) and status `approved` (for
an `unverified` row see R6), with the approval of R3. On a row whose match is
already recorded, R4 says what the same `m` seen again does.

**An automatic trade match.** On a row whose proposal is an automatic trade
match, `a` on the row line confirms that match ([§18.1][s181]), and
`match_source` stays `search`. The **create over the shown candidate** instead
is written as `a` on the row line **and** `u` on the proposed match's
candidate line. `decide` MUST then record a create, and clear `matched_entry`
and release its claim in the same staging transaction ([§18.1][s181]). That
`u` is part of the create and records nothing under `unrelated` (R5).

On such a row, `u` on the proposed match's line has this one meaning. The
proposed match can also be in the row's settlement evidence, because the
settlement screen holds every entry in the window at any amount
([§18.1][s181], *The settlement screen*). R5's judgement still does not apply
to that line:

- the parser MUST abort on `u` on the proposed match's line when the row line
  is `?`, `s` or `x`;
- `review-file` MUST write `-` on that line, whatever judgement (R5) is in
  force for its entries.

So a `u` the user sees on that line is always one the user typed, and `a`
next to it always means the create.

*Observable:* a row line `?` with `m` on one of its candidate lines records
`matched_entry` and `match_source`; the same `m` typed on the row line instead
exits 5 and records nothing.

### R2. Indistinguishable and destination-only candidates

**Indistinguishable candidates.** Entries under one row with equal review
fingerprints MUST be shown as **one** candidate line, never as several, with
their number on a `#` comment line directly above it. The wording of the
comment is free. The review record holds the number (R3).

An `m` on such a line MUST abort, also when the entries have different
canonical identities (for example an entry Autobook created from another
account's statement, which carries an `autobook-id`, and a hand-written copy
of it): the line does not name exactly one entry ([§8.2][s82],
[§18.1][s181]). The parser MUST NOT accept such an `m` because each identity
on its own resolves to exactly one entry. To match one of them, the user
first makes them differ, or removes the surplus one, in the ledger and takes
a new review. The decisions the row's offer allows otherwise stay available
and cover all of them: `a` creates over all where the offer is `full`, and
`u` judges all where R5 allows it. Under an orphaned row only `x` and `?`
remain (R1).

**Destination-only candidates.** A candidate found by searching a transfer's
destination account, and not by searching the row's source account
([§10.3][s103], [§18.1][s181]), MUST be shown as a candidate line of kind `e`,
with a `#` comment line directly above it that names the destination account.
It cannot be the row's match, because the match predicate searches the source
account ([§8.2][s82]); `m` on it MUST abort. It is decided through the row:
`a`, where the offer is `full`, creates over it, and it is part of the
approved set under the destination account (R3); `s` and `x` keep their
meanings. `u` on it MUST abort, because it is not a candidate of this line in
the closing-balance check ([§10.3][s103] step 7).

An entry that both searches find is shown once, under R1's rule: as kind `m`
where it passes the match predicate in the source account, else as kind `e`.
Its amount column shows its movement in the source account.

*Observable:* `m` on a line shown with "2 identical entries" exits 5; `a` on a
row with a destination-only candidate records that entry in the row's approved
set under the destination account.

### R3. The approved candidate set

The approved set is stored with the review, in the column
**`reviews.baselines`** ([0005 §11][s11]). `reviews.gate_results` keeps the
FX-gate results and is not changed by this requirement.

**Shape.** `baselines` MUST hold one JSON object, keyed by the proposal ID of
each listed row that shows candidate lines, has a screen baseline
([§18.1][s181], "One rule for every approval baseline"), or has an offer other
than `full`. An account is a list of its path components. An amount of money
is `amount_cents`, an integer. A posting amount that is not a whole number of
cents (units of a commodity in a hand-written entry) is held instead as
`units`, a decimal string exactly as the ledger states it. No amount is ever a
float.

```json
{
  "AB-01JZA1B2C3D4E5F6G7H8J9K0MN": {
    "offer": "full",
    "lines": [
      {
        "id": "m3fa9c2e1b7d0",
        "date": "2026-07-16",
        "amount_cents": -1850,
        "currency": "EUR",
        "account": ["Ausgaben", "Freizeit"],
        "postings": null,
        "entries": [
          {
            "identity": "3fa9c2e1b7d04a6c8f12d5b9e07a3c41f6b8029d7e5a1c3f4b6d8e0a2c4f6b81",
            "fingerprint": "3fa9c2e1b7d04a6c8f12d5b9e07a3c41f6b8029d7e5a1c3f4b6d8e0a2c4f6b81",
            "count": 1
          }
        ]
      }
    ],
    "shown": {
      "exact": [
        {
          "account": ["Aktiva", "Bank", "Girokonto"],
          "entries": [
            {
              "identity": "3fa9c2e1b7d04a6c8f12d5b9e07a3c41f6b8029d7e5a1c3f4b6d8e0a2c4f6b81",
              "fingerprint": "3fa9c2e1b7d04a6c8f12d5b9e07a3c41f6b8029d7e5a1c3f4b6d8e0a2c4f6b81",
              "count": 1
            }
          ]
        }
      ],
      "transfer": [
        { "account": ["Aktiva", "Bank", "Girokonto"], "entries": [] }
      ]
    },
    "approved": null,
    "unrelated": null
  }
}
```

| Member | Content |
|---|---|
| `offer` | `full`, `orphan`, `no_create` or `evidence_only` (*Conventions*), as `review-file` showed the row |
| `lines` | one object per candidate line: `id` (the part after the row ID and its dot), the read-only fields as shown (`amount_cents` and `currency` are R1's searched account and currency), `postings` (for a `(split)` line a list of `account`, `currency` and `amount_cents` or `units`, and `account` on the line itself is `null`; otherwise `null`) and `entries`, the entries the line stands for. An entry is in one line only (R1) |
| `shown` | the baselines the review showed, one member per screen that applies to the row: `exact` (exact-match candidates), `settlement` (settlement evidence), `transfer` (the amount-independent transfer screen). Each is a list with one object per searched account, whose `entries` is a multiset. An entry two screens found is in both |
| `approved` | `null`, or the approval `decide` recorded |
| `unrelated` | `null`, or the judgement of R5 |

Each element of an `entries` list is a distinct pair of canonical `identity`
and review `fingerprint` with its `count`.

`review-file` MUST write `offer`, `lines` and `shown` when it records the
review, with `approved` and `unrelated` `null`. None of `offer`, `lines` and
`shown` changes afterwards.

**What `decide` stores.** When it records `a` or `m` for a row in this object,
`decide` MUST set the row's `approved` to
`{"decision": "create", "match": null}` for a create, or to
`{"decision": "match", "match": {"identity": …, "fingerprint": …}}` for a
match, with the identity and fingerprint the review showed. The **approved
candidate set** of the row is then this record's `shown`: what the user saw,
never recomputed from the ledger at `decide` time. It is the set `apply` later
checks against ([§18.1][s181]). At most one review record holds a non-null
`approved` for a row: `decide` MUST set it to `null` in every other record
when it records a new one, and wherever R4 or R6 ends an approval.

**Empty is not none.**

- A screen that ran and found nothing is present with `"entries": []`. It is
  an **empty set**: the approval is bound to there being nothing, so an entry
  that appears before apply is a difference.
- A screen that does not apply to the row has no member in `shown`. There is
  **no set** for it.
- A row without an approval has `"approved": null`. Nothing of its `shown` is
  approved.

*Observable:* `a` on a trade line proposed with no candidate records
`approved.decision` `create` beside `shown.exact` with `"entries": []`; the
same row saved as `?` leaves `approved` `null`.

### R4. Replacement and withdrawal

**Replacement.** A later `decide` of a current review ([§10.3][s103]) MUST
replace the earlier decision of every row that is not `applied` and for which
the file records one: the status, the saved destination, a match chosen with
`m`, and the approval (R3). A row the same file's earlier `decide` rejected
with `x` is replaced like any other: `a` in that file then records it
`approved`, after the check of *A claim taken again* below where the row has
a `matched_entry` (an `unverified` row's `x` gives it a new revision, so the
file is then stale for it, R6). Three limits apply:

- Under a row already **rebound** (`match_source = rebound`), the `m` on the
  recorded entry's line is the same rebind seen again and counts as that row's
  approval; an `m` on any other candidate line MUST abort ([§8.2][s82]: "A
  different candidate under a rebound row aborts the parse"). Under a row with
  a **chosen** match, an `m` on another candidate replaces the match.
- An evidence-only row takes only the decisions R5 allows, and an orphaned
  row only those R1 allows.
- A replacement never takes a claim unchecked (below).

**A claim taken again.** `x` and `s` release a row's claim on its
`matched_entry` ([AGENTS.md, *Hard rules*][ag-hard]: "a rejected or skipped
row releases its claim"). Another row can take that entry while the review
is still current. A later `decide` that marks such a row `a`, so that the row
would claim its `matched_entry` again, MUST first check the entry again
under the writer lock, together with the file's other choices
([§18.1][s181]), as R1 does for an `m`:

- no other row claims the entry for the row's source account and currency;
- it still passes the conditions it was recorded under: the ordinary match
  predicate for an automatic match (`match_source = search`), and the
  chosen-match conditions of [§8.2][s82] for a chosen or rebound one.

If either check fails, the parse MUST abort. The row stays `rejected` or
`skipped`, and the other row keeps its claim. The same holds for an `m` on
such a row (R1).

**Applied rows.** A current file can still list an `applied` row, because
apply does not change a row's revision: for example, `apply --from` retried
with the same file after a run whose success the driver did not see
([§8.2][s82]). An applied row's decision changes only through `autobook undo`
([§18.1][s181], "One decision per row"). For a listed `applied` row:

- if the file records the decision the row was applied with (the same marks
  on the row line and its candidate lines, and the same saved destination),
  `decide` MUST treat it as a no-op, record nothing for that row, and process
  the rest of the file. That decision is: on a created row, `a` with the saved
  destination (`approved_account`, or `approved_splits` on a split), plus `u`
  on the proposed match's line for R1's create over an automatic trade match;
  on a row matched automatically (`match_source = search`), `a`; on a chosen
  or rebound match, `m` on the line of the recorded `matched_entry`;
- `?`, and leaving the row out, change nothing (*Implicit withdrawal* below);
- any other decision MUST abort, for example `x`, `s`, `a` with another
  destination, `a` on a chosen or rebound match, `m` on another candidate
  line, or `m` on a created row ([§8.2][s82]: "a different one on an applied
  row needs `autobook undo`").

**Implicit withdrawal.** A file withdraws a row **implicitly** when it omits
the row, or no longer marks it `a` and gives it no other decision (the row
line is `?` and no candidate line is marked `m`). This applies only to rows
whose status is `approved` ([§10.3][s103]; [#33][i33], "An implicit withdrawal
(a row the file omits) applies only to `approved` rows"). It MUST NOT change a
`rejected`, `skipped`, `unverified` or `applied` row.

| Status before | The file omits the row, or lists it as `?` |
|---|---|
| `approved` | returns to `pending`; `approved` (R3) becomes `null`; a match recorded from an `m` is cleared (below) |
| `rejected` | unchanged |
| `skipped` | unchanged |
| `unverified` | unchanged: it keeps its match, claim and state (R6) |
| `applied` | unchanged |
| `pending` | unchanged |

A listed `approved` row marked `s` or `x` is replaced by that decision.

**A withdrawn `m`.** On an `approved` row, a match an earlier `decide`
recorded from an `m` that this file no longer carries MUST be cleared, and the
row is decided by this file alone ([§10.3][s103]):

- for a chosen match (`match_source = chosen`), `matched_entry` and
  `match_source` become `NULL`, which releases the claim. No orphan is
  restored ([§18.1][s181]);
- for an orphaned row the `m` had rebound (`match_source = rebound`),
  `matched_entry` is restored to the old value kept in `human_correction`, so
  matching in the account stays paused ([§10.3][s103]). `match_source` is
  restored to what it was before the rebind, so `decide` MUST keep that in
  `human_correction` too. An `x` on the row then releases the restored claim
  ([§8.2][s82]).

*Observable:* after a `decide` that recorded an `m`, a `decide` of a file that
omits the row records status `pending` with `matched_entry` cleared, or, for a
rebound orphan, with the old `matched_entry` restored; the same file decided
again after the row was applied exits 0 and changes nothing.

### R5. The evidence-only "unrelated" decision

**Syntax.** The user marks `u` on each candidate line whose entry is unrelated
to the row. `u` is legal only:

- on a row that carries settlement evidence deferring a closing-balance
  assertion: on the lines whose entries are in its settlement evidence
  ([§18.1][s181]);
- on a row that cannot be created, a no-create row or an evidence-only row: on
  the lines of its exact candidates (kind `m`) ([§18.1][s181]);

and as part of R1's create over an automatic trade match. Anywhere else, it
MUST abort: always on an orphaned row ([§8.2][s82], R1), and on the proposed
match's line of an automatic trade match unless the row line is `a` (R1),
even where that entry is also settlement evidence.

The row line of a row carrying `u` may be `?`, `s` or `x`, which keep their
meanings and do not by themselves end a deferral ([§18.1][s181]). `a` with `u`
MUST abort, except in R1's case.

**Evidence-only rows.** On a row the review record holds with the offer
`evidence_only`, the row line may be `?` or `x`, and both leave the row
`rejected`; its candidate lines may be `-` or `u`. `a` or `s` on its row line
and `m` on any of its lines MUST abort. This applies to a rejected no-create
row as well: its offer is `evidence_only`, not `no_create` (*Conventions*), so
the `m` that R6 allows on a no-create row aborts on it, and a rejected row is
never turned into a match. It applies only to a row recorded with that offer:
a row the review listed with the offer `full`, which an earlier `decide` of
the same file rejected, is decided under R4.

**Effect.** The decision records the entries judged unrelated, bound to the
fingerprints shown. It MUST NOT create anything, and by itself changes neither
the row's status, nor its `matched_entry` or claim: a rejected row stays
rejected. The judged entry stays evidence for duplicate screening
([§18.1][s181]).

**Where it is recorded.** In the member `unrelated` of the row's object in
**`reviews.baselines`** (R3): a list with one object per searched account, in
the shape of one screen of `shown`, holding the entries of the lines marked
`u`, each with identity, fingerprint and count.

The judgement covers exactly that multiset: an entry added later, a changed
entry or a higher count is not covered, and defers the assertion again
([§10.3][s103] step 7).

**Keeping and replacing it.** `review-file` MUST write `u` on a candidate line
whose entries the judgement in force covers entirely, and `-` otherwise; on
the proposed match's line of an automatic trade match it always writes `-`
(R1). For a
listed row on which `u` is legal, `decide` MUST replace the judgement with the
lines marked `u` in this file (none marked: no judgement). A row the file
omits keeps its judgement: R4's implicit withdrawal does not apply to it. At
most one review record holds a non-null `unrelated` for a row. `propose` MUST
set it to `null` when a later statement repeats the line with a changed memo
([§18.1][s181]).

*Observable:* a rejected row saved with `u` on its candidate line stays
`rejected`, and `reviews.baselines` holds that entry's identity, fingerprint
and count under `unrelated`.

### R6. `m`, `s`, `x`, `a` on `unverified`, FX-held and multi-currency rows

**`unverified` rows.** Every decision on an `unverified` row is staging-only:
it MUST be recorded before the batch is selected and MUST NOT make the row
part of a write ([§10.3][s103]; [#33][i33], "A decision on an `unverified` row
is staging-only").

| Decision | Outcome |
|---|---|
| `a` | A **reapproval** ([§18.1][s181]): the approval is recorded (R3). The row stays `unverified` until `resolve` passes. |
| `m` | The chosen match is recorded (R1). The row stays `unverified` until `resolve` passes. On an `unverified` **create**, `m` MUST abort unless its write is verifiably gone ([§18.1][s181]). |
| `x` | The same **group-aware** rejection as `resolve --reject` ([§10.3][s103], [§10.4][s104]): the rows `resolve` would decide together with this one (rows that hold each other, a trade with its settlement rows, an S2 trade group's unresolved rows) all become `rejected`, also those the file omits, their claims are released, their entries stay as the user's, and **every row it rejects gets a new revision**, so an `a` saved for one of them in another review is refused as stale (exit 3, [§10.3][s103]). The parser MUST abort if the same file marks `a` or `m` on one of those rows. |
| `s` | A **no-op**: status, claim, `matched_entry`, approval and revision are kept. |
| `?` | No decision is recorded. |
| row omitted | The row keeps its match, claim and state (R4), unless an `x` on another row of its group rejects it. |

**FX-held and other no-create rows.** A no-create row (*Conventions*: an
FX-held row, a rule-excluded row, or any other `out_of_scope` row the review
shows) offers **no create** ([§7][s7]: "create always barred").
Unless it is rejected or orphaned (then *Conventions* gives it the offer
`evidence_only` or `orphan`, and R5 or R1 decides it), `review-file` MUST
record it with the offer `no_create` (R3), MUST mark it as R1 says, and MUST
NOT write `a` on it. The parser MUST abort on `a` on a row whose review record
holds the offer `no_create`, whatever the account column says, typed over or
not. Legal are `?`, `s` and `x` on the row line, `m` on a candidate line of
kind `m` (R1; it is always a chosen match, [§7][s7]) and `u` as in R5.

**Rows of a multi-currency source account.** Every line of such an account is
shown, and the user decides it with `m`, `a`, `s` or `x` ([§7][s7]). A line
whose disposition is `out_of_scope`, by the FX-leg gate or by a rule that
decides it, is a no-create row and has no `a` ([§7][s7]: "that disposition
only bars a create, as the FX gate does; `m`, `s` and `x` stay available").
Its candidates are shown claim-blind. The currency of a candidate is
**compared, never assumed**: a candidate is of kind `m` only if its movement
in the source account is in the row's currency with the row's amount, and an
equal number in another currency is not a match. Claims there are per account
**and** currency ([§8.2][s82]), so the `m` of a EUR row and the `m` of a GBP
row on one conversion entry are both accepted, while two `m` in the same
currency abort (R1). `a`, where the offer is `full`, is a create bound to
exactly the candidates shown, an empty set included (R3).

*Observable:* `s` on an `unverified` row exits 0 and changes nothing about the
row; `a` on a no-create row exits 5 and records nothing.

## Versioning and compatibility

While v1 is a draft it may change in place, and promises no compatibility
([ADR-0004][adr4]). Once it is stable, any change to the candidate-line
syntax, to the marks, to what a decision records, to the shape of
`reviews.baselines` or to when a parse aborts needs a new version.

A review file is short-lived and bound to the review record its header names,
so there is no old file to migrate: after a change, the user takes a new
review.

## Conformance

An implementation conforms when its tests cover every case below with the
stated outcome: [#32][i32]'s for what `review-file` writes and records,
[#33][i33]'s for what `decide` accepts and records. All data is synthetic.

### E1. Candidate lines and `m`

An orphaned row on `Aktiva:Bank:Girokonto` with two candidates, and the two
legs of a conversion on the multi-currency source
`Aktiva:Bank:Waehrungskonto`, which the user booked by hand as one entry.

```
# autobook-review 01JZA1B2C3D4E5F6G7H8J9K0MN
4b7a10                    ?   2026-07-16    -18,50 EUR   (orphaned match)             ZETA MARKT
4b7a10.m3fa9c2e1b7d0      m   2026-07-16    -18,50 EUR   Ausgaben:Freizeit            Zeta Markt
4b7a10.m71d2e05c9a4b      -   2026-07-17    -18,50 EUR   Ausgaben:Lebensmittel        Zeta Markt Imbiss
8c01d2                    ?   2026-07-20   -115,20 EUR   (none)                       UMTAUSCH
8c01d2.m5e0b77c4a912      m   2026-07-20   -115,20 EUR   (split)                      Umtausch
8c01d2.m5e0b77c4a912.0    >                -115,20 EUR   Aktiva:Bank:Waehrungskonto
8c01d2.m5e0b77c4a912.1    >                 100,00 GBP   Aktiva:Bank:Waehrungskonto
e93f05                    ?   2026-07-20    100,00 GBP   (none)                       UMTAUSCH
e93f05.m5e0b77c4a912      m   2026-07-20    100,00 GBP   (split)                      Umtausch
e93f05.m5e0b77c4a912.0    >                -115,20 EUR   Aktiva:Bank:Waehrungskonto
e93f05.m5e0b77c4a912.1    >                 100,00 GBP   Aktiva:Bank:Waehrungskonto
```

Two rows of one account and currency that see the same entry, both marked:

```
# autobook-review 01JZB2C3D4E5F6G7H8J9K0MNPQ
1a2b3c                    ?   2026-07-21    -42,90 EUR   (orphaned match)             MUSTERMARKT
1a2b3c.m9a1c04e8b2f7      m   2026-07-21    -42,90 EUR   Ausgaben:Lebensmittel        Mustermarkt
4d5e6f                    ?   2026-07-22    -42,90 EUR   (orphaned match)             MUSTERMARKT
4d5e6f.m9a1c04e8b2f7      m   2026-07-21    -42,90 EUR   Ausgaben:Lebensmittel        Mustermarkt
```

### E2. Indistinguishable and destination-only candidates

The first two rows are on the settlement account `Aktiva:Broker:Verrechnung`:
a trade line with two identical hand-written entries (equal review
fingerprints and, having no `autobook-id`, equal canonical identities), and a
transfer to `Aktiva:Bank:Girokonto`, queued for a fee entry in its window
(settlement evidence), whose only exact candidate is in the destination
account. The third row, `c5d6e7`, is a transfer from the multi-currency
source `Aktiva:Bank:Waehrungskonto` to `Aktiva:Bank:Girokonto`. It faces two
entries with the same content, so equal review fingerprints, but
**different canonical identities**. Autobook created the first one from the
matching line of the `Aktiva:Bank:Girokonto` statement, so it carries an
`autobook-id` and is claimed for `Aktiva:Bank:Girokonto` only. The user
booked the second one by hand, so its identity is its content hash. Neither
is claimed for `Aktiva:Bank:Waehrungskonto` in EUR.

```
# autobook-review 01JZC3D4E5F6G7H8J9K0MNPQRS
a07c31                    ?   2026-07-22   -250,00 EUR   Aktiva:Broker:Clearing       KAUF MUSTER ETF
#   2 identical entries
a07c31.mb44d0e91f2a6      -   2026-07-22   -250,00 EUR   Aktiva:Broker:Clearing       Kauf Muster ETF
6f2e88                    ?   2026-07-30   -200,00 EUR   Aktiva:Bank:Girokonto        UEBERTRAG
6f2e88.e40d6b1f8c357      -   2026-07-29     -3,00 EUR   Ausgaben:Gebuehren           Entgelt
#   only in Aktiva:Bank:Girokonto
6f2e88.e17c3a9d05b28      -   2026-07-30    200,00 EUR   Aktiva:Bargeld               Einzahlung
c5d6e7                    ?   2026-07-31   -200,00 EUR   Aktiva:Bank:Girokonto        UEBERTRAG
#   2 identical entries
c5d6e7.m6a3f9e2d8c14      -   2026-07-31   -200,00 EUR   Aktiva:Bank:Girokonto        Uebertrag
```

### E3. "Unrelated"

A rejected fee line, shown again for its evidence alone (offer
`evidence_only`), facing a hand-booked combined entry on its settlement
account; an FX-held row (an FX leg into a GBP account, offer `no_create`)
with an unrelated same-amount entry; and `3e4f5a`, an FX-held row the user
rejected with `x` in an earlier review, shown again because a same-amount
exact candidate defers a closing balance. It is both FX-held and rejected,
and *Conventions* gives it the offer `evidence_only`.

```
# autobook-review 01JZD4E5F6G7H8J9K0MNPQRSTV
#   rejected; shown for its evidence only
d41e90                    ?   2026-07-25     -5,00 EUR   Ausgaben:Gebuehren           MUSTER ENTGELT
d41e90.e2b9f4c6a1d83      u   2026-07-24   -105,00 EUR   (split)                      Kauf mit Entgelt
d41e90.e2b9f4c6a1d83.0    >                -105,00 EUR   Aktiva:Broker:Verrechnung
d41e90.e2b9f4c6a1d83.1    >                 100,00 EUR   Aktiva:Broker:Clearing
d41e90.e2b9f4c6a1d83.2    >                   5,00 EUR   Ausgaben:Gebuehren
#   FX leg held back by the FX-leg gate: no create
77b3c5                    ?   2026-07-26    -50,00 EUR   Aktiva:Bank:Pfundkonto       UEBERWEISUNG
77b3c5.mc8d21a6f40e9      u   2026-07-27    -50,00 EUR   Ausgaben:Freizeit            Zeta Markt
#   rejected; shown for its evidence only
3e4f5a                    ?   2026-07-28    -70,00 EUR   Aktiva:Bank:Pfundkonto       UEBERWEISUNG
3e4f5a.m0f5c8b3e6a27      -   2026-07-28    -70,00 EUR   Ausgaben:Lebensmittel        Mustermarkt
```

### E4. `unverified` rows

Three `unverified` creates, decided `a`, `x` and `s`; and an S1 trade line
`7e8f90` with its settlement fee row `9a0b1c`, both `unverified`, which
`resolve` decides together ([§10.4][s104]). The review listed both; the user
rejected the trade line and deleted the fee row's line.

```
# autobook-review 01JZE5F6G7H8J9K0MNPQRSTVWX
11aa22                    a   2026-07-10    -12,00 EUR   Ausgaben:Lebensmittel        MUSTERMARKT
33bb44                    x   2026-07-11    -23,00 EUR   Ausgaben:Freizeit            ZETA MARKT
55cc66                    s   2026-07-12    -34,00 EUR   Ausgaben:Lebensmittel        MUSTERMARKT
7e8f90                    x   2026-07-14   -300,00 EUR   Aktiva:Broker:Clearing       KAUF MUSTER ETF
```

### E5. Rows that offer no create

A row on `Aktiva:Bank:Girokonto` that a deciding rule put `out_of_scope`
(the rule books it into `Aktiva:Bank:Pfundkonto`, a GBP account, so the
FX-leg gate holds the rule's postings back), shown because the user's own
booking of the transfer is a match candidate; and two lines of the multi-currency source
`Aktiva:Bank:Waehrungskonto`, the first put `out_of_scope` by a deciding rule,
the second an ordinary line with no candidate. As `review-file` writes it:

```
# autobook-review 01JZF6G7H8J9K0MNPQRSTVWXYZ
#   out of scope (rule's postings: FX leg): no create
2c3d4e                    ?   2026-08-03    -80,00 EUR   Aktiva:Bank:Pfundkonto       UEBERWEISUNG
2c3d4e.md07e2b5a1c96      -   2026-08-03    -80,00 EUR   (split)                      Uebertrag Pfund
2c3d4e.md07e2b5a1c96.0    >                 -80,00 EUR   Aktiva:Bank:Girokonto
2c3d4e.md07e2b5a1c96.1    >                  68,40 GBP   Aktiva:Bank:Pfundkonto
#   out of scope (rule's postings: FX leg): no create
5f6a7b                    ?   2026-08-04    -60,00 EUR   Aktiva:Bank:Pfundkonto       UMTAUSCH
8b9c0d                    ?   2026-08-05    -25,00 EUR   Ausgaben:Lebensmittel        MUSTERMARKT
```

### Cases

"Exit 5" always means that nothing from the file is recorded.

| Case | Req. | Input | Outcome |
|---|---|---|---|
| C1 | R1 | E1, first file | `4b7a10`: `match_source` `rebound`, `approved`. `8c01d2`, `e93f05`: `match_source` `chosen`, `approved`, each with the entry's identity as `matched_entry` |
| C2 | R1 | E1, second file: two `m` on one entry in one account and currency | exit 5 |
| C3 | R1 | `m` typed on the row line `4b7a10`, its candidate lines left `-` | exit 5 |
| C4 | R1 | E1, first file, with the line `4b7a10.m000000000000  -  2026-07-16  -18,50 EUR  Ausgaben:Freizeit  Zeta Markt` added under `4b7a10`, every original line kept (an unknown candidate ID) | exit 5 |
| C5 | R1 | the amount, date, currency or account of a candidate line edited, for example `e93f05.m5e0b77c4a912` showing `-115,20 EUR` | exit 5 |
| C6 | R1 | an automatic trade match saved `a`, candidate line `-` | a match, `match_source` `search` |
| C7 | R1 | the same with `u` on the proposed candidate line | a create; `matched_entry` cleared |
| C8 | R1 | an automatic trade match whose proposed match is also in the row's settlement evidence, saved `s` (and again saved `x`) with `u` on the proposed match's line | exit 5 both times: that `u` means only the create |
| C9 | R1 | a row proposed as an automatic trade match whose proposed match's entry a judgement in force (R5) covers | `review-file` writes `-` on the proposed match's line; that file saved with `a` on the row records a match, `match_source` `search`, not a create |
| C10 | R1 | an entry of a row's source account at the row's amount that both the exact-match search and §7's amount-independent transfer screen find | `review-file` writes one line, of kind `m`; `lines` holds the entry once, `shown` in both screens |
| C11 | R1 | E1: what `review-file` writes for `e93f05.m5e0b77c4a912` | the amount column shows `100,00 GBP`, the movement in the row's currency |
| C12 | R1 | E1: what `review-file` records for `4b7a10` | offer `orphan` |
| C13 | R1 | E1, first file, with `a` on `4b7a10` and both its candidate lines `-` | exit 5: no create beside the entry the orphaned claim protects |
| C14 | R1 | E1, first file, with `s` on `4b7a10` and both its candidate lines `-` | exit 5 |
| C15 | R1 | E1, first file, with `x` on `4b7a10`, `4b7a10.m3fa9c2e1b7d0` `-` and `4b7a10.m71d2e05c9a4b` `u` | exit 5: no `u` on an orphaned row |
| C16 | R2 | two entries with one review fingerprint under a row | `review-file` writes one candidate line, with the number 2 |
| C17 | R2 | E2 with `m` on `a07c31.mb44d0e91f2a6` | exit 5 |
| C18 | R2 | E2: what `review-file` records for `c5d6e7` | one candidate line, with the number 2; its `entries` holds two elements, each with `count` 1, with one fingerprint and two different identities |
| C19 | R2 | E2 with `m` on `c5d6e7.m6a3f9e2d8c14` (equal fingerprints, different canonical identities, each identity resolving to exactly one entry, neither claimed for the source account and currency) | exit 5 |
| C20 | R2 | E2 with `m` on the destination-only `6f2e88.e17c3a9d05b28` | exit 5 |
| C21 | R2 | E2 with `a` on `6f2e88`, its candidate lines `-` | approved create; the destination-only entry is in `shown.exact` under `Aktiva:Bank:Girokonto` |
| C22 | R3 | `a` on a trade line proposed with no candidate | empty set: `approved.decision` `create`, `shown.exact` present with `"entries": []` |
| C23 | R3 | the same row saved `?` | none: `approved` is `null` |
| C24 | R4 | a newer file omits an `approved` row | `pending`; `approved` `null` |
| C25 | R4 | a newer file omits a `rejected`, a `skipped` and an `unverified` row | all three unchanged |
| C26 | R4 | `m` recorded on a trade-screen row, then a file with that candidate line `-` and the row `?` | `matched_entry` and `match_source` cleared; `pending` |
| C27 | R4 | `m` rebinding an orphan recorded, then a file that no longer carries it | the old `matched_entry` restored from `human_correction`; `pending`; matching stays paused |
| C28 | R4 | after C1, E1's first file with the `m` moved from `4b7a10.m3fa9c2e1b7d0` to `4b7a10.m71d2e05c9a4b` | exit 5: another candidate under a rebound row |
| C29 | R4 | a trade-screen row with two candidates, `m` recorded on the first, then a file with `m` on the second | `matched_entry` is the second entry; `match_source` `chosen`; `approved` |
| C30 | R4 | an ordinary row decided `x`, then the same, still current file with `a` on it, no other row having claimed its entry since | `approved`, not exit 5 |
| C31 | R4 | a row `r`, matched automatically to an entry and listed in a review, decided `x`; a later `propose` stages `r2`, of the same account and currency, which matches that entry and claims it while `pending`; the review is still current, and its file is decided again with `a` on `r` | exit 5: `r` stays `rejected`, and `r2` keeps its claim |
| C32 | R4 | after C1 and an apply of E1's first file, E1's first file decided again | exit 0; nothing about `4b7a10`, `8c01d2` or `e93f05` changes |
| C33 | R4 | after C32, the same file with `x` on `8c01d2` (its candidate line `-`) | exit 5 |
| C34 | R4 | after C32, the same file with `4b7a10` omitted | `4b7a10` stays `applied` |
| C35 | R5 | E3, `u` on the evidence-only row `d41e90` | stays `rejected`; the entry recorded under `unrelated` |
| C36 | R5 | E3, `u` on the FX-held row `77b3c5` | status unchanged, nothing created; the entry recorded under `unrelated` |
| C37 | R5 | E3 with `a` on `d41e90` and its candidate line `-` | exit 5 |
| C38 | R5 | E3 with `s` on `d41e90` and its candidate line `-` | exit 5 |
| C39 | R5 | after C35, an identical second copy of the judged entry appears | the next review shows one line for both, marked `-`: the judgement covers a count of 1 |
| C40 | R5 | E3: what `review-file` records for `3e4f5a`, rejected and FX-held | offer `evidence_only`, not `no_create`; the evidence-only comment above it |
| C41 | R5 | E3 with `m` on `3e4f5a.m0f5c8b3e6a27` | exit 5: a rejected row never becomes a match |
| C42 | R5 | E3 with `s` on `3e4f5a` | exit 5 |
| C43 | R5 | E3 with `u` on `3e4f5a.m0f5c8b3e6a27` | stays `rejected`, nothing created; the entry recorded under `unrelated` |
| C44 | R6 | E4, `11aa22` `a` | reapproval recorded; stays `unverified`; not in the write batch |
| C45 | R6 | E4, `33bb44` `x` | `rejected`, new revision, claim released; the ledger file is byte for byte unchanged |
| C46 | R6 | E4, `s` on the `unverified` row `55cc66` | nothing about the row changes |
| C47 | R6 | E4, `x` on `7e8f90`, the fee row `9a0b1c` omitted | `7e8f90` and `9a0b1c` both `rejected`, both revisions incremented, both claims released; the ledger file is byte for byte unchanged; another review, written before this `decide`, with `a` on `9a0b1c` is then refused (exit 3) |
| C48 | R6 | E4 with `9a0b1c`'s line kept and marked `a` | exit 5: `a` on a row the same file's `x` rejects |
| C49 | R6 | what `review-file` writes for `77b3c5`, `2c3d4e` and `5f6a7b` | never `a`: offer `no_create`, a no-create comment above each |
| C50 | R6 | E3 with `a` on `77b3c5` and its candidate line `-` | exit 5 |
| C51 | R6 | E5 with `a` on `2c3d4e` (rule-excluded) and its account typed over to `Ausgaben:Freizeit`, the other rows `?` | exit 5 |
| C52 | R6 | E5 with `a` on `5f6a7b` (multi-currency, `out_of_scope`) and its account typed over to `Ausgaben:Lebensmittel`, the other rows `?` | exit 5 |
| C53 | R6 | E5 with `a` on `8b9c0d` (multi-currency, ordinary), the other rows `?` | approved create bound to the candidates shown, here the empty set |
| C54 | R6 | E5 with `m` on `2c3d4e.md07e2b5a1c96` | a chosen match: `matched_entry` that entry, `match_source` `chosen`, `approved`; nothing created |
| C55 | R6 | E1, first file: the EUR and the GBP row both `m` on one entry | both recorded |

## Open questions

Choices no source fixes, **chosen for v1, to confirm**:

1. R1: all candidate lines use the ID form [§8.2][s82] gives an orphaned row's
   (row ID, kind letter, 12 hex digits), not a per-review index. `e` is added
   for lines that cannot be the match.
2. R1: the ID's 12 hex digits come from the review fingerprint. Today it is the
   same value as §8.2's content hash; should the two be split, the fingerprint
   is kept, because it is what approvals bind to ([§18.1][s181]).
3. R1: an entry two screens find is shown once, as kind `m` where it can be the
   match; the amount column shows the movement in the searched account and
   currency.
4. R1: an entry with other than two postings in one currency is shown as
   `(split)` with posting lines.
5. R1: the description of a candidate line is not compared, since the escaping
   of echoed text is not defined by v1.
6. R1: deleting only some candidate lines of a listed row aborts, as a missing
   split posting does.
7. R1: the create over an automatic trade match is `a` on the row plus `u` on
   the proposed candidate line. That `u` has no other meaning: with `?`, `s`
   or `x` it aborts, even where the entry is also settlement evidence, and
   `review-file` never writes `u` there. So the user cannot record the
   proposed match as unrelated without creating the row; a create over it
   already ends the deferral ([§18.1][s181]).
8. R1, R6: the no-create comment above a row; the parser binds to the offer in
   the review record, not to the comment.
9. R2: indistinguishable candidates are one line with a count, and `m` on it
   aborts even where the entries have different canonical identities.
10. R3: the shape of `reviews.baselines`, its `offer` member included; the
    approval refers to the record's `shown` rather than copying it; one record
    per row holds it.
11. R4: on a listed `applied` row the recorded decision is a no-op and any
    other aborts. [§8.2][s82] says so for `m`; v1 extends it to `a`, `s`, `x`
    and `u`, following "an applied row's decision changes only through
    `autobook undo`" ([§18.1][s181]).
12. R4: a withdrawn rebind restores `match_source` as well as `matched_entry`,
    so both are kept in `human_correction`.
13. R5: the mark `u`; `a` with `u` aborts; on an evidence-only row `a`, `s` and
    `m` abort; a listed row's marks replace its judgement, and an omitted row
    keeps it.
14. R6: `m` on an `unverified` create whose write is not verifiably gone
    aborts, rather than being recorded to wait. What "verifiably gone" means
    is the recovery specification's ([§10.4][s104]).
15. R6: a file that rejects one row of a group and reapproves another aborts.
16. R1: `review-file` never writes `m`, also under a row whose match an earlier
    `decide` recorded, so a saved file keeps that match only if the user marks
    it again; otherwise R4 withdraws it, and for a rebound orphan restores the
    orphaned claim and pauses matching in the account again. [§8.2][s82]'s
    "the candidate line stays in the review file regenerated from it" may
    instead mean the recorded `m` is written again. This needs an explicit
    decision before #32 is built.
17. *Conventions*: the order of the offers (`evidence_only`, then `orphan`,
    then `no_create`, then `full`). A rejected no-create row is evidence-only,
    so the `m` that a no-create row allows aborts on it ([§18.1][s181]: the
    evidence-only decision "leaves the rejection as it is").
18. R4: an `a` that makes a rejected or skipped row claim its `matched_entry`
    again checks the entry again under the writer lock and aborts if another
    row has claimed it since. No source names this case; v1 applies the
    claim rule of [AGENTS.md, *Hard rules*][ag-hard] and §8.2's chosen-match
    check to it.

Left open:

- **A conflict between sources.** [#32][i32]'s amendment shows a row for `m`
  "on a multi-currency source, and wherever a rule-excluded row has a
  candidate", and a row for an "unrelated" decision, and then says "Neither
  ever offers a create". [§7][s7] lets the user create a line of a
  multi-currency source account whose disposition is not `out_of_scope`
  (`a`, bound to the candidates shown), and [§18.1][s181] lets a row with
  deferring settlement evidence be created over it. The proposal wins: v1
  bars a create on every no-create row, whatever made it `out_of_scope` (R6),
  on every evidence-only row (R5) and on every orphaned row (R1), and nowhere
  else.
- An orphaned row accepts only `m` or `x` ([§8.2][s82]: "nothing else is
  accepted for an orphaned row"), while [§18.1][s181] offers the "unrelated"
  decision for rows with deferring settlement evidence. v1 follows §8.2 (R1):
  no `a`, `s` or `u` on an orphaned row.
- Whether an ordinary transfer row, queued because a destination search found
  a candidate, shows candidate lines when none of R1's cases applies. No
  source says; v1 does not require it.
- Two different fingerprints under one row that share their first 12 hex
  digits give a duplicate ID, which aborts under [§12][s12]. v1 defines no
  longer form.

[s1]: ../../proposals/draft/0005-beancount-ledger.md#1-scope
[s43]: ../../proposals/draft/0005-beancount-ledger.md#43-exit-codes
[s44]: ../../proposals/draft/0005-beancount-ledger.md#44-contracts-between-the-ledger-package-and-the-rest
[s7]: ../../proposals/draft/0005-beancount-ledger.md#7-correlation
[s82]: ../../proposals/draft/0005-beancount-ledger.md#82-match_existing
[s103]: ../../proposals/draft/0005-beancount-ledger.md#103-apply
[s104]: ../../proposals/draft/0005-beancount-ledger.md#104-idempotency
[s11]: ../../proposals/draft/0005-beancount-ledger.md#11-staging
[s12]: ../../proposals/draft/0005-beancount-ledger.md#12-review-file
[s16]: ../../proposals/draft/0005-beancount-ledger.md#16-build-order
[s181]: ../../proposals/draft/0005-beancount-ledger.md#181-s1-the-cash-side-v1
[ag-review]: ../../../../AGENTS.md#review-interface-rules-must
[ag-hard]: ../../../../AGENTS.md#hard-rules-for-anything-touching-a-ledger-must
[arch-review]: ../../architecture/05-building-block-view.md#review-file
[adr4]: ../../adr/0004-proposal-and-spec-process.md
[identity]: ../../../../src/autobook/book/identity.py
[i32]: https://github.com/Ralphovi/autobook/issues/32
[i33]: https://github.com/Ralphovi/autobook/issues/33
