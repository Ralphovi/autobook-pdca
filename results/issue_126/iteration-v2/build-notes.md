# Build notes — issue 126 / review-file spec, review part (iteration 2)

Docs only. Base `67232fc`. No test file, as the brief says (`brief.md:50`).
This iteration starts from the iteration-1 patch (`iteration-v1/patch.diff`) and
reworks it for the carry-forward findings. Below, `v1.md` means
`docs/design/specs/review-file/v1.md` in the patched tree, and `P` means
`docs/design/proposals/draft/0005-beancount-ledger.md`. Source lines are
pinned to `67232fc`.

## The failing gate (C4-ci, `nox -s docs`): cause, and what I changed

**Cause.** The harness rebuilds the gate tree with a plain `git apply`
(`autobook-pdca/src/pdca_harness/worktree.py:280`), so the new files stay
**untracked**. `.github/docs-check/docs_links.py:291` resolves links against
`git ls-files` only. In iteration 1, `docs/design/README.md` (tracked) linked to
`specs/README.md` and `specs/review-file/v1.md`, so those two links were
reported broken (`iteration-v1/gate-logs/C4-ci.log:122-124`). The links were
not wrong. The reviewer's suggested fix ("stage the new files, re-run") cannot
stick: whatever Do stages is wiped by the `reset --hard` + `clean -ffdxq` +
plain `apply` at `worktree.py:260-280` before the gate runs.

**What I changed.** `docs/design/README.md:23-30` names the two new paths in
code spans instead of linking them. Criterion (2) asks the README to *name* the
spec, and the brief's own wording does the same ("the review file
(`specs/README.md`)", `brief.md:73`). The links *inside* the new files are
unaffected (the spec index links the spec, and the spec links its sources).

**Cost of this choice.** The design index loses two hyperlinks. Restoring them is
two lines once the harness indexes new files:

```diff
-A further class, specifications (`specs/`, ADR-0004), holds normative,
-versioned contracts; `specs/README.md` indexes them. The first is the
-review-file specification, `specs/review-file/v1.md`, still a draft. The next
+A further class, specifications ([`specs/`](specs/README.md), ADR-0004), holds
+normative, versioned contracts. The first is the
+[review-file specification](specs/review-file/v1.md), still a draft. The next
```

**Rejected alternatives.**
- Fix the harness (`git apply --index`, or `git add -N` of new paths, at
  `worktree.py:280`). This removes the cause, but it is in the PDCA repo, outside
  the roots I may write to. **For the human / Act:** that is a ~2-line change. Any
  docs-only bundle that adds a Markdown file and links it from a tracked one hits
  this gate failure.
- Teach `docs_links.py` to also see untracked files (`ls-files --others
  --exclude-standard`). That is a code change to the target's CI tooling. The brief
  puts "any code" out of scope (`brief.md:47`), and it would also weaken the
  real CI check.
- Absolute `https://github.com/.../blob/main/...` links. The checker skips
  schemes, so the gate would pass, but those links would never be checked again,
  and they point at `main` before the file exists there. Worse than code spans.

**Evidence.** `./engine/nox.sh gate` run with `PDCA_WORKTREE` set, with the new
files **untracked** (as the harness will have them): all 8 sessions succeed,
`docs_links: 157 relative links in 42 Markdown files, 0 broken`. I also ran it
with the new files `git add -N`'d, so that their own links get scanned, then
un-staged them: `176 relative links in 44 Markdown files, 0 broken`. A
throwaway check resolved every `#anchor` in the spec's link definitions against
the real headings: `#1-scope`, `#43-exit-codes`,
`#44-contracts-between-the-ledger-package-and-the-rest`, `#7-correlation`,
`#82-match_existing`, `#103-apply`, `#104-idempotency`, `#11-staging`,
`#12-review-file`, `#16-build-order`, `#181-s1-the-cash-side-v1`, both AGENTS.md
headings, and architecture `#review-file`. The gate does not check anchors.

## Carry-forward findings, and where each is addressed

