"""Opening against the ledger, through ``autobook propose`` (proposal 0005 section 5).

The world (ledger, ``config.toml``, store, all in ``tmp_path``) is
``tests/test_admission.py``'s, and every statement is built by
``tests/fixtures/synthetic/ofx_builder.py``: everything is invented. Nothing of Autobook
is imported at module scope.
"""

from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any

import pytest

from tests import test_admission as base
from tests import test_decide
from tests.fixtures.synthetic import ofx_builder as b

World = base.World
# Assigned, not imported by name: pytest finds the fixtures in this module's namespace.
world = base.world
descriptor_1_restored = base.descriptor_1_restored

MISMATCH = "opening balance does not match the ledger"
NOT_CENTS = "the ledger's balance is not a whole number of cents"
MISSING = "previous statement not admitted"
UNRECONCILED = "does not reconcile with an admitted statement"
NO_PREDECESSOR = ("not_possible", "no_predecessor", None, None)

OLD = {"bankid": "333000", "acctid": "ACCT-0004"}  # Assets:Old, periodless

ACCOUNTS = """\
2020-01-01 open Equity:Opening
2020-01-01 open Assets:Checking:Pocket
"""


# --- the ledger and the statements --------------------------------------------------------


def ledger(world: World, *entries: str) -> None:
    text = base.ACCOUNTS + ACCOUNTS + "".join(entries)
    (world.root / "ledger.beancount").write_text(text, encoding="utf-8")


def txn(
    day: str,
    amount: str,
    currency: str = "EUR",
    account: str = "Assets:Checking",
    other: str = "Equity:Opening",
) -> str:
    return f'{day} * "SYNTHETIC"\n  {account}  {amount} {currency}\n  {other}\n'


def line(day: str, amount: str) -> b.Txn:
    return b.Txn(f"L-{day}-{amount}", day, amount, memo=f"synthetic {day}")


def st(start: str, end: str, balance: str | None, *txns: b.Txn, **kw: Any) -> bytes:
    """A statement of Assets:Checking (or of the account ``kw`` names)."""
    return b.ofx(b.Stmt(start=start, end=end, balance=balance, txns=list(txns), **kw))


def january(balance: str | None, *txns: b.Txn, **kw: Any) -> bytes:
    """January 2026 with one line of -15.00 unless ``txns`` says otherwise."""
    return st("20260101", "20260131", balance, *(txns or (line("20260103", "-15.00"),)), **kw)


def february(balance: str | None, **kw: Any) -> bytes:
    return st("20260201", "20260228", balance, line("20260203", "-20.00"), **kw)


SMALL = line("20260102", "-4.00")
NEW_YEAR = st("20260101", "20260102", None, SMALL)


def december(*txns: b.Txn) -> bytes:
    """28 to 30 December without a balance, to be handed over after :data:`NEW_YEAR`. The 31st
    is not covered, so its lines are outside the run that January is judged over."""
    return st("20251228", "20251230", None, *txns)


def old(day: str, amount: str, closes: str, balance: str) -> bytes:
    """A statement of the periodless source, from its line to its closing date."""
    return st(day, closes, balance, line(day, amount), **OLD)


# --- the review ---------------------------------------------------------------------------


def review(
    world: World, capsys: pytest.CaptureFixture[str], status: str, posted: str = "2026-01-03"
) -> None:
    """Mark the row of the day ``posted`` ``status`` in a review file and hand it back."""
    cli = importlib.import_module("autobook.cli")
    capsys.readouterr()
    assert cli.main(["review-file", "--config", str(world.config)]) == 0
    text = capsys.readouterr().out
    (row,) = world.query("SELECT proposal_id FROM proposals WHERE post_date = ?", posted)
    line_id = test_decide._id(text, row["proposal_id"])
    saved = world.root / "saved.review"
    saved.write_text(test_decide._edit(text, line_id, status=status), encoding="utf-8")
    saved.chmod(0o600)
    assert cli.main(["decide", "--from", str(saved), "--config", str(world.config)]) == 0
    capsys.readouterr()


