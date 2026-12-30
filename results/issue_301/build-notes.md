# Build notes: apply-in / apply-out specification (#301), attempt 9

The draft of attempt 8 stands, with its structure. This attempt makes the four fixes of its
sign-off. Three small things follow from them that your list does not name (points 1 to 3
below).

A line number without a file name is one of `docs/design/specs/apply-in/v1.md`. `0005:` is
`docs/design/proposals/draft/0005-beancount-ledger.md`. Both are lines of the patched tree
(base `a3bbaf3`).

The patch has two files: the new specification (5525 lines) and its row in the index
(`docs/design/specs/README.md:22`). Against the draft of attempt 8, 522 lines are new and
56 are gone; 376 of the new ones are JSON of the examples. There is no test file, since
the brief names none: this is documentation, and no honest test could drive a writer that does
not exist yet.

**The gate is green here:** `engine/nox.sh gate`, exit 0, 8 sessions, 3289 tests, 230 links,
none broken, on exactly the text of the patch. The new file was known to git for that run
(`git add -N`), as it is in a commit. In Check, C4-ci will report
`docs/design/specs/README.md:22` as a broken link again, because the gate's tree does not
track added files (eduralph/pdca-harness#1119). Nothing in the patch works around that, as
the sign-off asks.

## What each point of the sign-off led to

| Point | Change | Lines | Sources |
|---|---|---|---|
| 1. When and from where | For a match, the writer takes `postings` and `moved_accounts` from ledger 1, once W20 has passed. Both MUST be in the batch's journal before the exchange | 299-303, 310-314 | `0005:1858-1860`, `0005:2235-2243`, `0005:2248-2259` |
| 1. `autobook resolve` | It copies both, and MUST NOT read them from the ledger as it then stands | 316-323 | `0005:2366-2369`; the journal has only the hash of a file Autobook does not own: `0005:2236` |
| 1. Not known | `null` in both fields, only on an `unverified` row. The entry then counts as having moved every one of the user's own accounts. The affected rows wait, and no check refuses the batch | 296-297, 325-329, 838-846; W23 629 | `0005:1482-1486` |
| 1. The rest | The scope table, R2, open question 28 and the #302 item | 37, 142-144, 5387-5403, 5443-5457 | |
| 1. The example | C16, fifth case: yours. The sixth shows `null`, and that the rest of the batch goes on | 4163-4267, 4269-4414 | |
| 2. The source | For a create, both come from the postings as step 4 rendered them. The row's columns are no source | 305-309 | `0005:2369-2372`, `0005:3494-3499`; `src/autobook/pipeline/decide.py:371` clears the approved columns |
| 2. For #302 | The list asks for them beside the fingerprint | 5451-5457 | |
| 2. The example | C17, third case: yours | 4685-4802 | |
| 3. *Reads* | `unrelated` in W68, W70 and W72 | 675, 677, 679 | |
| 3. The rule | It holds for an unevidenced posting too, and an applied line still accounts for its own entry | 927-931 | `docs/design/specs/review-file/v1.md:1191-1194` |
| 4. C15 | 1 July in both runs, and the prose before the second | 3636, 3582-3587 | `src/autobook/pipeline/admission.py:842` |
| 4. The rule | `from` does not move. The bookmark bounds the days that a check looks at | 393-395 | `0005:2666-2668`; set when a statement is admitted: `0005:2942-2943` |

**Why W69, W71, W73 and W74 do not read `unrelated`** (point 3 asks for a check):

- W69 asks whether each line up to the bookmark is applied and whether each identity in transit
  is on one entry. No judgement changes either.
- W71 takes applied lines only, and the dates of their entries.
- W73 and W74 start from an asserted balance. A judgement can change which balance is asserted,
  so it reaches them through `result of step 7`, which both name. Beyond that they ask which
  lines are outstanding, and a line is outstanding whatever is judged.
- W66 and W67 had it already.

Kept as drafted, as the sign-off says: open questions 13 (5303), 22 (5355) and 29 (5404),
and that a statement completes only when every currency of `statements.currencies` is
confirmed (1011-1012).

## Please look at these at sign-off

1. **A sentence of mine on applied lines** (929-931): "An applied line still accounts for its
   own entry: a judgement by itself changes neither the row's status nor its claim."

   Your point 3 lets three checks read `unrelated`. Without this sentence, one could read a
   judgement against a line's **own** entry as ending what the line accounts for. The state can
   occur: the review-file specification keeps a judgement when the user later chooses that
   entry with `m` (C212 there, `docs/design/specs/review-file/v1.md:2491`). Read that way, the
   balance is deferred or the line stays outstanding, and the statement never completes. By
   the text it completes. The numbers are below, under *Judgements in step 7*.

   **If you do not want it**, delete the sentence. Nothing else refers to it.
2. **The first four cases of C16, and C20, have one more row.** R4 now says that a batch of
   matches alone has no journal and leaves no row `unverified`. These five examples showed just
   such a batch, so they showed a state that cannot occur. Each now has the row that its batch
   created: the same line of 6 July, -12.00, `applied`, in 8 lines (the lines at 3761, 3893, 3995, 4100 and 5191;
   their claims at 3807, 3939, 4041, 4146 and 5236). No outcome changes. The script now
   fails an example that lacks such a row.
3. **What a later reapproval does** (320-323). 0005 leaves to #302 how a reapproval replaces the
   evidence of an `unverified` row (`0005:2400-2402`). The review-file specification assumes
   that it does not drop the accounts (`docs/design/specs/review-file/v1.md:2784-2788`). So the
   text says that a reapproval takes nothing out of these two fields, and leaves the rest to
   #302.

   **In one case your point 2 holds less than attempt 8 did:**
   - The batch booked an expense. The user makes the entry a transfer to Savings and approves
     that in the review.
   - Before `autobook resolve` has validated it, the user removes the `autobook-id` and moves
     the entry out of the window.
   - The Savings line, approved as income, is created, so the transfer is booked twice. The two
     fields say "expense", since that is what the batch booked. Attempt 8 read the approved
     columns here and held the row.

   Adding the accounts of the reapproval to `moved_accounts` closes it (`reapproved.py`, at the
   end of these notes). I did not make that a rule, because you named step 4 as the source and
   0005 gives the question to #302. The text names it as open there.

   **If you want it decided now**, take that clause out and add: "`moved_accounts` then also
   names every account that the reapproved postings, or the matched entry as reapproved,
   move."
4. **What `null` costs.** In `lost.py`, with nothing known, no row that waited goes on after
   the user's edit. 21,573 rows wait that could go on, against 14,049 with the evidence. This
   can only arise where the journal of an earlier version lacks the record. If #302 asks for
   the record from the start, it never does.
5. **R2 and the scope table now ask something of the journal** (142-144, 37), which is #302's.
   That follows from your point 1. 0005's list of what the journal holds (`0005:2235-2243`)
   does not name it, so #302 has to take it over.
6. **C17's third case names `autobook resolve`** as what invalidated the approval
   (`0005:2369-2372`). A later statement with another memo does it too (`0005:3494-3499`), but
   would need a second statement in the example.
7. **`claims.hash` of an `unverified` match** has the same weak point as your point 2: it comes
   from the recorded approval, which can be gone. I left it, since no result depends on it. An
   entry with the fingerprint of the lost one also moves the account by exactly the row's
   amount, and that alone holds it (`C17, no fingerprint recorded` in the output below).
8. **Unchanged from attempt 8**, should you want to look again: the half-sentence on the
   transfer screen (810-812); a copy that has kept the `autobook-id`, left to #302; the 12,768
   rows of `lost.py` that go on and are wrong, none of which waited before the user's edit
   either; and the name `moved_accounts`.

## What I checked, and how

**The throwaway script** (criterion 6; text and output below) reads the tables and the
examples from the specification itself. It checks that each block parses, that every key is in
the table of its object and that no field is missing. Beyond that it models R5 to R7 and
compares its result with every `apply-out`. New in this attempt: evidence that is not known;
the created row beside an `unverified` one; the days of a statement that stays open; and
judgements in step 7. Result: 78 checks, 149 fields in 27 tables, 58 documents, 0 problems.

**What the draft of attempt 8 would have done** with the new examples, by the same script:

| Case | Attempt 8 | The text |
|---|---|---|
| C16, fifth case, the evidence read from the ledger after the user's edit | `created`, so booked twice | queued |
| C16, sixth case, `[]` for what is not known | both rows `created` | the first queued, the second `created` |
| C17, third case, with the proposed postings | `created`, so booked twice | queued |
| C15, the next run, from 16 July | the same result | the same result |

**Judgements in step 7**, on the ledger of C13:

| The line, and what is judged | The text | `unrelated` not read | An applied line judged unrelated to its entry is not applied |
|---|---|---|---|
| rejected, facing the user's entry, judged unrelated | `unevidenced` | `candidate` | `unevidenced` |
| the same, and the entry has a copy since | `candidate` | `candidate` | `candidate` |
| rejected, facing the other account's transfer, judged unrelated | `asserted`, nothing completes | `candidate` | `asserted`, nothing completes |
| judged unrelated to the user's entry, which it has matched since | `asserted`, completes | `asserted`, completes | `unevidenced`, never completes |
| the same with the other account's transfer | `asserted`, completes | `asserted`, completes | `asserted`, never completes |

**Around a lost entry** (`lost.py`): one row is `unverified`, the user has edited its entry in
every combination, and the batch has one more row. 101,281 cases, of which 42,029 wait before
the edit.

| Rule | Rows that the edit releases | Wrong rows that went on before the edit too | Rows that wait only since the edit and could go on |
|---|---|---|---|
| the text | 0 | 12,768 | 14,049 |
| the text, what the entry booked is not known (`null`) | 0 | 7,148 | 21,573 |
| not known, written as `[]` (attempt 8) | 16,131 | 17,278 | 1,218 |
| not known, only the claiming row's own movement counts | 9,671 | 16,610 | 5,330 |
| a create's postings from the proposed columns (attempt 8) | 3,279 | 12,768 | 14,049 |

**Random histories** (`sim.py`): 20,000 histories of two accounts. Whether `from` moves with the
bookmark or not makes no difference: 313,201 statements complete, none wrongly, and 132
histories keep a statement open, for other causes. So fix 4 corrects the example and changes no
outcome.

**Nothing else changed.** `two.py`, `moved.py` and `sim.py` with mistakes of the user's give the
same results as in attempt 8. The model is my reading of the text and no production code. It
finds contradictions between the rules and the examples; it does not prove a writer right.

**Quotations.** `quotes.py` finds 109 of the 110 quotations of the prose and the tables word by
word in their source. The last one, "More than the unevidenced postings explain", starts a
sentence and differs by its capital letter.

## What I ruled out

- **A field of its own for "not known"** (for 1), instead of `null`. It is one more row in the
  table, and it could contradict the two fields that it speaks about. `null` cannot.
- **`null` only in `moved_accounts`, and `[]` in `postings`** (for 1). `[]` would still mean two
  things there.
- **Every row of the batch waits where nothing is known** (for 1). Simpler to say, but it stops
  rows that cannot be the other side: C16's line of 28 July would wait too.
- **Rebuilding a match's entry from the journal** (for 1). The journal has the previous content
  of the owned file only, and of every other file the hash (`0005:2236-2237`).
- **The approved columns while the approval stands, else the rendered postings** (for 2). While
  it stands the two are equal, so the rendered postings alone do. After a reapproval they
  differ, which is point 3 above.
- **`unrelated` in every row from W66 to W74** (for 3). *Reads* names every source of a check,
  "and only these" (R6), so a field that a check does not need would be wrong there.
- **Moving `from` to the day after the bookmark** (for 4). Your sign-off rules it out, and it
  changes no outcome.
- **A sentence instead of the created row** in C16 and C20 (point 2). It cost 3 lines against 40,
  but it would have admitted that five examples leave out a staged line, while R5 asks for
  every one.

## For #37: fields the architecture rows do not name

New since attempt 8: `other_rows.postings` and `other_rows.moved_accounts` can be `null`, and
the **writer** takes both for a match, from ledger 1 after W20, so it is the writer that puts
them in the journal. No field was added or renamed.

`docs/design/architecture/05-building-block-view.md:244` (`apply-in`) and `:246`
(`apply-out`) stay as they are; #37 updates both when it builds the contracts. They do not
name:

- **The first call** as such, with `main_file`, `owned_file`, `store_id`,
  `source_accounts` and `preimages` (R3).
- **`apply-in`:** `contract`, `version`, `batch`; `other_rows` (with `moved_accounts`);
  `known_currencies`; `unrelated`; `accounts` with `kind`, `order` and
  `statement_currencies`. The row speaks of "closing-balance inputs"; these are `lines`
  (with `line_key`, `status`, `matched_entry`, `entry_date`), `statements` (with
  `currencies`, `line_keys`), `coverage` (with `from`, `to`, `periodless`),
  `closing_balances` and `bookmarks`.
- **Per row of `apply-in`:** `value_date`, `payee`, `proposed_postings`, `trade_line`,
  `bound_to_shown`, `was_applied`, `applied_entry`, `applied_hash`. The row names one
  "optional match hash"; it is `match.hash`, never `null` inside a `match`.
- **`apply-out`:** `contract`, `version`, `batch`, `operation_id`, `outcome`,
  `failed_check`, `completed`, `bookmarks`, `preimages`; per row `queue_reason` and
  `applied_hash`; per balance `currency`, `reason`, `difference` and `unevidenced`.
- **A word to change:** `:246` says of a row that "`applied` is reported only after the
  read-back". In the specification `applied` is an `outcome` of the batch, and a row is
  `created` or `matched` (R9).

**For #302.** What the journal has to hold, and `autobook resolve` to copy to an `unverified`
row (5451-5457):

- of a created entry: its fingerprint, and its postings as step 4 rendered them;
- of a matched entry, from ledger 1 once W20 has passed: the sum in each account and currency,
  and every account in which a posting is not zero, also where the postings cancel out.

And what it has to decide: how a reapproval changes this evidence (point 3 above), and what the
claim holds where only a copy has kept the identity.

**For #274**, as before. Which proposals go with a completed statement in a currency that gets
no new bookmark (5459-5462).

## Commit readiness

- `git apply --check --whitespace=error` on the clean base passes, and the result is byte for
  byte the tree I checked. No trailing whitespace.
- `gitleaks` on both files with the arguments of the project's hook: no leaks. The local
  version is 8.21.2; the hook pins 8.30.1. `typos` and `lint_docs.py`: clean. The pre-commit
  hooks themselves were not run, because they fetch gitleaks from github.com.
- `git status --porcelain --untracked-files=all` shows the two files, and beside them the
  sandbox's own placeholders (`.claude/*`, `.mcp.json`), which are not in the patch.

## Red to green, and the three questions

On the base, `git cat-file -e HEAD:docs/design/specs/apply-in/v1.md` fails; with the patch the
file is there and the gate passes. C4-verify cannot verify a patch that changes `docs/` only
(exit 77), as the brief expects. So the answers below are about the throwaway script, the only
thing here that can go red.

- **(a) Genuine red? Yes.** I undid each change in a copy of the text and ran the script on the
  copy (`undo.py`). The text itself gives no problem; each of the 51 undone changes gives
  at least one. "Round" is the attempt whose fix is undone. These are the 15 of this
  attempt; all are below, under *Undone changes*:

  ~~~~text
  nothing undone: 0 problem(s)
  round 9: C16's fifth case, where `autobook resolve` looks for the entry in the ledger: 3 problem(s), first: C16 5: an `unverified` row whose entry booked nothing
  round 9: C16's fifth case, where it finds the entry's other side as an expense: 1 problem(s), first: C16 5: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'created', None)]
  round 9: C16's sixth case writes `[]` for what is not known: 4 problem(s), first: C16 6: an `unverified` row whose entry booked nothing
  round 9: C16's sixth case has the postings and not the accounts: 15 problem(s), first: C16 6: evidence that is not known
  round 9: C16's sixth case books the line of 8 July: 2 problem(s), first: C16 7: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'queued', 'the entry is claimed by an unverified row'), ('AB-01JZ8M3Q6T5W9X2C4V7B1N0PNE', ' ...
  round 9: C16's sixth case queues the line of 28 July too: 1 problem(s), first: C16 7: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'queued', 'the entry is claimed by an unverified row'), ('AB-01JZ8M3Q6T5W9X2C4V7B1N0P ...
  round 9: C16's first case does not show the row that its batch created: 1 problem(s), first: C16 0: an `unverified` row, and none that its batch created
  round 9: nor does C20: 1 problem(s), first: C20 0: an `unverified` row, and none that its batch created
  round 9: C17's third case has the proposed postings: 1 problem(s), first: C17 5: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PNG', 'created', None)]
  round 9: C17's third case books the income: 2 problem(s), first: C17 5: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PNG', 'queued', 'the entry is claimed by an unverified row')]
  round 9: `other_rows.postings` is never `null`: 2 problem(s), first: other_row.postings: bad value None for 'array of `posting`' / 'never; `[]`: nothing is saved or proposed'
  round 9: W68 does not read `unrelated`: 1 problem(s), first: W68: does not read unrelated
  round 9: W70 does not read it: 1 problem(s), first: W70: does not read unrelated
  round 9: W72 does not read it: 1 problem(s), first: W72: does not read unrelated
  round 9: C15's July statement starts on 16 July in the next run: 2 problem(s), first: C15 2: the days of a statement that stays open have moved
  ~~~~

  The script cannot read prose. So a wrong sentence in a paragraph shows only through the
  examples and through the model, which I wrote from that text. The changes that are prose
  alone have no undone case for that reason: R2, the paragraphs of R4 and R6, open question 28
  and the #302 item.
- **(b) Production path? There is none yet.** The product is the document, and the script reads
  the document itself: its tables, its check table and its examples, no copy. The rules in the
  model are my reading of R5 to R7. The writer they describe is built in #37.
- **(c) Fixture includes the fault? Yes.** The ledger behind C16's fifth and sixth case holds
  the transfer on 15 July, after the user's edit, and none with the hash that the claim names.
  The one behind C17's third case holds the transfer on 17 July, without its `autobook-id`.
  Every case of `lost.py` has the user's edit.

## What I read beside the brief

The sign-off says to keep the draft, and it is only in `iteration-v8/patch.diff`. I also used the
`build-notes.md` of attempts 8 and 7: the scripts, the list for #37 and the source tables come
from there. In the target tree: `AGENTS.md`, 0005, the review-file specification, `reader.py`,
`contracts.py`, `decide.py` and `admission.py`.

One command was denied: a second reading of the last block of the brief, late in the session. I
had read that block before, so I worked from what I had, and did not try another way.

The gate needs `pypi.org` and `files.pythonhosted.org`, which the sandbox allows only when a
command asks for them.

## Where each field comes from in 0005

149 fields in 27 tables, each found by a verbatim phrase. In the specification itself each
field has its source column and the sections are linked. Changed in this attempt:
`other_row.postings`, `other_row.moved_accounts` and `range.from`.