| Finding | Fix (patched `path:line`) | Source (`67232fc`) |
|---|---|---|
| C5 / security: no-create must follow `out_of_scope`, not only the FX-held flag; rule-excluded rows can be created | New term **no-create row**, covering FX-held, rule-excluded and other held-back lines (`v1.md:75-85`). New **offer** recorded with the review (`v1.md:89-92`, `v1.md:319`). R1's table gives each row kind its offer (`v1.md:107-117`). R6 bars `a` on every `no_create` offer, typed over or not (`v1.md:500-508`), and on a multi-currency line whose disposition is `out_of_scope` (`v1.md:510-525`). The conflict note now bars create on every no-create and evidence-only row (`v1.md:748-757`). Cases C36–C41 (`v1.md:690-695`) | `P:128-140` (§1: held lines shown "never for a create"), `P:1083-1093` (deciding rule; "create always barred"), `P:1144-1147` ("that disposition only bars a create, as the FX gate does") |
| T5: grouped rejection vector | R6 `x` names the group and says "also those the file omits", with the stale refusal (`v1.md:495`). E4 adds trade `7e8f90` + fee row `9a0b1c` (`v1.md:613-626`). C34: both rejected, both revisions bumped, ledger byte-identical, an older review's `a` exits 3. C35: `a` on the sibling in the same file exits 5 (`v1.md:688-689`) | `P:1531-1539`, `P:2113-2117` |
| `m` re-applied on an applied row | R4 **Replacement** excludes `applied` rows. Rebound: same `m` = approval, other candidate aborts (`v1.md:359-372`). New **Applied rows** paragraph: same decision is a no-op, `?`/omitted changes nothing, anything else aborts (`v1.md:374-392`). The withdrawal table gains `applied` (`v1.md:401-408`). R1's `m` abort list points to R4. E1 gets a second orphan candidate; cases C20, C23–C25 (`v1.md:674-679`) | `P:1338-1358` (§8.2: same choice = approval or no-op; "a different one on an applied row needs `autobook undo`"; "A different candidate under a rebound row aborts"), `P:3235-3236` ("an applied row's decision changes only through `autobook undo`") |
| R5's rejected-row rule contradicts R4 | Limited to rows whose review record holds the offer `evidence_only` (`v1.md:449-454`). A `full` row the same file rejected is decided under R4, and R4 says so (`v1.md:362-365`). C22 (`x` then `a` in the same file → `approved`) (`v1.md:676`) | `P:3258-3261` |
| C4 and C20 pass for the wrong reason | C4 adds the unknown line and keeps every real line (`v1.md:658`). The old C20 is now C28, with its candidate line `-` (`v1.md:682`). C29 adds `s` (`v1.md:683`) | — |
| One entry shown as two candidate lines | **One line per entry**, across every screen (`v1.md:124-128`). Kind `m` wins (`v1.md:134-140`). R2's sentence points to it. R3 `lines` holds an entry once and `shown` lists it per screen (`v1.md:320-322`). C8 (`v1.md:662`) | `P:1259-1273` (screens) |
| Amount column ambiguous for a two-currency entry | "Net movement in the searched account and currency". The searched currency is defined, the column always has a value, and an entry with no such movement gets no line (`v1.md:155-168`). C5's example and C9 pin E1's GBP line (`v1.md:659-663`) | `P:293` (§4.4: movements "in each searched account's own sign and currency"), `P:1105-1108` |
| ID hash source vs §8.2's content hash | `v1.md:142-147` says they are built from the same fields and are one value in the reader, and that the fingerprint wins if they ever differ. Open question 2 | `P:1256-1262`, `P:1315`; `src/autobook/book/identity.py:7-9` ("The two are the same value"), `:61` (`content_hash`, one function for both) |
| Rule-excluded row treated as distinct from held | Covered by the no-create row above. C38 is exactly the scenario in the finding (rule-excluded, account typed over, `a` → exit 5). E5 (`v1.md:628-648`) | `P:1083-1093` |

## Deferred findings (`deferred-findings.json`): not build work