# --- what became of a file ------------------------------------------------------------------


def hand_over(world: World, *files: bytes) -> tuple[list[str | None], str]:
    """Hand ``files`` over in one call with ``--json``; each one's reason (None where it was
    admitted), and standard error. A rejected file has nothing staged, and neither its
    stored reason nor the report holds more than the fixed text."""
    result = world.propose(*(world.put(f) for f in files), as_json=True)
    report = json.loads(result.out)
    assert result.code == (7 if any(r["reason"] for r in report) else 0), result.err
    for data, entry in zip(files, report, strict=True):
        assert set(entry) == {"position", "checksum", "status", "reason"}
        row = world.statement(data)
        assert (row["status"], row["reason"]) == (entry["status"], entry["reason"])
        if entry["status"] == "rejected":
            assert world.staged(data) == (0, 0)
            assert entry["reason"] in (MISMATCH, NOT_CENTS, MISSING, UNRECONCILED)
        else:
            assert world.staged(data)[1] > 0
    return [r["reason"] for r in report], result.err


def admitted(world: World, data: bytes) -> None:
    reasons, err = hand_over(world, data)
    assert reasons == [None], err


def rejected(world: World, data: bytes, reason: str = MISMATCH) -> str:
    reasons, err = hand_over(world, data)
    assert reasons == [reason], err
    return err


def shown(
    account: str, day: str, in_ledger: str, opening: str, difference: str, currency: str = "EUR"
) -> str:
    """The line on standard error of a mismatch where no earlier entry was taken out."""
    return (
        f"error: file 1: rejected: {MISMATCH} ({account} at the end of {day}: the ledger has "
        f"{in_ledger} {currency}, the statement opens with {opening} {currency}, difference "
        f"{difference} {currency})"
    )


def check_record(world: World, data: bytes) -> tuple[Any, ...]:
    row = world.statement(data)
    return (
        row["balance_check"],
        row["balance_check_reason"],
        row["balance_anchor"],
        row["opening_balance"],
    )


# --- 1 and 2: a mismatch, and a match -------------------------------------------------------


def test_a_first_statement_over_a_ledger_that_disagrees_is_rejected(world: World) -> None:
    ledger(world)

    err = rejected(world, january("985.00"))

    assert shown("Assets:Checking", "2025-12-31", "0.00", "1000.00", "1000.00") in err
    assert world.query("SELECT * FROM proposals") == []


def test_the_balances_are_shown_with_their_signs(world: World) -> None:
    ledger(world, txn("2025-12-30", "-5.05", account="Liabilities:Card"))
    card = base.card_file(start="20260101", end="20260131")

    err = rejected(world, card)

    assert shown("Liabilities:Card", "2025-12-31", "-5.05", "0.00", "5.05") in err


def test_a_first_statement_over_a_ledger_that_agrees_is_admitted(world: World) -> None:
    ledger(world, txn("2025-12-01", "1000.00"))

    admitted(world, january("985.00"))

    assert check_record(world, january("985.00")) == NO_PREDECESSOR


def test_an_account_without_postings_has_a_balance_of_zero(world: World) -> None:
    ledger(world)

    admitted(world, january("-15.00"))


def test_before_the_first_day_of_the_calendar_the_balance_is_zero(world: World) -> None:
    ledger(world, txn("2026-01-05", "-15.00", other="Expenses:Food"))
    whole = ("00010101", "20260131")

    err = rejected(world, st(*whole, "985.00", line("20260105", "-15.00")))

    assert "(Assets:Checking at the start of 0001-01-01: the ledger has 0.00 EUR, " in err
    admitted(world, st(*whole, "-15.00", line("20260105", "-15.00")))


# --- 3: what counts in the ledger -----------------------------------------------------------

