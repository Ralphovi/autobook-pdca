# Build notes: issue 126, review-file spec (review part), iteration 3

Target: Ralphovi/autobook @ main, base `67232fc`. Worktree:
`$PDCA_WORKTREE` = `/home/eddie/development/autobook/autobook.pdca-wt-l0`.
Patch: `patch.diff`, three files, all docs:

- `docs/design/README.md`
- `docs/design/specs/README.md` (new)
- `docs/design/specs/review-file/v1.md` (new)

There is **no test file**, by design (brief *Test file*). C4-verify reports
UNVERIFIABLE because every touched path is `docs/*` (brief, *Falsifiability*).

Source citations below are pinned to `67232fc:path:line`. Spec lines are
patched-tree lines, written `v1.md:N` (= `docs/design/specs/review-file/v1.md`).

## Starting point

I started from iteration 2's patch (`iteration-v2/patch.diff`), which the
carry-forward names, and changed only what its findings call for. The rejected
approach was "README links turned into inline code, files left untracked", and
I did not repeat it.

## Carry-forward findings and how each is addressed

1. **The C4-ci green came from removing links** (adversary). This is fixed.
   - `docs/design/README.md:23-27` links to `specs/README.md`,
     `specs/review-file/v1.md` and ADR-0004 again, as real Markdown links.
   - Both new files are marked intent-to-add in the worktree
     (`git add -N docs/design/specs`). `.github/docs-check/docs_links.py`
     lists files with `git ls-files`, so it now scans them.
   - Result of `./engine/nox.sh gate`: `docs_links: 180 relative links in 44
     Markdown files, 0 broken`. Iteration 2's frozen run had 157 links in 42
     files. All sessions passed: fmt, lint, types, test-3.14, licences, typos,
     docs.
   - The tool strips `#fragment`s, so I checked all 14 by hand against the
     slugs of the real headings. All 14 resolve (`1-scope`, `43-exit-codes`,
     `44-contracts-…`, `7-correlation`, `82-match_existing`, `103-apply`,
     `104-idempotency`, `11-staging`, `12-review-file`, `16-build-order`,
     `181-s1-the-cash-side-v1`, both AGENTS.md headings, architecture
     `review-file`).
   - **Caveat for Check:** this depends on the gate running in this worktree
     with the index entry still present. `engine/nox.sh` runs in
     `$PDCA_WORKTREE` (its header comment). If the harness re-creates the tree
     from `patch.diff` with `git apply` and no `--index`, the two files are
     untracked again. The links in `docs/design/README.md` would then be
     reported as broken, the iteration-1 symptom. That is a harness/gate
     property, not something the patch can fix.

2. **C5, a rejected FX-held row shown for evidence** (review). R6 gave it
   `no_create`, which allows `m`. R5 gave it `evidence_only`, which forbids
   `m`. The fix:
   - *Conventions* now fixes one order for the offers: `evidence_only`, then
     `orphan`, then `no_create`, then `full` (`v1.md:89-101`). It says so
     explicitly for a rejected FX-held row (`v1.md:99`).
   - R5 states that `m` aborts on it (`v1.md:515-520`), and R6 defers to that
     order (`v1.md:571-577`).
   - Source: "an evidence-only decision that records the entries judged
     unrelated and leaves the rejection as it is"
     (`67232fc:docs/design/proposals/draft/0005-beancount-ledger.md:3258-3261`).
   - New example row `3e4f5a` in E3 (`v1.md:695-697`) and cases C40–C43
     (`v1.md:781-784`).

3. **T5, an `m` vector for equal fingerprints with different identities**
   (review). C11's two hand-written copies share an identity, so a plain
   identity-uniqueness check passed it.
   - New row `c5d6e7` in E2 (`v1.md:669-671`): a transfer on a multi-currency
     source facing an Autobook-created entry (with an `autobook-id`, claimed
     only for the other account) and a hand-written copy of it.
   - The two have equal fingerprints because metadata is excluded
     (`67232fc:docs/design/proposals/draft/0005-beancount-ledger.md:1256-1262`;
     `67232fc:src/autobook/book/identity.py:1-9`, "The two are the same value",
     no metadata). Their identities differ: `autobook-id` versus content hash
     (`67232fc:…/0005-beancount-ledger.md:1331`, `:1262`).
   - Neither is excluded by a claim. "An `autobook-id` alone does not exclude
     an entry" (`67232fc:AGENTS.md:292-293`).
   - So only the indistinguishable-line rule can make the `m` abort. R2 now
     says so normatively (`v1.md:268-278`). Cases C18 and C19
     (`v1.md:759-760`).