| Object | Field | 0005 |
|---|---|---|
| `first-call` | `main_file`, `owned_file` | `:313` |
| `first-call` | `store_id` | `:2625` |
| `first-call` | `source_accounts` | `:2909-2910` |
| `first-call` | `preimages` | `:1822-1823` |
| `preimage` | `path`, `sha256` | `:1822-1823`, `:2800` |
| `apply-in` | `contract`, `version` | `src/autobook/contracts.py:15-17`, the form of the existing contracts |
| `apply-in` | `batch` | `:2236`, `:2790` |
| `apply-in` | `rows` | `:1764` |
| `apply-in` | `other_rows` | `:1937` |
| `apply-in` | `lines` | `:2144-2145`, `:2149` |
| `apply-in` | `statements` | `:2177-2179` |
| `apply-in` | `coverage` | `:2082-2083` |
| `apply-in` | `closing_balances` | `:2023-2024` |
| `apply-in` | `bookmarks` | `:307` |
| `apply-in` | `accounts` | `:1934`, `:331` |
| `apply-in` | `clearing_accounts` | `:307` |
| `apply-in` | `known_currencies` | `:306` |
| `apply-in` | `holds` | `:1837-1838` |
| `apply-in` | `claims` | `:307` |
| `apply-in` | `unrelated` | `:2045` |
| `row` | `proposal_id`, `disposition`, `source_account`, `amount_cents`, `currency`, `date`, `narration`, `document_url` | `:307` |
| `row` | `payee` | `:4300` (open, #106) |
| `row` | `value_date` | `:1705` |
| `row` | `postings` | `:2714`, `:2718` |
| `row` | `proposed_postings` | `:1235` |
| `row` | `match` | `:307` |
| `row` | `trade_line` | `:3462-3463` |
| `row` | `clearing_account` | `:307` |
| `row` | `bound_to_shown` | `:1874-1875` |
| `row` | `shown` | `:307` |
| `row` | `gate` | `:307` |
| `row` | `was_applied` | `:1830-1831` |
| `row` | `applied_entry` | `:1826` |
| `row` | `applied_hash` | `:2731` |
| `posting` | `account`, `amount_cents`, `currency` | `:1973-1974`; for the entry of an `unverified` match `:2368-2369` |
| `match` | `mode` | `:307`, `:3657` |
| `match` | `identity` | `:307`, `:1858-1860` |
| `match` | `hash` | `:307`, `:1564` |
| `shown` | `exact`, `settlement`, `transfer` | `:2782-2783` |
| `screen` | `account`, `entries` | `:2781` |
| `shown_entry` | `identity`, `fingerprint`, `count` | `:1398` |
| `gate_leg` | `account`, `currency`, `result` | `:2778-2779` |
| `other_row` | `proposal_id`, `source_account`, `status`, `date`, `amount_cents`, `currency` | `:1938`, `:1941-1942` |
| `other_row` | `postings` | `:1942`; for an `unverified` row, as booked: `:2366-2369`, `:2235-2243` |
| `other_row` | `moved_accounts` | `:1482-1486`, `:1901`, `:2366-2369`; the reader's rule: `src/autobook/book/reader.py:1061-1072` |
| `line` | `source_account`, `line_key`, `proposal_id` | `:2149` |
| `line` | `date`, `amount_cents`, `currency` | `:2037-2038` |
| `line` | `status` | `:2031-2032` |
| `line` | `matched_entry`, `entry_date` | `:2091-2092`, `:2096-2097` |
| `statement` | `source_account`, `statement_sha256` | `:307` |
| `statement` | `currencies` | `:2113-2114` |
| `statement` | `line_keys` | `:2766-2769`; without the lines that left staging `:2858-2867` |
| `coverage` | `account`, `currency`, `ranges` | `:2081-2082` |
| `range` | `statement_sha256`, `from` | `:2666-2668`; set at admission: `src/autobook/pipeline/admission.py:842` |
| `range` | `to` | `:530-531`, `:2854` |
| `range` | `periodless` | `:2116` |
| `closing_balance` | `statement_sha256`, `account` | `:307` |
| `closing_balance` | `currency`, `amount_cents` | `:2029-2030` |
| `closing_balance` | `date` | `:2078-2079` |
| `bookmark` | `account`, `currency`, `through_date`, `bank_balance_cents` | `:2897-2898` |
| `bookmark` | `ledger_balance_cents` | `:2898-2899` |
| `bookmark` | `in_transit` | `:2900` |
| `bookmark` | `statement_sha256` | `:2863` |
| `source_account` | `account`, `kind` | `:1164-1165`, `:331` |
| `source_account` | `order` | `:1151-1152` |
| `source_account` | `statement_currencies` | `:1159-1160` |
| `clearing_account` | `account`, `source_account`, `currency`, `state` | `:1183-1184` |
| `hold` | `account` | `:1658` |
| `hold` | `kind` | `:2739` |
| `claim` | `account`, `currency` | `:1489-1490` |
| `claim` | `entry`, `proposal_id` | `:1497` |
| `claim` | `status` | `:1492-1493` |
| `claim` | `hash` | `:1476`; for an `unverified` create `:2368-2369`, `:2386-2387` |
| `unrelated` | `proposal_id`, `account`, `entries` | `:2046-2048` |
| `apply-out` | `contract`, `version`, `batch` | as in `apply-in` |
| `apply-out` | `operation_id` | `:2300-2301` |
| `apply-out` | `outcome` | `:2205-2206`, `:2011` |
| `apply-out` | `failed_check` | not in 0005; open question 9 |
| `apply-out` | `rows` | `:307` |
| `apply-out` | `balances` | `:307` |
| `apply-out` | `completed`, `bookmarks` | `:307` |
| `apply-out` | `preimages` | `:2529-2531` |
| `out_row` | `proposal_id`, `entry`, `status` | `:307` |
| `out_row` | `queue_reason` | `:1840-1841` |
| `out_row` | `applied_hash` | `:2731` |
| `balance` | `statement_sha256`, `result` | `:2155-2156`; `already_reconciled` `:2938` |
| `balance` | `currency` | `:2029-2030` |
| `balance` | `reason` | `:734-735` |
| `balance` | `difference` | `:2939-2941` |
| `balance` | `unevidenced` | `:2137-2138` |
| `unevidenced_posting` | `entry`, `date`, `amount`, `currency` | `:2137-2138` |
| `kept_preimage` | `path`, `sha256` | `:2529-2531` |
| `kept_preimage` | `kind` | `:2798-2799` |

## Where each check comes from in 0005

The lines of the quote in each row of R6, in the order of its table:

W01 `:1811-1812`, W02 `:1815-1816`, W03 `:1821-1822`, W04 `:1821-1822`, W05 `:1822-1823`, W06 `:2574-2575`, W07 `:2567-2568`, W08 `:2624-2625`, W09 `:2909`, W10 `:1825`, W11 `:1826`, W12 `:1830`, W13 `:1204-1205`, W14 `:1837-1839`, W15 `:1842`, W16 `:1846`, W17 `:1847`, W18 `:1851-1852`, W19 `:3462-3463`, W20 `:1858-1860`, W21 `:1864-1865`, W22 `:1857-1858`, W23 `:1477-1478`, W24 `:3543-3545`, W25 `:3643-3645`, W26 `:1324-1325`, W27 `:1235-1236`, W28 `:1238-1239`, W29 `:1866-1867`, W30 `:1882-1883`, W31 `:1874-1875`, W32 `:1876-1877`, W33 `:1893-1894`, W34 `:1900-1901`, W35 `:1383-1384`, W36 `:3633-3634`, W37 `:1905-1906`, W38 `:1911-1912`, W39 `:1916-1917`, W40 `:1937`, W41 `:3688-3689`, W42 `:3695-3697`, W43 `:3739-3740`, W44 `:1958-1959`, W45 `:1961`, W46 `:1963-1964`, W47 `:2267-2268`, W48 `:2270-2271`, W49 `:2272-2273`, W50 `:2579-2581`, W51 `:1968-1969`, W52 `:2547`, W53 `:1953-1954`, W54 `:1973-1974`, W55 `:1978`, W56 `:1990-1991`, W57 `:1995`, W58 `:2001`, W59 `:2004`, W60 `:2013`, W61 `:2017-2018`, W62 `:2024`, W78 `:2940-2941`, W63 `:2021`, W64 `:2078-2079`, W65 `:2082-2083`, W66 `:2049-2050`, W67 `:2063-2064`, W68 `:2110-2111`, W69 `:2960-2961`, W70 `:2137-2138`, W71 `:2096-2097`, W72 `:2031`, W73 `:2177-2179`, W74 `:2853-2854`, W75 `:2188`, W76 `:2194`, W77 `:2204-2205`

## The throwaway check (criterion 6)

`python3 -I check.py`, from the root of the target tree. "Round" in these outputs is the
attempt. Its output:

~~~~text
The first call 0 first-call parses; keys and required fields: ok
C1             0 apply-in   parses; keys and required fields: ok
C1             1 apply-out  parses; keys and required fields: ok
C1             2 apply-out  parses; keys and required fields: ok
C2             0 apply-in   parses; keys and required fields: ok
C2             1 apply-out  parses; keys and required fields: ok
C3             0 apply-in   parses; keys and required fields: ok
C3             1 apply-out  parses; keys and required fields: ok
C4             0 apply-in   parses; keys and required fields: ok
C4             1 apply-out  parses; keys and required fields: ok
C4             2 apply-out  parses; keys and required fields: ok
C4             3 apply-out  parses; keys and required fields: ok
C5             0 apply-in   parses; keys and required fields: ok
C5             1 apply-out  parses; keys and required fields: ok
C6             0 apply-in   parses; keys and required fields: ok
C6             1 apply-out  parses; keys and required fields: ok
C7             0 apply-in   parses; keys and required fields: ok
C7             1 apply-out  parses; keys and required fields: ok
C8             0 apply-in   parses; keys and required fields: ok
C8             1 apply-out  parses; keys and required fields: ok
C9             0 apply-in   parses; keys and required fields: ok
C9             1 apply-out  parses; keys and required fields: ok
C10            0 apply-in   parses; keys and required fields: ok
C10            1 apply-out  parses; keys and required fields: ok
C11            0 apply-in   parses; keys and required fields: ok
C11            1 apply-out  parses; keys and required fields: ok
C12            0 apply-in   parses; keys and required fields: ok
C12            1 apply-out  parses; keys and required fields: ok
C13            0 apply-in   parses; keys and required fields: ok
C13            1 apply-out  parses; keys and required fields: ok
C14            0 apply-in   parses; keys and required fields: ok
C14            1 apply-out  parses; keys and required fields: ok
C14            2 apply-out  parses; keys and required fields: ok
C15            0 apply-in   parses; keys and required fields: ok
C15            1 apply-out  parses; keys and required fields: ok
C15            2 apply-in   parses; keys and required fields: ok
C15            3 apply-out  parses; keys and required fields: ok
C16            0 apply-in   parses; keys and required fields: ok
C16            1 apply-out  parses; keys and required fields: ok
C16            2 apply-in   parses; keys and required fields: ok
C16            3 apply-in   parses; keys and required fields: ok
C16            4 apply-in   parses; keys and required fields: ok
C16            5 apply-in   parses; keys and required fields: ok
C16            6 apply-in   parses; keys and required fields: ok
C16            7 apply-out  parses; keys and required fields: ok
C17            0 apply-in   parses; keys and required fields: ok
C17            1 apply-out  parses; keys and required fields: ok
C17            2 apply-in   parses; keys and required fields: ok
C17            3 apply-out  parses; keys and required fields: ok
C17            4 apply-in   parses; keys and required fields: ok
C17            5 apply-out  parses; keys and required fields: ok
C18            0 apply-in   parses; keys and required fields: ok
C18            1 apply-out  parses; keys and required fields: ok
C18            2 apply-out  parses; keys and required fields: ok
C19            0 apply-in   parses; keys and required fields: ok
C19            1 apply-out  parses; keys and required fields: ok
C20            0 apply-in   parses; keys and required fields: ok
C20            1 apply-out  parses; keys and required fields: ok
cases wanted and not shown: []
C1 1: rows ['created'] balances ['asserted'] completed 1
C1 2: rows ['created'] balances ['failed'] completed 0
C2 1: rows ['created'] balances ['unevidenced'] completed 0
C3 1: rows ['matched', 'needs a match decision'] balances ['candidate'] completed 0
C4 1: rows ['matched'] balances ['unevidenced'] completed 0
C4 2: rows ['the entry has an identical copy'] balances [] completed 0
C4 3: rows ["the entry's autobook-id is on more than one entry"] balances [] completed 0
C5 1: rows ['created'] balances ['asserted'] completed 0
C6 1: rows ['matched', 'matched'] balances ['asserted', 'asserted'] completed 2
C7 1: rows ['created'] balances ['asserted', 'candidate'] completed 1
C8 1: rows ['created'] balances ['unevidenced', 'undated_balance'] completed 0
C9 1: rows ['created', 'destination currency unknown', 'created'] balances ['asserted'] completed 0
C10 1: rows ['matched', 'created', 'created'] balances ['asserted', 'asserted'] completed 1
C11 1: rows ['created'] balances ['candidate', 'unevidenced'] completed 0
C12 1: rows ['needs a match decision', 'fx-gate-changed', 'counterpart not bookable', 'created'] balances ['asserted'] completed 0
C13 1: rows ['created'] balances ['unevidenced'] completed 0
C14 1: rows ['created', 'created'] balances ['reconciled_period_changed'] completed 0
C14 2: rows ['needs a match decision', 'created'] balances ['reconciled_period_changed'] completed 0
C15 1: rows ['created'] balances ['asserted'] completed 2
C15 3: rows ['created'] balances ['asserted'] completed 2
C16 1: rows ['the entry is claimed by an unverified row'] balances [] completed 0
C16 2: rows ['the entry is claimed by an unverified row'] balances [] completed 0
C16 3: rows ['the entry is claimed by an unverified row'] balances [] completed 0
C16 4: rows ['the entry is claimed by an unverified row'] balances [] completed 0
C16 5: rows ['the entry is claimed by an unverified row'] balances [] completed 0
C16 7: rows ['the entry is claimed by an unverified row', 'created'] balances [] completed 0
C17 1: rows ['the entry is claimed by an unverified row', 'the entry is claimed by an unverified row'] balances [] completed 0
C17 3: rows ['the entry is claimed by an unverified row'] balances [] completed 0
C17 5: rows ['the entry is claimed by an unverified row'] balances [] completed 0
C18 1: rows ['created'] balances ['asserted', 'asserted'] completed 2
C18 2: rows ['created'] balances ['unevidenced', 'asserted'] completed 0
C19 1: rows ['created'] balances ['already_reconciled -20.00', 'asserted'] completed 2
C20 1: rows ['the entry is claimed by an unverified row'] balances [] completed 0

the same, with one rule of an earlier round:
C12, destination search bound by the bookmark: ['created', 'fx-gate-changed', 'counterpart not bookable', 'created'] ['asserted', 'reconciled_period_changed'] completed 0
C12, pairing among the rows still in the batch: ['needs a match decision', 'fx-gate-changed', 'created', 'transfer amounts disagree'] ['asserted', 'reconciled_period_changed'] completed 0
C12, every balance passed is evaluated, no bookmark check: ['needs a match decision', 'fx-gate-changed', 'counterpart not bookable', 'created'] ['asserted', 'failed'] completed 0
C13, a line judged by its entry's own date: ['created'] ['asserted'] completed 1
C14 2, the bookmark's balance compared only: ['created', 'created'] ['failed'] completed 0
C15, a statement completes whatever days it covers: ['created'] ['asserted'] completed 3
C1, every posting of an account without a bookmark counts: ['created'] ['unevidenced'] completed 0
C16 1, only the batch's row can show the transfer: the entry is claimed by an unverified row ; only the claiming row can: the entry is claimed by an unverified row ; neither: the entry is claimed by an unverified row ; neither, and the entry is in no screen as it was booked: created
C16 2, only the batch's row can show the transfer: the entry is claimed by an unverified row ; only the claiming row can: created ; neither: created ; neither, and the entry is in no screen as it was booked: created
C16 3, only the batch's row can show the transfer: created ; only the claiming row can: the entry is claimed by an unverified row ; neither: created ; neither, and the entry is in no screen as it was booked: created
C16 4, only the batch's row can show the transfer: created ; only the claiming row can: the entry is claimed by an unverified row ; neither: created ; neither, and the entry is in no screen as it was booked: created
C16 5, only the batch's row can show the transfer: created ; only the claiming row can: the entry is claimed by an unverified row ; neither: created ; neither, and the entry is in no screen as it was booked: created
C16 7, only the batch's row can show the transfer: the entry is claimed by an unverified row created ; only the claiming row can: the entry is claimed by an unverified row created ; neither: the entry is claimed by an unverified row created ; neither, and the entry is in no screen as it was booked: created created
C16 4, the claiming row shows a transfer by its postings, as in round 7: created
C17 3, the unchanged copy rules out the other entry, as in round 7: matched
C15 3, `line_keys` still names the lines that are gone, as round 7 could be read: ['created'] ['asserted'] completed 0
C16 7, what is not known counts as nothing booked: created created ; as the claiming row's own movement: created created
C16 5, the evidence read from the ledger after the edit: created
C17 5, `postings` from the proposed columns, as in round 8: created
C15 3, the July statement from 16 July on, as in round 8: ['created'] ['asserted'] completed 2 ; the same: True
C20, the settlement evidence of a lost entry goes by its sums: ['created'] [] completed 0
C19, a balance on or before the bookmark is asserted again: ['created'] ['failed'] completed 0
C19, the bookmark confirms no statement: ['created'] ['already_reconciled -20.00', 'asserted'] completed 0
C19, by the rules of round 6: ['created'] ['failed'] completed 0
C16, W23 needs the postings of both sides, and a match shows none: ['created'] [] completed 0
C17, W23 looks for no lost entry: ['matched', 'created'] [] completed 0
C18 1, one currency is enough: ['created'] ['asserted', 'asserted'] completed 2
C18 2, one currency is enough: ['created'] ['unevidenced', 'asserted'] completed 2
every example, by the rules of round 7 where they differ: C16 4 C17 3
every example, by the rules of round 6 where they differ: C16 3 C16 4 C16 5 C17 3 C19 1 C20 1

cases no example shows, by the text's rules (and an earlier one):
C1, its entry in the ledger already: ['already_in_ledger'] ; applied before and its entry gone: ['entry_missing']
C12, the gated row in other_rows: ['needs a match decision', 'counterpart not bookable', 'created'] ['asserted'] completed 0
C7, a second equal debit: ['ambiguous transfer', 'ambiguous transfer'] [] completed 0
C13, the entry moved to 11 July: ['created'] ['asserted'] completed 1
C13, the entry moved to 10 June: ['created'] ['reconciled_period_changed'] completed 0
C13, to 10 June and no bookmark yet: ['created'] ['unevidenced'] completed 0 ; without the claimed entry among the unevidenced: ['created'] ['failed'] completed 0
C14, the line still applied, its entry unchanged: ['created'] ['asserted'] completed 1 ; the balance compared only: ['created'] ['asserted'] completed 1
C14, the line still applied, its entry with another narration: ['created'] ['reconciled_period_changed'] completed 0 ; the balance compared only: ['created'] ['failed'] completed 0
C14, the line still applied, its entry with a copy of 2 August: ['created'] ['candidate'] completed 0 ; the balance compared only: ['created'] ['candidate'] completed 0
C15, the line of 3 July open, held by the longest statement only: ['created'] ['asserted'] completed 0
a late transfer of 20 June into Savings, whose first statement starts in July: ['created'] ['asserted', 'counterpart_span'] completed 1 ; without the rule for older transfers: ['created'] ['asserted', 'failed'] completed 0
the next batch, with that transfer in the ledger since admission: ['created'] ['asserted'] completed 1
a late transfer of 30 June into Savings, reconciled to 30 June: ['created'] ['asserted', 'reconciled_period_changed'] completed 1 ; without the bookmark check: ['created'] ['asserted', 'failed'] completed 0
then the line of 1 July in Savings, booked as income: ['needs a match decision'] ; by the transfer screen alone: ['transfer amounts disagree'] ; with that bound as well: ['created']
the same with a transfer the user wrote by hand, with a fee: ['needs a match decision'] ; a create always bound: ['created']
both in one batch: ['created', 'transfer amounts disagree']
the line of a transfer in transit that another line took: ['needs a match decision'] ; where a claim ends the transit: ['created']
a create of 2026-07-06 and a match of 2026-07-10, in the order of the batch: ['created', 'ambiguous match']
a create of 2026-07-15 and a match of 2026-07-10, in the order of the batch: ['matched', 'ambiguous match']
W23, the entry of an `unverified` row is lost (the text's rule | where another one differs):
  C16: held | round 5: transfer amounts disagree
  C16, the batch's row of 150.00: held | without the counterparts: transfer amounts disagree; round 5: transfer amounts disagree
  C16, the user typed an expense over the proposed transfer: held | round 5: transfer amounts disagree
  C16, the same over a proposed transfer of 150.00: held | without the counterparts: transfer amounts disagree; round 5: transfer amounts disagree
  C16, an expense of 200.00 that nothing in the batch shows as a transfer: held | round 5: transfer amounts disagree
  C16, the same, the entry changed to 201.00: held | round 5: created
  C16, the same, the entry was the user's income and is a transfer now: transfer amounts disagree | every rule says so
  C16, the same, the entry was the user's income and still is: created | every rule says so
  C16's second case: held | without the counterparts: created; only the claiming row can show the transfer: created; round 5: created
  C16's third case: held | without the counterparts: created; only the batch's row can show the transfer: created; round 6: created; round 5: created
  C16's fourth case: held | without the counterparts: created; the claiming row shows a transfer by its postings: created; only the batch's row can show the transfer: created; round 7: created; round 6: created; round 5: created
  C16's second case, the user typed an expense over the proposed transfer: held | without the counterparts: created; without the proposed postings: created; only the claiming row can show the transfer: created; round 5: created
  C16, the expense of 205.00, a fee included: held | round 5: created
  C16, the same, the entry moved to 24 July: held | round 5: created
  C16, the same, the entry changed to 201.00 and 206.00: held | round 5: created
  the same expense of 200.00, the claiming row being a create out of the first account: held | round 5: transfer amounts disagree
  the one of 205.00, the claiming row being such a create with the fee: held | round 5: created
  the same, its entry has only lost its `autobook-id`, the other bank's line is of 200.00: held | round 5: created
  the same, and the other bank's line is of 208.00: held | round 5: created
  the same line on 18 July, the entry moved to 20 July: held | in the claiming line's window only: created; without the entries that may be it: created; an entry without its `autobook-id` is in no transfer screen: created; round 5: created
  an expense of 50.00 beside it: held | round 5: transfer amounts disagree
  C16, the batch's row of 1 July, nine days before the claiming line: held | a lost entry is in no screen as it was booked: transfer amounts disagree; a matched entry counts only on the day of the claiming line: transfer amounts disagree; round 5: transfer amounts disagree
  C16, the entry moved to 12 July, in both windows: held | round 5: needs a match decision
  C16, the entry moved to 24 July, in neither: held | round 5: created
  C16, the entry deleted: held | round 5: created
  C16, a match to the entry on 13 July: held | round 5: matched
  C16, a match to it on 4 July, before the claiming line's window: held | round 5: matched
  C17: held held | without the entries that may be it: matched, held; round 5: matched, created
  C17's third case: held | round 5: created
  C17's third case, the second account's line on 16 July, one day too late to be near the claiming one: created | every rule says so
  C17's third case, a payment of 198.00 out of the second account: created | every rule says so
  C17, the entry deleted: match_changed held | a lost entry is in no screen as it was booked: match_changed, needs a match decision; round 5: match_changed, needs a match decision
  C17, no fingerprint recorded: held held | without the entries that may be it: matched, held; round 5: matched, created
  C17, the narration changed too, so the hash finds nothing: held held | without the entries that may be it: matched, held; round 5: matched, created
  C17, the entry moved to 20 July as well, out of the claiming line's window: held held | in the claiming line's window only: matched, held; without the entries that may be it: matched, held; round 5: matched, created
  C17, an entry of the same amount two months later, which the batch saw: held held | in the claiming line's window only: matched, created; without the entries that may be it: matched, created; round 5: matched, created
  C17, the amount of the entry changed to 43.90, and the batch's rows are of 43.90: matched created | every rule says so
  C17, the hash finds the lost entry and the batch saw another one: held | without the entries that may be it: matched; one entry with the hash is enough: matched; as many entries with the hash as there are lost claims with it rule out the others: matched; round 7: matched; round 6: matched; round 5: matched
  C17, two identical `unverified` creates that both lost their `autobook-id`; the user reworded one: held | without the entries that may be it: matched; one entry with the hash is enough: matched; round 5: matched
  C17, two identical `unverified` creates that both lost their `autobook-id`; the ledger has both and a third one by hand: held | without the entries that may be it: matched; one entry with the hash is enough: matched; as many entries with the hash as there are lost claims with it rule out the others: matched; round 7: matched; round 6: matched; round 5: matched
  a line of 11 July in the claiming account, matched to a transfer whose first side's statement has completed: matched | every rule says so
  a line of 11 July in the claiming account, matched to a transfer whose first side's statement is not known: held | without the entries that may be it: matched; round 5: matched
  C17, a create of 22 July that finds no such entry: created | every rule says so
  C17, a create of 50.00 on 17 July: created | every rule says so
  a matched entry of -200.00 EUR and +170.00 GBP, deleted, and the line in pounds as income: held | a lost entry is in no screen as it was booked: created; round 5: created
  a split of 500.00 into 200.00, the claiming line's, and 300.005, and the third account's line of 300.00 as income: held | an account that only `moved_accounts` names is in no transfer screen: created; a lost entry is in no screen as it was booked: created; round 7: created; round 6: created; round 5: created
  C20: held | a lost entry is in no screen as it was booked: created; the settlement evidence of a lost entry goes by its sums: created; round 6: created; round 5: created
  C20, the settlement account's line of 20 July, on the last day that the entry can reach: held | a lost entry is in no screen as it was booked: created; a matched entry counts only on the day of the claiming line: created; the settlement evidence of a lost entry goes by its sums: created; round 6: created; round 5: created
  C20, its line of 21 July: created | every rule says so
  C20, the same beside another line of that account, of 17 July: held | a lost entry is in no screen as it was booked: created; a matched entry counts only on the day of the claiming line: created; on a settlement account a lost entry is no trade evidence: created; the settlement evidence of a lost entry goes by its sums: created; round 6: created; round 5: created
  C5 on 15 July, a line of 11 July, and a hand-written trade that the line of 2 July matched, deleted: held | a lost entry is in no screen as it was booked: created; a matched entry counts only on the day of the claiming line: created; on a settlement account a lost entry is no trade evidence: created; round 5: created
the same cases where what the entry booked is not known (`null`): 51 ; none goes on that waits with the evidence
  a row more waits: 3: C16, the same, the entry was the user's income and is a transfer now; C16, the same, the entry was the user's income and still is; C17's third case, a payment of 198.00 out of the second account
  a row that waits with the evidence goes on by []: 19: C16, an expense of 200.00 that nothing in the batch shows as a transfer; C16, the same, the entry changed to 201.00; C16's third case; C16's fourth case; C16, the expense of 205.00, a fee included; C16, the same, the entry moved to 24 July; C16, the same, the entry changed to 201.00 and 206.00; the same expense of 200.00, the claiming row being a create out of the first account; the one of 205.00, the claiming row being such a create with the fee; an expense of 50.00 beside it; C16, the batch's row of 1 July, nine days before the claiming line; C17's third case; C17, the entry deleted; a matched entry of -200.00 EUR and +170.00 GBP, deleted, and the line in pounds as income; a split of 500.00 into 200.00, the claiming line's, and 300.005, and the third account's line of 300.00 as income; C20; C20, the settlement account's line of 20 July, on the last day that the entry can reach; C20, the same beside another line of that account, of 17 July; C5 on 15 July, a line of 11 July, and a hand-written trade that the line of 2 July matched, deleted
a create of the claiming row's account where what the entry booked is not known (with the evidence | not known):
  an expense of 50.00: created | created
  50.00 into a deposit without statements: created | the entry is claimed by an unverified row
C13, its line of 14 July and an entry of that amount, in step 7 (the text's rule | `unrelated` is not looked at | an applied line judged unrelated to its entry is not applied):
  the line is rejected, the entry is the user's, no judgement: ['candidate'] completed 0 | ['candidate'] completed 0 | ['candidate'] completed 0
  the same, judged unrelated: ['unevidenced'] completed 0 | ['candidate'] completed 0 | ['unevidenced'] completed 0
  the same, and the entry has a copy since: ['candidate'] completed 0 | ['candidate'] completed 0 | ['candidate'] completed 0
  the line is rejected, the entry is the other account's transfer, judged unrelated: ['asserted'] completed 0 | ['candidate'] completed 0 | ['asserted'] completed 0
  the line was judged unrelated to the user's entry, and has matched it since: ['asserted'] completed 1 | ['asserted'] completed 1 | ['unevidenced'] completed 0
  the same with the other account's transfer: ['asserted'] completed 1 | ['asserted'] completed 1 | ['asserted'] completed 0
C5, its open line of 24 July faces a hand-written trade of that day: ['settlement_evidence'] completed 0 ; judged unrelated: ['unevidenced'] completed 0
C18, which statements complete (the text's rule | one currency is enough):
  as it is: ['asserted', 'asserted'] completed 2 | ['asserted', 'asserted'] completed 2
  without the second statement: ['asserted'] completed 0 | ['asserted'] completed 1
  the line of 14 July, in euros, not booked: ['asserted', 'asserted'] completed 0 | ['asserted', 'asserted'] completed 0
  a statement of 1 to 7 July before them, in euros: ['asserted', 'asserted', 'asserted'] completed 3 | ['asserted', 'asserted', 'asserted'] completed 3
  the same, with the withdrawal: ['asserted', 'unevidenced', 'asserted'] completed 1 | ['asserted', 'unevidenced', 'asserted'] completed 3
  the second carries pounds too and states none: ['asserted', 'asserted'] completed 0 | ['asserted', 'asserted'] completed 2
C19, a balance on or before the bookmark (the text's rule | it is asserted again | the bookmark confirms no statement | both, as in round 6):
  as it is: ['already_reconciled -20.00', 'asserted'] completed 2 | ['failed'] completed 0 | ['already_reconciled -20.00', 'asserted'] completed 0 | ['failed'] completed 0
  the balance in pounds is of 31 July and agrees: ['already_reconciled 0.00', 'asserted'] completed 2 | ['asserted', 'asserted'] completed 2 a second bookmark of 2026-07-31 in GBP | ['already_reconciled 0.00', 'asserted'] completed 0 | ['asserted', 'asserted'] completed 2 a second bookmark of 2026-07-31 in GBP
  the balance in pounds is of 15 July and agrees: ['already_reconciled 0.00', 'asserted'] completed 2 | ['asserted', 'asserted'] completed 2 a second bookmark of 2026-07-15 in GBP | ['already_reconciled 0.00', 'asserted'] completed 0 | ['asserted', 'asserted'] completed 2 a second bookmark of 2026-07-15 in GBP
  the first statement is in pounds and states its balance in euros: ['asserted', 'asserted'] completed 2 | the same | ['asserted', 'asserted'] completed 0 | ['asserted', 'asserted'] completed 0
  the bookmark in pounds is of 14 July, with the payment in transit: ['asserted', 'asserted'] completed 2 | the same | the same | the same
  the user has changed the pounds of June since: ['already_reconciled -30.00', 'asserted'] completed 2 | ['reconciled_period_changed', 'asserted'] completed 2 | ['already_reconciled -30.00', 'asserted'] completed 0 | ['reconciled_period_changed', 'asserted'] completed 0
  the user has moved the bookmark in euros to 15 July, and the second statement states no balance: ['already_reconciled -20.00'] completed 1 | ['failed'] completed 0 | ['already_reconciled -20.00'] completed 0 | ['failed'] completed 0
  a statement of August in pounds after them: ['already_reconciled -20.00', 'asserted', 'asserted'] completed 3 | ['failed'] completed 0 | the same | ['failed'] completed 0
  the same, and the balance in euros does not agree: ['already_reconciled -20.00', 'failed'] completed 0 | ['failed'] completed 0 | the same | ['failed'] completed 0
  the same, and none is stated in euros: ['already_reconciled -20.00', 'asserted'] completed 0 | ['failed'] completed 0 | the same | ['failed'] completed 0
the user has moved a bookmark forward over a statement whose lines an earlier batch booked (the text's rule | without the words on such a line | as in round 6):
  the statement goes on after it: ['asserted'] completed 1 | ['reconciled_period_changed'] completed 0 | ['unevidenced'] completed 0
  the statement ends on that day: ['already_reconciled 0.00'] completed 1 | ['already_reconciled 0.00'] completed 0 | ['unevidenced'] completed 0
the user has moved a bookmark forward over a line that is not applied, or over an entry in transit that the directive does not name (the text's rule | as in round 6):
  the user has booked it by hand on 2 July, too early for the line: ['created'] ['reconciled_period_changed'] completed 0 | ['created'] ['failed'] completed 0
  booked by hand in two entries: ['created'] ['reconciled_period_changed'] completed 0 | ['created'] ['failed'] completed 0
  booked by hand, the line rejected: ['created'] ['reconciled_period_changed'] completed 0 | ['created'] ['failed'] completed 0
  booked by hand after the bookmark: ['created'] ['candidate'] completed 0 | ['created'] ['candidate'] completed 0
  not booked: ['created'] ['reconciled_period_changed'] completed 0 | ['created'] ['asserted'] completed 0
  matched, and the entry has another narration since: ['created'] ['reconciled_period_changed'] completed 0 | ['created'] ['failed'] completed 0
  it is the batch's own line, and the user has booked it by hand: ['needs a match decision'] [] completed 0 | ['created'] ['reconciled_period_changed'] completed 0
  it is the batch's own line, and the other account's statement has booked it as a transfer: ['needs a match decision'] [] completed 0 | ['created'] ['reconciled_period_changed'] completed 0
  the batch's own line is of the day after it, and its entry, written by hand, is not named: ['needs a match decision'] [] completed 0 | ['created'] ['failed'] completed 0
C5, two trade lines in one batch: ['created', 'created']
C5, an earlier S1 trade entry in the window, as applied: ['created']
C5, an earlier S1 trade entry in the window, edited since: ['evidence-changed']
C5, an earlier S1 trade entry in the window, its row has left staging: ['evidence-changed']
an ordinary line of the amount of an S1 trade entry, claimed by the trade's line: ['created'] ; no exemption in W32: ['the entry is trade evidence']
an ordinary line of the amount of a hand-written trade, claimed by the trade's line: ['the entry is trade evidence'] ; no exemption in W32: ['the entry is trade evidence']
an ordinary line of the amount of a hand-written trade and its fee, claimed by the trade's line: ['the entry is trade evidence'] ; no exemption in W32: ['the entry is trade evidence']
C10, two deleted entries that cancel: ['matched', 'created', 'created'] ['asserted'] completed 0
C11, one entry, its Savings posting edited to 150.00: ['created'] ['asserted', 'unevidenced'] completed 1
C10, no line yet for the posting in transit: ['created', 'created'] ['asserted', 'asserted'] completed 1
checks whose Reads were compared with the second listing: 34
read by no check: ['batch', 'contract', 'holds.kind', 'rows.applied_hash', 'rows.document_url', 'rows.narration', 'rows.payee', 'rows.value_date', 'version']
checks: 78
0005 line of each check's quote: W01:1811-1812 W02:1815-1816 W03:1821-1822 W04:1821-1822 W05:1822-1823 W06:2574-2575 W07:2567-2568 W08:2624-2625 W09:2909 W10:1825 W11:1826 W12:1830 W13:1204-1205 W14:1837-1839 W15:1842 W16:1846 W17:1847 W18:1851-1852 W19:3462-3463 W20:1858-1860 W21:1864-1865 W22:1857-1858 W23:1477-1478 W24:3543-3545 W25:3643-3645 W26:1324-1325 W27:1235-1236 W28:1238-1239 W29:1866-1867 W30:1882-1883 W31:1874-1875 W32:1876-1877 W33:1893-1894 W34:1900-1901 W35:1383-1384 W36:3633-3634 W37:1905-1906 W38:1911-1912 W39:1916-1917 W40:1937 W41:3688-3689 W42:3695-3697 W43:3739-3740 W44:1958-1959 W45:1961 W46:1963-1964 W47:2267-2268 W48:2270-2271 W49:2272-2273 W50:2579-2581 W51:1968-1969 W52:2547 W53:1953-1954 W54:1973-1974 W55:1978 W56:1990-1991 W57:1995 W58:2001 W59:2004 W60:2013 W61:2017-2018 W62:2024 W78:2940-2941 W63:2021 W64:2078-2079 W65:2082-2083 W66:2049-2050 W67:2063-2064 W68:2110-2111 W69:2960-2961 W70:2137-2138 W71:2096-2097 W72:2031 W73:2177-2179 W74:2853-2854 W75:2188 W76:2194 W77:2204-2205
PROBLEMS: 0
~~~~

Its text:

~~~~python
import copy, datetime, json, pathlib, re

spec = pathlib.Path("docs/design/specs/apply-in/v1.md").read_text(encoding="utf-8")
prop = pathlib.Path("docs/design/proposals/draft/0005-beancount-ledger.md").read_text(encoding="utf-8")
schema = pathlib.Path("src/autobook/staging.py").read_text(encoding="utf-8")
problems = []


def need(ok, what):
    if not ok:
        problems.append(what)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def section(title):
    return re.search(r"^### %s\..*?\n(.*?)(?=^##)" % title, spec, re.M | re.S).group(1)


def first_column(title, header):
    return {cells(l)[0].strip("`") for l in section(title).splitlines() if l.startswith("| `")} - {header}


tables = {}
for m in re.finditer(r"^#### The `([\w-]+)` object\n(.*?)(?=^#{2,4} |\Z)", spec, re.M | re.S):
    rows = [cells(l) for l in m.group(2).splitlines() if l.startswith("|")][2:]
    tables[m.group(1)] = {r[0].strip("`"): (r[1], r[2]) for r in rows}
statuses, reasons = first_column("R9", "status"), first_column("R10", "queue_reason")

SHA = r"[0-9a-f]{64}"
ULID = r"[0-9A-HJKMNP-TV-Z]{26}"
PATTERNS = {
    "string, SHA-256": SHA, "string, ULID": ULID, "string, proposal ID": "AB-" + ULID,
    "string, UUID": r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", "string, currency": r"[A-Z]{3}",
    "string, absolute path": r"/.+", "string, decimal": r"-?\d+(\.\d+)?",
    "string, an ID of R6": r"W\d\d", "string, canonical identity": r".+",
    "string, not empty": r".+", "string": r"(?s).*",
}


def of_type(v, t):
    ref = re.fullmatch(r"(array of )?`([\w-]+)`", t)
    if ref and ref.group(2) in tables:
        if ref.group(1):
            return isinstance(v, list) and all([obj(x, ref.group(2)) for x in v])
        return obj(v, ref.group(2))
    if t == "array of accounts":
        return isinstance(v, list) and all(of_type(x, "array of strings, account") for x in v)
    if t.startswith("array of strings"):
        if not (isinstance(v, list) and all(isinstance(x, str) and x for x in v)):
            return False
        if t.endswith("account"):
            return bool(v) and not any(":" in x for x in v)
        return not t.endswith("SHA-256") or all(re.fullmatch(SHA, x) for x in v)
    if t.startswith("integer"):
        low = {"integer, `1`": 1, "integer, from 0": 0, "integer, at least 1": 1}.get(t)
        return type(v) is int and (low is None or v >= low) and (t != "integer, `1`" or v == 1)
    if t == "boolean":
        return type(v) is bool
    if not isinstance(v, str):
        return False
    if t == "string, date":
        return datetime.date.fromisoformat(v).isoformat() == v
    if t in ("string, R9", "string, R10"):
        return v in (statuses if t.endswith("R9") else reasons)
    if t.startswith("string, `"):
        return v == t.split("`")[1]
    if t.startswith("string:"):
        return v in re.findall(r"`([^`]+)`", t)
    need(t in PATTERNS, f"unknown type {t!r}")
    return bool(re.fullmatch(PATTERNS.get(t, "(?!)"), v))


def obj(o, name):
    table = tables[name]
    if not isinstance(o, dict) or set(o) != set(table):
        keys = set(o) if isinstance(o, dict) else set()
        problems.append(f"{name}: missing {set(table) - keys} extra {keys - set(table)}")
        return False
    ok = True
    for key, (t, null) in table.items():
        good = not null.startswith("never") if o[key] is None else of_type(o[key], t)
        good &= o[key] != [] or "never `[]`" not in null
        if not good:
            problems.append(f"{name}.{key}: bad value {o[key]!r} for {t!r} / {null!r}")
        ok &= good
    return ok


# 1. every example block parses, and its keys and required fields are right
docs, name, count = {}, None, 0
for head, text in re.findall(r"^### ([^\n]+)|^```json\n(.*?)^```$", spec.split("## Conformance", 1)[1], re.M | re.S):
    if head:
        name, count = head.split(".")[0], 0
        continue
    d = json.loads(text)
    kind = d.get("contract", "first-call")
    docs[name, count] = d
    print(f"{name:14} {count} {kind:10} parses; keys and required fields:", "ok" if obj(d, kind) else "BAD")
    count += 1
flat = json.dumps(list(docs.values()))
for unused in sorted(set(tables) - {"first-call", "apply-in", "apply-out"}):
    if unused not in ("hold", "unrelated"):
        need(f'"{next(iter(tables[unused]))}"' in flat, f"no example reaches {unused}")

# 2. each document agrees with itself and with the apply-in before it; every case of criterion 6 is there
seen, pairs = set(), []
for (name, n), d in docs.items():
    at = f"{name} {n}"
    if d.get("contract") == "apply-in":
        given = d
        order = [(r["date"], r["proposal_id"]) for r in d["rows"]]
        need(order == sorted(order), f"{at}: row order")
        lines = {l["proposal_id"]: l for l in d["lines"]}
        staged = {r["proposal_id"] for r in d["rows"] + d["other_rows"]}
        need(staged == {l["proposal_id"] for l in d["lines"] if l["status"] != "applied"}, f"{at}: rows, other rows and lines")
        keys = {(tuple(l["source_account"]), l["line_key"]) for l in d["lines"]}
        for r in d["rows"]:
            l = lines[r["proposal_id"]]
            need(all(l[k] == r[k] for k in ("source_account", "date", "amount_cents", "currency")), f"{at}: row and line differ")
            need((r["match"] is None) == (r["postings"] is not None) == (r["bound_to_shown"] is not None), f"{at}: match or postings")
            if r["postings"] is not None:
                need(sum(p["amount_cents"] for p in r["postings"]) == 0, f"{at}: sum")
                need(r["postings"][0]["account"] == r["source_account"]
                     and r["postings"][0]["amount_cents"] == r["amount_cents"], f"{at}: source posting")
                need(r["proposed_postings"], f"{at}: a create shows no proposed postings")
            else:
                need(l["matched_entry"] == r["match"]["identity"], f"{at}: matched entry")
                need(any(e["identity"] == r["match"]["identity"] for s in r["shown"]["exact"] for e in s["entries"]), f"{at}: match not shown")
            if any(x["result"] == "currency_unknown" for x in r["gate"]):
                seen.add("gate, kept" if r["postings"] == r["proposed_postings"] else "gate, edited")
        for c in d["claims"]:
            need(c["hash"] is not None or c["status"] != "applied", f"{at}: applied claim without a hash")
            need(c["entry"].startswith("AB-") or c["hash"] in (None, c["entry"]), f"{at}: claim hash is not the content hash")
        for c in d["closing_balances"]:
            need(c["currency"] is not None or c["date"] is None, f"{at}: dated balance without a currency")
            [s] = [s for s in d["statements"] if s["statement_sha256"] == c["statement_sha256"]]
            need(c["date"] is None or c["currency"] in s["currencies"], f"{at}: a balance in a currency its statement does not carry")
        need({(tuple(s["source_account"]), x, s["statement_sha256"]) for s in d["statements"] for x in s["currencies"]}
             == {(tuple(c["account"]), c["currency"], r["statement_sha256"]) for c in d["coverage"] for r in c["ranges"]}, f"{at}: currencies and coverage")
        several = {tuple(a["account"]) for a in d["accounts"] if len(a["statement_currencies"]) > 1}
        for r in d["rows"]:
            need(tuple(r["source_account"]) not in several or r["bound_to_shown"] or r["match"] and r["match"]["mode"] == "chosen", f"{at}: not decided by the user")
        for s in d["statements"]:
            need(all((tuple(s["source_account"]), k) in keys for k in s["line_keys"]), f"{at}: a key in `line_keys` without an object in `lines`")
        days = {(tuple(c["account"]), r["statement_sha256"]): r for c in d["coverage"] for r in c["ranges"]}
        when = {(tuple(l["source_account"]), l["line_key"]): l["date"] for l in d["lines"]}
        for a in {tuple(s["source_account"]) for s in d["statements"]}:
            own = [(days[a, s["statement_sha256"]], s) for s in d["statements"] if tuple(s["source_account"]) == a]
            place = [(r["to"], r["from"], r["statement_sha256"]) for r, _ in own]
            need(place == sorted(place), f"{at}: order of the statements")
            need(all(r["from"] <= when.get((a, k), r["from"]) <= r["to"] for r, s in own for k in s["line_keys"]), f"{at}: a line outside its statement's days")
        need({k for k in days} == {(tuple(s["source_account"]), s["statement_sha256"]) for s in d["statements"]}, f"{at}: statements and coverage")
        for c in d["closing_balances"]:
            need(c["date"] is None or days[tuple(c["account"]), c["statement_sha256"]]["to"] <= c["date"], f"{at}: a balance inside its statement's days")
        settled = {tuple(c["source_account"]) for c in d["clearing_accounts"]}
        for r in d["rows"]:
            need((r["shown"]["settlement"] is not None) == (tuple(r["source_account"]) in settled), f"{at}: settlement set")
        for o in d["other_rows"]:  # `moved_accounts`: each account once, the row's own and every one that `postings` moves, and none but on an `unverified` row
            need((o["postings"] is None) == (o["moved_accounts"] is None) and (o["postings"] is not None or o["status"] == "unverified"), f"{at}: evidence that is not known")
            if o["postings"] is None or o["moved_accounts"] is None:
                seen.add("evidence that is not known")
                continue
            need(o["status"] != "unverified" or o["postings"], f"{at}: an `unverified` row whose entry booked nothing")
            named, shown_there = [tuple(a) for a in o["moved_accounts"]], {tuple(p["account"]) for p in o["postings"] if p["amount_cents"]}
            need(len(named) == len(set(named)) and (shown_there | {tuple(o["source_account"])} <= set(named) if o["status"] == "unverified" else not named), f"{at}: moved accounts of a staged row")
            if o["status"] == "unverified" and any(c["entry"] != c["proposal_id"] for c in d["claims"] if c["proposal_id"] == o["proposal_id"]):
                sums = [(tuple(p["account"]), p["currency"]) for p in o["postings"]]
                need(len(sums) == len(set(sums)) and all(p["amount_cents"] for p in o["postings"]), f"{at}: the postings of a match are not its sums")
                hidden = set(named) - shown_there
                seen |= {"settlement account of a lost entry that its postings do not show"} if hidden & settled else set()
                seen |= {"source account of a lost entry that its postings do not show"} if hidden & {tuple(r["source_account"]) for r in d["rows"]} - settled else set()
            else:
                need(set(named) == shown_there or o["status"] != "unverified", f"{at}: moved accounts of an `unverified` create")
        seen |= {r["disposition"] for r in d["rows"]} | {r["match"]["mode"] for r in d["rows"] if r["match"]}
        if all(r["match"] for r in d["rows"]):
            seen.add("matched only")
        if any(r["trade_line"] and r["shown"]["settlement"] == [{"account": r["source_account"], "entries": []}] for r in d["rows"]):
            seen.add("trade create, empty evidence set")
        if any(len(r["shown"]["exact"]) == 2 for r in d["rows"]):
            seen.add("transfer searched in two accounts")
        if (name, n - 2) in docs and docs[name, n - 2]["batch"] != d["batch"]:  # the next run
            was, done = docs[name, n - 2], docs[name, n - 1]
            over = {(tuple(m["account"]), m["currency"]): m["through_date"] for m in done["bookmarks"]}
            gone = {(tuple(l["source_account"]), l["line_key"]) for l in was["lines"] if l["date"] <= over.get((tuple(l["source_account"]), l["currency"]), "")}
            need(not gone & keys, f"{at}: a line on or before the new bookmark is still there")
            for s in was["statements"]:
                still = [t for t in d["statements"] if t["statement_sha256"] == s["statement_sha256"]]
                need(bool(still) != (s["statement_sha256"] in done["completed"]), f"{at}: a completed statement")
                left = [k for k in s["line_keys"] if (tuple(s["source_account"]), k) not in gone]
                need(all(t["line_keys"] == left for t in still), f"{at}: `line_keys` after an earlier statement completed")
                seen |= {"a line gone with an earlier statement"} if still and left != s["line_keys"] else set()
                reach = lambda x: [(c["account"], c["currency"], r) for c in x["coverage"] for r in c["ranges"] if r["statement_sha256"] == s["statement_sha256"]]
                need(not still or reach(d) == reach(was), f"{at}: the days of a statement that stays open have moved")
                seen |= {"a bookmark inside the days of an open statement"} if still and any(
                    r["from"] <= m["through_date"] < r["to"] for m in d["bookmarks"] for a, c, r in reach(d) if (m["account"], m["currency"]) == (a, c)) else set()
            made = {r["proposal_id"]: r for r in done["rows"]}
            for l in d["lines"]:
                if l["proposal_id"] in made:
                    need((l["status"], [c["hash"] for c in d["claims"] if c["proposal_id"] == l["proposal_id"]]) == ("applied", [made[l["proposal_id"]]["applied_hash"]]), f"{at}: a row the run before applied")
            need(all(m in d["bookmarks"] for m in done["bookmarks"]), f"{at}: the bookmarks the run before set")
    elif d.get("contract") == "apply-out":
        pairs.append((name, n, given, d))
        need(d["batch"] == given["batch"], f"{at}: batch")
        need([r["proposal_id"] for r in d["rows"]] == [r["proposal_id"] for r in given["rows"]], f"{at}: rows")
        need((d["failed_check"] is None) == (d["outcome"] == "applied"), f"{at}: failed_check")
        for r, g in zip(d["rows"], given["rows"]):
            need((r["queue_reason"] is None) == (r["status"] != "queued"), f"{at}: queue_reason")
            need((r["applied_hash"] is None) == (r["status"] not in ("created", "matched")), f"{at}: hash")
            seen |= {"queued row"} if r["status"] == "queued" else set()
            if r["status"] == "matched":
                need((r["entry"], r["applied_hash"]) == (g["match"]["identity"], g["match"]["hash"]), f"{at}: entry or applied_hash")
        now = {(tuple(m["account"]), m["currency"]): m["through_date"] for m in given["bookmarks"]}
        for b in d["balances"]:
            need((b["reason"] is None) == (b["result"] != "deferred"), f"{at}: reason")
            need((b["difference"] is None) == (b["result"] != "already_reconciled"), f"{at}: difference")
            [c] = [c for c in given["closing_balances"] if c["statement_sha256"] == b["statement_sha256"]]
            need(b["currency"] == c["currency"], f"{at}: currency of a balance")
            passed = c["date"] is not None and c["date"] <= now.get((tuple(c["account"]), c["currency"]), "")
            need(passed == (b["result"] == "already_reconciled"), f"{at}: a balance on or before the bookmark")
            seen |= {b["result"] + " balance"}
        for m in d["bookmarks"]:
            need(m["through_date"] > now.get((tuple(m["account"]), m["currency"]), ""), f"{at}: a new bookmark that is not later than the current one")
        seen |= {"completed statement"} if d["completed"] else set()
        for s in given["statements"]:  # a completed statement has a bookmark in each of its currencies, the current or a new one, on or after its last day
            if s["statement_sha256"] in d["completed"]:
                for x in s["currencies"]:
                    [to] = [r["to"] for c in given["coverage"] if c["currency"] == x for r in c["ranges"] if r["statement_sha256"] == s["statement_sha256"]]
                    need(any(m["account"] == s["source_account"] and m["currency"] == x and m["through_date"] >= to for m in d["bookmarks"] + given["bookmarks"]),
                         f"{at}: completed without a bookmark in {x}")
                    seen |= {"completed over the current bookmark"} if to <= now.get((tuple(s["source_account"]), x), "") else set()
                    seen |= {"completed in two currencies"} if len(s["currencies"]) > 1 else set()
        if d["outcome"] == "rolled_back" and any(p["kind"] == "rejected" for p in d["preimages"]):
            seen.add("rolled back with rejected pre-image")
for n in (2, 3, 4, 5):  # four more cases of C16, whose `apply-out` is the one above them
    need(re.search(r"^`apply-out`: the one above\.", section_c16 := spec.split("### C16. ")[1].split("### C17. ")[0], re.M) is not None, "C16: no word on the apply-out")
    pairs.insert(next(i for i, p in enumerate(pairs) if p[:2] == ("C16", 7)), ("C16", n, docs["C16", n], docs["C16", 1]))
    need([r["proposal_id"] for r in docs["C16", n]["rows"]] == [r["proposal_id"] for r in docs["C16", 1]["rows"]], f"C16 {n}: rows")
for (name, n), d in docs.items():  # a batch of matches alone has no journal, so it leaves no row `unverified` (R4)
    if d.get("contract") == "apply-in" and any(o["status"] == "unverified" for o in d["other_rows"]):
        made = {c["proposal_id"] for c in d["claims"] if c["entry"] == c["proposal_id"] and c["status"] in ("applied", "unverified")}
        need(made, f"{name} {n}: an `unverified` row, and none that its batch created")
        seen.add("the row that an interrupted batch created" if made else "")
wanted = {"the row that an interrupted batch created", "evidence that is not known", "a bookmark inside the days of an open statement", "already_reconciled balance", "completed over the current bookmark", "settlement account of a lost entry that its postings do not show", "source account of a lost entry that its postings do not show", "a line gone with an earlier statement", "create", "create_split", "search", "chosen", "trade create, empty evidence set", "matched only",
          "transfer searched in two accounts", "queued row", "deferred balance", "failed balance",
          "rolled back with rejected pre-image", "completed statement", "gate, kept", "gate, edited", "completed in two currencies"}
print("cases wanted and not shown:", sorted(wanted - seen))
need(wanted <= seen, "a case of criterion 6 is missing")

# 3. a model of R5 to R7: it sees one apply-in and a small ledger, and gives the rows, balances and completed statements
CK, SV, CASH = ("Assets", "Bank", "Checking"), ("Assets", "Bank", "Savings"), ("Assets", "Broker", "Cash")
OTHER, DAY = ("Expenses", "Other"), datetime.date.fromisoformat
ID = "AB-01JZ8M3Q6T5W9X2C4V7B1N0"


def entry(ident, date, *postings, fp=None):
    full = [x for x in re.findall(r'"(%s|AB-%s)"' % (SHA, ULID), flat) if x.startswith(ident)]
    ident = full[0] if full else ident
    return {"id": ident, "fp": fp or ident, "date": date, "ps": postings + ((OTHER, -sum(c for _, c in postings)),)}


def opening(account, cents):
    return entry("opening " + account[-1], "2020-01-01", (account, cents))


def key(account, currency="EUR"):  # an account in one currency; the euro is not written
    return tuple(account) + (() if currency in ("EUR", None) else ("@" + currency,))


def money(a):  # the currency of a key
    return a[-1][1:] if a[-1].startswith("@") else "EUR"


def whole(a):  # the account of a key
    return a[:-1] if a[-1].startswith("@") else a


def home(x):  # the source account of a row or a line, in its currency
    return key(x["source_account"], x["currency"])


def net(ps, account):
    return sum(c for a, c in ps if a == account)


def postings(ps):  # of a row, or of an entry of these ledgers as they are
    return [p if isinstance(p, tuple) else (key(p["account"], p["currency"]), p["amount_cents"]) for p in ps or []]


def near(a, b):
    return abs((DAY(a) - DAY(b)).days) <= 5


class Every:  # every one of the user's own accounts: what an entry moved where that is not known
    def __contains__(self, account):
        return account[0] in ("Assets", "Liabilities")  # a clearing account is searched nowhere, and is no source account


def moved_by(o):  # the accounts that the entry of an `unverified` row moved
    return Every() if o.get("moved_accounts", ()) is None else {tuple(a) for a in o.get("moved_accounts", ())}


def side(r, ps):  # one side of a possible pair
    return {"id": r["proposal_id"], "src": home(r), "date": r["date"], "cents": r["amount_cents"], "ps": postings(ps), "moved": moved_by(r)}


def facing(x, y):  # "Possible counterparts"
    return (y["src"] != x["src"] and y["cents"] * x["cents"] < 0 and near(y["date"], x["date"])
            and net(x["ps"], y["src"]) and net(y["ps"], x["src"]))


# rules to use instead of the text's on a lost entry (W23)
BARE = "an `unverified` match shows no postings"  # as in round 5: [] in `other_rows`
BOTH = "W23 needs the postings of both sides"
WORDS = "the claiming row's postings are needed unless they are []"
UNBOOKED = "a lost entry is in no screen as it was booked"
NAMELESS = "an entry without its `autobook-id` is in no transfer screen"
AMOUNTS = "the amount booked in the other account decides"
ONEDAY = "a matched entry counts only on the day of the claiming line"
PLAIN = "on a settlement account a lost entry is no trade evidence"
ONESIDED = "only the batch's row can show the transfer"  # as in round 6
CLAIMING = "only the claiming row can show the transfer"
NETS = "the settlement evidence of a lost entry goes by its sums"  # as in round 6
BOOKED = "as it was booked"
POSTED = "the claiming row shows a transfer by its postings"  # as in round 7
COUNTED = "as many entries with the hash as there are lost claims with it rule out the others"  # as in round 7
FIRST = "one entry with the hash is enough"
UNSEEN = "an account that only `moved_accounts` names is in no transfer screen"
NOTHING = "what is not known counts as nothing booked"  # as in round 8, which had only [] for it
SHOWN = "what is not known counts as the claiming row's own movement"
# and on a balance dated on or before the bookmark
AGAIN = "a balance on or before the bookmark is asserted again"  # as in round 6
ALONE = "the bookmark confirms no statement"  # as in round 6
PASSED = "a line on or before the bookmark is not applied"  # as in round 6: such a line is there only where the user has moved the bookmark over it
OVER = "a bookmark moved forward over a line that is not applied changes nothing"  # as in round 6
UNNAMED = "a directive whose balances do not differ by the entries it names in transit is like any other"  # as in round 6
# and on the judgements of step 7
UNJUDGED = "step 7 does not look at `unrelated`"
STRICT = "an applied line judged unrelated to its own entry is not applied"


def waits(x, y, may, *off):  # "A lost entry": x of the batch is a possible counterpart of the claiming row y, whichever of the two shows the transfer
    there, back = net(x["ps"], y["src"]) != 0, net(y["ps"], x["src"]) != 0 if POSTED in off else whole(x["src"]) in y["moved"]
    enough = there and CLAIMING not in off or back and ONESIDED not in off
    if WORDS in off:
        enough = there and (not y["ps"] or back)
    enough |= AMOUNTS in off and any(net(ps, x["src"]) == x["cents"] for ps in [y["ps"]] + [e["ps"] for e in may])
    return whole(y["src"]) != whole(x["src"]) and money(y["src"]) == money(x["src"]) and y["cents"] * x["cents"] < 0 and near(y["date"], x["date"]) and enough


class Run:
    """`old` names the rules of an earlier round to use instead of the text's."""

    def __init__(self, given, ledger, opens=(), old=()):
        for o in given["other_rows"]:
            need(o["postings"] is o["moved_accounts"] is None or None not in (o["postings"], o["moved_accounts"]) and (
                 o["status"] == "unverified" and {tuple(p["account"]) for p in o["postings"] if p["amount_cents"]} <= {tuple(a) for a in o["moved_accounts"]}
                 or o["status"] != "unverified" and not o["moved_accounts"]), f"a case whose `moved_accounts` does not fit: {o['postings']}")
        if NOTHING in old or SHOWN in old:
            put = lambda o: {"postings": [], "moved_accounts": []} if NOTHING in old else {
                "postings": [{"account": o["source_account"], "amount_cents": o["amount_cents"], "currency": o["currency"]}], "moved_accounts": [o["source_account"]]}
            given = given | {"other_rows": [o | put(o) if o["postings"] is None else o for o in given["other_rows"]]}
        if BARE in old:
            matches = {c["proposal_id"] for c in given["claims"] if c["status"] == "unverified" and c["entry"] != c["proposal_id"]}
            given = given | {"other_rows": [o | {"postings": []} if o["proposal_id"] in matches else o for o in given["other_rows"]]}
        self.d, self.opens, self.old = given, dict(opens), old
        self.ledger1 = ledger
        self.marks = {key(b["account"], b["currency"]): b for b in given["bookmarks"]}
        self.sources = {tuple(a["account"]): a for a in given["accounts"]}
        self.clearing = {tuple(c["account"]) for c in given["clearing_accounts"]}
        self.lines = given["lines"]
        self.written = {}  # proposal ID -> the row that writes it
        self.extra = ()  # entries that a screen counts although the ledger does not have them

    def copies(self, ledger, ident):
        return [e for e in ledger if e["id"] == ident]

    def balance(self, ledger, a, day):
        return sum(net(e["ps"], a) for e in ledger if e["date"] <= day)

    def validated(self, ledger, a, ident):  # the claim of A on this entry, else None
        for c in self.d["claims"]:
            if key(c["account"], c["currency"]) == a and c["entry"] == ident and c["status"] == "applied":
                hits = self.copies(ledger, ident)
                if len(hits) == 1 and hits[0]["fp"] == c["hash"]:
                    return c
        return None

    def origin(self, ledger, e, a):  # R5, "Whose entry it is"
        rows = [tuple(l["source_account"]) for l in self.lines if l["proposal_id"] == e["id"]]
        first = e["ps"][0][0]
        gone = not rows and first in self.marks and self.marks[first]["through_date"] >= e["date"]
        if whole(a) in rows or gone and whole(first) == whole(a):
            return "own"
        if not e["id"].startswith("AB-") or len(self.copies(ledger, e["id"])) != 1:
            return "nobody"
        claimed = any(c["entry"] == c["proposal_id"] == e["id"] and self.validated(ledger, key(c["account"], c["currency"]), e["id"])
                      for c in self.d["claims"])
        return "another" if claimed or e["id"] in self.written or gone else "nobody"

    def in_transit(self, ledger, a, e):
        return a in self.marks and e["id"] in self.marks[a]["in_transit"] and not (
            "a claim ends the transit" in self.old and self.validated(ledger, a, e["id"]))

    def reconciled(self, a, e):  # on or before the bookmark of the searched account
        return a in self.marks and e["date"] <= self.marks[a]["through_date"]

    def recorded(self, ledger, a):  # the days up to A's bookmark are as it recorded them
        mark = self.marks[a]
        book = self.balance(ledger, a, mark["through_date"])
        if "identities in transit not looked at" in self.old:
            return book == mark["ledger_balance_cents"]
        transit = [self.copies(ledger, i) for i in mark["in_transit"]]
        adds_up = UNNAMED in self.old or book - sum(net(e["ps"], a) for hits in transit for e in hits) == mark["bank_balance_cents"]
        return book == mark["ledger_balance_cents"] and all(len(hits) == 1 for hits in transit) and adds_up

    def changed(self, ledger, a):  # the same for a search, whatever this batch writes
        if a not in self.marks:
            return False
        waiting = any(home(l) == a and l["date"] <= self.marks[a]["through_date"] and l["status"] != "applied" for l in self.lines)
        return waiting and OVER not in self.old or not self.recorded([e for e in ledger if e["id"] not in self.written], a)

    def exact(self, ledger, a, day, cents, source=True, create=False):  # claim-blind
        bound = source and not (create and self.changed(ledger, a) and "a create always bound" not in self.old) or "destination bound by the bookmark" in self.old
        return [e for e in (*ledger, *self.extra) if (net(e["ps"], a) == cents or self.unknown(e, a)) and near(e["date"], day)
                and not (bound and self.reconciled(a, e) and not self.in_transit(ledger, a, e))
                and not (e["id"] in self.written and home(self.written[e["id"]]) == a)]

    def transfer(self, ledger, a, day, cents):
        changed = self.changed(ledger, a) and "transfer screen always bound" not in self.old
        return [e for e in (*ledger, *self.extra) if e["id"].startswith("AB-") and near(e["date"], day) and (net(e["ps"], a) * cents > 0 or self.hides(e, a))
                and self.origin(ledger, e, a) != "own"
                and not (self.reconciled(a, e) and e["id"] not in self.written and not changed
                         and not self.in_transit(ledger, a, e))
                and not (len(self.copies(ledger, e["id"])) == 1 and self.validated(ledger, a, e["id"]))]

    def unknown(self, e, a):  # what a lost entry moved here is not known: everywhere but in the claiming row's account and currency
        return e.get("known", a) != a

    def hides(self, e, a):  # a lost entry moved this account, and the postings of its row do not show how
        return self.unknown(e, a) or e["fp"] == BOOKED and UNSEEN not in self.old and whole(a) in e["moved"] and all(whole(x) != whole(a) for x, c in e["ps"] if c)

    def gate(self, ps):
        found = set()
        for a, currency in {(whole(a), money(a)) for a, _ in ps[1:]}:
            if a in self.clearing or a[0] not in ("Assets", "Liabilities"):
                continue
            if a in self.sources:
                if self.sources[a]["statement_currencies"] != [currency]:
                    found.add((a, "fx_leg"))
            elif self.opens.get(a, []) != [currency]:
                known = self.opens.get(a, [])
                found.add((a, "currency_unknown" if not known or currency in known else "fx_leg"))
        return found

    def trade(self, ledger, e):  # an S1 trade entry as written
        if not any(a in self.clearing for a, _ in e["ps"]) or len(self.copies(ledger, e["id"])) != 1:
            return False
        return e["id"] in self.written or any(c["entry"] == c["proposal_id"] == e["id"] and self.validated(ledger, key(c["account"], c["currency"]), e["id"])
                                              for c in self.d["claims"])

    def evidence(self, a, e):  # trade evidence, as far as these ledgers can show it: no costs, prices or securities
        return any(x in self.clearing for x, _ in e["ps"]) or self.settles(a) and len(e["ps"]) > 2

    def settles(self, a):  # a settlement account
        return any(tuple(c["source_account"]) == whole(a) for c in self.d["clearing_accounts"])

    def around(self, ledger, a, day, pid):  # the settlement evidence of a line: its own window, and one hop further what is trade evidence
        days = [l["date"] for l in self.lines if tuple(l["source_account"]) == whole(a) and l["proposal_id"] != pid and near(l["date"], day)]
        return [e for e in (*ledger, *self.extra) if self.stirs(e, a) and not self.trade(ledger, e)
                and (near(e["date"], day) or (self.evidence(a, e) or e["fp"] == BOOKED and PLAIN not in self.old) and any(near(e["date"], d) for d in days))]

    def stirs(self, e, a):  # does it move the settlement account by one posting that is not zero, in any currency? Of a lost entry only its row tells
        if e["fp"] == BOOKED and NETS not in self.old:
            return whole(a) in e["moved"]
        return any(whole(x) == whole(a) and c for x, c in e["ps"])

    def legs(self, r):  # the user's own accounts a create moves, but its source
        ps = postings(r["postings"])
        return {a: net(ps, a) for a, _ in ps[1:] if a[0] in ("Assets", "Liabilities") and a not in self.clearing}

    def screens(self, r, ledger):
        src, day, cents = home(r), r["date"], r["amount_cents"]
        bag = lambda es: sorted((e["id"], e["fp"]) for e in es if e["id"] != r["proposal_id"])
        out = {("exact", src): bag(self.exact(ledger, src, day, cents, create=not r["match"])), ("transfer", src): bag(self.transfer(ledger, src, day, cents))}
        for a, c in self.legs(r).items():
            out["exact", a] = bag(self.exact(ledger, a, day, c, source=False))
            out["transfer", a] = bag(self.transfer(ledger, a, day, c))
        if r["shown"]["settlement"] is not None:
            out["settlement", src] = bag(self.around(ledger, src, day, r["proposal_id"]))
        return out

    def free(self, r, ledger):  # the candidates of a match: no other row of the account claims them
        src = home(r)
        return [e for e in self.exact(ledger, src, r["date"], r["amount_cents"])
                if not any(key(c["account"], c["currency"]) == src and c["entry"] == e["id"] and c["proposal_id"] != r["proposal_id"] for c in self.d["claims"])]

    def lost(self, ledger):  # each claim of an `unverified` row whose entry is lost, with the row and the entries that may be it
        gone = [c for c in self.d["claims"] if c["status"] == "unverified" and not self.copies(ledger, c["entry"])]
        for c in gone:
            [o] = [o for o in self.d["other_rows"] if o["proposal_id"] == c["proposal_id"]]
            free = [e for e in ledger if self.origin(ledger, e, home(o)) == "nobody" and not self.validated(ledger, home(o), e["id"])]
            same = [e for e in free if e["fp"] == c["hash"]]
            twins = sum(t["hash"] == c["hash"] and t["account"] == c["account"] for t in gone)
            alone = c["hash"] and (COUNTED in self.old and len(same) >= twins or FIRST in self.old and same)  # those with the hash rule out the others
            yield c, o, same if alone else [e for e in free if e in same or net(e["ps"], home(o)) == o["amount_cents"]
                                          and ("a lost entry stays in its line's window" not in self.old or near(e["date"], o["date"]))
                                          or "on the claiming line's days whatever its amount" in self.old and net(e["ps"], home(o)) and near(e["date"], o["date"])]

    def booked(self, c, o):  # the entry of a claim as it was booked; that of a match on every day of its line's window
        own = c["entry"] == c["proposal_id"] or ONEDAY in self.old
        days = [0] if own else range(-5, 6)
        what = {"id": c["entry"], "fp": BOOKED, "ps": postings(o["postings"]), "moved": moved_by(o)}
        if o["postings"] is None:  # one movement of it is known: the claiming row's
            what |= {"ps": [(home(o), o["amount_cents"])], "known": home(o)}
        return [what | {"date": (DAY(o["date"]) + datetime.timedelta(n)).isoformat()} for n in days if o["postings"] != []]

    def shows(self, r, ledger, c, extra):  # does a screen of this create have the entry of the claim, if these stand in the ledger too?
        self.extra = extra
        found = any(i == c["entry"] for v in self.screens(r, ledger).values() for i, _ in v)
        self.extra = ()
        return found

    def view(self, r, ledger):  # what the projection may not disturb
        now = self.screens(r, ledger)
        if r["match"]:
            now = {k: v for k, v in now.items() if k[0] == "settlement"}
            if r["match"]["mode"] == "search":
                now["match", "only candidate"] = sorted(e["id"] for e in self.free(r, ledger))
        return now

    def there(self, r):  # step 2, W10 to W12
        if self.copies(self.ledger1, r["applied_entry"] if r["match"] else r["proposal_id"]):
            return "already_in_ledger", None
        return ("entry_missing", None) if r["was_applied"] else None

    def row(self, r):  # step 3 but the pairs: None, or (status, reason)
        ledger, src = self.ledger1, home(r)
        now = self.screens(r, ledger)
        shown = {(k, key(s["account"], r["currency"])): sorted((e["identity"], e["fingerprint"]) for e in s["entries"] for _ in range(e["count"]))
                 for k in ("exact", "transfer", "settlement") for s in r["shown"][k] or []}
        if r["match"]:
            m = r["match"]
            hits = self.copies(ledger, m["identity"])
            if not hits or len(hits) == 1 and hits[0]["fp"] != m["hash"]:
                return "match_changed", None
            if len(hits) > 1:
                if any(e["fp"] != m["hash"] for e in hits):
                    return "queued", "the entry's autobook-id is on more than one entry"
                if m["mode"] == "chosen":
                    return "queued", "the entry has an identical copy"
                return "queued", "ambiguous match" if not m["identity"].startswith("AB-") else "the entry's autobook-id is on more than one entry"
            free = self.free(r, ledger)
            if hits[0] not in free:
                return "queued", "match-fails"
            if m["mode"] == "search" and len(free) > 1:
                return "queued", "ambiguous match"
            if m["mode"] == "search" and r["trade_line"]:  # the trade predicate, whatever claims a candidate
                if len(self.exact(ledger, src, r["date"], r["amount_cents"])) > 1:
                    return "queued", "ambiguous match"
                if all(net(hits[0]["ps"], a) != -r["amount_cents"] for a in self.clearing):
                    return "queued", "match-fails"
            elif m["mode"] == "search" and self.evidence(src, hits[0]):
                return "queued", "the entry is trade evidence"
        held = [c for c in self.d["claims"] if c["status"] == "unverified"]
        ids = {r["match"]["identity"]} if r["match"] else {i for v in now.values() for i, _ in v}
        hard = {c["entry"] for c in held}
        mine = [r["postings"], r["proposed_postings"]] + ([e["ps"] for e in self.copies(ledger, r["match"]["identity"])] if r["match"] else [])
        both = BOTH in self.old
        waiting = False
        for c, o, may in self.lost(ledger):
            if "a lost entry is looked for nowhere" not in self.old:
                hard |= {e["id"] for e in may}
                waiting |= NAMELESS not in self.old and not r["match"] and self.shows(r, ledger, c, [e | {"id": c["entry"]} for e in may])
            waiting |= UNBOOKED not in self.old and not r["match"] and self.shows(r, ledger, c, self.booked(c, o))
            waiting |= "no counterpart of a lost entry waits" not in self.old and any(
                facing(side(r, ps), side(o, o["postings"])) if both else waits(side(r, ps), side(o, o["postings"]), may, *self.old)
                for ps in (mine[:1] if both and not r["match"] or "without the proposed postings" in self.old else mine))
        if ids & hard or waiting:
            return "queued", "the entry is claimed by an unverified row"
        saw = {(tuple(g["account"]), g["result"]) for g in r["gate"]}
        if self.gate(postings(r["proposed_postings"])) != saw:
            return "queued", "fx-gate-changed"
        if r["postings"]:
            new = self.gate(postings(r["postings"])) - saw
            if new:
                return "queued", "fx-gate-changed" if any(x == "fx_leg" for _, x in new) else "destination currency unknown"
            if r["bound_to_shown"]:
                if any(now[k] != shown.get(k, []) for k in now if k[0] == "exact"):
                    return "queued", "needs a match decision"
            else:
                for e in self.exact(ledger, src, r["date"], r["amount_cents"], create=True):
                    several = len(self.copies(ledger, e["id"])) > 1
                    if several and e["id"].startswith("AB-"):
                        return "queued", "the entry's autobook-id is on more than one entry"
                    if several or self.legs(r) or not self.validated(ledger, src, e["id"]):
                        return "queued", "needs a match decision"
                if any(self.evidence(src, e) and (e["id"], e["fp"]) not in shown.get(("exact", src), [])
                       and ("no exemption in W32" in self.old or not self.trade(ledger, e))
                       for e in self.exact(ledger, src, r["date"], r["amount_cents"], create=True)):
                    return "queued", "the entry is trade evidence"
                if any(now["exact", a] for a in self.legs(r)):
                    return "queued", "needs a match decision"
            if any(now[k] != shown.get(k, []) for k in now if k[0] == "transfer"):
                return "queued", "transfer amounts disagree"
        if any(now[k] != shown.get(k, []) for k in now if k[0] == "settlement"):
            return "queued", "evidence-changed"
        return None

    def pairs(self, verdict):  # "Possible counterparts"
        gated = lambda r, ps: side(r, ps) | {
            "out": bool(self.gate(postings(ps)) - {(tuple(g["account"]), g["result"]) for g in r.get("gate", [])})}
        sides, live = [], {}
        for r in self.d["rows"]:
            v = verdict.get(r["proposal_id"])
            if v is None and r["postings"]:
                live[r["proposal_id"]] = gated(r, r["postings"])
            elif v and v[0] != "already_in_ledger" and "survivors only" not in self.old:
                sides += [gated(r, ps) for ps in (r["postings"], r["proposed_postings"]) if ps]
        sides += [gated(r, r["postings"]) for r in self.d["other_rows"] if r["status"] in ("pending", "approved")]
        sides += live.values()

        def mates(x):
            found = {}
            for y in sides:
                if facing(x, y):
                    found.setdefault(y["id"], y)
                    found[y["id"]]["out"] |= y["out"]
            return list(found.values())

        both = lambda x, y: net(x["ps"], y["src"]) == y["cents"]
        place = lambda x: self.sources[whole(x["src"])]["order"]
        out = {}
        for i, x in live.items():
            near_by = mates(x)
            if any(y["out"] or place(y) is None for y in near_by):
                out[i] = "queued", "counterpart not bookable"
            elif len(near_by) > 1 or any(len(mates(y)) > 1 for y in near_by):
                out[i] = "queued", "ambiguous transfer"
            elif near_by:
                [y] = near_by
                if not both(x, y) and not both(y, x):
                    out[i] = "queued", "transfer amounts disagree"
                elif place(x) is None or both(y, x) and not (both(x, y) and place(x) < place(y)):
                    out[i] = "queued", "pending transfer"
        return out

    def rows(self):
        verdict = {r["proposal_id"]: self.there(r) or self.row(r) for r in self.d["rows"]}
        verdict.update(self.pairs(verdict))
        chosen, after = [], self.ledger1  # the projection, in one pass; `after` is the ledger with what is selected
        order = {"match": "ambiguous match", "exact": "needs a match decision", "transfer": "transfer amounts disagree", "settlement": "evidence-changed"}
        for r in self.d["rows"]:
            pid = r["proposal_id"]
            if verdict[pid]:
                continue
            new = [] if r["match"] else [{"id": pid, "fp": "as written", "date": r["date"], "ps": tuple(postings(r["postings"]))}]
            self.written.update({pid: r} if new else {})
            views = [(self.view(r, self.ledger1), self.view(r, after))] + [(self.view(q, after), self.view(q, after + new)) for q in chosen]
            clash = {k[0] for was, now in views for k in was if was[k] != now[k]}
            if clash:
                self.written.pop(pid, None)
                verdict[pid] = "queued", next(order[k] for k in order if k in clash)
            else:
                chosen.append(r)
                after = after + new
        self.new = after[len(self.ledger1):]
        self.verified = [r for r in self.d["rows"] if verdict[r["proposal_id"]] is None]
        return [(r["proposal_id"], *(verdict[r["proposal_id"]] or ("matched" if r["match"] else "created", None))) for r in self.d["rows"]]

    def step7(self):
        ledger = self.ledger1 + self.new
        done = {r["proposal_id"]: (r["match"]["identity"] if r["match"] else r["proposal_id"]) for r in self.verified}
        touched = {tuple(r["source_account"]) for r in self.verified} | {whole(a) for r in self.verified for a, _ in postings(r["postings"])}
        if "every balance passed" in self.old:
            touched = {tuple(b["account"]) for b in self.d["closing_balances"]}
        claims = {c["proposal_id"]: c for c in self.d["claims"]}
        got, asserted, self.new_marks = [], [], {}

        def judged(l, e):  # the line is judged unrelated to this entry, and the ledger has no more of it than the judgement saw
            return UNJUDGED not in self.old and any(u["proposal_id"] == l["proposal_id"] and s["identity"] == e["id"] and s["fingerprint"] == e["fp"]
                                                    and sum(x["fp"] == e["fp"] for x in self.copies(ledger, e["id"])) <= s["count"]
                                                    for u in self.d["unrelated"] for s in u["entries"])

        def entry_of(l):
            e = its_entry(l)
            return None if e and STRICT in self.old and judged(l, e) else e

        def its_entry(l):  # the entry of an applied line, else None
            pid, a = l["proposal_id"], home(l)
            mark = self.marks.get(a)
            if pid in done:
                return self.copies(ledger, done[pid])[0]
            if l["status"] != "applied":
                return None
            hits = self.copies(ledger, claims[pid]["entry"])
            if len(hits) != 1 or net(hits[0]["ps"], a) != l["amount_cents"]:
                return None
            if "the entry's own date" in self.old:
                return hits[0] if hits[0]["date"] == l["entry_date"] else None
            fits = near(hits[0]["date"], l["date"]) and (not mark or l["date"] <= mark["through_date"] and PASSED not in self.old
                                                         or hits[0]["date"] > mark["through_date"] or hits[0]["id"] in mark["in_transit"])
            return hits[0] if fits else None

        for b in self.d["closing_balances"]:
            a, to = key(b["account"], b["currency"]), b["date"]
            if whole(a) not in touched:
                continue
            result = lambda *x, gap=None: got.append((b["statement_sha256"], b["currency"], *x, gap))
            if to is None:
                result("deferred", "undated_balance", [])
                continue
            mark = self.marks.get(a)
            if mark and to <= mark["through_date"] and AGAIN not in self.old:  # "A balance on or before the bookmark"
                result("already_reconciled", None, [], gap=f"{(self.balance(ledger, a, to) - b['amount_cents']) / 100:.2f}")
                continue
            lines = [l for l in self.lines if home(l) == a]
            ranges = [r for c in self.d["coverage"] if key(c["account"], c["currency"]) == a for r in c["ranges"]]
            later = lambda day, n: (DAY(day) + datetime.timedelta(n)).isoformat()
            start = later(mark["through_date"], 1) if mark else min([r["from"] for r in ranges] + [l["date"] for l in lines])
            if "no bookmark, no bound" in self.old and not mark:
                start = "0001-01-01"

            entries = {l["proposal_id"]: entry_of(l) for l in lines}
            used = {e["id"] for e in entries.values() if e}
            covered = lambda lo, hi: all(mark and day <= mark["through_date"] or any(r["from"] <= day <= r["to"] for r in ranges)
                                         for day in (later(lo, n) for n in range((DAY(hi) - DAY(lo)).days + 1)))
            inside = [e for e in ledger if e["date"] <= to and any(x == a for x, _ in e["ps"])]
            if "no bookmark, no bound" not in self.old and not covered(start, to):
                result("deferred", "uncovered_history", [])
                continue
            open_lines = [l for l in lines if entries[l["proposal_id"]] is None or l["date"] <= to < entries[l["proposal_id"]]["date"]]

            def candidate(l):
                for e in self.exact(ledger, a, l["date"], l["amount_cents"]):
                    taken = e["id"] in used or self.validated(ledger, a, e["id"])
                    if e["date"] <= to and (len(self.copies(ledger, e["id"])) > 1 or not taken) and not judged(l, e):
                        return True
                return False

            if any(candidate(l) for l in open_lines):
                result("deferred", "candidate", [])
                continue

            if self.settles(a) and any(e["date"] <= to and any(x == a and c for x, c in e["ps"]) and not judged(l, e) for l in open_lines for e in self.around(ledger, a, l["date"], l["proposal_id"])):
                result("deferred", "settlement_evidence", [])
                continue

            def counterpart(e):
                if e["id"] in used:
                    return False
                if e["date"] >= start:
                    return self.origin(ledger, e, a) == "another"
                if mark:
                    return e["id"] in mark["in_transit"]
                return self.origin(ledger, e, a) == "another" and later(e["date"], 5) > to

            others = [e for e in inside if counterpart(e)]
            named = {c["entry"] for c in self.d["claims"] if key(c["account"], c["currency"]) == a}
            if "no bookmark check" in self.old:
                named = set()
            loose = [e for e in inside if e not in others and e["id"] not in used and (e["date"] >= start or e["id"] in named)]
            older = [e for e in inside if e not in others + loose and e["id"] not in used and e["date"] < start and self.origin(ledger, e, a) == "another"]
            older = [] if mark or "older transfers fail" in self.old else older
            expected = b["amount_cents"] + sum(net(e["ps"], a) for e in others)
            for l in lines:
                e = entries[l["proposal_id"]]
                if l["date"] <= to and (e is None or e["date"] > to):
                    expected -= l["amount_cents"]
                elif l["date"] > to and e and e["date"] <= to:
                    expected += l["amount_cents"]
            gap = self.balance(ledger, a, to) - expected

            def explained(es):
                each = [net(e["ps"], a) for e in es]
                return sum(x for x in each if x < 0) <= gap <= sum(x for x in each if x > 0)

            if any(not covered(later(e["date"], -5), to) for e in others) or not explained(loose) and explained(loose + older):
                result("deferred", "counterpart_span", [])
                continue
            waiting = mark and OVER not in self.old and any(l["date"] <= mark["through_date"] and entries[l["proposal_id"]] is None for l in lines)
            if mark and "no bookmark check" not in self.old and (waiting or not self.recorded(ledger, a)):
                result("deferred", "reconciled_period_changed", [])
                continue
            if not explained(loose):
                result("failed", None, [])
                return got, []
            if loose:
                result("deferred", "unevidenced", [(e["id"], e["date"], f"{net(e['ps'], a) / 100:.2f}") for e in loose])
                continue
            result("asserted", None, [])
            early = [e for l in lines if (e := entries[l["proposal_id"]]) and l["date"] > to >= e["date"]]
            ends = {r["statement_sha256"]: r["to"] for r in ranges}
            asserted.append({"at": a, "open": any(l["date"] <= to for l in open_lines), "mark": {
                "account": list(whole(a)), "currency": b["currency"], "through_date": to, "bank_balance_cents": b["amount_cents"],
                "ledger_balance_cents": self.balance(ledger, a, to), "in_transit": [e["id"] for e in others + early], "statement_sha256": b["statement_sha256"]},
                "confirms": [s for s in self.d["statements"] if tuple(s["source_account"]) == whole(a) and b["currency"] in s["currencies"]
                             and (ends[s["statement_sha256"]] <= to or "a statement completes whatever days it covers" in self.old)]})
            need(self.balance(ledger, a, to) - sum(net(e["ps"], a) for e in others + early) == b["amount_cents"] or asserted[-1]["open"],
                 "a new bookmark does not add up")
        booked = {(tuple(l["source_account"]), l["line_key"]) for l in self.lines if entry_of(l)}
        all_booked = lambda s: all((tuple(s["source_account"]), k) in booked for k in s["line_keys"])
        ends = {(key(c["account"], c["currency"]), r["statement_sha256"]): r["to"] for c in self.d["coverage"] for r in c["ranges"]}

        def marked(s, c):  # the bookmark in this currency confirms the statement
            a = key(s["source_account"], c)
            return ALONE not in self.old and a in self.marks and ends[a, s["statement_sha256"]] <= self.marks[a]["through_date"]

        left = asserted  # "Which statements complete": strike out until nothing more is struck out
        while True:
            seen = lambda s, c: marked(s, c) or any(y["at"] == key(s["source_account"], c) and s in y["confirms"] for y in left)
            keep = [x for x in left if not x["open"] and all(all_booked(s) for s in x["confirms"])
                    and ("one currency is enough" in self.old or all(seen(s, c) for s in x["confirms"] for c in s["currencies"]))]
            if len(keep) == len(left):
                break
            left = keep
        self.new_marks = {x["at"]: x["mark"] for x in left}  # the latest balance of each account and currency comes last
        self.tied = [a for a, m in self.new_marks.items() if a in self.marks and m["through_date"] <= self.marks[a]["through_date"]]
        need(AGAIN in self.old or not self.tied, "a new bookmark that is not later than the current one")
        if "one currency is enough" in self.old:
            return got, [s["statement_sha256"] for s in self.d["statements"] if any(s in x["confirms"] for x in left)]
        return got, [s["statement_sha256"] for s in self.d["statements"]
                     if tuple(s["source_account"]) in touched and all_booked(s) and all(seen(s, c) for c in s["currencies"])]


base = [opening(CK, 150000), opening(SV, 500000)]
pkh = entry(ID + "PKH", "2026-07-07", (CK, -10000), (SV, 10000), fp=docs["C6", 0]["claims"][0]["hash"])
pkx = entry(ID + "PKX", "2026-07-31", (CK, -6000), (SV, 6000), fp=docs["C10", 0]["claims"][1]["hash"])
pm1 = entry(ID + "PM1", "2026-08-31", (CK, -10000), (SV, 10000), fp=docs["C11", 0]["claims"][0]["hash"])
pm2 = entry(ID + "PM2", "2026-07-02", (CK, -100000), (CASH, 100000), fp=docs["C4", 0]["claims"][0]["hash"])
twin = docs["C4", 1]["balances"][0]["unevidenced"][0]["entry"]
c4 = [opening(CK, 250000), opening(CASH, 100000), pm2, entry(twin, "2026-07-04", (CASH, 100000))]
june = entry(ID + "PM7", "2026-06-29", (SV, -10000))
moved = entry(ID + "PM8", "2026-07-01", (CK, -4290), fp="as moved")
again = entry("put back", "2026-07-31", (CK, -2000))
early = [entry(ID + x, day, (CK, cents), fp=docs["C15", 0]["claims"][n]["hash"])
         for n, (x, day, cents) in enumerate((("PMD", "2026-07-03", -2500), ("PME", "2026-07-14", -4290)))]
pmc = entry(ID + "PMC", "2026-07-21", (CK, -1200), fp=docs["C15", 1]["rows"][0]["applied_hash"])
lost16 = entry("a" * 64, "2026-07-15", (CK, -20000), (SV, 20000))  # moved from 9 July, so it has another hash than the claim
lost17 = entry(docs["C17", 0]["claims"][0]["hash"], "2026-07-14", (CK, -4290))
UK = key(CK, "GBP")
two = [opening(CK, 150000), entry("pounds", "2020-01-01", (UK, 30000))] + [
    entry(ID + x, day, (CK, cents), fp=docs["C18", 0]["claims"][n]["hash"]) for n, (x, day, cents) in enumerate((("PMM", "2026-07-14", -4290), ("PMN", "2026-07-21", -1200)))]
cash18 = entry("79d1c2ee", "2026-07-12", (UK, -5000))
FEES = ("Expenses", "Fees")
gift16 = entry("a" * 64, "2026-07-15", (CK, -20150), (SV, 20000), (FEES, 150))  # the income of 9 July, a transfer now
two19 = two[:2] + [entry("9" * 64, "2026-07-14", (UK, -2000)), entry(ID + "PMR", "2026-07-21", (CK, -1200), fp=docs["C19", 0]["claims"][0]["hash"])]
PRE = ("Assets", "Deposits", "Prepaid")
odd16 = entry("a" * 64, "2026-07-15", (CK, -20150.5), (SV, 20000), (FEES, 150.5))  # 201.505 and 1.505
at17 = entry("b" * 64, "2026-07-17", (CK, -20000), (SV, 20000))  # the transfer of 10 July, without its `autobook-id`
six16 = entry(ID + "PND", "2026-07-06", (CK, -1200), fp=docs["C16", 5]["claims"][0]["hash"])
fresh17 = entry(docs["C17", 2]["rows"][0]["match"]["identity"], "2026-07-24", (CK, -4290))  # the entry itself; `lost17` is the copy, unchanged
LEDGERS = {  # the ledger of step 1 behind each apply-out, and what `open` names for accounts without statements
    ("C1", 1): (base[:1], ()), ("C1", 2): ([opening(CK, 148800)], ()),
    ("C2", 1): (base[:1] + [entry("6d0e656f", "2026-07-20", (CK, -1500))], ()),
    ("C3", 1): (base[:1] + [entry("b28111b0", "2026-07-05", (CK, -3000)), entry("by hand", "2026-07-15", (CK, -1850))], ()),
    ("C4", 1): (c4, ()), ("C4", 2): (c4 + [pm2], ()),
    ("C4", 3): (c4 + [entry(ID + "PM2", "2026-07-02", (CK, -20000), (CASH, 20000), fp="edited")], ()),
    ("C5", 1): ([opening(CASH, 100000)], ()),
    ("C6", 1): (base + [pkh, entry("4d57c96d", "2026-07-09", (CK, -2500))], ()), ("C7", 1): (base, ()),
    ("C8", 1): (base + [entry(ID + "PKP", "2026-07-03", (CK, -6450), fp="edited")], ()),
    ("C9", 1): (base[:1], {("Assets", "Deposits", "Rental"): [], ("Assets", "Deposits", "Parking"): []}),
    ("C10", 1): ([opening(CK, 147500), opening(SV, 500000), pkh, pkx], ()), ("C11", 1): (base + [pm1, pm1], ()),
    ("C12", 1): ([opening(CK, 150000), opening(SV, 511200), june], {PRE: []}), ("C13", 1): (base[:1] + [moved], ()),
    ("C14", 1): (base[:1], ()), ("C14", 2): (base[:1] + [again], ()), ("C15", 1): (base[:1] + early, ()), ("C15", 3): (base[:1] + early + [pmc], ()),
    ("C16", 1): (base + [six16, lost16], ()), ("C17", 1): (base[:1] + [lost17], ()), ("C18", 1): (two, ()), ("C18", 2): (two + [cash18], ()),
    ("C16", 2): (base + [six16, gift16], ()), ("C16", 3): (base + [six16, lost16], ()), ("C16", 4): (base + [six16, odd16], ()), ("C16", 5): (base + [six16, lost16], ()), ("C16", 7): (base + [six16, lost16], ()), ("C17", 5): (base + [at17], ()), ("C17", 3): (base[:1] + [lost17, fresh17], ()), ("C19", 1): (two19, ()), ("C20", 1): ([opening(CK, 150000), opening(CASH, 100000), six16], ()),
}


def show(run):
    rows = run.rows()
    left = [r for r in rows if r[1] in ("created", "matched")]
    balances, completed = run.step7() if left else ([], [])
    return rows, balances, completed


def told_of(b):
    return (b[3] or b[2]) + (f" {b[5]}" if b[5] else "")


stale = {}  # `entry_date`, against the ledger behind each apply-out
for name, n, given, d in pairs:
    ledger, opens = LEDGERS[name, n]
    run = Run(given, ledger, opens)
    for l in given["lines"]:
        hits = run.copies(ledger, l["matched_entry"] or (l["proposal_id"] if l["status"] in ("applied", "unverified") else None))
        now = hits[0]["date"] if len(hits) == 1 else None
        if now != l["entry_date"]:
            stale[f"{name} {n}"] = now
    rows, balances, completed = show(run)
    failed = any(b[2] == "failed" for b in balances)
    need(failed == (d["outcome"] == "rolled_back"), f"{name} {n}: outcome")
    if not failed:
        need(rows == [(r["proposal_id"], r["status"], r["queue_reason"]) for r in d["rows"]], f"{name} {n}: rows {rows}")
        need(completed == d["completed"], f"{name} {n}: completed {completed}")
        made = sorted(getattr(run, "new_marks", {}).values(), key=lambda m: (m["account"], m["currency"]))
        need(made == d["bookmarks"], f"{name} {n}: new bookmarks {made}")
    told = [(b["statement_sha256"], b["currency"], b["result"], b["reason"], [(u["entry"], u["date"], u["amount"]) for u in b["unevidenced"]], b["difference"]) for b in d["balances"]]
    need(balances == told, f"{name} {n}: balances {balances}")
    print(f"{name} {n}: rows", [r[2] or r[1] for r in rows], "balances", [told_of(b) for b in balances], "completed", len(completed))

need(stale == {"C4 2": None, "C4 3": None}, f"entry_date is not the ledger's: {stale}")  # the two the text names

print("\nthe same, with one rule of an earlier round:")


def old(name, n, *rules, given=None, ledger=None, opens=None):
    base_given = next(g for a, b, g, _ in pairs if (a, b) == (name, n))
    book, shut = LEDGERS[name, n]
    run = Run(given or base_given, ledger if ledger is not None else book, opens if opens is not None else shut, rules)
    rows, balances, completed = show(run)
    tied = [f"a second bookmark of {run.new_marks[a]['through_date']} in {money(a)}" for a in getattr(run, "tied", ())]
    return [r[2] or r[1] for r in rows], [told_of(b) for b in balances], f"completed {len(completed)}", *tied


print("C12, destination search bound by the bookmark:", *old("C12", 1, "destination bound by the bookmark"))
print("C12, pairing among the rows still in the batch:", *old("C12", 1, "survivors only"))
print("C12, every balance passed is evaluated, no bookmark check:", *old("C12", 1, "every balance passed", "no bookmark check"))
print("C13, a line judged by its entry's own date:", *old("C13", 1, "the entry's own date"))
print("C14 2, the bookmark's balance compared only:", *old("C14", 2, "identities in transit not looked at"))
print("C15, a statement completes whatever days it covers:", *old("C15", 1, "a statement completes whatever days it covers"))
print("C1, every posting of an account without a bookmark counts:", *old("C1", 1, "no bookmark, no bound"))
V5 = (BOTH, "a lost entry is looked for nowhere", UNBOOKED, BARE)
V7 = (POSTED, COUNTED, UNSEEN)
V6 = (*V7, ONESIDED, NETS, AGAIN, ALONE, PASSED, OVER, UNNAMED)
for n in (1, 2, 3, 4, 5, 7):
    print(f"C16 {n}, only the batch's row can show the transfer:", *old("C16", n, ONESIDED)[0], "; only the claiming row can:", *old("C16", n, CLAIMING)[0],
          "; neither:", *old("C16", n, ONESIDED, CLAIMING)[0], "; neither, and the entry is in no screen as it was booked:", *old("C16", n, ONESIDED, CLAIMING, UNBOOKED, NAMELESS)[0])
print("C16 4, the claiming row shows a transfer by its postings, as in round 7:", *old("C16", 4, POSTED)[0])
print("C17 3, the unchanged copy rules out the other entry, as in round 7:", *old("C17", 3, COUNTED)[0])
named = copy.deepcopy(docs["C15", 2])
named["statements"][0]["line_keys"] = docs["C15", 0]["statements"][2]["line_keys"]
print("C15 3, `line_keys` still names the lines that are gone, as round 7 could be read:", *old("C15", 3, given=named))
need(old("C15", 3)[2:] == ("completed 2",) and old("C15", 3, given=named)[2:] == ("completed 0",), "C15 3: a line that is gone makes no difference")
need(old("C16", 4, POSTED)[0] == ["created"] and old("C17", 3, COUNTED)[0] == ["matched"], "the new cases of C16 and C17: the rules of round 7 hold them too")
print("C16 7, what is not known counts as nothing booked:", *old("C16", 7, NOTHING)[0], "; as the claiming row's own movement:", *old("C16", 7, SHOWN)[0])
need(old("C16", 7, NOTHING)[0] == old("C16", 7, SHOWN)[0] == ["created", "created"], "C16 7: nothing shows what `null` is for")
from_ledger = copy.deepcopy(docs["C16", 5])  # had `autobook resolve` looked for the entry in the ledger, it would have found none
from_ledger["other_rows"][0].update(postings=[], moved_accounts=[])
print("C16 5, the evidence read from the ledger after the edit:", *old("C16", 5, given=from_ledger)[0])
columns = copy.deepcopy(docs["C17", 4])  # `postings` from the proposed columns, as in round 8
columns["other_rows"][0]["postings"][1]["account"] = columns["other_rows"][0]["moved_accounts"][1] = ["Expenses", "Household"]
print("C17 5, `postings` from the proposed columns, as in round 8:", *old("C17", 5, given=columns)[0])
need(old("C16", 5, given=from_ledger)[0] == old("C17", 5, given=columns)[0] == ["created"], "the new cases of C16 and C17: the evidence of round 8 holds them too")
stay = copy.deepcopy(docs["C15", 2])
stay["coverage"][0]["ranges"][0]["from"] = "2026-07-16"
print("C15 3, the July statement from 16 July on, as in round 8:", *old("C15", 3, given=stay), "; the same:", old("C15", 3, given=stay) == old("C15", 3))
print("C20, the settlement evidence of a lost entry goes by its sums:", *old("C20", 1, NETS))
print("C19, a balance on or before the bookmark is asserted again:", *old("C19", 1, AGAIN))
print("C19, the bookmark confirms no statement:", *old("C19", 1, ALONE))
print("C19, by the rules of round 6:", *old("C19", 1, *V6))
print("C16, W23 needs the postings of both sides, and a match shows none:", *old("C16", 1, *V5))
print("C17, W23 looks for no lost entry:", *old("C17", 1, *V5))
print("C18 1, one currency is enough:", *old("C18", 1, "one currency is enough"))
print("C18 2, one currency is enough:", *old("C18", 2, "one currency is enough"))
print("every example, by the rules of round 7 where they differ:", *(f"{a} {b}" for a, b, _, _ in pairs if old(a, b, *V7) != old(a, b)))
print("every example, by the rules of round 6 where they differ:", *(f"{a} {b}" for a, b, _, _ in pairs if old(a, b, *V6) != old(a, b)))

print("\ncases no example shows, by the text's rules (and an earlier one):")


def given_of(name):  # without the row that the interrupted batch of C16 and C20 created, which plays no part in the cases below
    g = copy.deepcopy(next(g for a, _, g, _ in pairs if a == name))
    return g | {k: [x for x in g[k] if x["proposal_id"] != ID + "PND"] for k in ("lines", "claims")}


# step 2: the entry is there already, and it is gone
g = given_of("C1")
r = g["rows"][0]
back = {"id": r["proposal_id"], "fp": "as applied", "date": r["date"], "ps": tuple(postings(r["postings"]))}
was_there = old("C1", 1, given=g, ledger=LEDGERS["C1", 1][0] + [back])[0]
r["was_applied"] = True
print("C1, its entry in the ledger already:", was_there, "; applied before and its entry gone:", old("C1", 1, given=g)[0])
# C12 where the command left the gated row out itself
g = given_of("C12")
[gated] = [r for r in g["rows"] if r["proposal_id"].endswith("PM4")]
g["rows"].remove(gated)
g["other_rows"] = [{k: gated[k] for k in ("proposal_id", "source_account")} | {"status": "pending", "moved_accounts": []} | {k: gated[k] for k in ("date", "amount_cents", "currency", "postings")}]
print("C12, the gated row in other_rows:", *old("C12", 1, given=g))
# two equal debits and one credit
g = given_of("C7")
twice = copy.deepcopy(g["rows"][0])
twice["proposal_id"], twice["date"] = ID + "PMZ", "2026-07-26"
g["rows"].append(twice)
print("C7, a second equal debit:", *old("C7", 1, given=g))
# C13's entry moved by three days only and into the reconciled period, and C13 for an account without a bookmark
g = given_of("C13")
g["lines"][0]["entry_date"] = "2026-07-11"
print("C13, the entry moved to 11 July:", *old("C13", 1, given=g, ledger=base[:1] + [entry(ID + "PM8", "2026-07-11", (CK, -4290), fp="as moved")]))
june10 = base[:1] + [entry(ID + "PM8", "2026-06-10", (CK, -4290), fp="as moved")]
g["lines"][0]["entry_date"] = "2026-06-10"
print("C13, the entry moved to 10 June:", *old("C13", 1, given=g, ledger=june10))
g["bookmarks"] = []
print("C13, to 10 June and no bookmark yet:", *old("C13", 1, given=g, ledger=june10), "; without the claimed entry among the unevidenced:",
      *old("C13", 1, "no bookmark check", given=g, ledger=june10))
# C14 where the line is still `applied` in staging: its entry as it was, with another narration, and there twice
g = given_of("C14")
[mark] = g["bookmarks"]
H = mark["in_transit"][0]
g["rows"] = g["rows"][1:]
g["lines"][0].update(status="applied", matched_entry=H, entry_date="2026-07-31")
g["claims"] = [{"account": list(CK), "currency": "EUR", "entry": H, "proposal_id": g["lines"][0]["proposal_id"], "status": "applied", "hash": H}]
kept = entry(H, "2026-07-31", (CK, -2000))
for name, book in (("unchanged", [kept]), ("with another narration", [again]), ("with a copy of 2 August", [kept, {**kept, "date": "2026-08-02"}])):
    print(f"C14, the line still applied, its entry {name}:", *old("C14", 2, given=g, ledger=base[:1] + book),
          "; the balance compared only:", *old("C14", 2, "identities in transit not looked at", given=g, ledger=base[:1] + book))
# C15 with the line of 3 July not applied, though only the longest statement has it
g = given_of("C15")
g["lines"][0].update(status="pending", entry_date=None)
g["other_rows"] = [{"proposal_id": ID + "PMD", "source_account": list(CK), "status": "pending", "date": "2026-07-03", "amount_cents": -2500, "currency": "EUR", "postings": [], "moved_accounts": []}]
g["claims"], g["statements"][0]["line_keys"] = g["claims"][1:], []
print("C15, the line of 3 July open, held by the longest statement only:", *old("C15", 1, given=g, ledger=base[:1] + early[1:]))
# a transfer that a late statement writes before the other account's first statement, where that account has no bookmark
g = given_of("C7")
g["rows"][0].update(date="2026-06-20")
g["lines"][0].update(date="2026-06-20")
g["bookmarks"] = g["bookmarks"][:1]
g["bookmarks"][0].update(through_date="2026-05-31")
g["coverage"][0]["ranges"].insert(0, {**g["coverage"][0]["ranges"][0], "from": "2026-06-01", "to": "2026-06-30"})
g["other_rows"], g["lines"] = [], g["lines"][:1]
g["statements"][1]["line_keys"] = []
g["closing_balances"][1]["amount_cents"] = 500000
print("a late transfer of 20 June into Savings, whose first statement starts in July:", *old("C7", 1, given=g),
      "; without the rule for older transfers:", *old("C7", 1, "older transfers fail", given=g))
there = entry(ID + "PKN", "2026-06-20", (CK, -20000), (SV, 20000), fp="there")
g["claims"].append({"account": list(CK), "currency": "EUR", "entry": there["id"], "proposal_id": there["id"], "status": "applied", "hash": "there"})
g["lines"].append({**g["lines"][0], "line_key": "SYN-9996", "proposal_id": there["id"], "status": "applied"})
g["rows"][0].update(date="2026-07-25")
g["lines"][0].update(date="2026-07-25")
g["other_rows"], g["closing_balances"] = [], g["closing_balances"][1:]
g["closing_balances"][0]["amount_cents"] = 520000
print("the next batch, with that transfer in the ledger since admission:", *old("C7", 1, given=g, ledger=base + [there]))
# a transfer that a late statement writes into the other account's reconciled period, and then that account's own line
g = given_of("C7")
g["rows"][0].update(date="2026-06-30")
g["lines"][0].update(date="2026-06-30")
g["lines"][1].update(date="2026-07-01")
g["other_rows"][0].update(date="2026-07-01", postings=[])
g["bookmarks"][0].update(through_date="2026-05-31")
g["coverage"][0]["ranges"].insert(0, {**g["coverage"][0]["ranges"][0], "from": "2026-06-01", "to": "2026-06-30"})
print("a late transfer of 30 June into Savings, reconciled to 30 June:", *old("C7", 1, given=g), "; without the bookmark check:", *old("C7", 1, "no bookmark check", given=g))
late = entry(ID + "PKM", "2026-06-30", (CK, -20000), (SV, 20000), fp="late")
g = given_of("C2")
g["rows"][0].update(source_account=list(SV), date="2026-07-01", amount_cents=20000, disposition="create", postings=[
    {"account": list(SV), "amount_cents": 20000, "currency": "EUR"}, {"account": ["Income", "Other"], "amount_cents": -20000, "currency": "EUR"}])
g["rows"][0]["proposed_postings"] = g["rows"][0]["postings"]
g["rows"][0]["shown"] = {"exact": [{"account": list(SV), "entries": []}], "settlement": None, "transfer": [{"account": list(SV), "entries": []}]}
g["lines"] = [{**g["lines"][0], "source_account": list(SV), "date": "2026-07-01", "amount_cents": 20000}]
g["bookmarks"] = given_of("C7")["bookmarks"]
g["accounts"] = given_of("C7")["accounts"]
g["closing_balances"] = []
print("then the line of 1 July in Savings, booked as income:", *old("C2", 1, given=g, ledger=base + [late])[:1],
      "; by the transfer screen alone:", *old("C2", 1, "a create always bound", given=g, ledger=base + [late])[:1],
      "; with that bound as well:", *old("C2", 1, "a create always bound", "transfer screen always bound", given=g, ledger=base + [late])[:1])
hand = entry("e" * 64, "2026-06-30", (CK, -20500), (SV, 20000), (("Expenses", "Fees"), 500))
g["rows"][0].update(postings=[{"account": list(SV), "amount_cents": 20000, "currency": "EUR"}, {"account": list(CK), "amount_cents": -20000, "currency": "EUR"}])
g["rows"][0]["proposed_postings"] = g["rows"][0]["postings"]
g["rows"][0]["shown"] = {k: v and v + [{"account": list(CK), "entries": []}] for k, v in g["rows"][0]["shown"].items()}
print("the same with a transfer the user wrote by hand, with a fee:", *old("C2", 1, given=g, ledger=base + [hand])[:1],
      "; a create always bound:", *old("C2", 1, "a create always bound", given=g, ledger=base + [hand])[:1])
g["rows"][0].update(postings=[{"account": list(SV), "amount_cents": 20000, "currency": "EUR"}, {"account": ["Income", "Other"], "amount_cents": -20000, "currency": "EUR"}])
# both in one batch: the projection has to see it
both = given_of("C7")
both["rows"] = [copy.deepcopy(both["rows"][0]), copy.deepcopy(g["rows"][0])]
both["rows"][0]["date"] = "2026-06-30"
both["other_rows"] = []
both["closing_balances"] = []
print("both in one batch:", *old("C7", 1, given=both)[:1])
# a transfer in transit, taken by another line of the same amount, when the transfer's own line arrives
g = given_of("C7")
away = entry(ID + "PMV", "2026-06-29", (SV, -20500), (CK, 20000), (("Expenses", "Fees"), 500), fp="away")
g["rows"][0].update(date="2026-07-02", amount_cents=20000)
for ps in ("postings", "proposed_postings"):
    g["rows"][0][ps] = [{"account": list(CK), "amount_cents": 20000, "currency": "EUR"}, {"account": list(SV), "amount_cents": -20000, "currency": "EUR"}]
g["lines"] = [{**g["lines"][0], "date": "2026-07-02", "amount_cents": 20000},
              {**g["lines"][0], "line_key": "SYN-9995", "proposal_id": ID + "PMT", "date": "2026-07-01", "amount_cents": 20000, "status": "applied",
               "matched_entry": away["id"], "entry_date": away["date"]}]
g["claims"].append({"account": list(CK), "currency": "EUR", "entry": away["id"], "proposal_id": ID + "PMT", "status": "applied", "hash": "away"})
g["bookmarks"][0].update(ledger_balance_cents=170000, in_transit=[away["id"]])
g["other_rows"], g["closing_balances"] = [], []
print("the line of a transfer in transit that another line took:", *old("C7", 1, given=g, ledger=base + [away])[:1],
      "; where a claim ends the transit:", *old("C7", 1, "a claim ends the transit", given=g, ledger=base + [away])[:1])
# a create that would give a `search` match a second candidate: whichever of the two is later is queued
for create, line, hand in (("2026-07-06", "2026-07-10", "2026-07-14"), ("2026-07-15", "2026-07-10", "2026-07-06")):
    g = given_of("C7")
    [m] = [copy.deepcopy(r) for r in given_of("C6")["rows"] if tuple(r["source_account"]) == SV]
    m.update(date=line, amount_cents=20000, match={"mode": "search", "identity": "c" * 64, "hash": "c" * 64})
    g["rows"][0]["date"] = create
    g["rows"] = sorted([g["rows"][0], m], key=lambda r: r["date"])
    g["other_rows"], g["closing_balances"] = [], []
    print(f"a create of {create} and a match of {line}, in the order of the batch:", *old("C7", 1, given=g, ledger=base + [entry("c" * 64, hand, (SV, 20000))])[:1])
# W23: the entry of an `unverified` row is lost, by the text's rule, by each half of it alone, and by the round before
SETS = {"the text": (), "in the claiming line's window only": ("a lost entry stays in its line's window",), "without the entries that may be it": ("a lost entry is looked for nowhere",),
        "without the counterparts": ("no counterpart of a lost entry waits",),
        **{s: (s,) for s in (FIRST, COUNTED, POSTED, UNSEEN, UNBOOKED, ONEDAY, PLAIN, NAMELESS, "without the proposed postings", ONESIDED, CLAIMING, NETS)}, "round 7": V7, "round 6": V6, "round 5": V5}
HELD, differs = "the entry is claimed by an unverified row", set()


def in_the_dark(g):  # the same, where nobody knows what the entries of the `unverified` rows booked
    g = copy.deepcopy(g)
    for o in g["other_rows"]:
        if o["status"] == "unverified":
            o.update(postings=None, moved_accounts=None)
    return g


dark = {"cases": 0, "a row more waits": [], "a row that waits with the evidence goes on by []": []}


def lost_case(what, name, g, ledger):
    g["closing_balances"] = []
    told = {k: old(name, 1, *v, given=g, ledger=ledger)[0] for k, v in SETS.items()}
    differs.update(k for k, v in told.items() if v != told["the text"])
    blind, nothing = (old(name, 1, *v, given=in_the_dark(g), ledger=ledger)[0] for v in ((), (NOTHING,)))
    dark["cases"] += 1
    need(all(b == HELD for b, t in zip(blind, told["the text"]) if t == HELD), f"{what}: goes on where what the entry booked is not known")
    dark["a row more waits"] += [what] if blind != told["the text"] else []
    dark["a row that waits with the evidence goes on by []"] += [what] if any(n != HELD for n, t in zip(nothing, told["the text"]) if t == HELD) else []
    print(f"  {what}:", *("held" if x == HELD else x for x in told["the text"]),
          "|", "; ".join(k + ": " + ", ".join("held" if x == HELD else x for x in v) for k, v in told.items() if v != told["the text"]) or "every rule says so")


def booked_to(r, account, cents=None):  # the postings of a two-posting row
    cents = r["amount_cents"] if cents is None else cents
    return [{"account": r["source_account"], "amount_cents": cents, "currency": "EUR"}, {"account": list(account), "amount_cents": -cents, "currency": "EUR"}]


def rebook(o, ps, *more):  # other postings of the claiming row, and what its entry moved beside them
    o["postings"], o["moved_accounts"] = ps, [list(a) for a in dict.fromkeys([tuple(p["account"]) for p in ps] + list(more))]


def amount(g, n, cents):
    r = g["rows"][n]
    r["amount_cents"] = cents
    for ps in ("postings", "proposed_postings"):
        r[ps] = r[ps] and booked_to(r, r[ps][1]["account"])
    [l] = [l for l in g["lines"] if l["proposal_id"] == r["proposal_id"]]
    l["amount_cents"] = cents


print("W23, the entry of an `unverified` row is lost (the text's rule | where another one differs):")
book16, INCOME, SPENT = LEDGERS["C16", 1][0], ("Income", "Other"), ("Expenses", "Leisure")
lost_case("C16", "C16", given_of("C16"), book16)
g = given_of("C16")
amount(g, 0, -15000)
lost_case("C16, the batch's row of 150.00", "C16", g, book16)
g = given_of("C16")
g["rows"][0]["postings"] = booked_to(g["rows"][0], SPENT)
lost_case("C16, the user typed an expense over the proposed transfer", "C16", g, book16)
part = copy.deepcopy(g)
amount(part, 0, -15000)
lost_case("C16, the same over a proposed transfer of 150.00", "C16", part, book16)
g["rows"][0]["proposed_postings"] = g["rows"][0]["postings"]
lost_case("C16, an expense of 200.00 that nothing in the batch shows as a transfer", "C16", g, book16)
lost_case("C16, the same, the entry changed to 201.00", "C16", g, base + [entry("a" * 64, "2026-07-15", (CK, -20100), (SV, 20100))])
gift = copy.deepcopy(g)
rebook(gift["other_rows"][0], booked_to(g["other_rows"][0], INCOME))
lost_case("C16, the same, the entry was the user's income and is a transfer now", "C16", gift, book16)
lost_case("C16, the same, the entry was the user's income and still is", "C16", gift, base + [entry("a" * 64, "2026-07-15", (SV, 20000))])
FEE = {"account": ["Expenses", "Fees"], "amount_cents": 500, "currency": "EUR"}
paid = lambda day, more=0: base + [entry("a" * 64, day, (CK, -20500 - more), (SV, 20000 + more), (("Expenses", "Fees"), 500))]
for n, what in ((2, "second"), (3, "third"), (4, "fourth")):
    lost_case(f"C16's {what} case", "C16", copy.deepcopy(docs["C16", n]), LEDGERS["C16", n][0])
typed = copy.deepcopy(docs["C16", 2])
typed["rows"][0]["postings"] = booked_to(typed["rows"][0], SPENT)
lost_case("C16's second case, the user typed an expense over the proposed transfer", "C16", typed, base + [gift16])
fee = copy.deepcopy(g)
amount(fee, 0, -20500)
[own, back] = fee["other_rows"][0]["postings"]
rebook(fee["other_rows"][0], [own, back | {"amount_cents": -20500}, FEE])
lost_case("C16, the expense of 205.00, a fee included", "C16", fee, paid("2026-07-15"))
lost_case("C16, the same, the entry moved to 24 July", "C16", fee, paid("2026-07-24"))
lost_case("C16, the same, the entry changed to 201.00 and 206.00", "C16", fee, paid("2026-07-15", 100))
for c in (g, fee):  # the claiming row wrote the entry itself
    c["claims"][0]["entry"], c["lines"][1]["matched_entry"] = c["claims"][0]["proposal_id"], None
lost_case("the same expense of 200.00, the claiming row being a create out of the first account", "C16", g, book16)
lost_case("the one of 205.00, the claiming row being such a create with the fee", "C16", fee, paid("2026-07-15"))
lost_case("the same, its entry has only lost its `autobook-id`, the other bank's line is of 200.00", "C16", g, base + [entry("a" * 64, "2026-07-10", (CK, -20500), (SV, 20000), (("Expenses", "Fees"), 500))])
amount(fee, 0, -20800)
lost_case("the same, and the other bank's line is of 208.00", "C16", fee, base + [entry("a" * 64, "2026-07-10", (CK, -20500), (SV, 20000), (("Expenses", "Fees"), 500))])
fee["rows"][0]["date"] = fee["lines"][0]["date"] = "2026-07-18"
lost_case("the same line on 18 July, the entry moved to 20 July", "C16", fee, base + [entry("a" * 64, "2026-07-20", (CK, -20500), (SV, 20000), (("Expenses", "Fees"), 500))])
amount(g, 0, -5000)
lost_case("an expense of 50.00 beside it", "C16", g, book16)
g = given_of("C16")
g["rows"][0].update(date="2026-07-01")
g["lines"][0].update(date="2026-07-01")
lost_case("C16, the batch's row of 1 July, nine days before the claiming line", "C16", g, book16)
for what, day in (("12 July, in both windows", "2026-07-12"), ("24 July, in neither", "2026-07-24")):
    lost_case(f"C16, the entry moved to {what}", "C16", given_of("C16"), base + [entry("a" * 64, day, (CK, -20000), (SV, 20000))])
lost_case("C16, the entry deleted", "C16", given_of("C16"), base)
g = given_of("C16")
g["rows"][0].update(disposition="match_existing", postings=None, proposed_postings=[], bound_to_shown=None, match={"mode": "chosen", "identity": "a" * 64, "hash": "a" * 64})
lost_case("C16, a match to the entry on 13 July", "C16", g, base + [entry("a" * 64, "2026-07-13", (CK, -20000), (SV, 20000))])
lost_case("C16, a match to it on 4 July, before the claiming line's window", "C16", g, base + [entry("a" * 64, "2026-07-04", (CK, -20000), (SV, 20000))])
book17 = LEDGERS["C17", 1][0]
lost_case("C17", "C17", given_of("C17"), book17)
third17 = lambda: copy.deepcopy(docs["C17", 4])
lost_case("C17's third case", "C17", third17(), LEDGERS["C17", 5][0])
g = third17()
g["rows"][0].update(date="2026-07-16")
g["lines"][1].update(date="2026-07-16")
lost_case("C17's third case, the second account's line on 16 July, one day too late to be near the claiming one", "C17", g, base + [at17 | {"date": "2026-07-22"}])
g = third17()
g["rows"][0].update(date="2026-07-15", amount_cents=-19800)
for ps in ("postings", "proposed_postings"):
    g["rows"][0][ps] = booked_to(g["rows"][0], SPENT)
g["lines"][1].update(date="2026-07-15", amount_cents=-19800)
lost_case("C17's third case, a payment of 198.00 out of the second account", "C17", g, base + [at17 | {"date": "2026-07-25"}])
lost_case("C17, the entry deleted", "C17", given_of("C17"), base[:1])
g = given_of("C17")
g["claims"][0]["hash"] = None
lost_case("C17, no fingerprint recorded", "C17", g, book17)


def renamed(g, ident):  # the batch's match and create saw this entry instead
    was = g["rows"][0]["match"]["identity"]
    return json.loads(json.dumps(g).replace(was, ident)) | {"claims": [g["claims"][0], *json.loads(json.dumps(g["claims"][1:]).replace(was, ident))]}


g = renamed(given_of("C17"), "b" * 64)
lost_case("C17, the narration changed too, so the hash finds nothing", "C17", g, base[:1] + [entry("b" * 64, "2026-07-14", (CK, -4290))])
lost_case("C17, the entry moved to 20 July as well, out of the claiming line's window", "C17", g, base[:1] + [entry("b" * 64, "2026-07-20", (CK, -4290))])
lost_case("C17, an entry of the same amount two months later, which the batch saw", "C17", g | {
    "rows": [r | {"date": "2026-09-16"} for r in g["rows"]], "lines": g["lines"][:1] + [l | {"date": "2026-09-16"} for l in g["lines"][1:]]},
    base[:1] + [entry("b" * 64, "2026-09-15", (CK, -4290))])
g = renamed(given_of("C17"), "b" * 64)
amount(g, 0, -4390)
amount(g, 1, -4390)
lost_case("C17, the amount of the entry changed to 43.90, and the batch's rows are of 43.90", "C17", g, base[:1] + [entry("b" * 64, "2026-07-14", (CK, -4390))])
g = renamed(given_of("C17"), "b" * 64)
lost_case("C17, the hash finds the lost entry and the batch saw another one", "C17",
          g | {"rows": g["rows"][:1], "lines": g["lines"][:2], "claims": g["claims"]}, base[:1] + [lost17 | {"date": "2026-07-10"}, entry("b" * 64, "2026-07-19", (CK, -4290))])
for what, found in (("the user reworded one", [lost17]), ("the ledger has both and a third one by hand", [lost17, lost17])):
    g = renamed(given_of("C17"), "b" * 64)  # a second `unverified` create, identical to the claiming one, and a chosen match to the entry of another hash
    twin = {"proposal_id": ID + "PMZ"}
    g["rows"], g["rows"][0]["match"]["mode"] = g["rows"][:1], "chosen"
    g["other_rows"].append(g["other_rows"][0] | twin)
    g["lines"] = g["lines"][:2] + [g["lines"][0] | twin | {"line_key": "SYN-9996"}]
    g["claims"].append(g["claims"][0] | twin | {"entry": twin["proposal_id"]})
    lost_case(f"C17, two identical `unverified` creates that both lost their `autobook-id`; {what}", "C17", g, base[:1] + found + [entry("b" * 64, "2026-07-14", (CK, -4290))])
for what, marks in (("has completed", [{"account": list(CK), "currency": "EUR", "through_date": "2026-07-31", "bank_balance_cents": 130000,
                                        "ledger_balance_cents": 130000, "in_transit": [], "statement_sha256": "0" * 64}]), ("is not known", [])):
    g = given_of("C16")  # the claiming row's own account, one line later
    g["rows"][0].update(source_account=list(SV), date="2026-07-11", amount_cents=20000, disposition="match_existing", postings=None, proposed_postings=[],
                        bound_to_shown=None, match={"mode": "search", "identity": ID + "PMV", "hash": "sent"})
    g["lines"][0].update(source_account=list(SV), date="2026-07-11", amount_cents=20000, matched_entry=ID + "PMV")
    g["bookmarks"] = marks
    rebook(g["other_rows"][0], booked_to(g["other_rows"][0], INCOME))  # another entry than the transfer that the line matches
    lost_case(f"a line of 11 July in the claiming account, matched to a transfer whose first side's statement {what}", "C16", g,
              base + [entry(ID + "PMV", "2026-07-11", (CK, -20000), (SV, 20000), fp="sent")])
g = given_of("C17")
g["rows"], g["lines"], g["claims"] = g["rows"][1:], g["lines"][:1] + g["lines"][2:], g["claims"][:1]
g["rows"][0].update(date="2026-07-22", bound_to_shown=False)
g["rows"][0]["shown"]["exact"][0]["entries"] = []
g["lines"][1]["date"] = "2026-07-22"
lost_case("C17, a create of 22 July that finds no such entry", "C17", g, book17)
amount(g, 0, -5000)
g["rows"][0]["date"] = g["lines"][1]["date"] = "2026-07-17"
lost_case("C17, a create of 50.00 on 17 July", "C17", g, book17)
# a matched entry in two currencies, deleted, and the line in the other currency, approved as income
g = given_of("C16")
g["rows"][0].update(source_account=list(CK), currency="GBP", amount_cents=17000)
for ps in ("postings", "proposed_postings"):
    g["rows"][0][ps] = [p | {"currency": "GBP"} for p in booked_to(g["rows"][0], INCOME)]
g["lines"][0].update(currency="GBP", amount_cents=17000)
g["other_rows"][0].update(amount_cents=-20000, postings=[{"account": list(SV), "amount_cents": -20000, "currency": "EUR"}, {"account": list(CK), "amount_cents": 17000, "currency": "GBP"}])
lost_case("a matched entry of -200.00 EUR and +170.00 GBP, deleted, and the line in pounds as income", "C16", g, base)
# a split over three accounts that the first account's statement wrote and the user has edited since: 500.00 out, 200.00 and 300.005 in; its `autobook-id` is gone, it stands ten days later, and the batch has the third account's line
g = given_of("C16")
JOINT = ("Assets", "Bank", "Joint")
g["rows"][0].update(source_account=list(JOINT), amount_cents=30000)
for ps in ("postings", "proposed_postings"):
    g["rows"][0][ps] = booked_to(g["rows"][0], INCOME)
g["lines"][0].update(source_account=list(JOINT), amount_cents=30000)
g["claims"][0]["entry"] = g["lines"][1]["matched_entry"] = ID + "PMV"
g["accounts"].append(g["accounts"][1] | {"account": list(JOINT), "order": 2})
rebook(g["other_rows"][0], [booked_to(g["other_rows"][0], CK)[0], {"account": list(CK), "amount_cents": -50000, "currency": "EUR"}], JOINT, FEES)
lost_case("a split of 500.00 into 200.00, the claiming line's, and 300.005, and the third account's line of 300.00 as income", "C16", g,
          base + [entry("a" * 64, "2026-07-20", (CK, -50000), (SV, 20000), (JOINT, 30000.5), (FEES, -0.5))])
# C20: the entry is there with another narration, its line's own account is the settlement account, and a movement in another currency
g = given_of("C20")
lost_case("C20", "C20", g, LEDGERS["C20", 1][0])
g["rows"][0].update(date="2026-07-20")
g["lines"][0].update(date="2026-07-20")
lost_case("C20, the settlement account's line of 20 July, on the last day that the entry can reach", "C20", g, LEDGERS["C20", 1][0])
g["rows"][0].update(date="2026-07-21")
g["lines"][0].update(date="2026-07-21")
lost_case("C20, its line of 21 July", "C20", g, LEDGERS["C20", 1][0])
g["lines"].append({**g["lines"][0], "line_key": "SYN-9994", "proposal_id": ID + "PMT", "date": "2026-07-17", "amount_cents": -100, "status": "pending"})
g["other_rows"].append({**g["other_rows"][0], "proposal_id": ID + "PMT", "source_account": list(CASH), "status": "pending", "date": "2026-07-17", "amount_cents": -100, "postings": [], "moved_accounts": []})
lost_case("C20, the same beside another line of that account, of 17 July", "C20", g, LEDGERS["C20", 1][0])
# a hand-written trade that stood five days after its line, deleted; its securities are not in cents, so its row does not show them
g = given_of("C5")
[r], [other], day_of = g["rows"], g["other_rows"], {ID + "PMU": "2026-07-02", ID + "PMV": "2026-07-11"}
r["date"] = g["lines"][0]["date"] = "2026-07-15"
g["lines"] = g["lines"][:1] + [g["lines"][1] | {"line_key": k, "proposal_id": k, "date": d, "amount_cents": c} for (k, d), c in zip(day_of.items(), (-10500, -100))]
g["other_rows"] = [other | {"proposal_id": k, "date": d, "amount_cents": c} for (k, d), c in zip(day_of.items(), (-10500, -100))]
g["other_rows"][0].update(status="unverified")
rebook(g["other_rows"][0], [{"account": list(CASH), "amount_cents": -10500, "currency": "EUR"}, {"account": list(FEES), "amount_cents": 500, "currency": "EUR"}], ("Assets", "Shares"))
g["claims"] = [{"account": list(CASH), "currency": "EUR", "entry": "e" * 64, "proposal_id": ID + "PMU", "status": "unverified", "hash": "e" * 64}]
lost_case("C5 on 15 July, a line of 11 July, and a hand-written trade that the line of 2 July matched, deleted", "C5", g, LEDGERS["C5", 1][0])
for k in SETS:
    if k not in differs and k != "the text":
        problems.append(f"no case shows what is different {k!r}")
print("the same cases where what the entry booked is not known (`null`):", dark["cases"], "; none goes on that waits with the evidence")
for k in ("a row more waits", "a row that waits with the evidence goes on by []"):
    print(f"  {k}: {len(dark[k])}:", "; ".join(dark[k]))
    need(dark[k], f"not known: no case where {k}")
# what waits only since nothing is known, and what goes on all the same
print("a create of the claiming row's account where what the entry booked is not known (with the evidence | not known):")
g = given_of("C17")
g["rows"], g["lines"], g["claims"] = g["rows"][1:], g["lines"][:1] + g["lines"][2:], g["claims"][:1]
amount(g, 0, -5000)
g["rows"][0].update(date="2026-07-17", bound_to_shown=False)
g["rows"][0]["shown"]["exact"][0]["entries"] = []
g["lines"][1]["date"] = "2026-07-17"
own_dark = []
for what, account in (("an expense of 50.00", SPENT), ("50.00 into a deposit without statements", PRE)):
    for ps in ("postings", "proposed_postings"):
        g["rows"][0][ps] = booked_to(g["rows"][0], account)
    g["rows"][0]["shown"] = {k: v and v[:1] + ([{"account": list(account), "entries": []}] if account[0] == "Assets" else []) for k, v in g["rows"][0]["shown"].items()}
    each = [old("C17", 1, given=x, ledger=base[:1], opens={PRE: ["EUR"]})[0] for x in (g, in_the_dark(g))]
    own_dark.append(each)
    print(f"  {what}:", *each[0], "|", *each[1])
need(own_dark == [[["created"], ["created"]], [["created"], [HELD]]], "a create of the claiming row's account where what the entry booked is not known")
# step 7: a line judged unrelated to an entry
print("C13, its line of 14 July and an entry of that amount, in step 7 (the text's rule | `unrelated` is not looked at | an applied line judged unrelated to its entry is not applied):")


def judged_case(what, status, entries, count, day="2026-07-14"):
    g = given_of("C13")
    line, e = g["lines"][0], entries[0]
    line.update(status=status, date=day, matched_entry=e["id"] if status == "applied" else None, entry_date=e["date"] if status == "applied" else None)
    g["claims"] = [g["claims"][0] | {"entry": e["id"], "hash": e["fp"]}] if status == "applied" else []
    if status != "applied":
        g["other_rows"] = [{"proposal_id": line["proposal_id"], "source_account": list(CK), "status": status, "date": day, "amount_cents": -4290, "currency": "EUR", "postings": [], "moved_accounts": []}]
    if e["id"].startswith("AB-"):  # the other account's line wrote it
        g["claims"].append({"account": list(SV), "currency": "EUR", "entry": e["id"], "proposal_id": e["id"], "status": "applied", "hash": e["fp"]})
    g["unrelated"] = [{"proposal_id": line["proposal_id"], "account": list(CK), "entries": [{"identity": e["id"], "fingerprint": e["fp"], "count": count}]}] if count else []
    each = [old("C13", 1, *rules, given=g, ledger=base[:1] + entries)[1:] for rules in ((), (UNJUDGED,), (STRICT,))]
    print(f"  {what}:", " | ".join(" ".join(map(str, x)) for x in each))
    return [(x[0][0].split()[0], x[1][-1]) for x in each]


hand13, sent13 = entry("f" * 64, "2026-07-13", (CK, -4290)), entry(ID + "PZY", "2026-07-13", (SV, 4290), (CK, -4290), fp="sent")
judged13 = {
    "rejected, the user's entry, no judgement": judged_case("the line is rejected, the entry is the user's, no judgement", "rejected", [hand13], 0),
    "rejected, the user's entry": judged_case("the same, judged unrelated", "rejected", [hand13], 1),
    "rejected, the user's entry, copied": judged_case("the same, and the entry has a copy since", "rejected", [hand13, hand13], 1),
    "rejected, a transfer": judged_case("the line is rejected, the entry is the other account's transfer, judged unrelated", "rejected", [sent13], 1),
    "applied, the user's entry": judged_case("the line was judged unrelated to the user's entry, and has matched it since", "applied", [hand13], 1),
    "applied, a transfer": judged_case("the same with the other account's transfer", "applied", [sent13], 1),
}
need(judged13 == {
    "rejected, the user's entry, no judgement": [("candidate", "0")] * 3,
    "rejected, the user's entry": [("unevidenced", "0"), ("candidate", "0"), ("unevidenced", "0")],
    "rejected, the user's entry, copied": [("candidate", "0")] * 3,
    "rejected, a transfer": [("asserted", "0"), ("candidate", "0"), ("asserted", "0")],
    "applied, the user's entry": [("asserted", "1"), ("asserted", "1"), ("unevidenced", "0")],
    "applied, a transfer": [("asserted", "1"), ("asserted", "1"), ("asserted", "0")],
}, f"judgements in step 7: {judged13}")
g = given_of("C5")  # a settlement account: its open line of 24 July faces a hand-written trade with its fee
trade5 = {"id": "9" * 64, "fp": "9" * 64, "date": "2026-07-24", "ps": ((CASH, -7700), (("Assets", "Shares"), 7200), (("Expenses", "Fees"), 500))}
faced = []
for count in (0, 1):
    g["unrelated"] = [{"proposal_id": g["other_rows"][0]["proposal_id"], "account": list(CASH), "entries": [{"identity": trade5["id"], "fingerprint": trade5["fp"], "count": 1}]}] if count else []
    faced.append(old("C5", 1, given=g, ledger=LEDGERS["C5", 1][0] + [trade5])[1:])
print("C5, its open line of 24 July faces a hand-written trade of that day:", *faced[0], "; judged unrelated:", *faced[1])
need([x[0][0].split()[0] for x in faced] == ["settlement_evidence", "unevidenced"], "a judgement on settlement evidence in step 7")
# completion, with two currencies: what is asserted, stated, booked or outstanding in each
print("C18, which statements complete (the text's rule | one currency is enough):")


def two_case(what, g, ledger=None):
    print(f"  {what}:", *(" ".join(map(str, old("C18", 1, *rules, given=g, ledger=ledger)[1:])) + x for rules, x in (((), " |"), (("one currency is enough",), ""))))


two_case("as it is", given_of("C18"))
g = given_of("C18")
g["statements"], g["closing_balances"], g["coverage"][0]["ranges"] = g["statements"][:1], g["closing_balances"][:1], g["coverage"][0]["ranges"][:1]
g["lines"], g["claims"] = g["lines"][:2], g["claims"][:1]
two_case("without the second statement", g, two[:3])
g = given_of("C18")
g["lines"][1].update(status="pending", entry_date=None)
g["claims"] = g["claims"][1:]
g["other_rows"] = [{"proposal_id": g["lines"][1]["proposal_id"], "source_account": list(CK), "status": "pending", "date": "2026-07-14", "amount_cents": -4290, "currency": "EUR", "postings": [], "moved_accounts": []}]
two_case("the line of 14 July, in euros, not booked", g, [e for e in two if not e["id"].endswith("PMM")])
g = given_of("C18")
g["statements"].insert(0, {"source_account": list(CK), "statement_sha256": "1" * 64, "currencies": ["EUR"], "line_keys": []})
g["coverage"][0]["ranges"].insert(0, {"statement_sha256": "1" * 64, "from": "2026-07-01", "to": "2026-07-07", "periodless": False})
g["closing_balances"].insert(0, {"statement_sha256": "1" * 64, "account": list(CK), "currency": "EUR", "date": "2026-07-07", "amount_cents": 150000})
two_case("a statement of 1 to 7 July before them, in euros", g)
two_case("the same, with the withdrawal", g, two + [cash18])
g = given_of("C18")
g["statements"][1]["currencies"] = ["EUR", "GBP"]
g["coverage"][1]["ranges"].append({**g["coverage"][0]["ranges"][1]})
two_case("the second carries pounds too and states none", g)
# C19: what the bookmark in pounds has passed
print("C19, a balance on or before the bookmark (the text's rule | it is asserted again | the bookmark confirms no statement | both, as in round 6):")
told19 = set()


def marked_case(what, g, ledger=None):
    each = [old("C19", 1, *rules, given=g, ledger=ledger)[1:] for rules in ((), (AGAIN,), (ALONE,), (AGAIN, ALONE))]
    told19.update(n for n, x in enumerate(each) if x != each[0])
    print(f"  {what}:", " | ".join("the same" if n and x == each[0] else " ".join(map(str, x)) for n, x in enumerate(each)))


marked_case("as it is", given_of("C19"))
g = given_of("C19")
g["closing_balances"][0].update(date="2026-07-31", amount_cents=28000)
marked_case("the balance in pounds is of 31 July and agrees", g)
g = given_of("C19")
g["closing_balances"][0]["amount_cents"] = 28000
marked_case("the balance in pounds is of 15 July and agrees", g)
g = given_of("C19")
g["closing_balances"] = [g["closing_balances"][0] | {"currency": "EUR", "amount_cents": 147500}, g["closing_balances"][1]]
marked_case("the first statement is in pounds and states its balance in euros", g)
g = given_of("C19")
g["bookmarks"][1].update(through_date="2026-07-14", bank_balance_cents=30000, in_transit=["9" * 64])
marked_case("the bookmark in pounds is of 14 July, with the payment in transit", g)
marked_case("the user has changed the pounds of June since", given_of("C19"), [e if e["id"] != "pounds" else entry("pounds", "2020-01-01", (UK, 29000)) for e in two19])
g = given_of("C19")
g["bookmarks"][0].update(through_date="2026-07-15", bank_balance_cents=147500, ledger_balance_cents=147500)
g["closing_balances"] = g["closing_balances"][:1]
marked_case("the user has moved the bookmark in euros to 15 July, and the second statement states no balance", g)
g = given_of("C19")
g["statements"].append({"source_account": list(CK), "statement_sha256": "2" * 64, "currencies": ["GBP"], "line_keys": []})
g["coverage"][1]["ranges"].append({"statement_sha256": "2" * 64, "from": "2026-08-01", "to": "2026-08-31", "periodless": False})
g["closing_balances"].append({"statement_sha256": "2" * 64, "account": list(CK), "currency": "GBP", "date": "2026-08-31", "amount_cents": 28000})
marked_case("a statement of August in pounds after them", g)
g["closing_balances"][1]["amount_cents"] += 100
marked_case("the same, and the balance in euros does not agree", g)
g["closing_balances"].pop(1)
marked_case("the same, and none is stated in euros", g)
need(told19 == {1, 2, 3}, "C19: an earlier rule that no case tells apart")
print("the user has moved a bookmark forward over a statement whose lines an earlier batch booked (the text's rule | without the words on such a line | as in round 6):")
g = given_of("C13")  # the line of the entry is applied and unmoved, and the statement ends where the bookmark is now
[first, second] = [l["date"] for l in g["lines"]]
at_line = [base[0], entry(g["claims"][0]["entry"], first, (CK, g["lines"][0]["amount_cents"]), fp=g["claims"][0]["hash"])]
g["lines"][0]["entry_date"] = first
g["bookmarks"][0].update(through_date=first, bank_balance_cents=150000 + g["lines"][0]["amount_cents"], ledger_balance_cents=150000 + g["lines"][0]["amount_cents"])
for what, day_of in (("the statement goes on after it", None), ("the statement ends on that day", first)):
    if day_of:
        g["coverage"][0]["ranges"][0]["to"] = g["closing_balances"][0]["date"] = day_of
        g["closing_balances"][0]["amount_cents"] = 150000 + g["lines"][0]["amount_cents"]
        g["statements"][0]["line_keys"] = g["statements"][0]["line_keys"][:1]
        g["lines"][1]["proposal_id"] = g["rows"][0]["proposal_id"]
    each = [old("C13", 1, *rules, given=g, ledger=at_line)[1:] for rules in ((), (PASSED,), V6)]
    print(f"  {what}:", " | ".join(" ".join(map(str, x)) for x in each))
    need(each[0] != each[1], f"a bookmark moved forward, {what}: the words on such a line make no difference")
print("the user has moved a bookmark forward over a line that is not applied, or over an entry in transit that the directive does not name (the text's rule | as in round 6):")


def over_case(what, day, held, book, status="pending", hers=None):
    """C13's lines are of 14 July, -42.90, and 21 July, -12.00, the second in the batch. The bookmark is now of `day`, where the ledger held `held` less than 1500.00."""
    g = given_of("C13")
    line = g["lines"][0]
    if hers is None and status != "applied":
        line.update(status=status, entry_date=None)
        g["claims"] = [c for c in g["claims"] if c["proposal_id"] != line["proposal_id"]]
    elif hers:  # a match to an entry of the user's, which has another content hash now
        line.update(matched_entry=hers, entry_date=None)
        g["claims"][0].update(entry=hers, hash=hers)
    bank = sum(l["amount_cents"] for l in g["lines"] if l["date"] <= day)
    g["bookmarks"][0].update(through_date=day, bank_balance_cents=150000 + bank, ledger_balance_cents=150000 - held)
    each = [old("C13", 1, *rules, given=g, ledger=base[:1] + book) for rules in ((), (OVER, UNNAMED), (OVER,), (UNNAMED,))]
    print(f"  {what}:", " | ".join(" ".join(map(str, x)) for x in each[:2]))
    need(not any("failed" in x for x in each[0][1]), f"{what}: a batch rolled back")
    told_over.update(n for n, x in enumerate(each) if x != each[0])
    return each[:2]


told_over = set()
mine = lambda day, *cents: [entry(f"by hand {n}", day, (CK, c), (SPENT, -c)) for n, c in enumerate(cents)]
over = [
    over_case("the user has booked it by hand on 2 July, too early for the line", "2026-07-14", 4290, mine("2026-07-02", -4290)),
    over_case("booked by hand in two entries", "2026-07-14", 4290, mine("2026-07-14", -4000, -290)),
    over_case("booked by hand, the line rejected", "2026-07-14", 4290, mine("2026-07-14", -4290), "rejected"),
    over_case("booked by hand after the bookmark", "2026-07-14", 0, mine("2026-07-16", -4290)),
    over_case("not booked", "2026-07-14", 0, []),
    over_case("matched, and the entry has another narration since", "2026-07-14", 4290, mine("2026-07-14", -4290), hers="b" * 64),
]
first_booked = [entry(given_of("C13")["claims"][0]["entry"], "2026-07-14", (CK, -4290), fp=given_of("C13")["claims"][0]["hash"])]
over += [
    over_case("it is the batch's own line, and the user has booked it by hand", "2026-07-21", 5490, first_booked + mine("2026-07-21", -1200), "applied"),
    over_case("it is the batch's own line, and the other account's statement has booked it as a transfer", "2026-07-21", 5490,
              first_booked + [entry(ID + "PZZ", "2026-07-20", (SV, 1200), (CK, -1200))], "applied"),
    over_case("the batch's own line is of the day after it, and its entry, written by hand, is not named", "2026-07-20", 5490, first_booked + mine("2026-07-20", -1200), "applied"),
]
need([x[0] for x, _ in over[-3:]] == [["needs a match decision"]] * 3, "a line whose entry a moved bookmark has passed is booked twice")
need(all(x[0] == ["created"] and x[1][0] in ("reconciled_period_changed", "candidate") for x, _ in over[:-3]), "a balance over a line under a moved bookmark")
need(all(x[2] == y[2] == "completed 0" for x, y in over), "a statement completes over a line that is not applied")
need(told_over == {1, 2, 3}, "a moved bookmark: one of the two conditions that no case tells apart")
# two trade lines a day apart, and an S1 trade entry of an earlier batch in the window: claimed, edited, and after its statement completed
CLEAR = tuple(docs["C5", 0]["clearing_accounts"][0]["account"])
g = given_of("C5")
second = copy.deepcopy(g["rows"][0])
second["proposal_id"], second["amount_cents"] = ID + "PMY", 2 * second["amount_cents"]
for p in second["postings"] + second["proposed_postings"]:
    p["amount_cents"] *= 2
g["rows"].append(second)
g["lines"].append({**g["lines"][0], "line_key": "SYN-9998", "proposal_id": ID + "PMY", "amount_cents": second["amount_cents"]})
g["closing_balances"] = []
print("C5, two trade lines in one batch:", *old("C5", 1, given=g)[:1])
for name, fp, gone in (("as applied", "as applied", False), ("edited since", "edited", False), ("its row has left staging", "as applied", True)):
    g = given_of("C5")
    day = g["rows"][0]["date"]
    g["closing_balances"] = []
    if gone:
        g["bookmarks"].append({"account": list(CASH), "currency": "EUR", "through_date": day, "bank_balance_cents": 92300, "ledger_balance_cents": 92300,
                               "in_transit": [], "statement_sha256": "0" * 64})
    else:
        g["claims"].append({"account": list(CASH), "currency": "EUR", "entry": ID + "PMW", "proposal_id": ID + "PMW", "status": "applied", "hash": "as applied"})
        g["lines"].append({**g["lines"][0], "line_key": "SYN-9997", "proposal_id": ID + "PMW", "amount_cents": -7700, "status": "applied"})
    trade = {"id": ID + "PMW", "fp": fp, "date": day, "ps": ((CASH, -7700), (CLEAR, 7700))}
    print(f"C5, an earlier S1 trade entry in the window, {name}:", *old("C5", 1, given=g, ledger=LEDGERS["C5", 1][0] + [trade])[:1])
# an ordinary line of the same amount as that earlier trade: the entry Autobook wrote for it, or a hand-written one its line matched
for name, ident, parts in (("an S1 trade entry", ID + "PMW", ((CASH, -7700), (CLEAR, 7700))), ("a hand-written trade", "d" * 64, ((CASH, -7700), (CLEAR, 7700))),
                           ("a hand-written trade and its fee", "d" * 64, ((CASH, -7700), (("Assets", "Shares"), 7200), (("Expenses", "Fees"), 500)))):
    g = given_of("C5")
    [r] = g["rows"]
    r.update(amount_cents=-7700, trade_line=False, clearing_account=None, bound_to_shown=False)
    for ps in ("postings", "proposed_postings"):
        r[ps] = [{"account": list(CASH), "amount_cents": -7700, "currency": "EUR"}, {"account": ["Expenses", "Tax"], "amount_cents": 7700, "currency": "EUR"}]
    g["closing_balances"], g["other_rows"], g["lines"] = [], [], [{**g["lines"][0], "amount_cents": -7700}]
    g["claims"].append({"account": list(CASH), "currency": "EUR", "entry": ident, "proposal_id": ID + "PMW", "status": "applied", "hash": "as applied"})
    g["lines"].append({**g["lines"][0], "line_key": "SYN-9997", "proposal_id": ID + "PMW", "status": "applied"})
    book = LEDGERS["C5", 1][0] + [{"id": ident, "fp": "as applied", "date": "2026-07-08", "ps": parts}]
    print(f"an ordinary line of the amount of {name}, claimed by the trade's line:", *old("C5", 1, given=g, ledger=book)[:1],
          "; no exemption in W32:", *old("C5", 1, "no exemption in W32", given=g, ledger=book)[:1])
# the round 2 and 3 cases
g = given_of("C10")
g["closing_balances"] = g["closing_balances"][:1]
g["lines"].append({**g["lines"][0], "line_key": "SYN-9999", "proposal_id": ID + "PMX", "amount_cents": 500})
g["claims"].append({**g["claims"][0], "entry": ID + "PMX", "proposal_id": ID + "PMX"})
g["closing_balances"][0]["amount_cents"] += 500
print("C10, two deleted entries that cancel:", *old("C10", 1, given=g))
one = entry(ID + "PM1", "2026-08-31", (CK, -10000), (SV, 15000), fp="edited")
print("C11, one entry, its Savings posting edited to 150.00:", *old("C11", 1, ledger=base + [one]))
g = given_of("C10")
g["rows"] = g["rows"][1:]
g["lines"] = [l for l in g["lines"] if not l["proposal_id"].endswith("PKY")]
g["claims"] = [c for c in g["claims"] if not c["proposal_id"].endswith("PKY")]
g["closing_balances"][1]["amount_cents"] -= 6000
g["statements"][1]["line_keys"].remove("SYN-0020")
print("C10, no line yet for the posting in transit:", *old("C10", 1, given=g))


# 4. the table of checks
def squash(t):
    return " ".join(t.replace("**", "").replace("`", "").replace("*", "").split())


def slug(h):
    return re.sub(r"[^\w\- ]", "", h.replace("`", "").lower()).replace(" ", "-")


heads = [(m.start(), len(m.group(1)), slug(m.group(2))) for m in re.finditer(r"^(#+) (.*)$", prop, re.M)]
spans = {s: (pos, next((p for p, l, _ in heads[i + 1:] if l <= level), len(prop)))
         for i, (pos, level, s) in enumerate(heads)}
links = dict(re.findall(r"^\[([\w-]+)\]: (\S+)$", spec, re.M))
table = [l for l in section("R6").splitlines() if re.match(r"\| W\d", l)]


def resolve(path, name):
    for part in path.split("."):
        if name is None or part not in tables[name]:
            return False
        ref = re.fullmatch(r"(array of )?`([\w-]+)`", tables[name][part][0])
        name = ref.group(2) if ref else None
    return True


def line_of(quote, anchor):
    lo, hi = spans[anchor]
    plain = prop[lo:hi].replace("**", "").replace("`", "").replace("*", "")
    m = re.search(r"\s+".join(map(re.escape, squash(quote).split())), plain)
    if not m:
        return None
    first = prop[:lo].count("\n") + 1 + plain[: m.start()].count("\n")
    return f"{first}-{first + m.group(0).count(chr(10))}" if "\n" in m.group(0) else str(first)


used, cites, reads = set(), [], set()
for n, line in enumerate(table, 1):
    c = cells(line)
    ident = c[0]
    if len(c) != 6 or not all(c):
        problems.append(f"{ident}: cells {len(c)}")
        continue
    need(ident == "W%02d" % (n if n < 63 else 78 if n == 63 else n - 1), f"{ident}: out of sequence")
    need(not re.search(r"staging|configuration", line, re.I), f"{ident}: says staging or configuration")
    link = re.fullmatch(r'\[§[\d.]+\]\[(\w+)\]: "(.*)"', c[3])
    anchor = links.get(link.group(1), "#").split("#")[1] if link else None
    at = line_of(link.group(2), anchor) if anchor in spans else None
    need(at is not None, f"{ident}: quote not in the linked section: {c[3]}")
    cites.append(f"{ident}:{at}")
    none, fields = False, []
    for seg in c[4].split("; "):
        if seg == "no `apply-in` field":
            none = True
        elif seg in ("ledger 1", "ledger 6", "files now") or re.fullmatch(r"result of step [1-8]", seg):
            pass
        else:
            first = seg.startswith("first call ")
            rest = seg[11:] if first else seg
            if not re.fullmatch(r"`[\w.]+`(, `[\w.]+`)*", rest):
                problems.append(f"{ident}: segment {seg!r} is not in the closed set")
                continue
            for p in re.findall(r"`([\w.]+)`", rest):
                need(resolve(p, "first-call" if first else "apply-in"), f"{ident}: no field {p}")
                reads.add(("first " if first else "") + p)
                fields += [] if first else [p]
    need(none != bool(fields), f"{ident}: 'no apply-in field' is wrong")
    if "queued:" in c[5]:
        used.update(set(re.findall(r"`([^`]+)`", c[5].split("queued:")[1])) - {"match_changed"})
    if c[1].startswith("7") and "deferred" in c[5] or "closing_balances" in c[4]:
        need("result of step 6" in c[4], f"{ident}: does not name the rows step 6 verified")
need(used == reasons, f"R10 and R6 differ: {used ^ reasons}")
need(set(re.findall(r"\bW\d\d\b", spec)) <= {cells(l)[0] for l in table}, "a cited check is absent")
order = re.findall(r"`(\w+)`", tables["balance"]["reason"][0])
table_order = [x for l in table for x in re.findall(r"deferred: `(\w+)`", l)]
need(order == table_order, f"order of the deferral reasons: {order} / {table_order}")
conflict = {cells(l)[0] for l in table if "conflict" in cells(l)[5]}
row = next(l for l in section("R11").splitlines() if l.startswith("| `conflict`"))
need(conflict == set(re.findall(r"W\d\d", row)), f"R11's conflicts: {conflict ^ set(re.findall(r'W[0-9][0-9]', row))}")

# the Reads column against a second listing, by rule: what each search, screen and judgement of R5 to R7 needs
BLIND = "rows.source_account rows.date rows.amount_cents rows.currency bookmarks "  # in the source account, whatever claims an entry
SEARCH = BLIND + "claims "
OWN = "rows.source_account rows.date rows.postings accounts clearing_accounts "  # the user's own accounts a create moves
ORIGIN = "lines claims bookmarks "  # whose entry it is; which line is applied
TRADE = "clearing_accounts known_currencies "
SETTLE = "rows.source_account rows.date lines claims " + TRADE
GATE = "accounts clearing_accounts "
PAIR = "rows.source_account rows.date rows.amount_cents rows.currency rows.postings "
SHOWN = "rows.bound_to_shown rows.shown.exact "
CLOSE = "closing_balances "
NEEDS = {
    "matched entry passes": SEARCH + "rows.match.identity", "is the only candidate": SEARCH + "rows.match",
    "`unverified` row claims": SEARCH + OWN + ORIGIN + SETTLE + "rows.match.identity rows.proposed_postings " + " ".join(
        "other_rows." + f for f in "proposal_id source_account date amount_cents currency postings moved_accounts".split()),
    "passes the trade predicate": BLIND + "rows.match rows.trade_line clearing_accounts",
    "line's `search` match is not trade": TRADE + "rows.match rows.trade_line rows.source_account",
    "The full FX-leg gate": GATE + "rows.match rows.proposed_postings rows.source_account",
    "**proposed** for a row": GATE + "rows.gate rows.proposed_postings", "**saved** for a create": GATE + "rows.gate rows.postings",
    "finds no candidate in its source account": SEARCH + "lines rows.bound_to_shown", "In that search an entry": BLIND + "lines rows.bound_to_shown",
    "held to a shown set are exactly": BLIND + OWN + "lines " + SHOWN, "finds no trade evidence": SEARCH + "lines " + TRADE + SHOWN,
    "claimed or not, in either account": BLIND + OWN + "lines " + SHOWN, "A split's postings into": OWN + SHOWN,
    "amount-independent transfer screen of": SEARCH + OWN + ORIGIN + "rows.shown.transfer", "settlement evidence is what": SETTLE + "rows.shown.settlement",
    "that the gate excludes, or": PAIR + GATE + "rows.proposed_postings rows.gate other_rows",
    "more than one possible counterpart": PAIR + GATE + "rows.proposed_postings rows.gate other_rows",
    "Of two creates of the batch": PAIR + "accounts.order", "The same comparison with": PAIR + "accounts.order rows.proposed_postings other_rows",
    "adds a second candidate": SEARCH + "rows.match rows.postings rows.proposal_id",
    "exact or transfer baseline": SEARCH + OWN + ORIGIN + "rows.shown.exact rows.shown.transfer rows.proposal_id",
    "enters another selected row's": "rows.source_account rows.date lines rows.trade_line rows.postings rows.shown.settlement rows.proposal_id " + TRADE,
    "Every day of the open period": CLOSE + "coverage bookmarks lines", "No outstanding line, and": CLOSE + ORIGIN + "unrelated",
    "No such line, on a settlement": CLOSE + ORIGIN + TRADE + "unrelated", "For each counterpart posting": CLOSE + ORIGIN + "coverage unrelated",
    "compared with the ledger and not asserted": CLOSE + "bookmarks", "is the one the bookmark records": CLOSE + ORIGIN, "is unevidenced": CLOSE + ORIGIN + "coverage unrelated",
    "counts by the date of its entry": CLOSE + ORIGIN, "is the **expected balance**": CLOSE + ORIGIN + "coverage unrelated",
    "A statement completes:": CLOSE + ORIGIN + "statements coverage", "asserted closing balance of its own": CLOSE + ORIGIN + "statements coverage",
}
for part, needed in NEEDS.items():
    found = [cells(l) for l in table if part.replace("matched entry", "That entry") in cells(l)[2]]
    need(len(found) == 1, f"{len(found)} checks with the words {part!r}")
    c = found[0] if found else [part] + [""] * 5
    named = set(re.findall(r"`([\w.]+)`", c[4]))
    for want in needed.split():
        need(any(want == n or want.startswith(n + ".") or n.startswith(want + ".") for n in named), f"{c[0]}: does not read {want}")
    if BLIND in needed and "claims" not in needed.split():
        need("claims" not in named, f"{c[0]}: reads claims, which it ignores")
print("checks whose Reads were compared with the second listing:", len(NEEDS))

# 5. every field of apply-in and of the first call that no check reads by name or through its object, against the list in R6
unread = set()
for top in ("apply-in", "first-call"):
    for field, (t, _) in tables[top].items():
        inner = re.fullmatch(r"(?:array of )?`([\w-]+)`", t)
        names = [field] + ([f"{field}.{f}" for f in tables[inner.group(1)]] if inner and inner.group(1) in tables else [])
        whole = ("first " if top == "first-call" else "") + field
        idle = [x for x in names[1:] if whole not in reads and not any(r.startswith(("first " if top == "first-call" else "") + x) for r in reads)]
        unread |= set(idle) or ({whole} if len(names) == 1 and whole not in reads else set())
said = set(re.findall(r"`([\w.]+)`", re.search(r"^No check reads (.*?)\n\n", section("R6"), re.M | re.S).group(1).replace("`apply-out`", "").replace("`hash`", "")))
print("read by no check:", sorted(unread))
need(unread == said, f"R6 names other unread fields: {unread ^ said}")

# 6. every column a Source cell names is in the schema of 0005 §11 or of staging.py
lo, hi = spans["11-staging"]
blocks = prop[lo:hi]
chapter5 = pathlib.Path("docs/design/architecture/05-building-block-view.md").read_text(encoding="utf-8")
for row in re.findall(r"^\| `[^\n]*\|$", spec, re.M):
    source = cells(row)[-1]
    for t, col in re.findall(r"`(proposals|statements|statement_lines|preimages|clearing_accounts|correction_holds|reviews)\.(\w+)`", source):
        in_prop = re.search(r"^%s\((.*?)^\)" % t, blocks, re.M | re.S)
        planned = col.startswith("doc_") and col in chapter5  # proposal 0002's columns, not built
        found = in_prop and re.search(r"\b%s\b" % col, in_prop.group(1)) or re.search(r"\b%s\b" % col, schema) or planned
        need(found, f"no column {t}.{col}")

need(all(len(l) <= 100 for t in re.findall(r"^```json\n(.*?)^```$", spec, re.M | re.S) for l in t.splitlines()), "a line of an example is too long")
print("checks:", len(table))
print("0005 line of each check's quote:", " ".join(cites))
print("PROBLEMS:", len(problems))
for p in problems:
    print(" -", p)
~~~~

## Undone changes

`python3 -I undo.py`, beside `check.py`. Its output:

~~~~text
nothing undone: 0 problem(s)
round 9: C16's fifth case, where `autobook resolve` looks for the entry in the ledger: 3 problem(s), first: C16 5: an `unverified` row whose entry booked nothing
round 9: C16's fifth case, where it finds the entry's other side as an expense: 1 problem(s), first: C16 5: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'created', None)]
round 9: C16's sixth case writes `[]` for what is not known: 4 problem(s), first: C16 6: an `unverified` row whose entry booked nothing
round 9: C16's sixth case has the postings and not the accounts: 15 problem(s), first: C16 6: evidence that is not known
round 9: C16's sixth case books the line of 8 July: 2 problem(s), first: C16 7: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'queued', 'the entry is claimed by an unverified row'), ('AB-01JZ8M3Q6T5W9X2C4V7B1N0PNE', 'created', No
round 9: C16's sixth case queues the line of 28 July too: 1 problem(s), first: C16 7: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'queued', 'the entry is claimed by an unverified row'), ('AB-01JZ8M3Q6T5W9X2C4V7B1N0PNE', 'created', No
round 9: C16's first case does not show the row that its batch created: 1 problem(s), first: C16 0: an `unverified` row, and none that its batch created
round 9: nor does C20: 1 problem(s), first: C20 0: an `unverified` row, and none that its batch created
round 9: C17's third case has the proposed postings: 1 problem(s), first: C17 5: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PNG', 'created', None)]
round 9: C17's third case books the income: 2 problem(s), first: C17 5: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PNG', 'queued', 'the entry is claimed by an unverified row')]
round 9: `other_rows.postings` is never `null`: 2 problem(s), first: other_row.postings: bad value None for 'array of `posting`' / 'never; `[]`: nothing is saved or proposed'
round 9: W68 does not read `unrelated`: 1 problem(s), first: W68: does not read unrelated
round 9: W70 does not read it: 1 problem(s), first: W70: does not read unrelated
round 9: W72 does not read it: 1 problem(s), first: W72: does not read unrelated
round 9: C15's July statement starts on 16 July in the next run: 2 problem(s), first: C15 2: the days of a statement that stays open have moved
round 8: C15's next run still names the lines that left staging: 5 problem(s), first: C15 2: a key in `line_keys` without an object in `lines`
round 8: C15's next run completes nothing: 1 problem(s), first: C15 3: completed ['7416cb96b13d424af283e0fa3444f7af013492e1cd5b16539b823728c166968f', 'ac67096c2fda08818e6d71c14f423b5f9edb273bc4f339f9db49cdaf7e0046d
round 8: C15's next run completes the August statement alone: 1 problem(s), first: C15 3: completed ['7416cb96b13d424af283e0fa3444f7af013492e1cd5b16539b823728c166968f', 'ac67096c2fda08818e6d71c14f423b5f9edb273bc4f339f9db49cdaf7e0046d
round 8: C16's fourth case names only what its `postings` show: 3 problem(s), first: a case of criterion 6 is missing
round 8: C17 matches the changed entry beside its unchanged copy: 2 problem(s), first: C17 3: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PNC', 'queued', 'the entry is claimed by an unverified row')]
round 8: R4 has no `moved_accounts`: 27 problem(s), first: other_row: missing set() extra {'moved_accounts'}
round 8: W23 does not read `moved_accounts`: 1 problem(s), first: W23: does not read other_rows.moved_accounts
round 7: C16 books the other side of the transfer, in each of its first five cases: 6 problem(s), first: C16 1: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'queued', 'the entry is claimed by an unverified row')]
round 7: C16's second case, where the batch's row shows no transfer either: 3 problem(s), first: C16 2: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'created', None)]
round 7: C16's third case, where the claiming row shows no transfer either: 1 problem(s), first: C16 3: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'created', None)]
round 7: C19 asserts the balance in pounds again: 3 problem(s), first: C19 1: a balance on or before the bookmark
round 7: C19 does not say the difference: 2 problem(s), first: C19 1: difference
round 7: C19 returns a second bookmark in pounds: 2 problem(s), first: C19 1: a new bookmark that is not later than the current one
round 7: C19 completes no statement: 2 problem(s), first: a case of criterion 6 is missing
round 7: C20 books the purchase: 2 problem(s), first: C20 1: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMS', 'queued', 'the entry is claimed by an unverified row')]
round 7: C20 does not say that the entry moved the settlement account: 3 problem(s), first: a case of criterion 6 is missing
round 7: no W78: 19 problem(s), first: W63: out of sequence
round 7: W78 does not read the bookmarks: 1 problem(s), first: W78: does not read bookmarks
round 7: W69 does not read the lines, on which it depends whether the user has moved the bookmark over one: 1 problem(s), first: W69: does not read lines
round 7: nor does the search of W29: 1 problem(s), first: W29: does not read lines
round 7: R8 has no `already_reconciled`: 2 problem(s), first: balance.result: bad value 'already_reconciled' for 'string: `asserted`, `failed` or `deferred`' / 'never'
round 7: R8 has no `difference`: 50 problem(s), first: balance: missing set() extra {'difference'}
round 6: C17 matches the lost entry to another line: 2 problem(s), first: C17 1: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMJ', 'queued', 'the entry is claimed by an unverified row'), ('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMK', 'queued', 'th
round 6: C17 creates over the lost entry: 2 problem(s), first: C17 1: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMJ', 'queued', 'the entry is claimed by an unverified row'), ('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMK', 'queued', 'th
round 6: C18 completes both statements on the balance in euros alone: 4 problem(s), first: C18 2: completed without a bookmark in EUR
round 6: C18 writes no bookmark in pounds: 2 problem(s), first: C18 1: completed without a bookmark in GBP
round 6: W73 does not read `statements`, which has the currencies: 1 problem(s), first: W73: does not read statements
round 6: W23 does not read the bookmarks, on which it depends whose entry it is: 2 problem(s), first: W23: does not read bookmarks
round 5: W74 does not read coverage: 1 problem(s), first: W74: does not read coverage
round 5: C15 completes the statement to 31 July too: 3 problem(s), first: C15 1: completed without a bookmark in EUR
round 5: W23 does not read the proposed postings: 1 problem(s), first: W23: does not read rows.proposed_postings
round 5: W06 only refuses: 1 problem(s), first: R11's conflicts: {'W06'}
round 5: R11 does not list W06: 1 problem(s), first: R11's conflicts: {'W06'}
round 5: C14: the first row is booked over the edited entry: 2 problem(s), first: C14 2: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMA', 'queued', 'needs a match decision'), ('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMB', 'created', None)]
round 5: C13 with the entry on 10 June, as before: 1 problem(s), first: entry_date is not the ledger's: {'C4 2': None, 'C4 3': None, 'C13 1': '2026-07-01'}
round 5: R10 without `ambiguous transfer`: 1 problem(s), first: R10 and R6 differ: {'ambiguous transfer'}
~~~~

