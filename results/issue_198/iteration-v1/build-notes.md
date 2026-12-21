# Build notes — #198, review-file spec (review part, child A)

Base: the lane worktree at `eb0a431` (`67232fc` + #186 folded). Source pins below are
`67232fc:path:line`. `patch.diff` touches three files:

- `docs/design/specs/review-file/v1.md` (new)
- `docs/design/specs/README.md` (new)
- `docs/design/README.md:23-31` (replaces `67232fc:docs/design/README.md:23-28`)

No test file, as the brief says (docs only; C4-verify will report UNVERIFIABLE).

## Please decide at sign-off

1. **E3 `3e4f5a`'s new history** (`v1.md:635-639`): rejected under the offer `full`,
   FX-held only later. Is that possible? The gate re-runs under the configuration in force,
   so I believe so.
2. **Stored shape for other-currency evidence** (`v1.md:400-407`, open question 13), as
   settled point 4 derives it.
3. **One thing I added beyond point 4:** a *line* amount that is not whole cents is stored as
   `units`. Before point 4 a line amount was always in the row's currency; now it can be the
   "one other currency", which may be a commodity (`0.125 ACME`). Without this the record
   would have to round or use a float. v3 already did this for postings
   (`v3:309-311`). One sentence at `v1.md:405-407`; strike it if you disagree.
4. **Offer name** `no_create_multi` (my choice; open question 15). I chose a second offer
   value over a boolean member because the brief lists the offer table and R3's `offer`
   member as the passages to amend.
5. **Orphan rules are absent until #199.** The brief says the `orphan` value's decision rules
   point to R4, and its A-side "Kept from v3" list no longer has "orphaned `a`/`s`/`u`
   aborts". So v3's *Orphaned rows* paragraph (`v3:138-145`) became a pointer, and C13/C14
   go to #199. #199 must take that paragraph from v3, or it is lost. R2, R5 and *Open
   questions* still mention the consequences, as v3 did.
6. **v3 question 16** (does `review-file` write `m` again?) is kept as open question 12 with
   "the next revision takes it". The parent brief's point 5 already decides it, but that
   point is child B's. R1's status column (`v1.md:180`) therefore still says `-` or `u`;
   #199 has to change it.

I found no new conflict between the brief and a source.

## Amendments to v3 (`v3:<line>` → `v1.md:<line>`)

Starting point was a byte copy of `sources/v1-draft-iteration-v3.md`, then edits only.

Planned by the brief:

| v3 | v1.md | What |
|---|---|---|
| 95-96, 101 | 104-107, 112-113 | Point 1: offer enumeration gains `no_create_multi`; `orphan` points to R4; parser never derives the offer from the file |
| (after 91) | 98-100 | Point 1: defines multi-currency / single-currency source account |
| 124-127 | 136-139 | Point 1: R1 offer table, no-create rows split |
| 132 | 144 | Point 1: comment line required for both no-create offers |
| 360 | 394 | Point 1: R3 `offer` member |
| 508 | 461-463 | Point 1: "`?`, or `s` or `x` where R6 allows them" |
| 572-577 | 513-529 | Point 1: R6 no-create paragraph; the one-sentence §1 / §18.1 reading is at 526-529. Evidence: `0005:137-139`, `0005:3257` |
| 593-594 | 545-547 | Point 1: R6 observable (the `unverified` half removed) |
| 178, 185-191 | 182, 189-214 | Point 4: amount rules for settlement evidence in another currency. Evidence: `0005:3085-3095` |
| 361 | 395, 400-407 | Point 4: R3 line amount. Moved into its own paragraph so the table cell stays readable |
| 679-682 | 636-639 | Point 1 + E3: backstory only. File lines and C40-C43 unchanged |
| 610-611 | 564-565 | Parser tests owned by #194 |
| 24-25 | 24-26 | Motivation also names #194 as the parser (same reason) |
| 166-170, 898 | 173-174, (gone) | `identity.py` link and clause dropped; "so for every entry the ID is the one §8.2 gives" rested on it, so it went too. AGENTS.md `:15-19` |
| 805-807 | 753-756 | Open question 2 no longer says "Today it is the same value" (that rested on `identity.py`) |

Required by settled points 2, 3 and 9, which the brief's list does not name:

| v3 | v1.md | What |
|---|---|---|
| (after 241) | 266-269 | Point 2: exactly one `u` |
| 243 | 271 | Point 3: "On such a row **with the offer `full`**" |
| (after 256) | 285-290 | Point 3: under `evidence_only` the formerly proposed line is ordinary |
| 504-506 | 457-459 | Point 3: R5 abort clause limited to `full` (and orphan ref → R4) |
| 539-540 | 492-493 | Point 3: "`review-file` always writes `-`" limited to `full` |
| 54-55 | 57-61 | Point 9: owners; arch ch.5 link gone. Also names #129 for the writer part, and adds rows for `(none)`, the trade clearing destination and the proposal hints so Scope names each undefined part |
| 817-822, 849-854 | 766-772, 789-802 | Open questions 7, 13-15 updated for points 1, 2, 3, 4 |

Required by the split:

| v3 | v1.md | What |
|---|---|---|
| (after 40) | 41-42 | Scope says R4 and `unverified` come with #199 |
| 138-145 | 150-151 | Orphan decision rules → R4 |
| 278, 870-875 | 312, 814-819 | "(R1)" references for orphan rules → R4 / R5 |
| 400-490 | 443 | R4 → placeholder |
| 554-566 | 507 | R6 `unverified` → placeholder |
| 700-714 | (gone) | E4 |
| 754-756 | 699 | C13, C14 removed; C15 (`u` on an orphan) kept, now mapped to R5 |
| 765-775, 785-789 | (gone) | C24-C34, C44-C48 |
| 830-843, 855-858 | (gone) | Open questions 11, 12, 14, 15, 18 (all R4 / `unverified`); the rest renumbered |

Small additions: E5 prose names the single-currency source and the three recorded offers
(`v1.md:659-667`); C49's outcome names both offers (`v1.md:717`); unused reference links
removed and new ones added.

## Case coverage

Case numbers from v3 are kept; gaps are child B's. New cases are C56-C76 (`v1.md:724-744`).

| Brief item | Cases |
|---|---|
| Point 1: `x` on `2c3d4e` / `s` on `2c3d4e` / `x` on a Waehrungskonto no-create line | C56 / C57 / C58 (also C59, C60) |
| Point 2: `a` + two `u` | C67 (also C68) |
| Point 3: rejected auto match, `?` + `u` | C69 |
| Point 4: GBP entry shown, in `shown.settlement`, `m` aborts | C70, C71 |
| Point 4: recording case | C72 (also C73, several non-row currencies) |
| Offers and precedence; parser ignores comment and account column | C12, C40, C49, C61, C62; C51, C52, C60 |
| Candidate ID, kinds `m` / `e` | C63 |
| One line per entry, `m` wins | C10 |
| Amount column; `(split)` | C11, C64 |
| Read-only compared; description not | C5, C66; C65 |
| Unknown candidate ID, real line kept | C4 |
| Indistinguishable: one line, count, `m` aborts | C16-C19 |
| `baselines` shape; empty vs none; no float | C74; C22, C23, C75; C76 |
| Rejected FX-held is `evidence_only` | C40 |
| Rule-excluded is no-create | C49, C51, C56 |

## Criterion 6: link check with the new files staged

Run in a scratch clone: `git apply patch.diff && git add -N docs/design/specs`.

```
== base: eb0a431
specs dir on base: no
'no specification yet' on base: 1
docs_links: 157 relative links in 42 Markdown files, 0 broken
== patched, git status:
 M docs/design/README.md
 A docs/design/specs/README.md
 A docs/design/specs/review-file/v1.md
== markdown files docs_links.py scans (git ls-files), specs:
docs/design/specs/README.md
docs/design/specs/review-file/v1.md
docs_links: 176 relative links in 44 Markdown files, 0 broken
exit=0
== red control: break one link inside v1.md
docs/design/specs/review-file/v1.md:840: broken link: ../../adr/0004-NOPE.md
docs_links: 176 relative links in 44 Markdown files, 1 broken
exit=1
```

`docs_links.py` prints no per-file list, so the `git ls-files` lines (it scans exactly
those, `.github/docs-check/docs_links.py:291,306`) and the red control are the proof that
`v1.md` is scanned. Per the brief this stays a §6 NEEDS-HUMAN item unless C4-ci runs with
the files tracked. I did not work around the harness gap.

## Criterion 8: anchor check

```
== anchors
11 fragments, 0 unresolved
exit=0
== anchor red control
11 fragments, 1 unresolved
  missing: 81-queu
exit=1
```

This ran against 0005 with #186 already folded in. No `0005…:NNN` citation in `v1.md`
(grep: none).

## Gate and hooks

- `./engine/nox.sh gate` on the lane worktree with the new files `git add -N`'d: exit 0.
  gate, fmt, lint, types, test-3.14 (1969 passed, 1 skipped: no `gnucash`), licences,
  typos, docs all succeeded.
- `pre-commit run` with the three files staged: both gitleaks hooks passed; the
  machine-local-files hook had no files to check.
- Greps: front matter and all template sections present; `docs/design/README.md` has no
  "no specification yet" and links `specs/README.md` and the spec; no architecture ch.5 or
  `identity.py` link; nothing IBAN-like.

ADR-0004's "autobook has none yet" (`0004-proposal-and-spec-process.md:51`) is left stale,
as the brief accepts.

## Refuting my own checks

- **(a) Genuine red?** Yes, as far as a docs change allows. On the base, `specs/` does not
  exist and the "no specification yet" grep hits. The link and anchor checks both go red on
  a deliberately broken input (above). None of this shows the *rules* are right: that is
  review's and your judgement.
- **(b) Production path?** Yes: the target's real `docs_links.py`, `lint_docs.py` and nox
  gate, and the bundle's anchor script. There is no code under test; the conformance cases
  are text for #32 / #194 to implement and nothing executes them yet.
- **(c) Fixture includes the fault?** Yes: the red control breaks a link inside the new,
  staged `v1.md` itself, which is exactly the file the harness gap would skip.

## Left in the worktree

`.scratch-linkcheck/` (the scratch clone) and `.nox-gate.log` are untracked and not in
`patch.diff`. I left them for the harness to reclaim.