OPENED = txn("2025-12-01", "1000.00")


@pytest.mark.parametrize(
    ("entries", "counted"),
    [
        pytest.param(OPENED + txn("2026-01-01", "-7.00"), "1000.00", id="on-the-first-day"),
        pytest.param(OPENED + txn("2025-12-31", "-7.00"), "993.00", id="the-day-before"),
        pytest.param(
            OPENED + txn("2025-12-31", "-7.00", "GBP"), "1000.00", id="another-currency"
        ),
        pytest.param(
            OPENED + txn("2025-12-31", "-7.00", account="Assets:Checking:Pocket"),
            "1000.00",
            id="a-sub-account",
        ),
        pytest.param(
            "2025-12-01 pad Assets:Checking Equity:Opening\n"
            "2025-12-02 balance Assets:Checking 1000.00 EUR\n",
            "1000.00",
            id="filled-in-by-pad",
        ),
    ],
)
def test_what_counts_in_the_ledgers_balance(world: World, entries: str, counted: str) -> None:
    ledger(world, entries)
    whole = int(counted.removesuffix(".00"))

    # One euro off either way is refused, the counted balance itself admitted.
    for off in (whole - 1, whole + 1):
        rejected(world, january(f"{off - 15}.00"))
    admitted(world, january(f"{whole - 15}.00"))


# --- 4: which statement is judged -----------------------------------------------------------


def test_an_older_month_is_not_judged_where_a_later_one_states_a_balance(world: World) -> None:
    ledger(world, txn("2025-12-01", "985.00"))
    admitted(world, february("965.00"))

    # January would have to open with 1000.00, which the ledger does not have.
    admitted(world, january("985.00"))


def test_an_older_month_is_judged_where_no_admitted_one_states_a_balance(world: World) -> None:
    ledger(world, txn("2025-12-01", "1000.00"))
    admitted(world, february(None))

    err = rejected(world, january("900.00"))

    assert shown("Assets:Checking", "2025-12-31", "1000.00", "915.00", "-85.00") in err
    admitted(world, january("985.00"))


def test_each_currency_of_a_source_is_judged_by_itself(world: World) -> None:
    ledger(world, txn("2025-12-01", "1000.00", account="Assets:Multi"))
    admitted(world, january("985.00", **base.MULTI))
    dollars = january("500.00", line("20260104", "-1.00"), curdef="USD", **base.MULTI)

    # The balance in EUR vouches for nothing in USD.
    err = rejected(world, dollars)

    assert shown("Assets:Multi", "2025-12-31", "0.00", "501.00", "501.00", "USD") in err


def test_a_statement_that_fails_the_chain_keeps_that_reason_and_its_hold(world: World) -> None:
    # AFTER is not compared with the empty ledger. The next statement agrees with neither.
    ledger(world)
    admitted(world, AFTER)

    rejected(
        world, st("20260211", "20260228", "900.00", line("20260215", "-5.00")), UNRECONCILED
    )

    assert len(world.query("SELECT * FROM correction_holds")) == 1


BOOKMARK = """\
2025-12-31 custom "autobook-reconciled" Assets:Checking 5.00 {currency}
  autobook-ledger-balance: 5.00 {currency}
  autobook-statement: "{statement}"
"""


def test_an_account_with_a_bookmark_is_not_judged(world: World) -> None:
    ledger(world, BOOKMARK.format(currency="EUR", statement="0" * 64))

    admitted(world, january("985.00"))


@pytest.mark.parametrize(
    "bookmark",
    [
        pytest.param(BOOKMARK.format(currency="GBP", statement="0" * 64), id="of-another"),
        pytest.param(BOOKMARK.format(currency="EUR", statement="none"), id="invalid"),
    ],
)
def test_only_a_valid_bookmark_of_the_currency_exempts(world: World, bookmark: str) -> None:
    ledger(world, bookmark)

    rejected(world, january("985.00"))