Its text:

~~~~python
"""Undo one fix at a time in a copy of the text, and run check.py on the copy: does it notice?"""
import contextlib, io, pathlib, re
here = pathlib.Path(__file__).resolve().parent
spec = pathlib.Path("docs/design/specs/apply-in/v1.md").read_text(encoding="utf-8")
check = (here / "check.py").read_text(encoding="utf-8")
W = "docs/design/specs/apply-in/v1.md"
ID, HELD = '"AB-01JZ8M3Q6T5W9X2C4V7B1N0', '"entry": null, "status": "queued",\n     "queue_reason": "the entry is claimed by an unverified row", "applied_hash": null}'
LOST = '"c4dcc5135e333c6a890a9770a59f8258aee5311959e41c970aaa77abe80acce0"'
FIRST, SECOND = (f'"{x}"' for x in ("c34844d52b50ebf8b372e66fc52ac27facd826ba40e28ba5eec4f8bbbddd872f", "7416cb96b13d424af283e0fa3444f7af013492e1cd5b16539b823728c166968f"))
SURE = ',\n     "currency": "EUR", "result": "asserted", "reason": null, "difference": null,\n     "unevidenced": []}'


def mark(day):
    return f'''{{"account": ["Assets", "Bank", "Checking"], "currency": "GBP", "through_date": "{day}",
     "bank_balance_cents": 28000, "ledger_balance_cents": 28000, "in_transit": [],
     "statement_sha256": {FIRST}}}'''


