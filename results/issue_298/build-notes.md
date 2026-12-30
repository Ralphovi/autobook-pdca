# Build notes: issue 298, amount-independent transfer screen (iteration 2)

Base: integration tip `f1ee57c` (carries #36 and #297). Line numbers are post-patch.

## What changed since iteration 1

Iteration 1 was sent back for one reason: the threat model still called the screen
"Designed only". The code in `src/` is **unchanged** from iteration 1; review found no
defect in it. This attempt adds:

- `.oss-scanner/threat_model.md`
  - `:88-89` and `:366-369`: the screen is listed as built, and nothing calls it yet (#232).
  - `:405-418`: what the screen does, what it leaves out, and where it fails closed.
  - `:419-428`: its limits. An edit out of the window or a removed ID releases the hold
    (#302, #38); an account's own entries are no finding there; it does not read the
    bookmark; no claim can hide an entry until #38 writes `applied_hash`; the hold mark
    refuses nothing by itself (#299, #38).
  - `:429-430`: only the run at apply, with the batch's other rows, stays designed only (#38).
  - The limits of the pairing, which shared that bullet, are kept in their own bullet.
- `docs/design/architecture/05-building-block-view.md:929-940`: now says that an entry whose
  ID names no staged row counts as a finding (adversary's third finding; brief case 6).
- `tests/test_transfer_screen.py`: one more variant, `unverified`, in
  `test_the_origin_alone_leaves_out_an_entry_of_the_searched_accounts_line`. It closes the
  adversary's test gap: letting the hold win over the origin used to leave all tests green.

## The whole change

- `src/autobook/pipeline/correlator.py`: `:473-504` result types; `:507` `screen_windows`;
  `:522` `screen_creates`; `:577` `_creates`; `:583` `_screened`, which reuses `_window`
  (`:388`) and `_movements` (`:396`); `:602` `_findings`. Also the docstring, the imports
  and `__all__`.
- `src/autobook/staging.py:868` `validated_claims()`, next to `claims()` (`:845`), which is
  unchanged.
- Docs: chapter 5 (`:840-843`, `:929-940`), chapter 9 (`:49`), and the threat model.
- `tests/test_transfer_screen.py`: new, 49 cases.

## For sign-off

1. **Bookmark (open, needs a decision).** The `apply-in` draft (R6, *Transfer screen*)
   leaves out entries on or before the searched account's bookmark. This brief lists no such
   exemption, so the screen does not apply one. It fails closed: a reconciled entry can still
   queue a create. The finding was deferred to you, so I did not change behaviour; the threat
   model states it as a fact. If #38 follows R6, the review and apply would disagree until
   one of them changes.
2. **Second transfer to an unimported account.** Always queued within five days, as the
   brief's open question says.
3. **An `unverified` claim beats a validated one** on the same entry. The brief does not say
   which wins; §8.2 lets nothing override the hold.
4. **The origin rule comes before the hold.** An account's own entry is no finding in that
   account, even while its row is `unverified`. Brief case 3 reads this way.
5. **A window must match exactly.** A wider answered window is refused, because `Occurrence`
   carries no date to cut it by (`src/autobook/contracts.py:525-530`).

## Ruled out

- Screening inside `correlate_transfers`: rejected in the brief (apply needs it alone).
- Returning the contract's `ScreenResult`: it has no place for the hold mark.
- Applying the bookmark here: outside the brief, and deferred to the human (item 1).

## Evidence

Run through `engine/nox.sh`.
- `gate`: exit 0. Format, lint, types, 3520 tests, licences, typos and docs passed; 15
  `live_paperless` tests are deselected by design.
- gitleaks over the patch: no leaks.
- I did not run `run-verify.sh` itself. I did its two legs by hand (below).

**(a) Genuine red?** Yes. With the `src/` hunks reverted, 49 of 49 fail; restored, 49 of 49
pass. All failures are `AttributeError` in test bodies: 48 on `correlator.screen_windows`,
which is reached just before `screen_creates`, and 1 on `Store.validated_claims`. That only
shows missing names, so rules were also broken one at a time. This time I ran one mutation,
the hold winning over the origin, and exactly the new variant fails. The wider set was run in
iteration 1 on the same `src/` and not repeated: origin rule removed or compared with the
create's source, unknown origin skipped, validated claim beating the hold, copies hidden,
hold by ID only, claims ignoring hash, currency or account, zero legs screened, source
account not screened, queued rows screened, windows repeated, claims of any status.

**(b) Production path?** Yes. The real pairing pass, `screen_windows` and `screen_creates`;
contracts built by the real reader from a synthetic ledger; a real staging store. Only the
status, disposition and claim columns are set with SQL, since `applied_hash` has no writer
before #38.

**(c) Fixture includes the fault?** Yes. Case 1 is the failing input itself: A's -105 is
booked as +105 to B, and B's +98 comes out of the real pairing pass as `create`. Each "not
queued" case holds the entry that must be ignored, and each "not hidden" case holds the
claim that must not count.

## Not verified

Nothing calls the screen yet (#232, #38), so there is no end-to-end run from
`autobook propose`. That is outside this slice.
