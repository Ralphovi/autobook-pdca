# Brief — issue 196 / review-file-spec-base-grammar

> The Plan artifact (docs 02 §PLAN). Do reads ONLY this file.
> All line numbers are on `origin/main` at `3e75efa`. `v1.md` is `docs/design/specs/review-file/v1.md`, "ch.5" is `docs/design/architecture/05-building-block-view.md`, "0005" and "0002" are the draft proposals. `review_file.py` and `review_parser.py` are in `src/autobook/pipeline/`.

- **Slug:** review-file-spec-base-grammar
- **Defect:** The review-file specification covers only its "review part" (R1–R6). It hands framing and encoding, the row-ID form, layout and the escaping of echoed text to #32, #194 and this issue (`v1.md:58`). The renderer and the parser have since settled all of it, but it is written down only in ch.5, as a description of what was built (`:1432-1463`, `:1543-1555`). So the two are tested against each other and not against one contract, and #197 cannot make the specification stable.
- **Success criterion:** In the patched tree:
  1. `v1.md` has seven new requirements after R6, with exactly these headings: `### R7. Framing and encoding`, `### R8. Header`, `### R9. Line identity`, `### R10. Columns and layout`, `### R11. Echoed text`, `### R12. Annotation lines`, `### R13. Errors`. So `grep -cE '^### R(7|8|9|10|11|12|13)\. ' v1.md` prints 7.
  2. Every item of *What each requirement states* below is there in RFC 2119 words. Each says what `review-file` writes, what the parser accepts, or both, wherever the two differ. Each requirement ends with an *Observable* paragraph (input, then outcome), as R1–R6 do.
  3. Each statement is either what the code does, or is recorded under *Open questions* as a difference. The differences known at Plan are in *Known differences*; each is recorded where that list says.
  4. *Conformance* has a case for every row of *Cases* below, numbered from **C300**, and the example E7 that *Example E7* describes.
  5. Nothing in `v1.md` hands anything to #196 any more: `grep -cE '#196|i196' v1.md` prints 0. The title, *Motivation*, *Scope*, *Conventions* and *Versioning* fit a specification of the whole file (see *Edits outside the new requirements*).
  6. Ch.5's *Review file* section points to R7–R13 and no longer restates them: `grep -cE '^- \*\*(Row ID|Layout|Comment lines|Echoed text)\b|^\*\*Framing and encoding\*\*' ch.5` prints 0. What ch.5 says there about how the code is built stays.
  7. R1–R6 and their cases keep their meaning. From the PDCA project root, each of these exits 0, with BASE the file before the patch:
     - `python3 -I results/issue_199/check-decision-table.py PATCHED`
     - `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md PATCHED`
     - `python3 -I results/issue_199/check-table-ownership.py --diff BASE PATCHED --own Status=pending`, and the same with `--own Status=unverified`
     - `python3 -I results/issue_198/check-0005-anchors.py PATCHED 0005`
  8. The front matter still says `status: draft` and `stability: unstable`.
  9. `nox -s gate` passes, and every example is visibly synthetic.