def booked(pid):  # the row created instead of queued
    return [(ID + pid + '", ' + HELD, ID + pid + '", "entry": ' + ID + pid + '", "status": "created",\n     "queue_reason": null, "applied_hash": ' + LOST + "}")]


def posting(account, cents):
    return f'{{"account": [{account}], "amount_cents": {cents}, "currency": "EUR"}}'


CHECKING, INCOME, SAVINGS, SPENT = '"Assets", "Bank", "Checking"', '"Income", "Other"', '"Assets", "Bank", "Savings"', '"Expenses", "Household"'
ROW78 = next(l for l in spec.split("\n") if l.startswith("| W78 |"))
FIELD = {n: next(l for l in spec.split("\n") if l.startswith(f"| `{n}` |")) + "\n" for n in ("moved_accounts", "difference")}
MOVED = '"moved_accounts": [["Assets", "Bank", "Savings"], ["Assets", "Bank", "Checking"]'
MADE_LINE = '    {"source_account": ["Assets", "Bank", "Checking"], "line_key": "SYN-0049",\n     "proposal_id": "AB-01JZ8M3Q6T5W9X2C4V7B1N0PND", "date": "2026-07-06",\n     "amount_cents": -1200, "currency": "EUR", "status": "applied", "matched_entry": null,\n     "entry_date": "2026-07-06"},\n'
MADE_CLAIM = '    {"account": ["Assets", "Bank", "Checking"], "currency": "EUR",\n     "entry": "AB-01JZ8M3Q6T5W9X2C4V7B1N0PND", "proposal_id": "AB-01JZ8M3Q6T5W9X2C4V7B1N0PND",\n     "status": "applied",\n     "hash": "3b0e8d5c71f94a26de07b1c8f35a9264807cd1e2b6f3490a5d8e17c42b96f03a"},\n'
BOOKED16 = f'''"postings": [
       {posting(SAVINGS, 20000)},
       {posting(CHECKING, -20000)}
     ],
     {MOVED}]}}'''
