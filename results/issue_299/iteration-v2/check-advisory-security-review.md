**Attacker-reachable inputs this diff touches:** counterparty text (row descriptions, and ledger narrations now echoed on candidate lines); ledger entries saved by other writers, and the plugins `review-file` now runs; the handed-back review file (`a`, `m` and `u` on candidate lines, now recorded). No model, paperless, network or ledger-write path is touched.

## Findings

- NEEDS-HUMAN [impl] — **High once `apply` (#38) exists, staging only today ("a row is booked twice, or a transfer from both statements"): the "creating the row books it again" warning is missing for entries on `e` lines.** `src/autobook/pipeline/review_file.py:644` (`_booked_beside`) looks only at lines of kind `m`.
  - **Input and who controls it:** an entry that the user, Fava or an earlier batch adds to the ledger after `propose` ran. No attacker is needed.
  - **What goes wrong:** the row has no queue reason, because `propose` never saw the entry. The review therefore does not say that `a` may book a second transfer. `decide` accepts the `a` silently (exit 0, empty standard error) and binds the approval to that entry as shown. By design (AGENTS.md, *A transfer is booked once*), apply's second search then lets the create pass.
  - **Reproduced through the commands, synthetic data, two cases:**
    1. A rule books a line of A, -10.00, to B. After `propose`, add `Assets:Savings 10.00 EUR / Income:Interest -10.00 EUR`. The only hint is `#   only in Assets:Savings` above the `e` line. `a` gives `approved`, `Assets:Savings`.
    2. A line of A, -10.00, is proposed to `Expenses:Food`. After `propose`, add an entry with an `autobook-id`, `Assets:Checking -10.50 EUR / Assets:Savings 10.50 EUR`. The `e` line has **no comment at all**. `a` gives `approved`, `Expenses:Food`. The transfer screen in `propose` exists to queue this kind of row as "transfer amounts disagree". This case needs an entry Autobook created, so it cannot arise in real use before #38.
  - **Test gap:** `tests/test_review_candidates.py:326` covers only the `m` case. The `e`-line tests (`:500`, `:517`) book the entry before `propose`.
  - **Document gap:** `.oss-scanner/threat_model.md:804-808` says a comment above the row warns of an entry booked by hand after `propose`. That is not true of case 1.
  - **Suggested fix:** add a comment for an `e` line on a row that takes `a` and has no queue reason that tells of it, with a test for each case, and correct the threat model.

- **Low (the scale has no class for a denial of service): the review file grows with pending rows × matching entries, and past 4 MiB the whole queue cannot be reviewed.** `src/autobook/pipeline/review_file.py:1076` (`_lines`), refused at `:935`.
  - **Input and who controls it:** many payments of one amount within a few days. A counterparty can send them, for example at 0.01 EUR each. Differing memos keep the entries from sharing a line.
  - **What goes wrong:** the source search ignores claims, so every pending row lists every entry of its amount in the window. 200 rows beside 200 entries gave 3.6 MB. 230 beside 230 gave exit 2, "the review file would be larger than `decide` reads", with nothing recorded. `review-file` has no option to list fewer rows, so unrelated rows are blocked too.
  - **Limits:** it fails closed and took under a second. It also needs the first few hundred payments to be in the ledger already. Capping the list would conflict with binding a create to everything shown, so I suggest a tracking issue rather than a change here.

## Checked, no finding

- **Forged rows or columns:** narrations go through `_shown` and account names through `_column`. Descriptions are cut by `_fitted`, and the parser never reads them. A narration cannot start a line, a comment or an ID.
- **What an approval binds to:** `m`, `a` and a held match take identity and fingerprint from the review record, not from the file's text. `decide` then checks that the identity resolves in the whole ledger, the fingerprint, the match predicate, and claims per account and currency. The claim check also covers an entry that has gained an `autobook-id` since.
- **Lost matches and older reviews:** a create, confirm or `m` over a lost match is refused, and giving the match up raises the revision. `record_approvals` leaves an approval in one review at most. `u` is refused.
- **Money:** `_units` uses `Decimal` and integers only. Amounts that are not whole cents stay exact strings. No float is used.
- **Privacy:** errors and notices name row or proposal IDs and fixed text only. Exceptions that could quote an entry are dropped. The review record leaves narrations out. Nothing is sent anywhere.
- **Ledger boundary and store:** `review-file` loads through the existing reader and its guards, keeps plugin output off standard output, checks the owned file before loading, and writes only the review record. `beancount` is not imported outside `book/`.
- **Pre-marking:** no row the command writes is `a`, since the batch, `auto` and ambiguity gates are still unrecorded.

The probes ran on the host with the instance's Python environment. I did not re-run the full gate; its result is taken from `gate-logs/`.

<!-- pdca:leaf-complete -->
