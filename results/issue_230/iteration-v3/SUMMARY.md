# Result — issue 230 / written-split-on-possible-fx-leg

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The design does not say whether the user may write a split on a row the FX-leg gate only queued. `0005:3033-3034` allows one "On a row that is not a match, a trade line or an FX-gated row", and nothing defines "FX-gated row". It can mean only the rows the gate holds back, or also a row it queues as a "possible FX leg" because a guess pointed at an account in another currency. The parser accepts the split on the queued row, because it goes by the offer (`_WRITABLE`, `src/autobook/pipeline/review_parser.py:90`, `:551`). The specification records that as undecided (`v1.md:1579-1581`; C342, `v1.md:2541`; open question 50, `v1.md:2896-2904`), and no test holds the behaviour.
- Success criterion: One rule, stated in 0005 and followed by the specification, chapter 5 and tests:
  1. **0005 §12 defines the term** next to the sentence at `:3033`. For a split the user writes, an FX-gated row is:
     - a row that is `out_of_scope`, with create barred (§7); or
     - a row that takes `m` only because of a candidate's own ground (§8.2, "Where §7 offers a candidate only because of the candidate itself").

     Any other row the gate only **queued**, as a "possible FX leg" or with "destination currency unknown", is not one, and the user may write a split on it. **The second bullet wins** where both fit: a row with "destination currency unknown" that also has a candidate on its own ground is FX-gated. A "possible FX leg" never falls under it, since that is a ground of the row itself. Do not write "holds the row back" for the first bullet: in §8.2 those words also cover rows the gate only queues (`v1.md:2699-2704`).

     The text gives the reason in one sentence: the guess may be wrong, §7 already lets the user type over the account, and the gate runs on the saved parts. It says "may write", never "is approved", and refers to §7 for what follows from the saved parts. No other rule of 0005 changes.
  2. **R10 of `v1.md` follows it** (`:1577-1581`). "Whether it may be accepted … is open" is replaced by the rule: on a row the gate only queued, the parser MUST accept such a split where the row's offer is `full` or `no_chosen_match`, and MUST refuse it under `fx_confirmation`, as on any row. Accepting it approves nothing by itself: R3 (*A destination typed over*) and §7's checks on the saved parts (L1) decide that. The offers that allow a split stay `full` and `no_chosen_match`.
  3. **C342 is normative for the queued row.** "As built", "not normative" and the pointer to question 50 are gone. Its last variant is replaced, because C318's `KHPV4Y` is decided by a rule and E7's ledger has no fitting account. The new one says what it adds, as C335 does for `Eigenkapital:Anfangsbestand`:
     - the kNN, not a rule, proposes `Aktiva:Bank:Waehrungskonto` for `KHPV4Y`, and the gate queued the row as a possible FX leg;
     - the loaded ledger also opens `Aktiva:Bank:Waehrungskonto` for EUR and GBP, a source account whose admitted statements carry both, and one asset account whose `open` names no currency and which is no source.

     Its outcomes, each with `a` on the row:
     | The saved split | Outcome |
     |---|---|
     | C318's parts, two expense accounts; no candidate line, the record holds no `shown` | accepted: an approved create of the split the user wrote |
     | the same parts, with a candidate line left `-` and a `shown` | accepted, but `approved` stays `null`: the row stays `pending` with the edit kept, since the search in the guessed account falls away (R3) |
     | one part to `Aktiva:Bank:Waehrungskonto` | exit 5 (§7, L1), at the line `decide` names on the base |
     | one part to the account without a currency; no candidate line, no `shown` | accepted, not approved: the row stays `pending` with the edit kept, and the file's other decisions are recorded (§7) |

     The last outcome is the gate's, not R3's, so two sentences of `v1.md` that leave no room for it get one clause each: R3 on a row without `shown` (`:688-691`, "`a` is recorded as usual"), and L1 ("Two of their results refuse no file", in `:847-858`). Leave them alone if the base already says it. No new case ID is used: #292, #293, #294 and #303 have reserved ranges.
  4. **Open question 50 is closed** in the form the withdrawn ones have (`v1.md:2707-2709`): withdrawn, pointing at 0005 §12, its number not reused. `grep -n "question 50" -r docs/` finds nothing, and ch.5 no longer lists 50 among the points the specification leaves undecided (`:1572`, "(37 to 43, 50)").
  5. **Guard tests** in `tests/test_fx_gate.py` hold the boundary. The guess is a rule with `auto = false` that proposes M, a source with EUR and GBP statements whose `open` allows **both**. An account opened for GBP only would not do: the parser already refuses a part there on the base ("the account does not allow the row's currency"), without the gate. Every test first asserts that staging holds the row as `queue` with "possible FX leg".
     - **a. Approved.** Two expense parts: exit 0, the row `approved`, `approved_splits` exactly the saved parts, `approved_account` NULL. The row comes from `autobook propose`; the review is recorded as `World.record` in `tests/test_decide.py:175` does it, with `fx_ground=True`, the `FxLeg` that staging holds and **no screens**, so the record holds no `shown`; the file is saved through `decide`. `review-file` is not used here: from #299 on it records a `shown`, and R3 then gives the outcome of d.
     - **b. The account the gate named.** Through `propose`, `review-file` and `decide` (`cli.main`), with one part to M: exit 5, staging unchanged, and the message holds **the gate's own reason**.
     - **c. Currency unknown.** The same way, with one part to an asset account that is no source and whose `open` names no currency: exit 0, the row `pending`, no approval, the edit in `human_correction`, and another row's decision in the same file recorded.
     - **d. A candidate was shown.** At the parser, as `_parse` in `tests/test_decide.py:307` does it, because `decide` records no file with a candidate line until #299 (`src/autobook/pipeline/decide.py:643`). The row has `fx_ground=True`, the guess M and one candidate with its screen; two expense parts, the candidate line left `-`. The decision is a create with the saved parts, `searches_changed` true and `approval` None.
     - **e. No split offered.** At the renderer and parser: on a row with the offer `no_create`, and on one with `fx_confirmation`, a written split is refused with "the review did not offer a split on this row". The second row has an `FxLeg` with "destination currency unknown" and a candidate with `fx_offered=True`, which is the overlap of criterion 1.

     `_written` (`tests/test_decide.py:1474`) drops the row's candidate lines, and the parser then refuses the file for that. So d and e need the split added with the candidate line kept.
  6. `nox -s gate` passes, and every relative link and link reference in the changed text resolves.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: What "FX-gated row" means for a split the user writes, in the documents and in guard tests. / out of scope: **any file under `src/`**, comments included (a production hunk would make C4-verify fail, since reverting it turns nothing red); the gate itself and what it does with an account typed over (#128); L1's missing refusal of an unchanged possible FX leg (#219); the `previous_split` offer and where it is shown (#294); candidate lines and `m` (#299); the gate at apply (#38); proposing the row again with the split the user wrote (#317); any other rule of 0005, and any other rule of `v1.md` beyond the two clauses of criterion 3.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — no behavioral production change to revert (test-only or docs-only patch)
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #230’s rule for when a user may write a split on a row queued by the FX-leg gate and when the saved split can be approved.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the maintainer’s ruling on #230 and the prior-art search across the four affected paths, including closed work — the ruling reverses the issue’s stated request, and the brief is the available record of the path search (`brief.md:9`, `brief.md:57`, `brief.md:71`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the documentation check exited 1 with two question 50 references and no definition of “FX-gated row,” reproducing the specification gap closed by the withdrawal and definition (`docs/design/specs/review-file/v1.md:2915`, `docs/design/proposals/draft/0005-beancount-ledger.md:3045`). |
| C3 Change | PASS | The draft proposal, v1, chapter 5 and synthetic FX tests are the four paths in the patch, within the brief’s documentation and regression-test scope (`brief.md:52`, `docs/design/architecture/05-building-block-view.md:1888`, `tests/test_fx_gate.py:2105`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether documentation red→green and mutation-tested guards suffice for this clarification — the prerequisite already supplies the behavior, and the behavioral verifier exited 77 (`brief.md:45`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify the unknown-currency overlap by whether the candidate is the **only** ground for `m` — with an FX-offered candidate and independent settlement evidence, the renderer returned `full` and the parser accepted the split the overlap sentence bars (`docs/design/proposals/draft/0005-beancount-ledger.md:3051`, `src/autobook/pipeline/review_file.py:360`, `src/autobook/pipeline/review_file.py:374`). |
| T1 Structure | PASS | R10 delegates approval to R3 and the saved-posting checks in §7 and L1, and G3 agrees with L1 on keeping an edit pending (`docs/design/specs/review-file/v1.md:859`, `docs/design/specs/review-file/v1.md:1018`, `docs/design/specs/review-file/v1.md:1602`). |
| T2 Shape | PASS | The four affected paths are design prose and synthetic tests, consistent with the threat-model scan’s scope result (`gate-logs/T2-threat-model.log:10`, `tests/test_fx_gate.py:5`). |
| T3 Runtime | PASS | The CLI checks exercised approval with exact saved parts, atomic refusal with the FX gate’s reason, and a pending edit alongside another recorded decision (`tests/test_fx_gate.py:2148`, `tests/test_fx_gate.py:2164`, `tests/test_fx_gate.py:2181`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit re-runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm that #317 covers written splits after #299 — an edit that takes away a shown search stays pending and needs a later review that presents the saved split for approval (`brief.md:73`, `tests/test_fx_gate.py:2219`, `src/autobook/pipeline/decide.py:444`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that users should be able to correct an FX-queued guess with a split under a create-capable offer, including when a changed search requires a second review — this sets the approval boundary for #230 (`brief.md:71`, `docs/design/specs/review-file/v1.md:1593`). |

## Evidence

- The patched documentation check exited 0 with zero question 50 references and one definition. The FX module passed 263 tests on the stashed base and 272 after restore. The four focused modules passed 599 tests. Six in-memory mutations caused the expected test failures for writable offers, saved-posting checks, changed searches, the forbidden offers, acceptance after an unknown-currency queue, and the possible-FX row’s independent ground. The target patch was restored and passed the reverse application check.
- The C5 probe staged a synthetic `destination currency unknown` row through `propose`, then supplied a recorded review with a candidate marked `fx_offered` and a populated settlement screen. The recorded offer was `full`. The parser returned `create` with both saved parts. The probe stopped at parsing because today’s CLI refuses to record a file containing candidate lines (`src/autobook/pipeline/review_file.py:360`, `src/autobook/pipeline/decide.py:715`).
- The held-entry guard refused `a` with exit 5, then accepted the same written split marked `?` and left the row pending (`tests/test_fx_gate.py:2260`, `docs/design/architecture/05-building-block-view.md:1911`).
- The local nox docs and typos sessions passed, with 231 relative links checked and zero broken. The 52 licence-checker unit tests passed. The local full nox run stopped at offline package installation in five sessions, and Docker socket access was unavailable. The frozen nox run shows 4,170 passing tests plus successful formatting, lint, type, licence, typos and docs sessions. The frozen container collected 4,182 tests, matching local collection with Fava skipped locally (`gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:168`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).
- The additional local Python 3.13 non-live run finished with 4,049 passing tests, one skip and 118 Paperless socket-denial outcomes. All 118 tracebacks ended in the sandbox’s `PermissionError` when opening a TCP socket, including the closed-port assertion (`tests/test_paperless.py:116`, `tests/test_paperless.py:781`).
- The brief records searches by path and term and identifies merged prior art in #225, #290 and #315. The single-commit target has no remote or closed-work records, so the closed/rejected result rests on the brief (`brief.md:57`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 230, written split on a queued FX row

I re-ran the tests in a scratch copy of the target, with probe tests against the production `propose`, `decide`, renderer and parser. The code behaves as the brief describes. Two sentences of the new rule text are wrong.

- NEEDS-HUMAN [impl] — `docs/design/proposals/draft/0005-beancount-ledger.md:3051-3053`: the new overlap sentence is too wide, and it contradicts R10. It says that a row queued with "destination currency unknown" that "also has a candidate on its own ground" **is** FX-gated, with no further condition. The definition above it (`:3046`) says **only because** of a candidate's own ground.
  - **Failing case:** a "destination currency unknown" row that the trade screens queued, or that has settlement evidence deferring an assertion, and that also has an `fx_offered` candidate. `_offer` (`src/autobook/pipeline/review_file.py:374-381`) and *Conventions*, *Offer*, item 3 (`docs/design/specs/review-file/v1.md`) give it `full`, because the row has its own ground for `m`.
  - **Result:** R10 (`v1.md:1593-1597`) then says the parser MUST accept the split, while 0005 says the user may not write it. I ran this with `trade_queued=True` and with `deferring_evidence=True`. Both recorded the offer `full`, and the split parsed as a `create`. Without either flag the offer is `fx_confirmation` and the split is refused.
  - **Fix:** limit the sentence to a row with no other ground for `m`. The `fx_confirmation` case of the test at `tests/test_fx_gate.py:2230` covers only the row without such a ground, so a `full` variant would hold the boundary.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1597-1602`: R10's new exception is false where the search found several entries. It says `decide` refuses `a` "where an entry already in the ledger may be the row's line and only the user can confirm it". The code refuses only on `match_held` (`src/autobook/pipeline/review_parser.py:959`). On a queued row that is set for exactly one candidate (`src/autobook/pipeline/disposition.py:526-533`). Chapter 5 says so too: "ambiguous match" "bars no `a`" (`docs/design/architecture/05-building-block-view.md:1714-1715`).
  - **Failing case:** two hand-written −10,00 EUR entries on the row's date, then `propose`, `review-file`, and `decide` with a split into `FOOD` and `FEES`. Exit 0, and the row is `approved`. This holds for "possible FX leg; ambiguous match" and for "destination currency unknown; ambiguous match". With one such entry, `decide` refuses the `a`, as the text says.
  - **Also undocumented:** where both entries go to `Assets:Multi`, each candidate has its own FX ground. By the new 0005 definition the "currency unknown" row is then FX-gated and takes no split, yet `decide` approves it today, because no review shows the candidates before #299.
  - **Fix:** say "exactly one entry", and say that until #299 a row with several candidates is not barred. The guard test at `tests/test_fx_gate.py:2260` books one entry only.

- Minor, no action required: `docs/design/specs/review-file/v1.md:2731-2734` (question 27) now covers only rows L1 queues "with no account typed over". A row whose account is typed over from `FOOD` to `FEES`, and whose source account's `open` no longer names a currency, is also queued by L1, but not *for* the typed account. It is recorded through the `create` row with Edited `no` (I ran it: `pending`, edit kept). "Other than for an account typed over" would cover it.

## Attempted and not refuted

- **Red→green.** C4-verify is unverifiable (`gate-logs/C4-verify.log`) because the patch has no production hunk, as the brief expects. All 272 tests of `tests/test_fx_gate.py` pass here. I ran `test_fx_gate.py`, `test_decide.py` and `test_review_file.py` against these mutations, and new tests failed each time:
  - `_WRITABLE` emptied: the approved, refused, unknown-currency, shown-candidate and waiting-entry tests fail.
  - `_WRITABLE` widened by `no_create` and `fx_confirmation`: both cases of the FX-gated test fail, and nothing else does.
  - The gate skipped in the parser: the refused-part and unknown-currency tests fail.
  - `searches_changed` forced to false: the shown-candidate test fails.
  - `match_held` ignored for a written split: only the new waiting-entry test fails.
  - `fx_confirmation` returned for a possible FX leg with an `fx_offered` candidate: only the new shown-candidate test fails. This was the round 2 gap, and it is closed.
- **Production path.** The approved, refused and unknown-currency tests use the real `propose` and `decide`. The shown-candidate test stops at the parser, since `decide` records no file with a candidate line before #299.
- **Other round 2 findings.** G3 now agrees with the definition of Edited (`v1.md:1015-1021`), and "destination currency unknown" rows have accepting tests.
- **Other statuses.** A split with a part into `Assets:Multi`, saved at `?`, `s` or `x`, approves nothing on either kind of queued row.
- **C342.** I found no conflict with C318, C107 or the decide table. `Aktiva:Bank:Sparkonto` is used in no other case.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **none in code**, because the patch changes only documents and `tests/test_fx_gate.py`. It does make a behaviour normative for one untrusted input, the **review file as handed back** (threat model, *Where untrusted input enters*, item 5). So I checked that the code behaves as the new text says.

**No finding.**

What I checked, by reading the target source:

- **A written split cannot get past the FX-leg gate.** `_written_split` always reports the row as typed over (`src/autobook/pipeline/review_parser.py:514`). `_gate` therefore judges the saved parts and does not take the "result changed, leave it out" exit (`:916`). An excluded leg refuses the whole file (`:918-919`). A leg of unknown currency that the review did not show gives no approval (`:920-922`, `:968`), and `decide` keeps the row `pending` with the edit (`src/autobook/pipeline/decide.py:299-300`, `:444-451`). This matches L1's third result (`docs/design/specs/review-file/v1.md:851-862`) and C342 (`:2559`).
- **FX-gated rows stay closed.** A split is accepted only under `full` and `no_chosen_match` (`review_parser.py:93`, `:570-571`). `out_of_scope` rows get a no-create offer. A row held only on a candidate's own ground gets `fx_confirmation`, also when its currency is unknown (`src/autobook/pipeline/review_file.py`, `_offer`). The new definition in 0005 §12 says the same and widens nothing.
- **No silent create beside a possible existing entry.** `match_held` refuses `a` before the gate runs (`review_parser.py:959-960`). A candidate the review showed, whose search the split drops, leaves no approval (`:950-956`, `:968`). R10 states the first case as an exception, and the new tests cover both (`tests/test_fx_gate.py:2198`, `:2260`). A row with several candidates that no review can show yet is a gap the threat model already records (#299); this patch does not widen it.
- **Money and accounts.** Parts are whole cents and must sum exactly to minus the source posting (`review_parser.py:579-593`). Each account must be in the chart, not the source account and not under Equity. On `a`, it must also be open and allow the currency (`_checked_create`, `:843-868`). The patch adds no float and no new parsing path.
- **Forged structure and leaks.** The renderer, the escaping, the parser's framing and all messages are unchanged. The new tests assert only fixed-text refusals. Their memos, accounts and amounts are synthetic (`OVER ONE`, `GROCER TWO`).
- **The tests cover the harmful cases, not only the friendly path.** They cover a part into an account with two currencies (exit 5, staging unchanged, `tests/test_fx_gate.py:2164`), a part of unknown currency (not approved, `:2181`), and both kinds of FX-gated row (refused, `:2231`).

Limits: I did not run the tests, because `beancount` is not installed for the interpreter available here. That they pass comes from the frozen gate log (`gate-logs/C4-ci.log:137`, 4170 passed). `apply` is not built (#38), so the gate's repeat at apply cannot be checked yet; the threat model already says so.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the maintainer’s ruling on #230 and the prior-art search across the four affected paths, including closed work — the ruling reverses the issue’s stated request, and the brief is the available record of the path search (`brief.md:9`, `brief.md:57`, `brief.md:71`).
- [ ] C4 Verification (red→green) — Decide whether documentation red→green and mutation-tested guards suffice for this clarification — the prerequisite already supplies the behavior, and the behavioral verifier exited 77 (`brief.md:45`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Qualify the unknown-currency overlap by whether the candidate is the **only** ground for `m` — with an FX-offered candidate and independent settlement evidence, the renderer returned `full` and the parser accepted the split the overlap sentence bars (`docs/design/proposals/draft/0005-beancount-ledger.md:3051`, `src/autobook/pipeline/review_file.py:360`, `src/autobook/pipeline/review_file.py:374`).
- [ ] T5 Judgment — Confirm that #317 covers written splits after #299 — an edit that takes away a shown search stays pending and needs a later review that presents the saved split for approval (`brief.md:73`, `tests/test_fx_gate.py:2219`, `src/autobook/pipeline/decide.py:444`).
- [ ] Validation — fitness-to-purpose — Confirm that users should be able to correct an FX-queued guess with a split under a create-capable offer, including when a changed search requires a second review — this sets the approval boundary for #230 (`brief.md:71`, `docs/design/specs/review-file/v1.md:1593`).
- [ ] `docs/design/proposals/draft/0005-beancount-ledger.md:3051-3053`: the new overlap sentence is too wide, and it contradicts R10. It says that a row queued with "destination currency unknown" that "also has a candidate on its own ground" **is** FX-gated, with no further condition. The definition above it (`:3046`) says **only because** of a candidate's own ground.
- [ ] `docs/design/specs/review-file/v1.md:1597-1602`: R10's new exception is false where the search found several entries. It says `decide` refuses `a` "where an entry already in the ledger may be the row's line and only the user can confirm it". The code refuses only on `match_held` (`src/autobook/pipeline/review_parser.py:959`). On a queued row that is set for exactly one candidate (`src/autobook/pipeline/disposition.py:526-533`). Chapter 5 says so too: "ambiguous match" "bars no `a`" (`docs/design/architecture/05-building-block-view.md:1714-1715`).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — no behavioral production change to revert (test-only or docs-only patch)
- [ ] **1. Criterion 3 makes a wrong outcome normative: on the row C342 describes, the split is generally not approved.** The brief wants C342's queued variant to end in "accepted: a create of the split the user wrote". That variant has offer `full` *and a candidate line* (`v1.md:2541`, pointing at C107). C107's guess is `Aktiva:Bank:Waehrungskonto`, one of the user's own accounts (`v1.md:2429`).
- [ ] **2. The definition in criterion 1 contradicts itself for a "destination currency unknown" row that has an FX candidate.** The second bullet makes a row FX-gated if it takes `m` only because of a candidate's own ground. The next paragraph says a row queued with "destination currency unknown" "is not one: the user may write a split on it". A row can be both.
- [ ] **3. "A row the gate holds back, so `out_of_scope`" reuses a phrase that already means something wider.** In 0005 §8.2, "holds the row back" means "the gate's verdict on the postings proposed for the row". `v1.md:2699-2704` reads that as including the rows the gate **only queues** as a possible FX leg. Used in §12, the same words would cover the very rows the ruling excludes, and so recreate the ambiguity being fixed.
- [ ] **4. The guard-test fixture is described in a way that can miss the gate.** Criterion 5 asks for "a guess that points at an account in another currency". 0005 §7 queues a guess as a "possible FX leg" only where its `open` **allows the line's currency** and the gate would still exclude it (`0005:1293-1297`). A guess at an account opened only for another currency is discarded by validation instead.
- [ ] **5. C342 cannot be written as specified without a new fixture.** It builds on E7 through C318. E7's ledger "opens the accounts the file shows and no other, each … for EUR" (`v1.md:2285` ff.). It therefore has no foreign-currency account "the gate named" and no asset or liability account whose `open` names no currency. In E7, `KHPV4Y` is also decided by a rule, which the gate would put out of scope rather than queue.
- [ ] **6. The ruling that reverses the issue is not in the tracker record.** The issue title is "Reject user-written splits on FX-gated rows", and its body asks to "reject the split as required by proposal 0005 §12". `notes.json` has `"comments":[]`. The brief cites a "maintainer, 2026-12-26" ruling with no link, so neither Do nor a reviewer can verify the premise of the whole change.
- [ ] T5 Judgment — Confirm that #317 will re-propose saved split postings when #299 starts recording candidate searches. A split can invalidate the shown search and stay pending, and #317's current scope describes re-proposing a single typed account. `tests/test_fx_gate.py:2957`, `src/autobook/pipeline/decide.py:299`
- [ ] C1 Spec — Record the maintainer’s ruling on #230 and link it from the PR — the tracker asks for the opposite policy on splits for rows the FX gate only queued (`brief.md:71`, `docs/design/proposals/draft/0005-beancount-ledger.md:3045`).
- [ ] T5 Judgment — Confirm the affected-path prior-art search and include written splits in #317 — the supplied history cannot establish what earlier work rejected, and users may otherwise be unable to approve an edit left pending after #299 (`brief.md:57`, `brief.md:73`, `tests/test_fx_gate.py:2167`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether documentation red→green and mutation-tested guards suffice for this clarification — the prerequisite already supplies the behavior, and the behavioral verifier exited 77 (`brief.md:45`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Qualify the unknown-currency overlap by whether the candidate is the **only** ground for `m` — with an FX-offered candidate and independent settlement evidence, the renderer returned `full` and the parser accepted the split the overlap sentence bars (`docs/design/proposals/draft/0005-beancount-ledger.md:3051`, `src/autobook/pipeline/review_file.py:360`, `src/autobook/pipeline/review_file.py:374`).; `docs/design/proposals/draft/0005-beancount-ledger.md:3051-3053`: the new overlap sentence is too wide, and it contradicts R10. It says that a row queued with "destination currency unknown" that "also has a candidate on its own ground" **is** FX-gated, with no further condition. The definition above it (`:3046`) says **only because** of a candidate's own ground.; `docs/design/specs/review-file/v1.md:1597-1602`: R10's new exception is false where the search found several entries. It says `decide` refuses `a` "where an entry already in the ledger may be the row's line and only the user can confirm it". The code refuses only on `match_held` (`src/autobook/pipeline/review_parser.py:959`). On a queued row that is set for exactly one candidate (`src/autobook/pipeline/disposition.py:526-533`). Chapter 5 says so too: "ambiguous match" "bars no `a`" (`docs/design/architecture/05-building-block-view.md:1714-1715`).. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