BOOKED17 = f'''"postings": [
       {posting(CHECKING, -20000)},
       {posting(SAVINGS, 20000)}
     ],
     "moved_accounts": [[{CHECKING}], [{SAVINGS}]]}}'''
AUGUST, FRESH = (f'"{x}"' for x in ("ac67096c2fda08818e6d71c14f423b5f9edb273bc4f339f9db49cdaf7e0046d3", "09a7acc9a91b719cf3f75245048eb222811628f4676086e5da142a0453bb66e2"))
# (old, new): `old` stands once in the text. (after, old, new): the first `old` after the text `after`
CASES = [
    ("nothing undone", []),
    ("round 9: C16's fifth case, where `autobook resolve` looks for the entry in the ledger", [("The user changed the entry before `autobook resolve` ran.", BOOKED16, '"postings": [], "moved_accounts": []}')]),
    ("round 9: C16's fifth case, where it finds the entry's other side as an expense", [("The user changed the entry before `autobook resolve` ran.", BOOKED16, BOOKED16.replace(CHECKING, SPENT))]),
    ("round 9: C16's sixth case writes `[]` for what is not known", [('"postings": null, "moved_accounts": null}', '"postings": [], "moved_accounts": []}')]),
    ("round 9: C16's sixth case has the postings and not the accounts", [('"postings": null, "moved_accounts": null}', BOOKED16.split("moved_accounts")[0] + 'moved_accounts": null}')]),
    ("round 9: C16's sixth case books the line of 8 July", [("What the entry booked is not known: the row has no record of it", *booked("PMF")[0])]),
    ("round 9: C16's sixth case queues the line of 28 July too", [(ID + 'PNE", "entry": ' + ID + 'PNE",\n     "status": "created", "queue_reason": null,\n     "applied_hash": "c97a40e6d2185bf3907e6cd41ab8253f6e0d79b4125ca83fd64b0e9718f2a35c"}', ID + 'PNE", ' + HELD)]),
    ("round 9: C16's first case does not show the row that its batch created", [("### C16. ", MADE_LINE, ""), ("### C16. ", '"line_keys": ["SYN-0049", "SYN-0035"]', '"line_keys": ["SYN-0035"]'), ("### C16. ", MADE_CLAIM, "")]),
    ("round 9: nor does C20", [("### C20. ", MADE_LINE, ""), ("### C20. ", '"line_keys": ["SYN-0049", "SYN-0046"]', '"line_keys": ["SYN-0046"]'), ("### C20. ", MADE_CLAIM, "")]),
    ("round 9: C17's third case has the proposed postings", [("The columns of the claiming row do not show", BOOKED17, BOOKED17.replace(SAVINGS, SPENT))]),
    ("round 9: C17's third case books the income", booked("PNG")),
    ("round 9: `other_rows.postings` is never `null`", [("| `null`: the row is `unverified`, and what its entry booked is not known; `[]`:", "| never; `[]`:")]),
    ("round 9: W68 does not read `unrelated`", [("| `coverage`, `lines`, `claims`, `unrelated`, `bookmarks`, `closing_balances`, `accounts`;", "| `coverage`, `lines`, `claims`, `bookmarks`, `closing_balances`, `accounts`;")]),
    ("round 9: W70 does not read it", [("| `lines`, `claims`, `unrelated`, `coverage`, `bookmarks`, `closing_balances`, `accounts`;", "| `lines`, `claims`, `coverage`, `bookmarks`, `closing_balances`, `accounts`;")]),
    ("round 9: W72 does not read it", [("| `closing_balances`, `lines`, `claims`, `unrelated`, `coverage`, `bookmarks`, `accounts`;", "| `closing_balances`, `lines`, `claims`, `coverage`, `bookmarks`, `accounts`;")]),
    ("round 9: C15's July statement starts on 16 July in the next run", [("The next run. The first two statements have completed", '"from": "2026-07-01", "to": "2026-07-31"', '"from": "2026-07-16", "to": "2026-07-31"')]),
    ("round 8: C15's next run still names the lines that left staging", [('"line_keys": ["SYN-0034"]}', '"line_keys": ["SYN-0032", "SYN-0033", "SYN-0034"]}')]),
    ("round 8: C15's next run completes nothing", [('"completed": [\n    ' + SECOND + ',\n    ' + AUGUST + '\n  ]', '"completed": []')]),
    ("round 8: C15's next run completes the August statement alone", [('"completed": [\n    ' + SECOND + ',\n    ' + AUGUST + '\n  ]', '"completed": [' + AUGUST + ']')]),
    ("round 8: C16's fourth case names only what its `postings` show", [(MOVED + ',\n      ["Expenses", "Fees"]]', '"moved_accounts": [["Assets", "Bank", "Savings"]]')]),
    ("round 8: C17 matches the changed entry beside its unchanged copy", [(ID + 'PNC", ' + HELD, ID + 'PNC", "entry": ' + FRESH + ', "status": "matched",\n     "queue_reason": null, "applied_hash": ' + FRESH + "}")]),
    ("round 8: R4 has no `moved_accounts`", [(FIELD["moved_accounts"], "")]),
    ("round 8: W23 does not read `moved_accounts`", [("`other_rows.postings`, `other_rows.moved_accounts`, `lines`", "`other_rows.postings`, `lines`")]),
    ("round 7: C16 books the other side of the transfer, in each of its first five cases", [("### C16. ", *booked("PMF")[0])]),
    ("round 7: C16's second case, where the batch's row shows no transfer either", [("Only the batch's row shows the transfer.", posting(SAVINGS, 20150), posting(SPENT, 20150))] * 2),
    ("round 7: C16's third case, where the claiming row shows no transfer either", [("Only the claiming row shows the transfer.", posting(CHECKING, -20000), posting(INCOME, -20000)),
                                                                                       ("Only the claiming row shows the transfer.", MOVED + "]", '"moved_accounts": [["Assets", "Bank", "Savings"], ["Income", "Other"]]')]),
    ("round 7: C19 asserts the balance in pounds again", [('"currency": "GBP", "result": "already_reconciled", "reason": null, "difference": "-20.00",', '"currency": "GBP", "result": "failed", "reason": null, "difference": null,')]),
    ("round 7: C19 does not say the difference", [('"result": "already_reconciled", "reason": null, "difference": "-20.00",', '"result": "already_reconciled", "reason": null, "difference": null,')]),
    ("round 7: C19 returns a second bookmark in pounds", [('"bank_balance_cents": 146300, "ledger_balance_cents": 146300, "in_transit": [],\n     "statement_sha256": ' + SECOND + "}\n  ]",
                                                            '"bank_balance_cents": 146300, "ledger_balance_cents": 146300, "in_transit": [],\n     "statement_sha256": ' + SECOND + "},\n    " + mark("2026-07-31") + "\n  ]")]),
    ("round 7: C19 completes no statement", [("### C19.", '"completed": [\n    ' + FIRST + ",\n    " + SECOND + "\n  ]", '"completed": []')]),
    ("round 7: C20 books the purchase", booked("PMS")),
    ("round 7: C20 does not say that the entry moved the settlement account", [('"moved_accounts": [["Assets", "Bank", "Checking"], ["Expenses", "Fees"],\n      ["Assets", "Broker", "Cash"]]', '"moved_accounts": [["Assets", "Bank", "Checking"], ["Expenses", "Fees"]]')]),
    ("round 7: no W78", [(ROW78 + "\n", "")]),
    ("round 7: W78 does not read the bookmarks", [(ROW78, ROW78.replace("`closing_balances`, `bookmarks`;", "`closing_balances`;"))]),
    ("round 7: W69 does not read the lines, on which it depends whether the user has moved the bookmark over one", [("| `bookmarks`, `lines`, `claims`, `closing_balances.account`,", "| `bookmarks`, `claims`, `closing_balances.account`,")]),
    ("round 7: nor does the search of W29", [("`rows.bound_to_shown`, `lines`, `claims`, `bookmarks`; ledger 1 | queued: `needs a match decision`", "`rows.bound_to_shown`, `claims`, `bookmarks`; ledger 1 | queued: `needs a match decision`")]),
    ("round 7: R8 has no `already_reconciled`", [("`asserted`, `failed`, `deferred` or `already_reconciled` |", "`asserted`, `failed` or `deferred` |")]),
    ("round 7: R8 has no `difference`", [(FIELD["difference"], "")]),
    ("round 6: C17 matches the lost entry to another line", [(ID + 'PMJ", ' + HELD, ID + 'PMJ", "entry": ' + LOST + ', "status": "matched",\n     "queue_reason": null, "applied_hash": ' + LOST + "}")]),
    ("round 6: C17 creates over the lost entry", booked("PMK")),
    ("round 6: C18 completes both statements on the balance in euros alone", [('"date": "2026-07-12", "amount": "-50.00", "currency": "GBP"}\n     ]},\n    {"statement_sha256": ' + SECOND + SURE + '\n  ],\n  "completed": []',
                                                                              '"date": "2026-07-12", "amount": "-50.00", "currency": "GBP"}\n     ]},\n    {"statement_sha256": ' + SECOND + SURE + '\n  ],\n  "completed": [\n    ' + FIRST + ',\n    ' + SECOND + '\n  ]')]),
    ("round 6: C18 writes no bookmark in pounds", [(',\n    ' + mark("2026-07-15"), "")]),
    ("round 6: W73 does not read `statements`, which has the currencies", [('applied too" | `statements`, `coverage`, `lines`', 'applied too" | `coverage`, `lines`')]),
    ("round 6: W23 does not read the bookmarks, on which it depends whose entry it is", [("`clearing_accounts`, `known_currencies`, `bookmarks`; ledger 1; ledger 6 | queued: `the entry is claimed", "`clearing_accounts`, `known_currencies`; ledger 1; ledger 6 | queued: `the entry is claimed")]),
    ("round 5: W74 does not read coverage", [("whose closing balance is asserted over its days\" | `statements`, `coverage`,", "whose closing balance is asserted over its days\" | `statements`,")]),
    ("round 5: C15 completes the statement to 31 July too", [('    ' + FIRST + '\n  ],\n  "bookmarks"', '    ' + FIRST + ',\n    ' + SECOND + '\n  ],\n  "bookmarks"')]),
    ("round 5: W23 does not read the proposed postings", [("`rows.postings`, `rows.proposed_postings`, `other_rows.proposal_id`,", "`rows.postings`, `other_rows.proposal_id`,")]),
    ("round 5: W06 only refuses", [("| refused; before an exchange back conflict |", "| refused |")]),
    ("round 5: R11 does not list W06", [(", and W06 before an exchange back, in steps 5, 7 and 8)", ")")]),
    ("round 5: C14: the first row is booked over the edited entry", [('"entry": null, "status": "queued",\n     "queue_reason": "needs a match decision", "applied_hash": null},\n    {"proposal_id": "AB-01JZ8M3Q6T5W9X2C4V7B1N0PMB"', '"entry": "AB-01JZ8M3Q6T5W9X2C4V7B1N0PMA", "status": "created",\n     "queue_reason": null, "applied_hash": "c1ec41e05ac9bcf1e479d0ad99282825214ea206056306665191dea8783c2b82"},\n    {"proposal_id": "AB-01JZ8M3Q6T5W9X2C4V7B1N0PMB"')]),
    ("round 5: C13 with the entry on 10 June, as before", [('"entry_date": "2026-07-01"},', '"entry_date": "2026-06-10"},')]),
    ("round 5: R10 without `ambiguous transfer`", [("| `ambiguous transfer` | more than one possible counterpart | [0005 §10.3][s103]; [#297][i297] |\n", "")]),
]
for name, swaps in CASES:
    text = spec
    for after, old, new in [s if len(s) == 3 else ("", *s) for s in swaps]:
        assert after or text.count(old) == 1, (name, text.count(old))
        head, tail = text.split(after, 1) if after else ("", text)
        assert old in tail and old != new, (name, "nothing to undo")
        text = head + after + tail.replace(old, new, 1)
    copy = here / "undone.md"
    copy.write_text(text, encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(check.replace(f'"{W}"', repr(str(copy)), 1), "check.py", "exec"), {"__name__": "check"})
    n = int(re.search(r"PROBLEMS: (\d+)", out.getvalue()).group(1))
    first = re.search(r"^ - (.*)$", out.getvalue(), re.M)
    print(f"{name}: {n} problem(s)" + (f", first: {first.group(1)[:150]}" if first else ""))