# --- 5: the one adjustment ------------------------------------------------------------------

# Paid on 3 January by the bank, dated 30 December by the user.
EARLY = txn("2025-12-30", "-15.00", other="Expenses:Food")


def test_an_entry_dated_before_the_period_is_taken_out(world: World) -> None:
    ledger(world, OPENED, EARLY)

    # The ledger has 985.00 at the end of the year; without that payment, 1000.00.
    err = rejected(world, january("970.00"))
    assert (
        "the ledger has 985.00 EUR (1000.00 EUR without the earlier entries that its lines "
        "book), the statement opens with 985.00 EUR, difference -15.00 EUR" in err
    )
    admitted(world, january("985.00"))


@pytest.mark.parametrize("day", ["2026-01-01", "2026-01-05"])
def test_an_entry_dated_in_the_period_is_not_taken_out(world: World, day: str) -> None:
    ledger(world, OPENED, txn(day, "-15.00", other="Expenses:Food"))

    # The entry fits the line, but the balance at the end of the year does not hold it.
    for wrong in ("970.00", "1000.00"):
        rejected(world, january(wrong))
    admitted(world, january("985.00"))


def test_a_line_of_zero_is_not_searched(world: World) -> None:
    ledger(world, OPENED, EARLY)
    admitted(world, NEW_YEAR)
    admitted(world, december(line("20251229", "0.00")))  # outside the run, and one in it
    lines = (SMALL, line("20260103", "-15.00"), line("20260104", "0.00"))

    rejected(world, january("966.00", *lines))
    admitted(world, january("981.00", *lines))


def test_a_line_with_two_such_entries_adjusts_nothing(world: World) -> None:
    ledger(world, OPENED, EARLY, txn("2025-12-31", "-15.00", other="Expenses:Food"))

    rejected(world, january("985.00"))  # as if one of the two were taken out
    admitted(world, january("955.00"))


# The same payment written as a conversion: the search queues a line it fits for the user
# rather than claiming the entry for it, so a second line finds the entry too.
CONVERTED = (
    '2025-12-30 * "SYNTHETIC"\n'
    "  Assets:Checking  -15.00 EUR @ 1.10 USD\n"
    "  Expenses:Food     16.50 USD\n"
)


@pytest.mark.parametrize("entry", [EARLY, CONVERTED], ids=["claimed", "queued"])
def test_an_entry_is_taken_out_once_however_many_lines_fit_it(world: World, entry: str) -> None:
    ledger(world, OPENED, entry)
    lines = (line("20260102", "-15.00"), line("20260103", "-15.00"))

    rejected(world, january("985.00", *lines))  # as if it were taken out twice
    admitted(world, january("970.00", *lines))


def test_the_lines_of_a_source_with_several_currencies_are_searched(world: World) -> None:
    multi = "Assets:Multi"
    ledger(
        world,
        txn("2025-12-01", "1000.00", account=multi),
        txn("2025-12-30", "-15.00", account=multi, other="Expenses:Food"),
    )

    rejected(world, january("970.00", **base.MULTI))
    admitted(world, january("985.00", **base.MULTI))


# --- 6 and 11: a first statement without a closing balance ----------------------------------


def test_the_later_statement_is_judged_over_both_and_rejected(world: World) -> None:
    ledger(world, txn("2025-12-01", "900.00"))
    admitted(world, january(None))

    err = rejected(world, february("965.00"))

    assert shown("Assets:Checking", "2025-12-31", "900.00", "1000.00", "100.00") in err
    assert world.statement(january(None))["status"] == "admitted"
    ledger(world, OPENED)
    admitted(world, february("965.00"))
    assert check_record(world, february("965.00")) == NO_PREDECESSOR


def test_a_line_two_statements_hold_is_counted_once(world: World) -> None:
    ledger(world, OPENED)
    late = line("20260120", "-4.00")
    admitted(world, january(None, late))
    both = st("20260115", "20260228", "976.00", late, line("20260203", "-20.00"))

    admitted(world, both)


