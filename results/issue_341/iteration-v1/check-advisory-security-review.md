# Security review (advisory): issue_341, review-file-spec-open-rules

**Untrusted inputs touched:** the review file as handed back (threat model, *Where untrusted input enters*, item 5), entries the user edits in the ledger between review and `decide`, and paperless metadata echoed in the document hint. The patch changes specification text only. No code path changes today, and `decide` still refuses every `u` (`src/autobook/pipeline/decide.py:1013`). The findings are about rules that #127, #38 and D3 will build, and that #344 then freezes. I checked them by reading; there is nothing to run.

`v1` is `docs/design/specs/review-file/v1.md`, `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [human] — **Medium (nearest level; the scale has no exact entry).** `docs/design/specs/review-file/v1.md:929`: the new L4 accepts `u` on the row's **own** entry when an older review is saved after that entry was edited.
  - **Input and who controls it:** the review file and the ledger, both the user's. No attacker is needed.
  - **What goes wrong:** the patch adds "A line holds a possible entry where the loaded ledger holds one with an identity in the line's `entries`". Once the own entry is edited, its old identity resolves to nothing. The line that showed it then holds no possible entry, so `u` on it no longer aborts. L4's first bullet does not catch it either, since that needs the entry to be located. The base refused this ("on every line"), so it is a regression.
  - **Concrete input (match):** E4, U3 is written; the user edits F's narration; U3 is saved with `u` on `9a0b1c.m3c5e7a9b1d24`, F's own line. Base: exit 5. Patch: accepted, with F's identity and fingerprint recorded as unrelated.
  - **Concrete input (create):** U4 is written; the user removes D's `autobook-id`; U4 is saved with `u` on `7d9f1b.e9d1f3b5e7a68`. Same result.
  - **Consequence:** if the user restores the old text or ID, the entry is located again and the judgement covers it. The closing-balance check then no longer counts the row's own entry as a candidate (0005:2050-2056). It subtracts the line as unbooked although the entry is in the ledger. The assertion can then fail a sound batch, or pass over an offsetting error, where it should be deferred. R5 also makes a `-` on that line end no coverage while the row is `unverified` (`v1:1530`), so the user cannot clear the judgement in that state. The hard hold itself stays, so I see no double booking.
  - **Not covered by a case:** C196 tests `u` in U3 on Z's line only, and C195 tests D's line only in a review written after the removal.
  - **Possible fix:** also abort on a line whose recorded `entries` hold the own entry's identity, whether or not it can still be located. R5 already uses that test for `-` (`v1:1530-1536`). Add the two inputs above as cases. A line that shows an entry the ledger no longer holds could be refused in the same way.
  - **Why human:** the brief says `u` aborts *only* on a line with a possible entry, so the fix needs that wording relaxed.

- NEEDS-HUMAN [human] — **Low (specification conflict; the outcome depends on how #38 reads it).** `docs/design/specs/review-file/v1.md:775`: the fixed order lets `decide` load the ledger and the store before it takes the writer lock.
  - **Input and who controls it:** the ledger and staging, changed by a second Autobook run at the wrong moment. No attacker is needed.
  - **What goes wrong:** the text puts loading "after step 1 and before the step that needs it, and v1 fixes no more about its place". The lock is step 2, and the first step that needs the ledger is later, so loading between steps 1 and 2 conforms. The threat model's *What must hold* (*One writer lock*) and 0005 §10.6 (0005:2532-2536) require the lock **before** the ledger is read. Stage 2's rules say "under the writer lock, in the loaded ledger", which does not say when it was loaded.
  - **Concrete input:** `decide` passes step 1 and loads the ledger and claims. Another run then takes the lock, writes an entry or a claim and releases it. `decide` takes the lock and judges G2 and L4 against the old load, so it can record a match on an entry that is now claimed or changed. `apply` checks again before it writes, which is why this is Low.
  - **Possible fix:** one sentence saying that the configuration may load before step 2 (it may be needed to find the lock), but the ledger and the store are read only once the lock is held.
  - **Why human:** the brief asked for this wording.

## Checked, no finding

- **File rule for creates** (`v1:925-930`, recovery R6). An entry read from a file unchanged since step 1 cannot be the entry the operation had yet to write. So accepting `u` on Z in an unchanged `hand.bean` (C195) is sound. The rule stays off for matches (C196) and wherever the evidence's `files` is not held.
- **Identical copies on one line.** Copies share an identity, and one possible copy is enough to refuse the line. An own entry that lost its ID cannot pass behind an unchanged twin.
- **Stored destination** (`v1:1275`, C248). `a` approves the booked postings that the review shows, and another account typed over exits 5. A new proposal cannot be shown while the booked account is validated. This agrees with recovery R5.
- **Order of the checks, exit codes** (`v1:762-777`, C249, C250). Every refusal records nothing. The journal refusal comes before the parse, as 0005 §10.4 asks. The version gate still comes before any decision is recorded, so a stale review is never accepted; only its exit code can differ.
- **Document hint** (`v1:2121-2160`). Still required: no document content, names looked up at writing and not stored, correspondent and tags as echoed text (R11), and nothing in logs, error messages or model requests. The parser reads nothing from the line. The hazard of an overlong line that blocks the whole review stays on record, and the D3 document has to bound it. C329 still checks for leaks.
- **Build-status notes** (questions 58 and 62 to 65). They state the missing lock, journal refusal, version gate and `u` support as not built. I found none that claims a protection the code lacks.
- **Privacy.** The new example data is synthetic.
<!-- pdca:leaf-complete -->