~~~~

## Around a lost entry

`python3 -I lost.py`, beside `check.py`. Its output:

~~~~text
a line of the user's two accounts: cases: 91611, waiting before the edit: 37717, wrong if the row goes on after it: 45859
a line of a third account: cases: 7600, waiting before the edit: 3520, wrong if the row goes on after it: 6232
a line of the settlement account: cases: 2070, waiting before the edit: 792, wrong if the row goes on after it: 0
the text: released by the edit: 0 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 12768; newly held: 35004 (14049 could go on)
     128 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by half a cent more, matched it by hash
      56 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by whole cents, wrote it
     304 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by half a cent more, matched it by hash
      56 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, wrote it
     128 wrong, went on before too: created as an expense, against the claiming line; the third account moved by half a cent more, matched it by hash
      56 wrong, went on before too: created as an expense, against the claiming line; the third account moved by whole cents, wrote it
     636 wrong, went on before too: created as an expense, the other account; its amount as it was, its other account changed, booked as no transfer
     176 wrong, went on before too: created as an expense, the other account; its amount as it was, its other account changed, booked as no transfer, a copy left
     840 wrong, went on before too: created as an expense, the other account; its amount changed, its other account changed, booked as no transfer
     280 wrong, went on before too: created as an expense, the other account; its amount changed, its other account changed, booked as no transfer, a copy left
     304 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by half a cent more, matched it by hash
      56 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by whole cents, wrote it
    6368 wrong, went on before too: created, the two lines are 8 days apart
     604 wrong, went on before too: matched, the claiming account; its amount changed
     354 wrong, went on before too: matched, the claiming account; its amount changed, a copy left
     152 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer
      52 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer, a copy left
     604 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed
     354 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, a copy left
     152 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer
      52 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer, a copy left
    1056 wrong, went on before too: matched, the two lines are 8 days apart