def test_an_earlier_match_does_not_hide_its_own_entry(world: World) -> None:
    ledger(world, OPENED, EARLY)
    admitted(world, january(None))
    (row,) = world.query("SELECT disposition, matched_entry FROM proposals")
    assert row["disposition"] == "match_existing"
    assert row["matched_entry"] is not None

    admitted(world, february("965.00"))


def test_a_match_the_user_approved_is_still_taken_out(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    ledger(world, OPENED, EARLY)
    admitted(world, january(None))
    review(world, capsys, "a")
    (row,) = world.query("SELECT status, matched_entry FROM proposals")
    assert (row["status"], row["matched_entry"] is not None) == ("approved", True)

    # The approved line keeps its claim on the entry, which is still its own.
    admitted(world, february("965.00"))


def test_a_bank_id_that_another_source_uses_too_names_this_sources_line(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    world.write_config(base.EXTRA.replace('ids = "synthesised"', 'ids = "bank"'))
    extra = {"bankid": "777000", "acctid": "ACCT-0009"}
    ledger(
        world,
        txn("2025-12-01", "1000.00", account="Assets:Extra"),
        txn("2025-12-30", "-15.00", account="Assets:Extra", other="Expenses:Food"),
    )
    admitted(world, january(None, **extra))
    review(world, capsys, "a")
    admitted(world, january(None, **base.SAVINGS))  # its line has the same bank ID
    keys = world.query("SELECT DISTINCT line_key FROM proposals")
    assert keys == [{"line_key": "L-20260103--15.00"}]

    # The approved line of Assets:Extra keeps its claim on the entry, which is still its own.
    admitted(world, february("965.00", **extra))


def test_a_pending_match_of_a_line_outside_the_run_does_not_hold_the_entry(
    world: World,
) -> None:
    # A statement of 3 and 4 January, admitted first, has its line matched to the entry.
    # propose searches that row again, after an earlier line, so it holds nothing against
    # the line of 1 January: a statement of that day alone agrees with the ledger.
    ledger(world, OPENED, EARLY)
    admitted(world, st("20260103", "20260104", None, line("20260103", "-15.00")))
    (row,) = world.query("SELECT disposition FROM proposals")
    assert row["disposition"] == "match_existing"

    admitted(world, st("20260101", "20260101", "985.00", line("20260101", "-15.00")))


# A payment of 29 December that the user dated the 30th. A line of -15.00 in January fits the
# entry as well, but it is the older line's, so the ledger's 985.00 is right for January.
OLDER = december(line("20251229", "-15.00"))
WHOLE = (SMALL, line("20260103", "-15.00"))


@pytest.mark.parametrize("state", ["pending", "approved", "skipped", "booked-since"])
def test_an_entry_of_an_older_line_outside_the_run_stays_in_the_balance(
    world: World, capsys: pytest.CaptureFixture[str], state: str
) -> None:
    ledger(world, OPENED, *([] if state == "booked-since" else [EARLY]))
    admitted(world, NEW_YEAR)
    admitted(world, OLDER)
    if state == "booked-since":
        ledger(world, OPENED, EARLY)
    elif state != "pending":
        review(world, capsys, "a" if state == "approved" else "s", "2025-12-29")
        (row,) = world.query("SELECT status FROM proposals WHERE post_date = '2025-12-29'")
        assert row["status"] == state

    rejected(world, january("981.00", *WHOLE))  # as if it were taken out
    admitted(world, january("966.00", *WHOLE))

    # The search of `propose` gives the entry to the same line.
    matched = world.query("SELECT post_date FROM proposals WHERE matched_entry IS NOT NULL")
    assert matched == [{"post_date": "2025-12-29"}]


FRANCS = """
[[sources]]
account = ["Assets", "Francs"]
kind = "bank"
bankid = "123000"
acctid = "ACCT-0012"
accttype = "CHECKING"
ids = "synthesised"
currencies = ["CHF"]
"""


@pytest.mark.parametrize("price", ["USD", "CHF"], ids=["configured", "held-in-staging"])
def test_an_older_line_keeps_an_entry_with_a_price_in_a_known_currency(
    world: World, price: str
) -> None:
    # A price in a currency nobody uses would make the entry a trade, which no line claims.
    ledger(
        world,
        "2020-01-01 open Assets:Francs CHF\n",
        OPENED,
        '2025-12-30 * "SYNTHETIC"\n'
        f"  Assets:Checking  -15.00 EUR @ 1.10 {price}\n"
        f"  Expenses:Food     15.00 EUR @ 1.10 {price}\n",
    )
    if price == "CHF":
        world.write_config(FRANCS)
        francs = {"bankid": "123000", "acctid": "ACCT-0012", "curdef": "CHF"}
        admitted(world, january(None, line("20260120", "-1.00"), **francs))
        world.write_config()  # its source is no longer configured; staging still holds it
    admitted(world, NEW_YEAR)
    admitted(world, OLDER)

    rejected(world, january("981.00", *WHOLE))  # as if it were taken out
    admitted(world, january("966.00", *WHOLE))

    matched = world.query("SELECT post_date FROM proposals WHERE matched_entry IS NOT NULL")
    assert matched == [{"post_date": "2025-12-29"}]


@pytest.mark.parametrize(
    ("account", "older"),
    [
        pytest.param(
            "Assets:Checking",
            base.card_file(
                start="20251228",
                end="20251230",
                balance=None,
                txns=[line("20251229", "-15.00")],
            ),
            id="another-source",
        ),
        pytest.param(
            "Assets:Multi",
            st(
                "20251228",
                "20251230",
                None,
                line("20251229", "-15.00"),
                curdef="USD",
                **base.MULTI,
            ),
            id="another-currency",
        ),
    ],
)
def test_an_older_line_elsewhere_does_not_keep_the_entry(
    world: World, account: str, older: bytes
) -> None:
    # The same amount on another card or in another currency is another payment.
    ledger(
        world,
        txn("2025-12-01", "1000.00", account=account),
        txn("2025-12-30", "-15.00", account=account, other="Expenses:Food"),
    )
    admitted(world, older)
    ids = base.MULTI if account == "Assets:Multi" else {}

    rejected(world, january("970.00", **ids))  # as if the entry stayed in the balance
    admitted(world, january("985.00", **ids))


def test_an_older_line_of_the_same_call_keeps_its_entry(world: World) -> None:
    ledger(world, OPENED, EARLY)
    first = st("20260101", "20260105", None, *WHOLE)
    admitted(world, first)
    # Until the older line is staged, the entry is matched to the line in the run.
    matched = world.query("SELECT post_date FROM proposals WHERE matched_entry IS NOT NULL")
    assert matched == [{"post_date": "2026-01-03"}]

    reasons, err = hand_over(world, OLDER, january("981.00", *WHOLE))

    assert reasons == [None, MISMATCH], err
    admitted(world, january("966.00", *WHOLE))


# --- 7: a periodless source -----------------------------------------------------------------


def test_a_periodless_first_call_is_rejected_whole_on_a_mismatch(world: World) -> None:
    # The second file alone agrees with the ledger the day before it starts.
    ledger(
        world,
        txn("2025-12-01", "500.00", account="Assets:Old"),
        txn("2026-01-20", "485.00", account="Assets:Old"),
    )
    first = old("20260105", "-15.00", "20260131", "985.00")
    second = old("20260203", "-20.00", "20260228", "965.00")

    reasons, err = hand_over(world, first, second)

    assert reasons == [MISMATCH, MISSING], err
    assert shown("Assets:Old", "2026-01-04", "500.00", "1000.00", "500.00") in err
    assert world.query("SELECT * FROM proposals") == []


def test_a_periodless_first_statement_that_agrees_is_admitted(world: World) -> None:
    ledger(world, txn("2025-12-01", "1000.00", account="Assets:Old"))
    first = old("20260105", "-15.00", "20260131", "985.00")
    second = old("20260203", "-20.00", "20260228", "965.00")

    reasons, err = hand_over(world, first, second)

    assert reasons == [None, None], err
    assert check_record(world, first) == NO_PREDECESSOR


# --- 8: again after a correction ------------------------------------------------------------


def test_the_rejected_file_is_admitted_once_the_ledger_agrees(world: World) -> None:
    ledger(world)
    rejected(world, january("985.00"))

    ledger(world, OPENED)

    admitted(world, january("985.00"))


# --- 9: a balance dated after the period ----------------------------------------------------

# 1 to 10 February, its balance dated the 20th: it takes in the -5.00 of the 15th.
AFTER = st("20260201", "20260210", "975.00", line("20260203", "-20.00"), asof="20260220")
REST = st(
    "20260211", "20260228", "974.00", line("20260215", "-5.00"), line("20260225", "-1.00")
)


def test_a_balance_dated_after_its_period_waits_for_the_whole_run(world: World) -> None:
    ledger(world)
    admitted(world, AFTER)  # days 11 to 20 are not covered: nothing is compared

    err = rejected(world, REST)

    assert shown("Assets:Checking", "2026-01-31", "0.00", "1000.00", "1000.00") in err
    ledger(world, OPENED)
    admitted(world, REST)


def test_it_is_judged_at_once_where_the_later_days_are_covered(world: World) -> None:
    ledger(world)
    admitted(world, st("20260211", "20260220", None, line("20260215", "-5.00")))

    rejected(world, AFTER)

    ledger(world, OPENED)
    admitted(world, AFTER)


# --- 10: a balance that is not whole cents --------------------------------------------------

SUB_CENT = txn("2025-06-01", "10.005")


def test_a_balance_that_is_not_whole_cents_rejects_the_statement(world: World) -> None:
    ledger(world, SUB_CENT)

    err = rejected(world, january("-4.99"), NOT_CENTS)

    assert f"rejected: {NOT_CENTS} (Assets:Checking at the end of 2025-12-31)\n" in err


def test_a_statement_that_is_not_judged_needs_no_balance_in_cents(world: World) -> None:
    ledger(world, SUB_CENT)

    admitted(world, january(None))


# --- the balance through the contract -------------------------------------------------------


def test_the_balance_crosses_the_boundary_as_a_contract(tmp_path: Path) -> None:
    reader = importlib.import_module("autobook.book.reader")
    contracts = importlib.import_module("autobook.contracts")
    main = tmp_path / "ledger.beancount"
    main.write_text(
        base.ACCOUNTS
        + ACCOUNTS
        + txn("2025-12-01", "1000.00")
        + txn("2026-01-02", "-0.005", "GBP"),
        encoding="utf-8",
    )
    day = importlib.import_module("datetime").date
    account = ("Assets", "Checking")
    queries = (
        contracts.BalanceQuery(account, "EUR", day(2025, 11, 30)),
        contracts.BalanceQuery(account, "EUR", day(2025, 12, 1)),
        contracts.BalanceQuery(account, "GBP", day(2026, 1, 2)),
    )
    reading = reader.read(main, (account,))

    existing = reading.existing(contracts.ExistingRequest((), (), (), (), (), (), queries))

    assert [r.query for r in existing.balances] == list(queries)
    assert [r.balance_cents for r in existing.balances] == [0, 100000, None]
    assert contracts.existing_from_json(contracts.existing_to_json(existing)) == existing
    document = contracts.serialise_existing(existing)
    document["balances"][0]["balance_cents"] = 1.0
    with pytest.raises(contracts.ContractError, match="expected an integer"):
        contracts.parse_existing(document)