4. **The spec let an orphaned row take a create** (adversary). There is now
   an `orphan` offer and a normative **Orphaned rows** paragraph
   (`v1.md:138-145`):
   - `?` or `x` on the row line; `m` per R1;
   - `a`, `s` or `u` abort.
   - Source:
     `67232fc:docs/design/proposals/draft/0005-beancount-ledger.md:1323-1324`
     ("nothing else is accepted for an orphaned row, and the strict parser
     aborts on anything else (exit 5)").
   - R2's "other decisions stay available" now reads "the decisions the row's
     offer allows" and names orphans (`v1.md:274-278`).
   - The R1 table gives an orphaned row `orphan` (`v1.md:117`).
   - The *Left open* bullets now say "on every orphaned row (R1)".
   - Cases C12–C15 (`v1.md:753-756`).

5. **R4's x→a replacement re-approved a match without checking the claim**
   (adversary). New **A claim taken again** paragraph (`v1.md:418-433`),
   pointed to from the *Replacement* sentence (`v1.md:403-407`):
   - before an `a` makes a rejected or skipped row claim its `matched_entry`
     again, `decide` re-checks under the writer lock that no other row claims
     the entry for that account and currency, and that it still passes the
     conditions it was recorded under; otherwise the parse aborts (exit 5).
   - Sources: "a rejected or skipped row releases its claim … two pending rows
     can never select the same entry" (`67232fc:AGENTS.md:299-301`); §8.2's
     chosen-match check (`67232fc:…/0005-beancount-ledger.md:1325-1329`, `:3141-3145`).
   - Case C31 is the adversary's sequence (`v1.md:772`). C30 is now qualified
     "no other row having claimed its entry since".
   - The choice is listed as Open question 18.

6. **`u` had two meanings on an automatic trade match's line** (security
   review, "High if reachable"). The reviewer could not establish whether
   the proposed match can also be settlement evidence. It can: the settlement
   screen holds "every entry there … at any amount", and "a trade line's sole
   exact candidate is still proposed as its match"
   (`67232fc:docs/design/proposals/draft/0005-beancount-ledger.md:3085-3088`, `:3112`).
   So the overlap is real, and the fix is normative (`v1.md:243-256`):
   - on that line `u` means only the create: `?`, `s` or `x` with it aborts;
   - `review-file` always writes `-` there, whatever judgement is in force;
   - R5's syntax and *Keeping and replacing it* say the same (`v1.md:505-508`,
     `:537-540`);
   - cases C8 and C9 (`v1.md:749-750`);
   - Open question 7 records the cost: the user cannot record that one entry
     as "unrelated" without creating the row. A create over it already ends
     the deferral (`67232fc:…/0005-beancount-ledger.md:3253-3256`).

## Not addressed here (human judgement, per the carry-forward)

- **Should a regenerated file write the recorded `m` again?** (validation item,
  and a deferred finding). It stays Open question 16 for an explicit sign-off
  decision. I did not settle it unilaterally. §8.2's "The candidate line stays
  in the review file regenerated from it" (`67232fc:…/0005-beancount-ledger.md:1338-1339`) reads either
  way, and the brief makes such items the human's.
- **C1 prior-art, C4 docs-only verification:** these are human items at
  sign-off.
- **The other entries in `deferred-findings.json`** concern the earlier, wider
  brief: size limits, ID prefix, escaping. The narrowed brief moved them to
  #32/#194. They are out of this bundle's scope.

## Criteria check (red on `67232fc` → green on the patch)

| Criterion | Base `67232fc` | Patched |
|---|---|---|
| (1) spec exists, front matter, 7 template sections, DRAFT banner | the file is absent | `type: spec`, `status: draft`, `version: v1`, `stability: unstable`, `tracking-issue: 126`; 7/7 sections; banner at `v1.md:14` |
| (2) index; README no longer says "no specification yet" | the index is absent; `67232fc:docs/design/README.md:23` has the phrase | `specs/README.md:17` lists v1 draft; the phrase count is 0; the ledger-entry-format note is kept (`docs/design/README.md:28-31`) |
| (3) R1–R6 each have a case | n/a | cases per requirement: R1 15, R2 6, R3 2, R4 11, R5 9, R6 12 (55 cases) |
| (6) `nox -s gate` | n/a | all sessions passed; 44 files, 0 broken links |
| (7) synthetic data only | n/a | MUSTERMARKT, ZETA MARKT, Muster ETF, `Aktiva:Bank:*`; no IBAN, creditor ID or real name. `gitleaks stdin` found no leaks in all 3 files |

## Refuting my own evidence (a/b/c)

- **(a) Genuine red?** Yes, for the deterministic checks. On `67232fc`,
  `git cat-file -e HEAD:docs/design/specs/review-file/v1.md` fails. So does
  the same check for `specs/README.md`. `docs/design/README.md` still contains
  "no specification yet" (count 1). All three are green on the patch. The
  link check is also binding: with the files untracked, the README links fail
  it, as iteration 1's gate log showed. No behavioural test exists to go red,
  because the patch is docs only, and that is by design.
- **(b) Production path?** Yes for what can be checked: the real gate
  (`./engine/nox.sh gate` → the target's `noxfile.py`), in the real worktree.
  No executable production code is touched. Whether the six topics are
  settled well enough to build from is human judgement, not something a
  machine proves.
- **(c) Fixture includes the fault?** The cases include the failing inputs
  each finding named:
  - `a` and `s` on the orphan `4b7a10`;
  - the x→a claim race (C31);
  - `m` on the rejected FX-held `3e4f5a`;
  - the equal-fingerprint, different-identity pair `c5d6e7`;
  - `u` with `s`/`x` on a proposed trade match that is also evidence.

  They are prose vectors for #32/#33 to implement. Nothing here executes them.

## Commit-readiness

- The target's `.pre-commit-config.yaml` runs only the secret guard
  (forbidden machine-local files, plus gitleaks twice). No touched path
  matches the forbidden-file pattern, and `gitleaks stdin` is clean on all
  three files.
- There is no trailing whitespace, and each file ends with a newline. There
  is no Markdown formatter hook. The `typos` and `docs` nox sessions pass.
- PR keyword: `Refs #126`, never `Closes #126` (brief, *Ordering note*).