- **Falsifiability:** The greps of criteria 1, 5 and 6 are red on the base. Run at Plan they print 0, 2 and 5, where the patch must give 7, 0 and 0. The commands of criterion 7 are guards: run at Plan with the base as both files, all exit 0. C4-verify cannot give a red-to-green, because the patch is `docs/*` only: `engine/scripts/run-verify.sh` reports it UNVERIFIABLE (exit 77) into §6. That is expected. No command can judge criteria 2 and 3. The reviewer checks them against the code, using the `path:line` references given below.
- **Invariant to restore:** One written contract defines every byte-level rule of the review file, and the renderer and the parser each conform to it. Any place where one of them does not is named. Source: ADR-0004 (a specification is the normative contract) and `docs/design/templates/spec.md`, *Requirements* ("precise enough that an independent implementation can conform without reading the reference code").
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** No file in common with #224 (ch.9) or #237 (`handback.py`, its test, ch.6), so no scheduling field is set. Outside this batch, #211 and #215 have bundles that edit `v1.md` and are not accepted yet. Whichever lands later must rebase. This is why the cases start at C300: #211 has reserved C187–C199 and C210–C219, and #215 has C220 onwards.
- **Surfaces:** data
- **Difficulty:** medium
- **Scope:** Write the review file's base grammar, as built, into `v1.md`; reduce ch.5's copy of it to a pointer; name the specification for the whole file in `docs/design/specs/README.md`. / out of scope: any code or test; any new semantics; what R1–R6 decide; the writer part (#129); the hand-back privacy check (0005 §12, #195); making the specification stable (#197); editing 0005, 0002 or AGENTS.md; the tracker.
- **Repro instruction:** On `main`, run the greps of criteria 1, 5 and 6.
- **External dependencies:** none
- **Test file:** none (docs only; the checks are the commands of criteria 1, 5, 6 and 7, and `nox -s gate`)
- **Citations expected:** In `v1.md`, link sections by anchor and never by line number, as it does now. In `build-notes.md`, give for every normative statement the `path:line` in the renderer or parser that does it, and for every case the existing test that covers it, or "no test".
- **Prior-art check (triage cycles):** Searched by path. `v1.md`: #198 (PR #201), #203 (PR #207), #204 (PR #209), #210 (PR #212); none wrote any base grammar. Ch.5's text came with #32 (PR #213) and #194 (PR #225). The repository has no open PR.
- **Disposition hint:** likely-fix

**Which source wins.** Where a proposal and the code differ on something already built, the code governs (`docs/design/architecture/README.md`, introduction). For the hint line, which is not built, the maintainer's decision governs.

## What each requirement states

These are the facts at `3e75efa`. Read the cited code before writing each one. For what a row, a status, a split or a pre-mark *means*, link 0005 §12 and do not restate it.

**R7. Framing and encoding** (`review_parser.py:228-253`, `review_file.py:73-82`, `:631-642`, `:745-749`)
- UTF-8 without a byte order mark. Every line ends with LF, the last one included. CR is refused, so CRLF is too.
- At most 4 MiB (4,194,304 bytes) for the file and 8192 bytes for a line, without its LF.
- No character of Unicode category Cc, Cf, Cs, Zl or Zp anywhere, in descriptions and comments too. That covers NUL, tab, CR and the bidi controls.
- `review-file` cuts a description short with `…` where its line would be longer than 4096 bytes. That leaves the user room to type a longer account. If the file would still be over a limit, it writes nothing, records nothing and exits 2.
- Accounts, IDs, dates and amounts are compared as they are written, with no Unicode normalisation: a homoglyph is another account.

**R8. Header** (`review_parser.py:62`, `:256-260`; `review_file.py:606-616`)
- Line 1 is `# autobook-review <ULID>`: 26 characters of Crockford base32 in upper case, naming the review record. The parser allows trailing spaces after it and nothing else.
- A file whose first line is not that, or whose review is not recorded, is exit 3, not exit 5 (0005 §10.3).
- Line 2, as written, is a comment that names the columns. The parser does not need it.
- Until the version gate (#46) exists, the header carries the review's ID and nothing else, and the review's `version_tuple` is NULL. #46 must treat such a review as stale.

**R9. Line identity** (`review_file.py:702-710`, `:599-603`, `:831-834`; `review_parser.py:65-68`, `:333-383`)
- A row's ID is the last 6 characters of its proposal ID. Where two rows of the review would share them, every row's ID is longer by the same number of characters, as few as tell them apart. Not the first characters: a ULID starts with its time, which the rows of one run share.
- `reviews.row_revisions` maps back: proposal ID to `{"row_id", "revision"}`. The parser looks an ID up exactly as the review showed it. A longer or shorter ending of the same proposal ID is not that row.
- A posting line's ID is `<row>.<n>`, and under a candidate line `<row>.<candidate>.<n>` (R1). `n` is 0, or one to four digits without a leading zero.
- Exit 5: a malformed ID, an unknown ID, an ID that occurs twice, a line whose parent line is missing. Exit 3: a row that staging holds but this review does not, and a row proposed again since the review.

**R10. Columns and layout** (`review_file.py:465-471`, `:535-541`, `:599-628`, `:721`, `:564`; `review_parser.py:295-330`, `:354-359`, `:528-539`)
- The columns, in order: ID, status, date, amount with currency, account, description.
- *Written:* two or more spaces between columns, each padded to its widest value in the file (counted in characters, and at least its name in line 2), amounts right-aligned, no trailing space on a line without a description. Rows by date and then proposal ID; a row's candidate lines by date and then ID.
- *Accepted:* one or more spaces (U+0020 only) between columns, leading and trailing spaces, any order of lines after the header. A blank line and a line whose **first character** is `#` are skipped. A `#` after a space is a malformed ID.
- An amount has `-` where negative and no `+`, no thousands separator, a decimal comma, then the currency. Cents always have two decimals. Exact units (candidate and evidence lines) keep the ledger's decimals. The parser compares the number and the currency as text and accepts no other spelling of either, on the parts of a user's split as well.
- Between the number and the currency *one* space is written and *one or more* are accepted: the parser splits the line at runs of spaces and joins the two with one (`review_parser.py:304`, `:330`, `:357`). The same holds for the space inside `(orphaned match)` (`:328-329`).
- A date is `YYYY-MM-DD`. Accounts are colon-form.
- A posting line has `>` as its status, no date and no description.
- Placeholders of the account column: `(none)`, `(split)` and `(orphaned match)`, the last with the one space a column may hold besides the one in an amount. `(split)` can also stand for a candidate's amount and currency (R1).
- The description is the rest of the line. The parser never reads it.

**R11. Echoed text** (`review_file.py:78-82`, `:451-471`, `:332-337`)
- Echoed text is the row's name (its payee and memo text), a candidate's narration, a rule ID, a queue reason, a gate result, every account and currency, and the correspondent and tags of R12's hint line.
- Each character that R7 forbids is written as U+FFFD, one for one.
- In an **account or a currency**, so is every white-space character, **wherever it is shown**: in the columns, and in comment lines too (the kNN accounts, `:494`; the account and currency of an FX gate result, `:510`; the accounts of a destination-only comment, `:568`). In all other echoed text (name, narration, rule ID, queue reason, gate result) a space stays a space.
- Consequence to state: no echoed text can start a line, a comment, an ID or a status. This answers the abuse case "a memo with a newline and a fake review row" (`.oss-scanner/threat_model.md:652`).
- `review-file` must not pre-mark `a` on a row whose destination, source account, kNN candidate or currency escaping would change, or whose account reads as a placeholder: `a` approves what is shown.
- An account column left as written means the staged account, never the shown text read back.

**R12. Annotation lines** (`review_file.py:486-532`, `:564-570`)
- Each is a comment, `#`, three spaces, then the text. The parser ignores them all and binds to nothing on them.
- Order above a row, each where it applies: method; document hint; queue reason (`queued: <reason>`); fixed trade line; FX gate result (`FX gate: <account> <currency>: <result>`, several joined by `; `); the pause (R4); the held match (R4); and last, directly above the row, either the no-create or the evidence-only comment (R1). A row has at most one of those two.
- A row with a no-create offer has **no** `FX gate:` line. Its gate results stand inside its no-create comment: `out of scope (<account> <currency>: <result>; …): no create`, or `out of scope: no create` where there is none (`:513-515`, `:528-529`).
- Above a candidate line stands at most one comment, directly above it. It holds the number of identical entries, the destination-only note, or both joined by `; ` (`:565-570`; R2).
- R1, R2 and R4 say that the wording of their comments is free. Keep that: R12 fixes their order and place and gives today's wording as an example, not as a MUST.
- Method: `rule <rule ID>`; `knn: <account> .81 | <account> .07`, best first, two decimals without the leading zero; `llm`.
- **Document hint, as decided on the issue (2026-12-13):**
  - It shows the paperless document ID, correspondent, document date and tags, in the form of 0002 §7: `doc 4711 Muster Versand 2026-07-12 [Geschenk]`. A weak match is marked `weak`. R12 requires no more than this list says. What it leaves open is under *Known differences*.
  - It never shows document content: no OCR text, title, notes or custom-field value.
  - The names are looked up when `review-file` renders and are never stored. Staging keeps `doc_id` and `doc_match` only.
  - Correspondent and tag text is echoed text (R11).
  - Until D3 (#41) fills `doc_id`, the line is reserved.
  - Correspondent names and tags may stand in the review file, which is private (ch.8 §8.5, `08-crosscutting-concepts.md:184-191`), but never in staging, a log or an error message (AGENTS.md, *Privacy rules*).

**R13. Errors** (`review_parser.py:96-116`, `:228-253`; `review_file.py:790-810`; `src/autobook/cli.py`)
- The parse stops at the first error. Nothing is recorded, on any refusal.
- Exit 5 for a file that does not parse, exit 3 for a review that is not current (R8, R9). Exit 2 where `review-file` cannot write the review. Exit 1, with nothing written or recorded, where no row is pending (ch.5 `:1390-1398`). The codes are 0005 §4.3's: link it, do not restate its table.
- The message gives the line number and a fixed reason. For a row the file does not list, it gives the row's ID instead.
- Standard error must not quote the file: no memo, name, account, amount, description, correspondent or tag. It may give a line number, a row ID, a fixed reason and a limit. `review-file` may name a row it cannot show by its proposal ID, where it has a valid one.

## Known differences

- **#231 (open bug), under *Open questions*.** `review_file.py:631-642` also adds `…` to a posting line that is over 4096 bytes, though it has no description. The parser then refuses the unchanged file. R7 must say that only a description is cut. Record the renderer's behaviour as a known difference that #231 fixes.
- **The hint line, in R12 itself.** Today's renderer takes only numbers and writes `doc <id>` (`review_file.py:222-223`, `:500-504`; `tests/test_review_file.py:901`), and ch.5 says so (`:1451-1452`). R12 states the decision and says that D3 (#41) brings the renderer to it. The maintainer decided that this needs no open question.
- **Details of the hint line that neither the decision nor 0002 §7 fixes, under *Open questions* as *not decided*:** where `weak` stands; how several tags are separated and ordered; what is written for a part that paperless does not have; and whether the count the renderer can write today, `doc candidates: <n>` (`review_file.py:501-502`), stays, since the decision does not list it. State each as a question that D3 (#41) must have answered before it builds the line. Choose no answer, and write no MUST or SHOULD about it in R12.
- **Looking the names up, under *Open questions*.** Today `review-file` reads staging only: no configuration and no network (ch.5 `:1428-1430`, `:2249`, `:2428`). The decision has it ask paperless for the names while it renders, which 0002 §7 and ch.8 §8.5 also expect. No source says what it writes when paperless cannot be reached or the document is gone. Record that as *not decided* too, with no answer chosen.
- **0002 §7's example, in one sentence in R12.** It puts the rule and the document on one comment line, joined by `|`, and shows an amount without its currency. The renderer writes one comment per line. R12 follows the renderer.
- **White space in echoed text, in R11 itself.** Ch.5 (`:1460-1461`) says only "white space in a column before the description", which is narrower than the code. R11 states what the code does, and ch.5's sentence goes away with the pointer, so no open question is needed. Mention it in `build-notes.md`.
- If you find another place where the code and ch.5 disagree, state what the code does and record it under *Open questions*. Do not choose silently.

## Cases (from C300)

One case or more for each; group small ones in one row, as the existing table does.

| For | Input | Outcome |
|---|---|---|
| R7 | a BOM; CRLF; a tab; a NUL; a bidi control; invalid UTF-8; no final LF; a line over 8192 bytes; a file over 4 MiB | exit 5 with the line number, nothing recorded |
| R7 | a name of 9000 characters | the description is cut with `…`, and the unchanged file is accepted |
| R7 | a queue whose file would be over 4 MiB | `review-file` exits 2, writes and records nothing |
| R8 | no header; a header that names no recorded review | exit 3 |
| R8 | what `review-file` writes above the first row | line 1 is the header with the review's ID, line 2 the comment that names the columns |
| R9 | rows reordered; two rows sharing their last 6 characters | the same decisions; every ID of that review is longer |
| R9 | a malformed ID; an unknown ID; an ID twice; `.01` as a posting number; a posting line without its row | exit 5 |
| R9 | a row pasted from another review; a row proposed again since | exit 3 |
| R10 | what `review-file` writes for rows with amounts, accounts and dates of different widths and order, two of them on one date, one without a description | columns padded, amounts right-aligned, rows by date and then proposal ID, no trailing space |
| R10 | what `review-file` writes for a row with several candidate lines | by date and then ID |
| R10 | columns pulled together to one space; several spaces between an amount and its currency, and inside `(orphaned match)`; a blank line; an added `#` line | accepted, the same decisions |
| R10 | a no-break space between columns; `-42.90` or `+42,90` for the amount | exit 5 |
| R11 | a memo with a line break and a forged row marked `a` | one row on one line; the forged row does not exist |
| R11 | an account typed with a homoglyph and marked `a` | exit 5: no such account |
| R11 | an account that holds a space and a bidi control, as the destination and as a kNN candidate; a name with two spaces in a row | U+FFFD for both characters, in the column and in the `knn:` comment; the name keeps its spaces |
| R11 | that account on a row that passes every gate | `?`, not `a` |
| R12 | what `review-file` writes above a row with a method, a queue reason, an FX gate result and a pause; the same row with a no-create offer | the comments in R12's order; with the no-create offer no `FX gate:` line, the result in the last comment |
| R12 | what `review-file` writes above a destination-only candidate line that stands for two identical entries | one comment with both notes |
| R12 | what `review-file` writes for a row with one linked document (one tag, not weak) | the decided form. The case says that it applies from D3 (#41) on |
| R12 | every comment line but the header deleted; the hint line changed | accepted, the same decisions |
| R13 | any refusal above | standard error holds no text of the file |

`tests/test_decide.py:1383-1446` covers most of R7, R9 and R11, `:1593-1667` the forged row, the long name and the oversized queue. A case without a test is not a reason to leave it out: list those in `build-notes.md` as a follow-up.

**Example E7.** One review file as `review-file` writes it, with a sentence on what each row shows. Make it with `review_file.write_review_file` from synthetic rows, paste the output unchanged, and put the script in `build-notes.md`. It holds:
- the header and the column comment;
- a row a rule decides, pre-marked `a`, under its `rule` comment;
- a row with a `knn:` comment that names two accounts;
- a row with `(split)` and its three posting lines;
- a queued row with `(none)` under its `queued:` comment;
- amounts of different widths, one of them positive.

E7 gives the full proposal ID of each row, so that a reader can check R9. It shows no candidate line (E1–E3 do) and no document hint (its form is not built). `GOLDEN` in `tests/test_review_file.py:106-125` is a peer for the content, but its IDs are not random-looking, so do not copy it.

## Edits outside the new requirements

- **Title and front matter of `v1.md`:** drop "review part" from the title. Keep `tracking-issue: 126` and the file name.
- ***Motivation* (`v1.md:18-26`):** it presents the document only as what 0005 §18.1 leaves to the review part. Add that proposal 0005 fixes the format and its principles but not the byte-level rules (framing, row-ID form, layout, escaping), which #32 and #194 settled as built and which R7–R13 now define. Do not name #196 there (criterion 5).
- ***Scope*:** it now covers the base grammar (R7–R13) and the review part (R1–R6). Remove the rows of the "does not define" table that R7–R13 now define: framing and row-ID form (`:58`), and the hint row (`:57`). Keep the rows that point to 0005 for semantics, and shorten those that R8–R10 define in part (the row format, the header).
- ***Conventions*, the note on row IDs (`:149-150`):** it says the examples' IDs are illustrative "(see *Scope*)", which no longer explains anything. Say instead that E1–E6 use short lower-case IDs for readability, which are not of R9's form, and that E7 uses real ones. Do not rewrite E1–E6 or their cases.
- ***Open questions*, question 5:** it gives as its reason that v1 does not define the escaping of echoed text. R11 now does. Keep the choice (a candidate's description is not compared) and correct the reason: the user may edit it, and it may have been cut.
- ***Versioning*:** add the base grammar to what needs a new version once stable.
- ***Conformance*:** say that the new cases belong to #32 and #194 as the others do.
- **New open questions** take the next numbers after the last one. Do not renumber any. The section opens with "Choices no source fixes, **chosen for v1, to confirm**", which does not fit #231 or the undecided points, so put these after the list under a lead-in of their own ("Not decided, or not yet as specified").
- **Ch.5, `:1432-1463` and `:1543-1555`:** replace with a pointer to R7–R13. Keep the `reviews.gate_results` bullet (`:1464-1466`), which is about staging, and keep the code names a reader needs (`MAX_FILE_BYTES` and `MAX_LINE_BYTES` in `review_file.py`, read by the parser). Two other places lean on the removed text and must still make sense: `:1463` refers to *Framing and encoding*, "below", and `:1775` says of the candidate file that "the framing limits are the review file's". Do not touch the bullet on `pipeline/handback.py`. The threat model restates the framing limits and the escaping as security properties (`.oss-scanner/threat_model.md:556-580`). It agrees with R7 and R11 today: leave it, and check that R7 and R11 do not contradict it.
- **`docs/design/specs/README.md`:** the link text becomes "Review file". The status stays `draft`.

## Plan review (2026-12-23)

Plan-review response: all six findings were checked against `3e75efa`, hold, and are worked in above.

- R12 has the no-create and candidate comments and the full order. R11 has the white-space rule for accounts and currencies in comments. R10 has the accepted spaces inside an amount.
- The suggested answers on the hint line are withdrawn. They are recorded as undecided, with no requirement attached.
- The writer's side has cases, E7 is described, and *Motivation* is on the list of edits.
- The scripts of criterion 7 were also run on a copy of `v1.md` with a `### R7` heading, an E7 and a C300 row added: all exit 0, so these additions do not trip them.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the reproduced documentation red→green and direct parity checks suffice, or obtain the criterion 7 validator results. The docs-only pytest oracle exited 77 and the instance validators have no Check logs. `brief.md:15`, `gate-logs/C4-verify.log:10`.; C5 Causal adequacy — Correct the contract for edited split amounts, kNN annotation order, and refusal precedence so independent implementations agree with the reference behavior. `docs/design/specs/review-file/v1.md:1498`, `docs/design/specs/review-file/v1.md:1516`, `docs/design/specs/review-file/v1.md:1578`.; `docs/design/specs/review-file/v1.md:1498-1500` (R11) says the parser MUST take an account column left as written, "on a row line or a posting line of a split", to mean the staged account, "never the shown text read back". **The code does not do this once the user changes an amount of a proposed split.** `_destinations` then goes to `_written_split` (`src/autobook/pipeline/review_parser.py:492-495`), which reads every part's account with `_parsed(posting.account)` (`:564`) and never uses `_typed` (`:445-459`).; `docs/design/specs/review-file/v1.md:1500-1501` (R11) says the parser MUST abort on a typed-over account the ledger does not have, and gives `(none)` as the only other value. `(split)` typed over an ordinary row's account is also legal: it starts a split the user writes (`review_parser.py:483`, `:495`; 0005 §12, *A split the user writes*). Reproduced: `(split)` typed over `Ausgaben:Rest`, with `.0`, `.1` and `.2` added, is accepted as a create. An independent parser built from R11 alone would refuse that file. Name `(split)` beside `(none)` and link 0005 §12.; **Low** (specification wording; no code leaks today), `docs/design/specs/review-file/v1.md:1564-1566`. Input: correspondent names and tags, written by document authors or by paperless's model. R12 says they "MUST NOT reach staging, a log or an error message" and leaves out the **model backend**. `AGENTS.md:615-616` says they "never reach staging, logs or a model backend", and the threat model's "Nothing personal leaves the machine" says the same. An implementation that follows only this specification could read them back from the review file or the renderer and send them to a backend without breaking R12. The brief's wording ("never in staging, a log or an error message") has the same gap. Fix: add "or a model backend" (a shared pack and a fixture could be named too).; **Low** (availability; reachable only once D3 builds the hint line), `docs/design/specs/review-file/v1.md:1330` and `:1336-1337`, with the hint line at `:1544`. Input: the number and length of a linked document's tags and the correspondent name, set by a document author or a model. R7 forbids cutting any `#` comment line, R12 puts no bound on the hint line, and a line over 8192 bytes makes `review-file` write nothing and exit 2. Example: one synthetic pending row whose document has 100 tags of 100 characters each blocks the review of **every** pending row. None of open questions 38–42 covers the length. Fix: add it as one more "Not decided" question for D3, without choosing an answer.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain the criterion 7 results on the patched tree or decide whether the direct comparisons cover their purpose. The counts turned green at 7, 0, and 0. This bundle lacks the specified instance validators, pin input, and their patched-tree logs. `brief.md:15`, `gate-logs/C4-verify.log:10`; C5 Causal adequacy — Correct R7, R11, and R13 so independent implementations agree on the 4096-byte fitting target, refuse a typed-over source account even at `?`, and account for partial stdout writes after a review commits. `docs/design/specs/review-file/v1.md:1344`, `docs/design/specs/review-file/v1.md:1556`, `docs/design/specs/review-file/v1.md:1669`; `docs/design/specs/review-file/v1.md:1556-1570` (R11, *Typing over an account*) allows an input the parser refuses. The list says "an account the loaded ledger has" is legal "whatever the row's status". It leaves only what "a row marked `a` may book to" to 0005 §12. **Failing case:** E7 with `Aktiva:Bank:Girokonto`, the row's own source account, typed over the account of `KHPV4Y`. At each of `a`, `?`, `s` and `x` the parser exits 5, "the destination is the source account" (`src/autobook/pipeline/review_parser.py:501-502`, `:467-468`). The same happens on `8CX8NP.1` with its row at `?` (`:598-599`). A split the user writes with a part under Equity also exits 5 at `?` (`:568-569`). A parser built from R11 accepts all of these at `?`, `s` and `x`. 0005 §12 (*Strict parser*) does not limit the source-account refusal to `a` either. This is the paragraph iteration 1 was sent back for, and its list is still incomplete. No case in C300 to C333 covers it. Fix: state both exclusions for every status, note that a source account *proposed* and left alone on an unapproved row refuses nothing, and add a case.; `docs/design/specs/review-file/v1.md:1552-1554` (R11) and `:2787-2795` (question 38) make a safety claim that is false as written. They say a part whose account escaping changed "names no account of the ledger, and the file aborts", and that "it never books to another account". **Failing case:** C324's split, where the chart holds both `Ausgaben:Versicherung:Haft<U+200B>pflicht` (staged) and `Ausgaben:Versicherung:Haft<U+FFFD>pflicht`. With `a`, `.1` at `100,00 EUR`, `.2` at `1089,00 EUR` and the accounts left alone, the parser returns a `create` to the U+FFFD account, not the staged one, and does not abort (`src/autobook/pipeline/review_parser.py:564-571`). The case is contrived, and I did not check that Beancount loads such a name; `CoaAccount` accepts it. The claim matters because question 38 uses it to call the open difference harmless. Fix the wording only: the file aborts *unless* the ledger has an account spelled exactly as shown, in which case that account is taken.; `docs/design/specs/review-file/v1.md:1415-1424` (R9, *What aborts*) and `:1500` (R10) never say that a posting line under a row that is not split aborts. **Failing case:** E7 with only `KHPV4Y.0 > -42,90 EUR Aktiva:Bank:Girokonto` added and `Ausgaben:Lebensmittel` left in the row's account column. The ID is well formed and unique, and its parent is present, so no abort rule in R9 or R10 applies. The parser exits 5, "a posting line on a row that has none" (`src/autobook/pipeline/review_parser.py:484-486`). 0005 §12 does not settle it: it says the user may write a split "by writing its posting lines under it", which can be read as needing no `(split)`. Fix: add the rule to R9 or R11, and a case.; `docs/design/specs/review-file/v1.md:2393` (C320) has a variant that cannot be built as a homoglyph. It asks for `Ausgaben:Lebensmittel` "with a Greek omicron … in place of a Latin one", but that name contains no `o`. The Cyrillic variant works and exits 5 at all four statuses. Fix: use an account of E7 that has an `o`, such as `Ausgaben:Versicherung:Haftpflicht` on `8CX8NP.1`, or drop the omicron. Low severity.; **Low** (reachable only if the user's own ledger holds an odd account name), `docs/design/specs/review-file/v1.md:2791-2792` (open question 38; the same reasoning is at `:1552-1553`). The text says that reading an escaped account as text in a user-written split "never books to another account". That holds only if no ledger account is literally spelled like the escaped form. U+FFFD is category So, so R7 does not bar it, and `_written_split` reads the shown text as the account (`src/autobook/pipeline/review_parser.py:564-565`). Reproduced with `_destinations` and a synthetic chart holding both `Ausgaben:Zeta<U+200B>Markt` (the staged part) and `Ausgaben:Zeta<U+FFFD>Markt`: after changing only the two part amounts and leaving the accounts as written, the split books to the U+FFFD account and not the staged one. The booked account is the one the file showed, so this is not a memo-driven attack. Whether a real Beancount load accepts such a name is unconfirmed, because `beancount` is not installed for this interpreter. The behaviour is the code's and predates this patch; only the unconditional sentence is new. Fix: qualify open question 38 and R11, so that they say the file aborts only where the ledger has no account spelled as shown; otherwise the part books to that shown account, not the staged one.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the reproduced documentation red→green and direct parity checks satisfy criterion 7, or obtain its patched-tree validator results. The four instance scripts, pin input, and their outputs were unavailable. The pytest oracle exited 77 as expected for this documentation patch. `brief.md:15`, `gate-logs/C4-verify.log:10`; C5 Causal adequacy — Make the contract preserve accepted one-part rule proposals and report exit 3 when a longer, unrecognized suffix also identifies an unlisted proposal. Independent parsers could otherwise reject an unchanged review or report the wrong exit code. `docs/design/specs/review-file/v1.md:1517`, `docs/design/specs/review-file/v1.md:1433`; `docs/design/specs/review-file/v1.md:1596-1598` (R11, *A proposed account left alone*) contradicts `:1587-1589` in the same requirement. The first says without exception that a proposed account the user did not type "is not refused at `?`, `s` or `x`, not even where it is the row's source account or the ledger no longer has it". The second says every part of a split the user writes is held to the account rule, "one left as written included", "whatever the row's status".; `docs/design/specs/review-file/v1.md:1557-1561` (R11, *Reading an account back*) is false for a destination that reads `(split)`, and *Open questions* does not record the difference. The text says an account column left as written on the line of a row that is not split MUST mean the staged account.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 4 — carry-forward (from the previous attempt)
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: success, took a second
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 5 — carry-forward (from the previous attempt)
- Sign-off rationale: Sign-off rejected for one security item and three small spec-text gaps. Keep everything else as it is (R7–R13, C300–C346, E7 and the ch.5 pointer all checked out; the criterion-7 validators all exit 0). 1. C345 (security, High): do NOT make it a conformance requirement that a deleted account column lets the description's first word (counterparty text) become the booked account. Drop the third clause of C345 (the `Ausgaben:Haushalt 4711` → "accepted: a create to `Ausgaben:Haushalt`"), or mark it explicitly non-normative / pending open question 42, so a later parser fix does not break conformance. Also qualify R10's "nothing in it changes a decision" so it points to that exception. Keep open question 42. 2. R11 and R13: state that the current-chart checks for a create skip a row already `applied` (a re-approval is a no-op the parser accepts; `review_parser.py` `_decision`: `kind == "create" and row.status != "applied"`). Carry the exception into R13's check order. 3. Label E7 and the writer-only cases (incl. the FX and no-create variants in C326) as fixtures for the writer called directly. The staging adapter cannot produce E7's pre-marks and kNN scores. 4. R10 split on an FX-ground row with offer `full`: add an open question saying the code accepts a split the user writes there, and that it is undecided whether 0005 §12's "FX-gated row" covers it. Add that row to C342. Do not choose an answer. No other changes; docs only; spec stays draft/unstable.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Sign-off rejected for one security item and three small spec-text gaps. Keep everything else as it is (R7–R13, C300–C346, E7 and the ch.5 pointer all checked out; the criterion-7 validators all exit 0).
  1. C345 (security, High): do NOT make it a conformance requirement that a deleted account column lets the description's first word (counterparty text) become the booked account. Drop the third clause of C345 (the `Ausgaben:Haushalt 4711` → "accepted: a create to `Ausgaben:Haushalt`"), or mark it explicitly non-normative / pending open question 42, so a later parser fix does not break conformance. Also qualify R10's "nothing in it changes a decision" so it points to that exception. Keep open question 42.
  2. R11 and R13: state that the current-chart checks for a create skip a row already `applied` (a re-approval is a no-op the parser accepts; `review_parser.py` `_decision`: `kind == "create" and row.status != "applied"`). Carry the exception into R13's check order.
  3. Label E7 and the writer-only cases (incl. the FX and no-create variants in C326) as fixtures for the writer called directly. The staging adapter cannot produce E7's pre-marks and kNN scores.
  4. R10 split on an FX-ground row with offer `full`: add an open question saying the code accepts a split the user writes there, and that it is undecided whether 0005 §12's "FX-gated row" covers it. Add that row to C342. Do not choose an answer.
  No other changes; docs only; spec stays draft/unstable.
- Full previous attempt preserved in `iteration-v5/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