the text, what the entry booked is not known: released by the edit: 0 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 7148; newly held: 48148 (21573 could go on)
      56 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by whole cents, wrote it
      56 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, wrote it
      56 wrong, went on before too: created as an expense, against the claiming line; the third account moved by whole cents, wrote it
      56 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by whole cents, wrote it
    3544 wrong, went on before too: created, the two lines are 8 days apart
     604 wrong, went on before too: matched, the claiming account; its amount changed
     354 wrong, went on before too: matched, the claiming account; its amount changed, a copy left
     152 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer
      52 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer, a copy left
     604 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed
     354 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, a copy left
     152 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer
      52 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer, a copy left
    1056 wrong, went on before too: matched, the two lines are 8 days apart
not known, and written as `[]`, as in the draft of attempt 8: released by the edit: 16131 (1647 in the third account, 792 in the settlement account); wrong, but they went on before too: 17278; newly held: 17663 (1218 could go on)
     526 released: another payment, created, the other account; its amount as it was
     840 released: another payment, created, the other account; its amount as it was, its other account changed
     840 released: another payment, created, the other account; its amount changed
     840 released: another payment, created, the other account; its amount changed, its other account changed
     250 released: another payment, created, the two lines are 8 days apart
      76 released: created as a transfer, against the claiming line; the third account moved by half a cent more, matched it by ID
      76 released: created as a transfer, against the claiming line; the third account moved by whole cents, matched it by ID
      76 released: created as a transfer, against the claiming line; the third account moved by whole cents, matched it by hash
      33 released: created as a transfer, against the claiming line; the third account moved by whole cents, wrote it
     132 released: created as a transfer, the same direction as the claiming line; the third account moved by half a cent more, matched it by ID
     132 released: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, matched it by ID
     132 released: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, matched it by hash
      66 released: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, wrote it
     132 released: created as an expense, against the claiming line; the third account moved by half a cent more, matched it by ID
     132 released: created as an expense, against the claiming line; the third account moved by whole cents, matched it by ID
     132 released: created as an expense, against the claiming line; the third account moved by whole cents, matched it by hash
      66 released: created as an expense, against the claiming line; the third account moved by whole cents, wrote it
     632 released: created as an expense, the other account; its amount as it was
    1008 released: created as an expense, the other account; its amount as it was, its other account changed
    1008 released: created as an expense, the other account; its amount changed
    1008 released: created as an expense, the other account; its amount changed, its other account changed
     132 released: created as an expense, the same direction as the claiming line; the third account moved by half a cent more, matched it by ID
     132 released: created as an expense, the same direction as the claiming line; the third account moved by whole cents, matched it by ID
     132 released: created as an expense, the same direction as the claiming line; the third account moved by whole cents, matched it by hash
      66 released: created as an expense, the same direction as the claiming line; the third account moved by whole cents, wrote it
     876 released: created, the claiming account; its amount as it was
     228 released: created, the claiming account; its amount as it was, booked as no transfer
     876 released: created, the claiming account; its amount as it was, its other account changed
     228 released: created, the claiming account; its amount as it was, its other account changed, booked as no transfer
    1400 released: created, the claiming account; its amount changed
     364 released: created, the claiming account; its amount changed, booked as no transfer
    1400 released: created, the claiming account; its amount changed, its other account changed
     364 released: created, the claiming account; its amount changed, its other account changed, booked as no transfer
    1004 released: created, the two lines are 8 days apart
     198 released: the entry moved it by another currency
     198 released: the entry moved it by half a cent
     198 released: the entry moved it by one amount
     198 released: the entry moved it by two that cancel out
     104 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by half a cent more, matched it by ID
     216 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by half a cent more, matched it by hash
     104 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by whole cents, matched it by ID
      76 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by whole cents, matched it by hash
      56 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by whole cents, wrote it
     120 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by half a cent more, matched it by ID
     304 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by half a cent more, matched it by hash
     120 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, matched it by ID
      88 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, matched it by hash
      56 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, wrote it
     120 wrong, went on before too: created as an expense, against the claiming line; the third account moved by half a cent more, matched it by ID
     304 wrong, went on before too: created as an expense, against the claiming line; the third account moved by half a cent more, matched it by hash
     120 wrong, went on before too: created as an expense, against the claiming line; the third account moved by whole cents, matched it by ID
      88 wrong, went on before too: created as an expense, against the claiming line; the third account moved by whole cents, matched it by hash
      56 wrong, went on before too: created as an expense, against the claiming line; the third account moved by whole cents, wrote it
     852 wrong, went on before too: created as an expense, the other account; its amount as it was
     636 wrong, went on before too: created as an expense, the other account; its amount as it was, its other account changed, booked as no transfer
     176 wrong, went on before too: created as an expense, the other account; its amount as it was, its other account changed, booked as no transfer, a copy left
     952 wrong, went on before too: created as an expense, the other account; its amount changed
     840 wrong, went on before too: created as an expense, the other account; its amount changed, its other account changed, booked as no transfer
     280 wrong, went on before too: created as an expense, the other account; its amount changed, its other account changed, booked as no transfer, a copy left
     120 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by half a cent more, matched it by ID
     304 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by half a cent more, matched it by hash
     120 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by whole cents, matched it by ID
      88 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by whole cents, matched it by hash
      56 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by whole cents, wrote it
    7542 wrong, went on before too: created, the two lines are 8 days apart
     604 wrong, went on before too: matched, the claiming account; its amount changed
     354 wrong, went on before too: matched, the claiming account; its amount changed, a copy left
     152 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer
      52 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer, a copy left
     604 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed
     354 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, a copy left
     152 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer
      52 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer, a copy left
    1056 wrong, went on before too: matched, the two lines are 8 days apart
not known, and only the claiming row's own movement counts: released by the edit: 9671 (1627 in the third account, 792 in the settlement account); wrong, but they went on before too: 16610; newly held: 22443 (5330 could go on)
     526 released: another payment, created, the other account; its amount as it was
     840 released: another payment, created, the other account; its amount as it was, its other account changed
     840 released: another payment, created, the other account; its amount changed
     840 released: another payment, created, the other account; its amount changed, its other account changed
     250 released: another payment, created, the two lines are 8 days apart
      66 released: created as a transfer, against the claiming line; the third account moved by half a cent more, matched it by ID
      66 released: created as a transfer, against the claiming line; the third account moved by whole cents, matched it by ID
      76 released: created as a transfer, against the claiming line; the third account moved by whole cents, matched it by hash
      33 released: created as a transfer, against the claiming line; the third account moved by whole cents, wrote it
     132 released: created as a transfer, the same direction as the claiming line; the third account moved by half a cent more, matched it by ID
     132 released: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, matched it by ID
     132 released: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, matched it by hash
      66 released: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, wrote it
     132 released: created as an expense, against the claiming line; the third account moved by half a cent more, matched it by ID
     132 released: created as an expense, against the claiming line; the third account moved by whole cents, matched it by ID
     132 released: created as an expense, against the claiming line; the third account moved by whole cents, matched it by hash
      66 released: created as an expense, against the claiming line; the third account moved by whole cents, wrote it
     632 released: created as an expense, the other account; its amount as it was
    1008 released: created as an expense, the other account; its amount as it was, its other account changed
    1008 released: created as an expense, the other account; its amount changed
    1008 released: created as an expense, the other account; its amount changed, its other account changed
     132 released: created as an expense, the same direction as the claiming line; the third account moved by half a cent more, matched it by ID
     132 released: created as an expense, the same direction as the claiming line; the third account moved by whole cents, matched it by ID
     132 released: created as an expense, the same direction as the claiming line; the third account moved by whole cents, matched it by hash
      66 released: created as an expense, the same direction as the claiming line; the third account moved by whole cents, wrote it
     300 released: created, the two lines are 8 days apart
     198 released: the entry moved it by another currency
     198 released: the entry moved it by half a cent
     198 released: the entry moved it by one amount
     198 released: the entry moved it by two that cancel out
      60 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by half a cent more, matched it by ID
     216 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by half a cent more, matched it by hash
      60 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by whole cents, matched it by ID
      76 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by whole cents, matched it by hash
      56 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by whole cents, wrote it
     120 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by half a cent more, matched it by ID
     304 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by half a cent more, matched it by hash
     120 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, matched it by ID
      88 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, matched it by hash
      56 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, wrote it
     120 wrong, went on before too: created as an expense, against the claiming line; the third account moved by half a cent more, matched it by ID
     304 wrong, went on before too: created as an expense, against the claiming line; the third account moved by half a cent more, matched it by hash
     120 wrong, went on before too: created as an expense, against the claiming line; the third account moved by whole cents, matched it by ID
      88 wrong, went on before too: created as an expense, against the claiming line; the third account moved by whole cents, matched it by hash
      56 wrong, went on before too: created as an expense, against the claiming line; the third account moved by whole cents, wrote it
     852 wrong, went on before too: created as an expense, the other account; its amount as it was
     636 wrong, went on before too: created as an expense, the other account; its amount as it was, its other account changed, booked as no transfer
     176 wrong, went on before too: created as an expense, the other account; its amount as it was, its other account changed, booked as no transfer, a copy left
     952 wrong, went on before too: created as an expense, the other account; its amount changed
     840 wrong, went on before too: created as an expense, the other account; its amount changed, its other account changed, booked as no transfer
     280 wrong, went on before too: created as an expense, the other account; its amount changed, its other account changed, booked as no transfer, a copy left
     120 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by half a cent more, matched it by ID
     304 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by half a cent more, matched it by hash
     120 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by whole cents, matched it by ID
      88 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by whole cents, matched it by hash
      56 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by whole cents, wrote it
    6962 wrong, went on before too: created, the two lines are 8 days apart
     604 wrong, went on before too: matched, the claiming account; its amount changed
     354 wrong, went on before too: matched, the claiming account; its amount changed, a copy left
     152 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer
      52 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer, a copy left
     604 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed
     354 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, a copy left
     152 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer
      52 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer, a copy left
    1056 wrong, went on before too: matched, the two lines are 8 days apart