All eight are plan-level, held for the human. I acted on one: open question
16 (`v1.md:735-742`, formerly 12) now states its cost (an accidental withdrawal
re-pauses the account for a rebound orphan) and the reading of §8.2 that
conflicts with it (`P:1338-1339`, "the candidate line stays in the review file
regenerated from it"). It asks for an explicit decision before #32. I did not
change the choice itself.

## Sources per requirement (unchanged from iteration 1, still valid)

- **R1.** `P:2510-2518`; `P:1339-1353`; `sources/issue-32.md:26-32`. ID form
  `P:1310-1321`. Two `m` abort: `sources/issue-33.md:29-30`; `P:3148-3153`.
  Automatic trade match: `P:3155-3161`.
- **R2.** `P:3274-3275`; `P:1328`; `P:3143-3144`; `P:3189-3194`.
- **R3.** `P:2443-2454`; `P:3162-3167`; `P:3195-3196`; integer cents
  `AGENTS.md:251-256`.
- **R4.** `P:1544-1554`; `sources/issue-33.md:32-33`; `P:3139-3141`.
- **R5.** `P:3245-3266`; `P:1805-1810`; `P:1831-1835`; `P:2969-2972`.
- **R6.** `P:1529-1540`; `sources/issue-33.md:30-32`; `P:2978-2979`;
  `P:2112-2118`; `P:1090-1095`; `P:1133-1151`.

## Choices worth a human eye (new this iteration)

1. **`offer` in `reviews.baselines`** (`v1.md:319`). The parser needs to know
   what the *review* offered: a row's disposition can change between review and
   decide, and `gate_results` covers only the FX gate. A rejected row shown for
   evidence and a rejected row that is merely re-listed also look the same in
   `proposals`. I chose to bind to the review record, like everything else here.
   The alternative is to derive it from `proposals.disposition`/`status` at
   parse time. That costs no new member, but the parser would then judge the
   file against state the user never saw.
2. **Applied-row rule extended beyond `m`** (open question 11). 0005 says it
   for `m` only. I generalised it from "an applied row's decision changes only
   through undo". Aborting is the strict-parser default. The alternative,
   silently ignoring, would hide a user's edit.
3. **`s`/`x` stay legal on every no-create row.** §7 names them explicitly
   only for multi-currency sources (`P:1146-1147`). Neither creates, so I kept
   them legal everywhere.

## Checks run

- `./engine/nox.sh gate` (the project's runner, `PDCA_WORKTREE` set): fmt, lint,
  types, test-3.14, licences, typos and docs all succeed, with the new files
  untracked as the harness leaves them.
- `docs_links.py` with the new files intent-to-add: 0 broken (176 links).
  Anchors checked by hand (above).
- Throwaway checks over the spec: the JSON example parses and has no float; every
  link reference is defined and used; no `path:line` citation appears in the
  spec; candidate IDs are a kind letter plus 12 hex digits; cases per R are R1:9,
  R2:4, R3:2, R4:10, R5:5, R6:12.
- `gitleaks stdin --ignore-gitleaks-allow` (the commit hook's staged-blob command)
  on all three files: exit 0. `git diff --check`: clean.
- `patch.diff`: `git apply --cached --check` onto `67232fc` (temporary index)
  OK, and `git apply -R --check` against the worktree OK.
- Privacy: every name is synthetic (`MUSTERMARKT`, `ZETA MARKT`, `Zeta Markt
  Imbiss`, `MUSTER ETF`, `Aktiva:Bank:Pfundkonto`, …). There is no IBAN,
  creditor ID, employer or bank name.

## Refuting the evidence

There is no behavioural test, so C4-verify reports UNVERIFIABLE (by design,
`brief.md:33`).

- **(a) Genuine red?** Yes, for the deterministic checks. At `67232fc`,
  `docs/design/specs/README.md` and `…/review-file/v1.md` are absent, and
  `docs/design/README.md` contains "no specification yet" once. In the patched
  tree, both files exist, and the front matter (`type: spec`, `status: draft`,
  `version: v1`, `stability: unstable`, `tracking-issue: 126`), the seven
  template sections, the DRAFT banner and R1–R6 all match. The phrase count is
  0. Iteration 1's gating red is now green under the harness's own tree shape.
- **(b) Production path?** The checks read the shipped documents. No code
  changes. Nothing proves R1–R6 are *implementable* until #32 and #194 build
  against them.
- **(c) Fixture includes the fault?** Partly. The gate run reproduced the exact
  failing condition (new files untracked) and passed. The conformance vectors
  are prose, and no implementation has run them. I checked them by hand,
  including that C4 and C28 now fail for the reason they name.

So: structure, links and the gate are verified mechanically. Whether R1–R6 are
right and complete is **not** verified, and remains the sign-off judgement.
