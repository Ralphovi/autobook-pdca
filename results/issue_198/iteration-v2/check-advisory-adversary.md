# Adversarial review: issue 198 (review-file spec v1, review part)

This patch only touches docs, so no test can go red and then green. I attacked the gate evidence, the brief's criteria and the internal consistency of `docs/design/specs/review-file/v1.md`. Every cited line is in `$PDCA_TARGET`.

## The evidence

- **The C4-ci red comes from the environment, not from the patch.** I reproduced it both ways.
  - In both frozen attempts, the only broken links are the two that point *to* the untracked `specs/` files (`gate-logs/C4-ci.log:125-127`, `:254-256`). Every other session passed (`:131-137`).
  - I made a scratch copy of the target, ran `git add -N docs/design/specs`, and then ran `python3 -I .github/docs-check/docs_links.py`. It reported `176 relative links in 44 Markdown files, 0 broken`. Without the new files the count is 42, so `v1.md` and `specs/README.md` were both scanned. `lint_docs.py` reported OK.
  - Criterion (6) still needs a human, because the gate itself never scanned `v1.md`.
- **The criterion (8) checks pass.**
  - No `0005…:NNN` line citation appears in the three touched files.
  - All 11 fragments into 0005 resolve to GitHub heading slugs on this tree, and so do the 2 fragments into AGENTS.md (`v1.md:872-884`). I used my own slug script; the bundle's `check-0005-anchors.py` is not available here.
  - The target's 0005 already has the cross-references the carry-forward cites (`0005:3372`), so this looks like the folded tree. Someone should still confirm that #186 is folded.
- **The ID and money checks pass.**
  - Every candidate ID has 12 hex digits, and every JSON identity and fingerprint has 64.
  - The ULIDs use Crockford's alphabet and have 26 characters.
  - The JSON holds no float. Units are a string (`v1.md:367-371`, C76).
- NEEDS-HUMAN [human] — **C4-ci (`gate-logs/C4-ci.log:125-129`) and C4-verify (`gate-logs/C4-verify.log:10`, exit 77) can't sign off this patch.** C4-ci never ran with the new files tracked, and C4-verify cannot run on a docs-only patch. My scratch rerun shows 0 broken links in 44 files, but that is advisory, not a gate. The human accepts criterion (6) on this evidence or on a harness rerun with the files tracked.

## The fix: inputs that break it

- NEEDS-HUMAN [impl] — **R2 and R5 contradict each other on an entry that is both destination-only and settlement evidence.**
  - R2 (`v1.md:339-348`) says that `u` on a destination-only line "MUST abort, because it is not a candidate of this line in the closing-balance check".
  - R5 (`v1.md:475-477`) makes `u` legal on any line whose entry is in the row's settlement evidence.
  - The settlement screen holds *every* entry that moves the settlement account in the window (`0005:3200-3207`), and that evidence defers the assertion (`0005:3362-3368`). So R2's stated reason is false for such an entry.
  - **Concrete case.** Take E2's row `6f2e88` (`Aktiva:Broker:Verrechnung` → `Aktiva:Bank:Girokonto`, −200,00 EUR, offer `full`). Its window holds a hand-booked entry: `Verrechnung −203,00 EUR`, `Girokonto +200,00 EUR`, `Ausgaben:Gebuehren +3,00 EUR`.
    - The exact search of the source misses it, because −203 ≠ −200.
    - The destination search finds it, so R2 makes it a destination-only line.
    - The settlement screen holds it, so it defers Verrechnung's EUR closing balance.
  - With `?` on the row and `u` on that line, R2 gives exit 5 and R5 records it under `unrelated`.
  - The amount column also has two readings. R1 `:191-192` says the searched account of a destination-only line is the destination account, which gives `200,00 EUR`. R1 `:202-209` says a line the settlement screen holds shows its movement in the settlement account, which gives `-203,00 EUR`. So #32 and #194 can disagree on the read-only compare (`:247-251`).
  - It is also undetermined which searched account the `unrelated` entry is stored under (`:511-514`).
  - R2's tie-break at `:350-352` only covers the exact search together with the destination search. No case covers this overlap: C20, C21 and C80 use separate lines.
  - **Fix:** add a precedence rule (settlement-screen membership decides both the `u` legality and the amount column, or the other way round), plus one case.
- NEEDS-HUMAN [impl] — **E3 does not say whether the source accounts are single-currency, yet C49 checks the offer that `review-file` derives from that.**
  - C49 (`v1.md:755`) requires `review-file` to record `no_create` for `77b3c5`.
  - E3's prose (`v1.md:663-670`) states that offer outright, but never says that `77b3c5`'s source account is single-currency. Under *Conventions* (`:105-107`), that fact alone decides between `no_create` and `no_create_multi`.
  - E5 does state it for its rows (`:690-701`).
  - A test written from E3 alone cannot derive the expected output. **Fix:** name `77b3c5`'s source account in E3 and say it is single-currency.
- NEEDS-HUMAN [human] — **A file that `review-file` itself wrote aborts after the most natural edit.**
  - R5 `:520-523` says `review-file` writes `u` on a line that a judgement in force covers.
  - R5 `:492-493` says `a` with `u` aborts outside R1's automatic-match case. R1 `:259-260` likewise bars `m` while any `u` stands under the row.
  - **Case:** a `full` row whose settlement-evidence line was judged unrelated in an earlier review is shown again with `u` already written. The user types `a`, and the parse exits 5 until they clear the `u` they never typed. The same happens to `m` on a no-create row whose other exact candidate already holds a judgement.
  - The rule is consistent and fails loudly, so it is not a correctness defect. Still, no case pins it, and a create ends the deferral anyway (`0005:3369-3371`). Whether the redundant `u` should abort or be ignored is a UX choice for the human.

## The verdict

- I attacked the parts the carry-forward asked to fix, and could not refute them:
  - R1's offer table now gives a rule-excluded or FX-held row with deferring evidence a no-create offer (`v1.md:129-145`, R6 `:542-547`, C77/C78);
  - `x` or `s` with `u` on a `full` row is pinned (`:486-493`, C80);
  - the `(split)` amount-column form has an inline example and a compare rule (`:215-233`, C73/C81).
- I also checked every case that brief criterion (4) requires, and all are in the table:
  - point 1: C56, C57, C58;
  - point 2: C67;
  - point 3: C69;
  - point 4: C70, C71, C72;
  - kept from v3: C4, C5, C10, C11, C16–C19, C40, C49, C63, C65, C74.
- In the README, criterion (2) holds:
  - the paragraph drops "no specification yet" and the old ordinals;
  - it still defers the ledger format to the writer;
  - it links both the index and the spec (`docs/design/README.md:23-31`).
- One claim the reviewer would rationalise: that settled point 4 plus the R2 text cover every display case. They do not; see the R2/R5 overlap above.

<!-- pdca:leaf-complete -->
