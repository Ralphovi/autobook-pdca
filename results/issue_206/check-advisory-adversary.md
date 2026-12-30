# Adversary review: issue 206 / fx-confirmation-per-candidate

**Result: I could not refute the fix.** I raise no NEEDS-HUMAN item. The two notes at the end are residual wording risks. Neither fails a success criterion, and neither is worth a rebuild on its own.

`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md` in the patched tree.

## Evidence

- **Red to green, by text.** `grep -c 'only because'` on 0005 prints `0` at the pre-fix commit and `1` in the patched tree (`0005:1558`). This is a wording check, not a behavioural test. I therefore read the base paragraph too: no sentence there limits `m` to one candidate, so the red state is real.
- **C4-verify is unverifiable, as the brief predicts.** It exits 77 because the patch ships no test (`gate-logs/C4-verify.log`). This is neither a toolchain fault nor evidence against the fix.
- **C4-ci.** The frozen log shows all 8 nox sessions passing. I re-ran `docs_links.py`, `adr_index.py`, their unit tests and `typos` on 0005, and all passed. I did not re-run the full `nox -s gate`. A pass there says nothing about whether the rule is right.
- **Scope.** `git diff --numstat` lists 0005 only (18 added, 5 removed). The two hunks are in §8.2 (`0005:1552-1569`) and in §12's *Status* paragraph (`0005:3073-3076`). #208's "held" exception was already in the base, so the brief's precondition is met.

## Refutation attempts that failed

- **Two candidates that each have their own ground.** "That candidate's line alone" (`0005:1558-1559`) could seem to allow only one of them. The next rule limits only "candidates without such a ground" (`0005:1561-1563`), so both lines take `m`.
- **An ordinary candidate beside a two-currency one** (the defect itself; C104 in `docs/design/specs/review-file/v1.md:2278`). A new `m` on the ordinary line now aborts with exit 5 (`0005:1561-1563`), which matches the specification.
- **A single-currency candidate whose own postings the gate would hold back.** It is named as a ground at `0005:1553-1554` and `0005:1560-1561`, in line with §7 (`0005:1313-1322`). §7 also says "holds back" of such a case, which would open every line. The "means here" sentence (`0005:1568-1569`) prevents that reading in §8.2.
- **Two grounds on one row.** "Also where a candidate has a ground of its own" (`0005:1567-1568`) keeps every line open on a row the gate holds back, a trade-screen row and a multi-currency source line.
- **The same choice on a line that has since lost its ground** (C224, `v1.md:2332`). It is not treated as a new choice (`0005:1563-1565`), and the existing no-op or approval rule still applies (`0005:1580-1582`).
- **Contradiction elsewhere in 0005.** I searched for the brief's terms across line breaks and read the main hits, including `0005:1286-1292`, `0005:1788-1793`, `0005:3331-3335` and `0005:3686-3690`. None grants `m` on a sibling line of a candidate-ground row. "Whatever the candidate's currencies" (`0005:1792`) concerns approval of an `m` already accepted, not which lines accept one.
- **§12 restating the rule.** It only refers to §8.2 (`0005:3075`), as criterion 2 asks.

## Residual wording risks (notes only)

- `0005:1563-1565`: "The same choice seen again is not a new one, **on whichever line it stands**" could be read against `0005:1540-1541`, where `m` on a line shared by entries with the same fingerprint aborts. Concrete case: a chosen match is approved, an identical copy is added, and the user types `m` on the shared line. The held-match text ("no line can then carry the row's `m`", `0005:1589-1590`) settles it as an abort. The base text had the same tension, and the brief asks for this phrase.
- `0005:1565-1569`: "holds the row back" is defined as the gate's verdict on the row's proposed postings. It does not say whether that includes a row the gate **only queues** as a "possible FX leg", because its postings are a model's guess (§7, `0005:1293-1297`). Concrete case: C107 and C115 (`v1.md:2281`, `v1.md:2289`), where the specification accepts `m` on an ordinary candidate. The "verdict" wording supports that result but does not state it. The gap predates this patch and is outside the brief's criteria. #197, which closes the specification's open question 23, is a natural place to settle it.

<!-- pdca:leaf-complete -->
