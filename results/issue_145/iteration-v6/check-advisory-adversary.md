# Adversarial review: issue 145 / threat-model-onto-0005 (round 6)

Scope: the six sign-off repairs of iteration 5, judged on the patched
`.oss-scanner/threat_model.md` and `SECURITY.md` at `$PDCA_TARGET`, against proposal 0005,
chapter 14 and AGENTS.md.

## Evidence

- Attempted to refute the red→green evidence; could not. C4-verify exits 77 by design
  (`gate-logs/C4-verify.log`: "patch ships no test"). This is a docs-only slice, and the brief
  names that outcome in *Falsifiability*. It is not a defect. I re-ran the deterministic check
  from criterion 2 on the patched file and got 13 hits. Each one is an allowed category:
  - `.oss-scanner/threat_model.md:11` is (d), proposal 0001 superseded.
  - `:578-580` and `:855-856` are (b), the import rule with the B1 export-half exception.
  - `:660-661` is (a) and (c), the one-off conversion and the driver's converters.
  - `:669-682` and `:759` are (e), the leftovers, "do not extend".

  The no-AI sentence matches criterion 6 word for word at `.oss-scanner/threat_model.md:610-612`
  and `SECURITY.md:42-45`. The only network code in `src/` is `pipeline/paperless.py:37` and
  `:608` (`http.client`, one origin), and the only `subprocess` call is `secret-tool` at `:387`.
  So the invariant holds for the code as built. C4-ci is green (`gate-logs/C4-ci.log`: docs
  links 0 broken, ADR index 0 problems).
- I spot-checked every code citation the file adds, and each one holds:
  - `pyproject.toml:87-94`, the ruff ban;
  - `tests/test_import_boundary.py:3-4`, `:29`;
  - `tests/book/synthetic_book.py:10-11`, the `noqa: TID251` waiver;
  - `paperless.py:13-14`, `:326`, `:419`;
  - `trial.py:701`, `:878`;
  - `reader.py:37-38`;
  - the six `book/` stubs, and the seven 18-line `pipeline/` stubs named at `:55-56`.

## The six repairs

I tried to refute each repair and could not refute five of them:
- **Repair 1, read-back mismatch.** `.oss-scanner/threat_model.md:510-518` and the High at
  `:781-788` match 0005 `:1719-1722`, step 8 `:1913-1917`, `:2882` and `:3173-3174`. The matched-only
  batch is covered too: exit 6 with nothing to restore, 0005 `:280` and `:1688-1693`.
- **Repair 2, undo recovery.** `:478-491` and the High at `:792-798` match 0005 `:2056-2063`. The
  refusal exception says "a journal recovery (by `apply` or `undo`)" in all four places:
  `:565`, `:630`, `:835` and `:877`.
- **Repair 4, relinquished entries.** `:304-308`, `:499-505` and `:804-806` match 0005
  `:2134-2144`.
- **Repair 5, symbolic link.** `:443-449` and `:742-744` match 0005 `:2275-2281`, and ch.14
  `:159` is cited as the open item without being edited.
- **Repair 6, ambiguity flag.** `:869-873` matches AGENTS.md `:483` and `:495-497`.

Repair 3 does not hold in one case:

- NEEDS-HUMAN [impl] — **The rewritten *Conflicting balances* bullet says a hold is never
  raised in a case where 0005 requires one, and it leaves out the rule that every rejection
  still scans for holds.**
  - **The bullet.** `.oss-scanner/threat_model.md:163-165` ends: "The pair the balance check
    itself compares … is that check, whose failure rejects without a hold."
  - **What 0005 says.** 0005 `:591-594` says the statement's own check runs first, and that if
    it fails, "the statement is rejected without a hold and no pair … is evaluated (the scan
    above, same-date and over admitted coverage alone, **still runs and holds**)". 0005
    `:567-571` and `:693-698` widen this: every rejection, for any reason, still scans every
    readable statement of the file for cash correction markers and for end-of-day closing
    balances that conflict with an admitted one. It records their holds before stopping. 0005
    `:780-782` says the same for correction records "in every intact record of a file rejected
    for another reason".
  - **What the threat model says.** `grep -n -i 'scan\|rejected for another'` on the patched
    file returns nothing. Neither the admission bullet (`:86-115`, `:153-165`, `:192-194`) nor
    the High list (`:807-832`) carries the rule.
  - **Failing case.** Statement A is admitted with a closing balance of 1,000.00 EUR on
    31 March. Statement B, another export of the same account, states 950.00 EUR for 31 March.
    B's own opening→closing check fails, or B is rejected first for an unresolved overlap or
    for holding two statements. An implementation that stops at the first rejection reason
    raises no `balance_conflict` hold, so booking goes on into a source whose two files
    disagree. A reviewer grading against this file finds no rule broken, and `:163-165` even
    reads as endorsing "no hold".
  - **Fix.** One clause in the *Conflicting balances* bullet: "any rejection, this one
    included, still scans the file's readable statements for correction markers and for
    closing balances that conflict with an admitted one, and records their holds (0005 §5,
    `:567-571`, `:693-698`)". Also one High: "a rejected statement's correction marker or
    conflicting closing balance raises no hold".
  - **Scope.** This lies inside the bullet that repair 3 rewrote, so it is within this
    round's "fix exactly these six" mandate. If the human reads it as outside that mandate,
    defer it with an issue reference instead.

## The verdict

- I could not refute the verdict except on the point above. The sign-off premise that "the
  rewrite is otherwise sound" holds as far as my spot-checks went. Five of the six repairs are
  stated in the words of 0005, and the file makes no false claim about the tree that I found. I
  did not re-audit sections the human froze ("change nothing else"), and I raise no
  pre-existing or out-of-round item.

<!-- pdca:leaf-complete -->
