# Build notes: issue 145 (threat-model-onto-0005), iteration 3

The reviewer does not see this file. Line numbers refer to `origin/main` `80f10c1`, the
worktree HEAD, unless marked "patched".

## Starting point

I applied iteration 2's patch (`iteration-v2/patch.diff`) cleanly to `80f10c1`. I then
fixed each `[impl]` finding from the iteration-2 carry-forward and the v2 check-review and
adversary reports. No rejected wording went back in unchanged.

`patch.diff` still touches two files:
- `.oss-scanner/threat_model.md`;
- `SECURITY.md:42-43`. This hunk is unchanged from v1 and v2. It is criterion 6's sentence,
  word for word.

Diffstat: 454 insertions and 163 deletions (v2 was 364/160).

## Iteration-2 findings and fixes

Each row gives the finding, its source, what the patched file now says, and the sources I
checked it against.

| Finding (source) | Fix (patched file) | Sources checked |
|---|---|---|
| **C5-1: admission coverage is not per currency; overlap is not count-aware; periodless sources not distinguished** (check-review) | The admission bullet now judges coverage and the balance check **per currency**: a statement covers a day only in the currencies it carries. The missing-predecessor rule is per currency. The overlap rule is "count-aware in both directions" on days in a currency both statements carry. A new **periodless source** sub-bullet says: every statement must state an end-of-day closing balance in the one currency, so "no closing balance" is never "not possible" there; a statement is admitted only onto the latest one in the chain; a failed check rejects without a hold; a first chain needs every file in the call admitted, and a file not attributed to exactly one source starts no chain. *Out of order* now also names conflicting balances as a hold. *Components* item 7 and the "accounts without statement balances" gap match these rules. | 0005 §5 `:486-503` (per-currency coverage, count-aware overlap), `:521-529` (missing statement), `:601-650` (periodless) |
| **C5-2: a unique search result is not a unique entry; claims not per currency** (check-review) | `match_existing` now has two sub-bullets. (1) **Identity:** a hand-written entry by its content hash, a created entry by its `autobook-id`. To accept a match, searched or chosen, its identity must resolve to exactly one entry in the whole ledger, at proposal, apply, read-back and recovery. Entries that share an identity stay candidates. (2) **Claims** are per account and per currency on multi-currency sources; an orphaned claim pauses matching for the account. The entry-identity bullet now says the created-entry case uses `autobook-id`, and that two entries can share a content hash. New High text: an identity that resolves to more than one entry, or a claim in one currency that blocks or stands in for another. | 0005 §8.2 `:1219-1241`, `:1259-1266`; §10.3 step 3 `:1594-1605` |
| **C5-3: approval and Critical leave out currency** (check-review) | "Exactly what is written" now covers amount **and currency**, and every split posting's account, amount and currency. Every row shows its currency, the parser rejects a currency that differs from staging, and the read-back compares amount and currency together. The Critical item adds "currency" and split postings. | 0005 §12 `:2474-2509`; §10.3 step 6 `:1711-1716`; ch.14 `14-threat-model.md:89` |
| **C5-4: unconditional rollback contradicts the post-exchange conflict rule** (check-review) | The read-back/assertion bullet now separates two cases. If the owned file still holds exactly the rendered content, the batch is rolled back with a checked exchange (exit 6). If the owned file or its metadata changed after the exchange, that is a **conflict** (exit 4): the save is kept, the pre-image is kept, nothing is exchanged away, and nothing is marked applied. The High item now applies only to the first case. A new High item covers a conflict that exchanges away, overwrites or deletes either version, or marks a row applied. | 0005 §10.3 step 7 `:1735-1755`; §4.3 exit 4 and exit 6 rows `:278`, `:280` |
| **C5-5: disposition and batch gate lack their invariant** (check-review) | Two new must-hold bullets. (1) **Each failure stops at its own level**: a row is queued, a statement is rejected, a batch writes nothing. (2) **Out-of-scope lines** get `out_of_scope` and are left out of the coverage and drift metrics. A new High item covers an out-of-scope line that is silently queued or counted. | 0005 §1 `:128-141`, §9.2 `:1370-1384`; AGENTS.md rubric `:693-695` |
| **Gate claim false: `nox -s live` not part of gate** (adversary) | *How to exercise* now says `gate` does not run the live-paperless tests. `nox -s live` runs `tests/live/` against paperless-ngx 3.3.0 in `testenv/`, and CI runs it in its own workflow, so a green `gate` alone does not exercise the client against a real paperless. I also added "the licence check" to the gate list, because `gate` runs it. | `noxfile.py:88-93` (`-m "not applier and not live_paperless"`); AGENTS.md `:61-64`; `noxfile.py:168-171` (`live`); `.github/workflows/testenv.yml:1-5` |
| **A refusal that changes a ledger file was graded Medium; no rule for the version or batch gate** (adversary) | New must-hold bullet: **a refusal leaves every ledger file byte-identical**, covering the batch gate, the version gate and an unwritable ledger. The version gate is checked at `propose`, `decide` and `apply`, and a stale review file is refused. New High item: a refusal changes a ledger file, a batch-level gate failure still writes, or a review generated before a version change is booked. The Medium item now covers only staging writes beyond the holds, or a ledger left unusable. The journal-recovery exception is stated as "not a refusal's write". | AGENTS.md `:463-470`; 0005 §4.3 exit 3 `:277`, exit 5 `:279`, §9.3 `:1389-1410` |
| **False claim that the linter's ban "gains `ofxstatement`" and the `beancount` rule later** (adversary) | I dropped that parenthetical. The leftover list keeps AGENTS.md's items, and now names the `noqa: TID251` waivers in `tests/book/`. A sub-bullet says the import rule is already enforced: ruff bans `gnucash` and `ofxstatement`, and `tests/test_import_boundary.py` confines `beancount`. Removing or weakening that rule is a finding, not cleanup. | `pyproject.toml:87-94`; `tests/test_import_boundary.py:1-11`, `:28-29`; `tests/book/synthetic_book.py:10-11`; AGENTS.md `:15-19` |
| **GnuCash term "placeholder account" at patched v2 `:270`** (adversary) | Model output can now name "one not open on the line's date, one whose `open` directive does not allow the line's currency, an account under the Equity root, the source account itself, or a split". `grep -i placeholder` on the patched file finds nothing. | ch.14 `14-threat-model.md:102` (the LLM label constraint), `:86` (source account) |