a create's postings from the proposed columns, as in the draft of attempt 8: released by the edit: 3279 (231 in the third account, 0 in the settlement account); wrong, but they went on before too: 12768; newly held: 35004 (14049 could go on)
     176 released: another payment, created, the other account; its amount as it was
     280 released: another payment, created, the other account; its amount as it was, its other account changed
     280 released: another payment, created, the other account; its amount changed
     280 released: another payment, created, the other account; its amount changed, its other account changed
      33 released: created as a transfer, against the claiming line; the third account moved by whole cents, wrote it
      66 released: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, wrote it
      66 released: created as an expense, against the claiming line; the third account moved by whole cents, wrote it
     352 released: created as an expense, the other account; its amount as it was
     560 released: created as an expense, the other account; its amount as it was, its other account changed
     560 released: created as an expense, the other account; its amount changed
     560 released: created as an expense, the other account; its amount changed, its other account changed
      66 released: created as an expense, the same direction as the claiming line; the third account moved by whole cents, wrote it
     128 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by half a cent more, matched it by hash
      56 wrong, went on before too: created as a transfer, against the claiming line; the third account moved by whole cents, wrote it
     304 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by half a cent more, matched it by hash
      56 wrong, went on before too: created as a transfer, the same direction as the claiming line; the third account moved by whole cents, wrote it
     128 wrong, went on before too: created as an expense, against the claiming line; the third account moved by half a cent more, matched it by hash
      56 wrong, went on before too: created as an expense, against the claiming line; the third account moved by whole cents, wrote it
     636 wrong, went on before too: created as an expense, the other account; its amount as it was, its other account changed, booked as no transfer
     176 wrong, went on before too: created as an expense, the other account; its amount as it was, its other account changed, booked as no transfer, a copy left
     840 wrong, went on before too: created as an expense, the other account; its amount changed, its other account changed, booked as no transfer
     280 wrong, went on before too: created as an expense, the other account; its amount changed, its other account changed, booked as no transfer, a copy left
     304 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by half a cent more, matched it by hash
      56 wrong, went on before too: created as an expense, the same direction as the claiming line; the third account moved by whole cents, wrote it
    6368 wrong, went on before too: created, the two lines are 8 days apart
     604 wrong, went on before too: matched, the claiming account; its amount changed
     354 wrong, went on before too: matched, the claiming account; its amount changed, a copy left
     152 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer
      52 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer, a copy left
     604 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed
     354 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, a copy left
     152 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer
      52 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer, a copy left
    1056 wrong, went on before too: matched, the two lines are 8 days apart
the draft of attempt 7: released by the edit: 872 (396 in the third account, 0 in the settlement account); wrong, but they went on before too: 15341; newly held: 30426 (12044 could go on)
the claiming row shows a transfer by its postings, as in that draft: released by the edit: 0 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 13572; newly held: 33024 (12873 could go on)
entries with the hash rule out the others, as in that draft: released by the edit: 20 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 14177; newly held: 33399 (13853 could go on)
an account that only `moved_accounts` names is in no transfer screen, as in that draft: released by the edit: 278 (228 in the third account, 0 in the settlement account); wrong, but they went on before too: 13080; newly held: 34295 (13652 could go on)
the draft of attempt 6: released by the edit: 1268 (396 in the third account, 396 in the settlement account); wrong, but they went on before too: 16421; newly held: 25666 (8364 could go on)
only the batch's row can show the transfer, as in that one: released by the edit: 0 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 14652; newly held: 28624 (9553 could go on)
only the claiming row can show it: released by the edit: 0 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 15078; newly held: 32694 (14049 could go on)
without the possible counterparts: released by the edit: 0 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 21158; newly held: 22096 (9531 could go on)
settlement evidence by the sums: released by the edit: 296 (0 in the third account, 296 in the settlement account); wrong, but they went on before too: 12768; newly held: 34676 (13721 could go on)
without the entry as it was booked: released by the edit: 8626 (1044 in the third account, 592 in the settlement account); wrong, but they went on before too: 15078; newly held: 25713 (7068 could go on)
a matched entry only on the day of the claiming line: released by the edit: 1686 (240 in the third account, 192 in the settlement account); wrong, but they went on before too: 14902; newly held: 27673 (8852 could go on)
a matched entry on its own day, if a field had it: released by the edit: 0 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 15078; newly held: 25713 (7068 could go on)
without the entries that may be the lost one: released by the edit: 284 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 20947; newly held: 26433 (13657 could go on)
these only in the claiming line's window: released by the edit: 48 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 13896; newly held: 33716 (13889 could go on)
these not in the transfer screen: released by the edit: 0 (0 in the third account, 0 in the settlement account); wrong, but they went on before too: 13064; newly held: 34508 (13849 could go on)
~~~~

Its text:

~~~~python
"""python3 -I lost.py: W23 over every combination of three small worlds (the model of check.py has to lie beside it).

The first world. One entry of 200.00, booked for the line of one account, whose row is now `unverified`: a transfer to the user's other account, with no
fee, with one of 5.00 or with one of 1.505 (so that the other account moves by a sum that is not in whole cents), or no transfer. The row wrote it on the
day of its line, matched it by its hash (a hand-written one), or matched it by its ID (the other account's row wrote it); a matched one stands on the
line's day or four days later. The user has then edited the entry so that no entry has its identity: the ID removed, moved, reworded, another amount,
another other account, in every combination. Where it had an ID, the user may have left a copy of it as it was, without the ID.

The batch has one more row, up to eight days before or after that line, approved over whatever its screens show, so that only a hard hold can stop it:
a line of the other account (the same amount, 5.00 less for the other bank's fee, or an expense of 50.00 that has nothing to do with it), created as a
transfer or as an expense or matched to the entry or its copy; or a second line of the claiming account, created or matched.

The second world. The entry moves three accounts of the user's: out of the first, into the second and in or out of a third, there by whole cents or not.
The row of the first or of the second account wrote or matched it. The user removes its ID, moves it, or deletes it. The batch has the third account's line.

The third world. The row is that of a fee of 9.90 in one account, and its entry also moved the settlement account or did not: by one amount, by two that
cancel out, by half a cent, or in another currency. The user deletes it, or takes these postings out. The batch has a line of the settlement account.

Each row is tried with the entry as it was and after the edit. A row that waits before and goes on after has been released by the edit, which 0005
forbids. "Not known" is the same where the row has no record of what its entry booked, and "from the proposed columns" where a row that wrote its entry
shows what was proposed, an expense, and not what was written. Beside that, in the first two worlds a row is wrong if it goes on where a line matches the entry or its copy, or where the other side of the
transfer is created although the entry still moves that account, or creates the claiming account's movement a second time.
"""
import contextlib, datetime, io, itertools, pathlib
from collections import Counter
from fractions import Fraction

here = pathlib.Path(__file__).resolve().parent
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile((here / "check.py").read_text(encoding="utf-8").split("\nbase = [opening(")[0], "check.py", "exec"), ns)
Run, net, whole, CK, SV, CASH = ns["Run"], ns["net"], ns["whole"], ns["CK"], ns["SV"], ns["CASH"]
BOTH, BARE, UNBOOKED, NAMELESS, AMOUNTS, ONEDAY, ONESIDED, CLAIMING, NETS, PLAIN, POSTED, COUNTED, FIRST, UNSEEN = (
    ns[k] for k in ("BOTH", "BARE", "UNBOOKED", "NAMELESS", "AMOUNTS", "ONEDAY", "ONESIDED", "CLAIMING", "NETS", "PLAIN", "POSTED", "COUNTED", "FIRST", "UNSEEN"))
FEES, SPENT, INCOME, CLEAR, THIRD = ("Expenses", "Fees"), ("Expenses", "Leisure"), ("Income", "Other"), ("Assets", "Broker", "Clearing"), ("Assets", "Bank", "Joint")
KNOWN = "the day of the matched entry is known"
DARK, COLUMNS = "what the entry booked is not known", "what the entry booked is read from the proposed columns"
NOTHING, SHOWN = ns["NOTHING"], ns["SHOWN"]
V7 = (POSTED, COUNTED, UNSEEN)
RULES = {
    "the text": (),
    "the text, what the entry booked is not known": (DARK,),
    "not known, and written as `[]`, as in the draft of attempt 8": (DARK, NOTHING),
    "not known, and only the claiming row's own movement counts": (DARK, SHOWN),
    "a create's postings from the proposed columns, as in the draft of attempt 8": (COLUMNS,),
    "the draft of attempt 7": V7,
    "the claiming row shows a transfer by its postings, as in that draft": (POSTED,),
    "entries with the hash rule out the others, as in that draft": (COUNTED,),
    "an account that only `moved_accounts` names is in no transfer screen, as in that draft": (UNSEEN,),
    "the draft of attempt 6": (*V7, ONESIDED, NETS),
    "only the batch's row can show the transfer, as in that one": (ONESIDED,),
    "only the claiming row can show it": (CLAIMING,),
    "without the possible counterparts": ("no counterpart of a lost entry waits",),
    "settlement evidence by the sums": (NETS,),
    "without the entry as it was booked": (UNBOOKED,),
    "a matched entry only on the day of the claiming line": (ONEDAY,),
    "a matched entry on its own day, if a field had it": (KNOWN,),
    "without the entries that may be the lost one": ("a lost entry is looked for nowhere",),
    "these only in the claiming line's window": ("a lost entry stays in its line's window",),
    "these not in the transfer screen": (NAMELESS,),
}
day = lambda n: (datetime.date(2026, 7, 15) + datetime.timedelta(n)).isoformat()


def made(ident, n, ps, text=""):
    return {"id": ident or "h:" + repr((n, ps, text)), "fp": "h:" + repr((n, ps, text)), "date": day(n), "ps": tuple(ps)}


def dress(ps):
    return [dict(account=list(whole(a)), amount_cents=c, currency=ns["money"](a)) for a, c in ps]


def row(pid, src, n, cents, ps, match=None):
    return dict(proposal_id=pid, source_account=list(src), date=day(n), amount_cents=cents, currency="EUR", postings=None if match else dress(ps),
                proposed_postings=[] if match else dress(ps), match=match, bound_to_shown=None if match else True, gate=[], trade_line=False, was_applied=False,
                applied_entry=None, shown=dict(settlement=[] if src == CASH else None))


def kept(pid, src, cents, entry):  # the claiming row, with what staging keeps of its entry: the sums in whole cents, and every account it moved
    sums = Counter()
    for a, c in entry:
        sums[a] += c
    return row(pid, src, 0, cents, [(a, int(c)) for a, c in sums.items() if c and c == int(c)]) | {
        "moved_accounts": [list(a) for a in dict.fromkeys(whole(a) for a, c in entry if c)]}


def line(r, status):
    return {k: r[k] for k in ("source_account", "proposal_id", "date", "amount_cents", "currency")} | dict(
        line_key=r["proposal_id"], status=status, matched_entry=None, entry_date=None)


def claim_of(claim, before):
    return [dict(account=list(claim), currency="EUR", entry=before["id"], proposal_id="AB-C", status="unverified", hash=before["fp"])]


def cases():
    HOW = ("wrote it", "matched it by hash", "matched it by ID")
    for (was, fee), claim, how, at in itertools.product((("a transfer", 0), ("a transfer", 500), ("a transfer", Fraction(301, 2)), ("no transfer", 0)), (SV, CK), HOW, (0, 4)):
        if was == "no transfer" and how == "matched it by ID" or how == "wrote it" and at or fee != int(fee) and (claim == CK or how == "wrote it"):
            continue
        there, plain = CK if claim == SV else SV, INCOME if claim == SV else SPENT
        sums = {CK: -20000 - fee, SV: 20000}
        booked = [(claim, sums[claim]), (plain if was == "no transfer" else there, sums[there])] + [(FEES, fee)] * bool(fee)
        pid = {"wrote it": "AB-C", "matched it by hash": None, "matched it by ID": "AB-O"}[how]
        for moved, text, more, other, copied in itertools.product((-20, -9, -4, 0, 4, 9, 20), ("", "x"), (0, 100), (False, True), (False, True)):
            if not (moved or text or more or other) and (pid is None or copied) or copied and pid is None:
                continue  # nothing changed, or its identity is still there, so it is not lost
            now = [(a, c + (0 if a == FEES else more if c > 0 else -more)) for a, c in booked]
            now = [({there: plain, plain: there}.get(a, a) if other else a, c) for a, c in now]
            before, after = made(pid, at, booked), made(None, at + moved, now, text)
            book = [after] + [made(None, at, booked)] * copied
            edit = ("its amount changed" if more else "its amount as it was") + (", its other account changed" if other else "") + (", booked as no transfer" if was == "no transfer" else "") + ", a copy left" * copied
            claiming, claims = kept("AB-C", claim, sums[claim], booked), claim_of(claim, before)
            for gap in (-8, -5, -2, 0, 2, 5, 8):
                batch = [(claim, sums[claim], "created", None)]
                for e, what in zip(book, ("matched", "matched to the copy")):
                    batch += [(a, int(net(e["ps"], a)), what, e) for a in (claim, there) if abs((ns["DAY"](e["date"]) - ns["DAY"](day(gap))).days) <= 5
                              and net(e["ps"], a) and net(e["ps"], a) == int(net(e["ps"], a))]
                if how != "matched it by ID":  # else the other account's row is applied already
                    batch += [(there, int(sums[there]) - less, form, None) for less in (0, 500) for form in ("created as a transfer", "created as an expense")]
                batch += [(there, 5000 if sums[there] > 0 else -5000, "another payment, created", None)]
                for src, cents, form, target in batch:
                    ps = [(src, cents), (claim, -cents)] if form == "created as a transfer" else [(src, cents), (SPENT, -cents)]
                    r = row("AB-R", src, gap, cents, ps, dict(mode="chosen", identity=target["id"], hash=target["fp"]) if target else None)
                    wrong = target is not None or form.startswith("created as") and (net(now, there) != 0 or net(ps, claim) != 0 and net(now, claim) != 0)
                    what = f"{form.split(' as ')[0]}, the two lines are 8 days apart" if abs(gap) == 8 else f"{form}, {'the other' if src == there else 'the claiming'} account; {edit}"
                    yield "a line of the user's two accounts", wrong, what, r, claiming, claims, before, book, target


def three():
    for part, claim, how, at in itertools.product((30000, Fraction(60001, 2), -5000, -Fraction(10001, 2)), (SV, CK), ("wrote it", "matched it by hash", "matched it by ID"), (0, 4)):
        if how == "wrote it" and (at or part != int(part)):
            continue
        sums = {CK: -20000 - int(part), SV: 20000}
        booked = [(CK, sums[CK]), (SV, 20000), (THIRD, part)] + [(FEES, int(part) - part)] * (part != int(part))
        pid = {"wrote it": "AB-C", "matched it by hash": None, "matched it by ID": "AB-O"}[how]
        before, claiming = made(pid, at, booked), kept("AB-C", claim, sums[claim], booked)
        for moved, text, gone in ((0, "x", False), (4, "", False), (9, "", False), (-9, "", False), (0, "", True)) + (((0, "", False),) if pid else ()):
            book = [] if gone else [made(None, at + moved, booked, text)]
            for gap, form in itertools.product(range(-9, 10), ("created as a transfer", "created as an expense")):
                cents = int(part)
                ps = [(THIRD, cents), (CK if form == "created as a transfer" else SPENT, -cents)]
                what = f"{form}, {'the same direction as' if cents * sums[claim] > 0 else 'against'} the claiming line; the third account moved by {'whole cents' if part == cents else 'half a cent more'}, {how}"
                yield "a line of a third account", bool(book), what, row("AB-R", THIRD, gap, cents, ps), claiming, claim_of(claim, before), before, book, None


def settled():
    moves = {"one amount": [(CASH, -30000), (SPENT, 30000)], "two that cancel out": [(CASH, -30000), (CASH, 30000)], "half a cent": [(CASH, Fraction(1, 2)), (SPENT, -Fraction(1, 2))],
             "another currency": [(CASH + ("@GBP",), -30000), (SPENT, 30000)], "nothing": []}
    for (what, more), at, gone, gap, cents in itertools.product(moves.items(), (-5, 0, 3), (True, False), range(-11, 12), (-30000, -990, 700)):
        fee = [(CK, -990), (FEES, 990)]
        before = made(None, at, fee + more)
        r = row("AB-R", CASH, gap, cents, [(CASH, cents), (CLEAR, -cents)]) | {"trade_line": True}
        yield "a line of the settlement account", False, f"the entry moved it by {what}", r, kept("AB-C", CK, -990, fee + more), claim_of(CK, before), before, [] if gone else [made(None, at, fee, "without them")], None


START = [made(None, -900, [(a, 900000), (INCOME, -900000)]) for a in (CK, SV)]


class Known(Run):
    def booked(self, c, o):
        return [e for e in super().booked(c, o) if e["date"] == self.d["day"]]


def told(r, claiming, claims, book, target, rules, booked=None):  # what becomes of the row, approved over whatever its screens show with these entries in the ledger
    r = r | {"match": r["match"] and dict(mode="chosen", identity=target["id"], hash=target["fp"])}
    if DARK in rules:
        claiming = claiming | {"postings": None, "moved_accounts": None}
    if COLUMNS in rules and claims[0]["entry"] == "AB-C":
        own, other = claiming["source_account"], list(SPENT)
        claiming = claiming | {"moved_accounts": [own, other], "postings": [dict(account=a, amount_cents=c, currency="EUR") for a, c in ((own, claiming["amount_cents"]), (other, -claiming["amount_cents"]))]}
    ledger = START + book
    given = dict(rows=[r], other_rows=[{k: claiming[k] for k in ("proposal_id", "source_account", "date", "amount_cents", "currency", "postings", "moved_accounts")} | {"status": "unverified"}],
                 lines=[line(claiming, "unverified"), line(r, "approved")], claims=claims, bookmarks=[], statements=[], coverage=[],
                 clearing_accounts=[dict(account=list(CLEAR), source_account=list(CASH), currency="EUR", state="active")], closing_balances=[], unrelated=[],
                 accounts=[dict(account=list(a), kind="source", order=n, statement_currencies=["EUR"]) for n, a in enumerate((CK, SV, CASH, THIRD))])
    r["shown"] = {"settlement": r["shown"]["settlement"]} | {
        k: [dict(account=list(a), entries=[dict(identity=i, fingerprint=f, count=1) for i, f in v]) for (kind, a), v in Run(given, ledger).screens(r, ledger).items() if kind == k]
        for k in ("exact", "transfer") + ("settlement",) * (r["shown"]["settlement"] is not None)}
    [(_, status, reason)] = (Known if KNOWN in rules else Run)(given | {"day": booked}, ledger, (), rules).rows()
    return status, reason


found, total, HOLD = {name: Counter() for name in RULES}, {}, "the entry is claimed by an unverified row"
for world, wrong, what, r, claiming, claims, before, book, target in itertools.chain(cases(), three(), settled()):
    waited = told(r, claiming, claims, [before], before, ())[1] == HOLD  # as long as the entry is found, every rule here says the same
    sums = total.setdefault(world, Counter())
    sums["cases"] += 1
    sums["waiting before the edit"] += waited
    sums["wrong if the row goes on after it"] += wrong
    for name, rules in RULES.items():
        status, reason = told(r, claiming, claims, book, target, rules, before["date"])
        if status in ("created", "matched"):
            found[name]["released" if waited else "went on before too"] += 1
            found[name][f"released there: {world}"] += waited
            if wrong or waited:
                found[name][("released: " if waited else "wrong, went on before too: ") + what] += 1
        elif reason != HOLD:
            found[name][f"other: {status} {reason}"] += 1
        elif not waited:
            found[name]["newly held, wrong if it went on" if wrong else "newly held, though it could go on"] += 1
for world, sums in total.items():
    print(world + ":", ", ".join(f"{k}: {n}" for k, n in sums.items()))
for name, c in found.items():
    count = lambda start: sum(n for k, n in c.items() if k.startswith(start))
    print(f"{name}: released by the edit: {c['released']} ({c['released there: a line of a third account']} in the third account, {c['released there: a line of the settlement account']} in the settlement account); "
          f"wrong, but they went on before too: {count('wrong, ')}; newly held: {count('newly')} ({c['newly held, though it could go on']} could go on)")
    for k, n in sorted(c.items()):
        if k.startswith("other") or name.startswith(("the text", "not known", "a create's")) and k.startswith(("released: ", "wrong, ")):
            print(f"   {n:5} {k}")
assert not ns["problems"], ns["problems"][:3]
~~~~

## Random histories

`sim.py` is the script in `iteration-v7/build-notes.md`, lines 3117-3672, with these changes:

~~~~diff
--- iteration-v7/sim.py
+++ sim.py
@@ -7,3 +7,4 @@
 by commas, are rules of an earlier round to use instead of the text's, "broker" (Savings is then a settlement account with trades and fees), or
-"only hand", "only copy" and so on, for one kind of spoiling alone.
+"only hand", "only copy" and so on, for one kind of spoiling alone. "gone lines stay" is the draft of attempt 7 read literally: the `line_keys` of an open
+statement still name the lines that left staging with an earlier one. "the first day moves" is attempt 8's reading of `coverage.ranges.from`: the bookmark moves it.
 """
@@ -204,3 +205,3 @@
             other_rows=[dict(proposal_id=r["pid"], source_account=list(r["acc"]), status=r["status"], date=r["date"], amount_cents=r["cents"], currency="EUR",
-                             postings=self.doc(r)["proposed_postings"], settlement_accounts=[]) for r in self.rows.values() if r not in batch and r["status"] != "applied"],
+                             postings=self.doc(r)["proposed_postings"], moved_accounts=[]) for r in self.rows.values() if r not in batch and r["status"] != "applied"],
             lines=[dict(source_account=list(r["acc"]), line_key=r["pid"], proposal_id=r["pid"], date=r["date"], amount_cents=r["cents"], currency="EUR",
@@ -458,4 +459,5 @@
                 if s["acc"] == a:
-                    s["pids"] = [p for p in s["pids"] if p in self.rows]
-                    s["lo"] = max(s["lo"], number(mark["through_date"]) + 1)
+                    self.shared = getattr(self, "shared", 0) + any(p not in self.rows for p in s["pids"])
+                    s["pids"] = [p for p in s["pids"] if p in self.rows or "gone lines stay" in OLD]
+                    s["lo"] = max(s["lo"], number(mark["through_date"]) + 1) if "the first day moves" in OLD else s["lo"]
         return bool(left)
@@ -533,3 +535,3 @@
     runs, errors = int(sys.argv[1]), float(sys.argv[2])
-    bad, stuck, fails, done, passed, why, example = 0, 0, 0, 0, 0, Counter(), {}
+    bad, stuck, fails, done, passed, shared, why, example = 0, 0, 0, 0, 0, 0, Counter(), {}
     for seed in range(runs):
@@ -540,2 +542,3 @@
         passed += getattr(w, "passed", 0)
+        shared += getattr(w, "shared", 0)
         for b in w.bad:
@@ -553,3 +556,3 @@
     print(f"{runs} worlds, mistakes {errors}, rules {list(OLD)}: {done} statements completed; worlds with a wrong completion: {bad}, "
-          f"with a statement that stays open: {stuck}, with a batch rolled back: {fails}; balances on or before a bookmark: {passed}")
+          f"with a statement that stays open: {stuck}, with a batch rolled back: {fails}; balances on or before a bookmark: {passed}; an open statement lost lines to a completed one: {shared}")
     for k, n in why.most_common(20):
~~~~

`python3 -I sim.py 20000 0`:

~~~~text
20000 worlds, mistakes 0.0, rules []: 313201 statements completed; worlds with a wrong completion: 0, with a statement that stays open: 132, with a batch rolled back: 16; balances on or before a bookmark: 0; an open statement lost lines to a completed one: 996
      40 stuck: rejected at admission   (seed 202)
      33 stuck: reconciled_period_changed   (seed 93)
      15 stuck: not evaluated   (seed 2494)
      11 stuck: asserted   (seed 350)
       9 stuck: counterpart_span   (seed 1366)
       9 stuck: candidate   (seed 3678)
       8 stuck: unevidenced   (seed 3011)
       7 stuck: undated_balance   (seed 161)
~~~~

`python3 -I sim.py 20000 0 "the first day moves"`:

~~~~text
20000 worlds, mistakes 0.0, rules ['the first day moves']: 313201 statements completed; worlds with a wrong completion: 0, with a statement that stays open: 132, with a batch rolled back: 16; balances on or before a bookmark: 0; an open statement lost lines to a completed one: 996
      40 stuck: rejected at admission   (seed 202)
      33 stuck: reconciled_period_changed   (seed 93)
      15 stuck: not evaluated   (seed 2494)
      11 stuck: asserted   (seed 350)
       9 stuck: counterpart_span   (seed 1366)
       9 stuck: candidate   (seed 3678)
       8 stuck: unevidenced   (seed 3011)
       7 stuck: undated_balance   (seed 161)
~~~~

`python3 -I sim.py 10000 0.3`:

~~~~text
10000 worlds, mistakes 0.3, rules []: 142196 statements completed; worlds with a wrong completion: 685, with a statement that stays open: 1786, with a batch rolled back: 176; balances on or before a bookmark: 0; an open statement lost lines to a completed one: 780
    2758 WRONG in transit without a line to come   (seed 31)
     783 stuck: reconciled_period_changed   (seed 3)
     493 stuck: not evaluated   (seed 18)
     237 stuck: undated_balance   (seed 138)
      87 stuck: asserted   (seed 34)
      72 stuck: unevidenced   (seed 305)
      35 stuck: rejected at admission   (seed 202)
      32 stuck: counterpart_span   (seed 48)
      32 stuck: candidate   (seed 310)
      15 stuck: failed   (seed 1265)
~~~~

`python3 -I sim.py 10000 0.3 broker`:

~~~~text
10000 worlds, mistakes 0.3, rules ['broker']: 143260 statements completed; worlds with a wrong completion: 674, with a statement that stays open: 1934, with a batch rolled back: 73; balances on or before a bookmark: 0; an open statement lost lines to a completed one: 1095
    2765 WRONG in transit without a line to come   (seed 31)
     674 stuck: reconciled_period_changed   (seed 13)
     555 stuck: not evaluated   (seed 44)
     274 stuck: unevidenced   (seed 29)
     269 stuck: undated_balance   (seed 48)
      61 stuck: settlement_evidence   (seed 9)
      33 stuck: candidate   (seed 214)
      29 stuck: asserted   (seed 508)
      18 stuck: counterpart_span   (seed 529)
      12 stuck: rejected at admission   (seed 449)
       9 stuck: failed   (seed 2039)
~~~~

## The other scripts

Their text is in `iteration-v7/build-notes.md`:

- `two.py` (lines 2558-2722), run again with 30,000 accounts: the output is that of attempt 7
  (lines 2418-2552).
- `moved.py` (lines 2810-2937), run again: the output is that of attempt 7 (lines 2730-2804).
  One name differs in it, as in attempt 8: `moved_accounts=[]` for `settlement_accounts=[]`.
- `quotes.py` (lines 3836-3855), run again:

~~~~text
109 quotations found; 1 not:
   More than the unevidenced postings explain
~~~~

- `reapproved.py` is new, for point 3 of the sign-off list above. Its output:

~~~~text
both fields as step 4 rendered it, an expense (the text): ['created']
both fields from the approved columns, the transfer (attempt 8): ['the entry is claimed by an unverified row']
as rendered, and `moved_accounts` with the accounts of the reapproval added: ['the entry is claimed by an unverified row']
~~~~

  Its text:

~~~~python
"""The batch booked an expense, the user made the entry a transfer to Savings and approved that, then lost it: what does the Savings line do? (the model of check.py)"""
import contextlib, copy, io, pathlib
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(pathlib.Path("build/check.py").read_text(encoding="utf-8").split("\ndef given_of(")[0], "check.py", "exec"), ns)
docs, old, LEDGERS = ns["docs"], ns["old"], ns["LEDGERS"]
[row] = docs["C17", 4]["other_rows"]
checking = {"account": ["Assets", "Bank", "Checking"], "amount_cents": -20000, "currency": "EUR"}


def told(*moved, booked):
    g = copy.deepcopy(docs["C17", 4])
    g["other_rows"][0].update(postings=[checking, {"account": booked, "amount_cents": 20000, "currency": "EUR"}], moved_accounts=[list(a) for a in moved])
    return old("C17", 5, given=g)[0]


CK, SV, EX = ["Assets", "Bank", "Checking"], ["Assets", "Bank", "Savings"], ["Expenses", "Household"]
print("both fields as step 4 rendered it, an expense (the text):", told(CK, EX, booked=EX))
print("both fields from the approved columns, the transfer (attempt 8):", told(CK, SV, booked=SV))
print("as rendered, and `moved_accounts` with the accounts of the reapproval added:", told(CK, EX, SV, booked=EX))
~~~~

- `waits.py`, `where.py`, `differ.py` and `link.py` (lines 2968-3001, 3681-3707, 3718-3744 and
  3861-3894) were not run again. Nothing that they look at has changed.