## Deliberately not changed: deferred `[human]` items

The carry-forward says these are held for the human and are not build work:

- **The second sentence of the no-AI statement carries no mode condition.** The adversary's
  `[human]` finding is that "The only network connection Autobook opens is …" read
  literally forbids the model adapter's connection in AI mode. I kept the sentence word for
  word, as criterion 6 requires, in both files. The High severity item is still scoped to
  "in no-AI mode", following the brief. **Human, please decide** whether to amend it, for
  example to "In no-AI mode, the only network connection …". The v2 note on a PostgreSQL
  staging store over TCP touches the same sentence.
- T5 prior-art coverage.

## Criterion 2: the deterministic check

I ran the grep of criterion 2 on `git show HEAD:.oss-scanner/threat_model.md`: **41** lines.
On the patched file it returns **14** lines, and each falls under (a)–(e):
- `:11` (d): proposals 0001 and 0003 are superseded.
- `:408-410` (b) and (a): the import rule with the export-half `gnucash` exception.
- `:469-470` (c) and (a): the driver's converters, and the one-off conversion, out of scope.
- `:478-491` (e), with (b) at `:491`: the GnuCash-era leftovers, "historical, do not
  extend", the `tests/book/` waiver, and the note that the import rule is already enforced.
- `:563` (e): the `applier` nox session is a leftover.
- `:610-611` (b): severity for `ofxstatement` anywhere, or `gnucash` outside the export
  half.

Criterion 6: after whitespace normalisation, the exact sentence is present in both
`SECURITY.md` and the patched threat model (scripted check, both `True`). HEAD `:224`
states the opposite.

## Kept bullets

The paperless-client, bill-matcher and linkage-backtest bullets are unchanged from v2. The
only edits there are `:75` "applier" → "writer" and `:81` "book" → "ledger".

## Gate and commit-readiness

- `./engine/nox.sh gate`, run with `PDCA_WORKTREE` set to the worktree, ran all 8 sessions
  and every one succeeded:
  - fmt, lint and types;
  - test-3.14: 746 passed, 1 skipped (the `gnucash` import skip, as on base);
  - licences;
  - typos;
  - docs: `lint_docs: OK`, `docs_links: 154 … 0 broken`, `adr_index: 0 problems`.
- The target's pre-commit hooks (`.pre-commit-config.yaml`) are the machine-local-file
  guard and gitleaks. Neither changed file is machine-local, and `git diff | gitleaks
  stdin` reports "no leaks found". `git diff --check` is clean.

## Forced refutation (docs-only, so no test is shipped, as the brief says)

- **(a) Genuine red?** Yes, for the deterministic check. The criterion-2 grep returns 41
  lines on HEAD and 14 allowed lines on the patched file. The criterion-6 sentence is
  absent on HEAD (`:224` says the opposite) and present in both patched files. Reverting the
  patch brings back all 41 lines and `:224`.
- **(b) Production path?** No test drives code; this is prose checked against code and
  design. This iteration I re-read each new anchor on this tree:
  - `noxfile.py:88-93`, `:168-171`;
  - `pyproject.toml:79`, `:87-94`;
  - `tests/test_import_boundary.py`;
  - `tests/book/synthetic_book.py:10-11`;
  - AGENTS.md `:15-19`, `:61-64`, `:463-470`, `:693-695`;
  - 0005 §1, §4.3, §5, §8.2, §9.2, §9.3, §10.3 steps 3, 6 and 7, and §12.
- **(c) Fixture includes the fault?** Not applicable: there is no fixture. The grep runs
  over the real file.

C4-verify will report UNVERIFIABLE (77) by design, as the brief's *Falsifiability* says.

## For the PR body (the brief's instruction)

- Start with the Motivation. Then name the known follow-up: the rest of SECURITY.md (the
  opening `:3` and `:14-17`, and *Scope* `:73-82`) still describes the GnuCash design. Ask
  the human to open an issue for it.
- `Refs #140`: the patched file states the kNN gates as `classifier.py` implements them.
