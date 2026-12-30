"""The FX-leg gate, through ``autobook propose``, ``review-file`` and ``decide``.

Proposal 0005 sections 7 (*A transfer leg in another currency is caught without its
counterpart*) and 12; AGENTS.md, *The currency is read* and *A transfer is booked once*.
Every statement is built by ``tests/fixtures/synthetic/ofx_builder.py``; the ledger, the
rules file and the configuration are written to ``tmp_path``, and everything in them is
invented. The commands are called as ``autobook.cli.main([...])``, and staging is read
with plain SQL. The world is ``test_propose_classify``'s, with a chart of this module's.

A and B are sources in EUR, G a source with GBP statements and M a source configured with
EUR and GBP. The other asset accounts are never imported.

Nothing of Autobook is imported at module scope or in a fixture: a missing module must
fail a test, not the collection.
"""

from __future__ import annotations

import datetime
import json
import os
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from tests.test_propose_classify import (
    KNN,
    MULTI_REASON,
    Result,
    World,
    marked,
    rule,
    shown,
    split_rule,
)

A = "Assets:Checking"
B = "Assets:Savings"
G = "Assets:Pound"
M = "Assets:Multi"
EURO = "Assets:Euro"  # `open` names EUR only
STERLING = "Assets:Sterling"  # GBP only
LOOSE = "Assets:Loose"  # no currency
SEVERAL = "Assets:Several"  # EUR among several
CARD = "Liabilities:Card"
ABROAD = "Liabilities:Abroad"  # GBP only
LOAN = "Liabilities:Loan"  # no currency
FOOD = "Expenses:Food"
FEES = "Expenses:Fees"
INCOME = "Income:Salary"
EQUITY = "Equity:Drawings"
BACK = rule("back", "BACK", A)
TO_POUND = rule("over", "OVER", G)
# Each account's `open`: the currencies it names, "" for none.
OPENS = {
    A: "EUR",
    B: "EUR",
    G: "GBP",
    M: "EUR,GBP",
    EURO: "EUR",
    STERLING: "GBP",
    LOOSE: "",
    SEVERAL: "EUR,USD",
    CARD: "EUR",
    ABROAD: "GBP",
    LOAN: "",
    FOOD: "",
    FEES: "",
    INCOME: "",
    EQUITY: "",
}

FX = "FX leg"
TWO = "two currencies"
UNKNOWN = "destination currency unknown"
POSSIBLE = "possible FX leg"
NOT_BOOKABLE = "counterpart not bookable"
PENDING = "pending transfer"
UNCONFIRMED = "an entry already in the ledger needs your confirmation"
NOT_CONFIGURED = "the source account is not configured"
CONVERSION = "the entry moves more than one currency"
TRADE = "the entry is trade evidence"
AMBIGUOUS = "ambiguous match"
CHANGED = "the FX-leg gate's result is not the one the review showed"
EXCLUDED = (
    "the FX-leg gate excludes the row (FX leg or two currencies), so `a` cannot book it: "
    "mark it `s` and book it by hand, or type another account"
)
TO_CONFIRM = "the entry in the ledger has to be confirmed first, so `a` cannot create beside it"
MAY_BE_BOOKED = (
    "#   an entry already in the ledger may be this line, so a is refused, whatever the"
    " account: mark it s, or leave it at ?"
)

BOOK_THEM = "note: {} bank line(s) Autobook cannot book; book them by hand\n"
CHECK_THEM = (
    "note: {} bank line(s) Autobook cannot book may be in the ledger already; check before"
    " you book them by hand\n"
)

_POSTING = re.compile(r"(?P<head>(?P<id>[0-9A-Z]+)\.(?P<n>[0-9]+)\s+>\s+\S+\s+\S+\s+)\S+")


class Books(World):
    """:class:`World` over a chart whose ``open`` directives a test can change, with the
    entries it books by hand."""

    def __init__(self, root: Path, capsys: pytest.CaptureFixture[str]) -> None:
        self.opens = dict(OPENS)
        self.entries: list[str] = []
        super().__init__(root, capsys)

    def write_ledger(self, *booked: tuple[str, str, str]) -> None:
        assert not booked
        opens = "".join(
            f"2020-01-01 open {account} {currencies}".rstrip() + "\n"
            for account, currencies in self.opens.items()
        )
        text = 'option "operating_currency" "EUR"\n' + opens + "".join(self.entries)
        self.ledger.write_text(text, encoding="utf-8")

    def configure(
        self,
        *names: str,
        currencies: dict[str, tuple[str, ...]] | None = None,
        knn: str = "",
    ) -> None:
        listed = {M: ("EUR", "GBP")} | (currencies or {})
        super().configure(*names, currencies=listed, knn=knn)

    def open(self, account: str, currencies: str) -> None:
        self.opens[account] = currencies
        self.write_ledger()

    def book(self, day: str, narration: str, account: str, amount: str = "10.00") -> None:
        """An entry that moves ``amount`` EUR from A to ``account``."""
        self.entries.append(
            f'{day} * "{narration}"\n  {A}  -{amount} EUR\n  {account}  {amount} EUR\n'
        )
        self.write_ledger()

    def write(self, day: str, narration: str, *postings: str) -> None:
        """An entry of the user's own with these posting lines."""
        lines = "".join(f"  {posting}\n" for posting in postings)
        self.entries.append(f'{day} * "{narration}"\n{lines}')
        self.write_ledger()

    def teach(self, memo: str, account: str) -> None:
        """Three lines of January approved to ``account``, from which kNN proposes it: the
        ledger's own transfers between sources are not learnt from, and ``decide`` now
        refuses such an approval, so it is set with SQL."""
        self.configure(knn=KNN)
        self.rules("")
        self.proposed(self.statement((memo, "-3.00"), (memo, "-4.00"), (memo, "-5.00")))
        self.sql("UPDATE proposals SET status = 'approved', approved_account = ?", account)

    def id_of(self, memo: str, text: str) -> str:
        """The ID the review shows the row of ``memo`` under."""
        proposal = self.row(memo)["proposal_id"]
        (found,) = [row_id for row_id in shown(text) if proposal.endswith(row_id)]
        return found

    def listed(self, memo: str, text: str) -> bool:
        proposal = self.row(memo)["proposal_id"]
        return any(proposal.endswith(row_id) for row_id in shown(text))

    def shown_as(self, memo: str, text: str) -> tuple[str, str]:
        return shown(text)[self.id_of(memo, text)]

    def comments(self, memo: str, text: str) -> list[str]:
        """The comment lines directly above the row's line."""
        row_id = self.id_of(memo, text)
        found: list[str] = []
        for line in text.splitlines():
            if line.split(" ", 1)[0] == row_id:
                return found
            found = [*found, line] if line.startswith("#   ") else []
        raise AssertionError("the row is not in the review file")

    def mark(self, text: str, memo: str, status: str, account: str | None = None) -> str:
        return marked(text, self.row(memo), status, account)

    def type_posting(self, text: str, memo: str, number: int, account: str) -> str:
        """``text`` with the account of one posting line of a split typed over."""
        row_id, lines = self.id_of(memo, text), text.split("\n")
        for index, line in enumerate(lines):
            found = _POSTING.fullmatch(line)
            if found and (found["id"], found["n"]) == (row_id, str(number)):
                lines[index] = found["head"] + account
                return "\n".join(lines)
        raise AssertionError("no such posting line")

    def write_split(self, text: str, memo: str, *parts: tuple[str, str]) -> str:
        """``text`` with a split of the user's own under the row of ``memo``: the source
        posting and ``parts``, each an amount and its account."""
        row_id = self.id_of(memo, text)
        lines = self.mark(text, memo, "a", "(split)").split("\n")
        at = next(i for i, line in enumerate(lines) if line.split(" ", 1)[0] == row_id)
        lines[at + 1 : at + 1] = [
            f"{row_id}.{n} > {amount} EUR {account}"
            for n, (amount, account) in enumerate((("-10,00", A), *parts))
        ]
        return "\n".join(lines)

    def refused(self, text: str) -> Result:
        """``decide`` refuses the file and records nothing."""
        before = self.snapshot()
        result = self.decide(text)
        assert result.code == 5, result
        assert self.snapshot() == before
        return result

    def recorded(self, text: str) -> Result:
        result = self.decide(text)
        assert result.code == 0, result.err
        return result

    def legs(self, memo: str) -> list[tuple[str, str, str]]:
        """What the gate stored for the row: account, currency and result."""
        stored = json.loads(self.row(memo)["fx_gate"])
        assert not any(":" in part for leg in stored for part in leg["account"]), stored
        return [(":".join(leg["account"]), leg["currency"], leg["result"]) for leg in stored]

    def splits(self, memo: str) -> list[tuple[str, int]]:
        stored = self.row(memo)["proposed_splits"]
        return [(":".join(p["account"]), p["amount_cents"]) for p in json.loads(stored)]

    def disposed(self, memo: str) -> tuple[str, str | None]:
        row = self.row(memo)
        return row["disposition"], row["queue_reason"]

    def assert_out_of_scope(self, memo: str) -> None:
        row = self.row(memo)
        assert self.disposed(memo) == ("out_of_scope", None), memo
        assert (row["proposed_account"], row["matched_entry"]) == (None, None), memo
        assert row["proposed_splits"] is not None, memo
        reserved = self.sql(
            "SELECT * FROM transfers_pending WHERE proposal_id = ?", row["proposal_id"]
        )
        assert reserved == [], memo


@pytest.fixture
def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Books:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg-config"))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    return Books(tmp_path, capsys)


@pytest.fixture(autouse=True)
def descriptor_1_restored() -> Iterator[None]:
    """The command leaves descriptor 1 on standard error; put it back after each test."""
    saved = os.dup(1)
    try:
        yield
    finally:
        os.dup2(saved, 1)
        os.close(saved)


def gate_comment(*legs: tuple[str, str]) -> str:
    return "#   FX gate: " + "; ".join(f"{account} EUR: {result}" for account, result in legs)


# --- 1. a deciding rule ------------------------------------------------------------------


@pytest.mark.parametrize("allows", ["GBP", ""], ids=["gbp-only", "no-currency"])
def test_a_deciding_rule_into_a_sterling_source_is_out_of_scope(
    world: Books, allows: str
) -> None:
    world.open(G, allows)
    world.rules(rule("to-pound", "TOPOUND", G) + rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("TOPOUND ONE", "-10.00"), ("GROCER ONE", "-7.00")))

    world.assert_out_of_scope("TOPOUND ONE")
    assert world.splits("TOPOUND ONE") == [(G, 1000)]
    assert world.legs("TOPOUND ONE") == [(G, "EUR", FX)]
    row = world.row("TOPOUND ONE")
    assert (row["method"], row["rule_id"]) == ("rule", "to-pound")
    text = world.review()
    assert not world.listed("TOPOUND ONE", text)
    assert world.disposed("GROCER ONE") == ("create", None)
    assert world.legs("GROCER ONE") == []


# --- 2. a guess --------------------------------------------------------------------------


def _not_auto(world: Books) -> str:
    world.rules(rule("to-pound", "AMAZON", G) + "auto = false\n")
    return "AMAZON ONE"


def _flagged(world: Books) -> str:
    world.rules('ambiguity_flags = ["AMAZON"]\n' + rule("to-pound", "AMAZON", G))
    return "AMAZON ONE"


def _stale(world: Books) -> str:
    """A mined rule without an acceptance record is stale (proposal 0004 section 4)."""
    mined = f'created-by = "mined"\nsource = "{A}"\nsign = "out"\n'
    world.rules(rule("to-pound", "AMAZON", G) + mined)
    return "AMAZON ONE"


def _neighbour(world: Books) -> str:
    world.teach("KAPPA SEND", G)
    return "KAPPA SEND"


@pytest.mark.parametrize(
    "guess",
    [_not_auto, _stale, _flagged, _neighbour],
    ids=["auto-false", "stale", "flag", "knn"],
)
def test_a_guess_into_a_sterling_source_is_queued_and_cannot_be_approved(
    world: Books, guess: Any
) -> None:
    world.open(G, "")
    memo = guess(world)
    world.proposed(world.statement((memo, "-10.00"), month=2))

    assert world.disposed(memo) == ("queue", POSSIBLE)
    assert world.legs(memo) == [(G, "EUR", FX)]
    assert world.row(memo)["proposed_account"] == G
    text = world.review()
    assert world.shown_as(memo, text) == ("?", G)
    assert world.comments(memo, text)[-1] == gate_comment((G, FX))
    refused = world.refused(world.mark(text, memo, "a"))
    assert EXCLUDED in refused.err
    world.recorded(world.mark(text, memo, "s"))
    assert world.row(memo)["status"] == "skipped"


@pytest.mark.parametrize(
    "guess",
    [_not_auto, _stale, _flagged, _neighbour],
    ids=["auto-false", "stale", "memo-rule-under-a-flag", "knn"],
)
def test_a_guess_whose_destination_validation_discards_is_gated_too(
    world: Books, guess: Any
) -> None:
    """G's ``open`` allows GBP only, so nothing is proposed; the comment names G."""
    memo = guess(world)
    world.proposed(world.statement((memo, "-10.00"), month=2))

    assert world.disposed(memo) == ("queue", POSSIBLE)
    assert world.row(memo)["proposed_account"] is None
    assert world.legs(memo) == [(G, "EUR", FX)]
    text = world.review()
    assert world.shown_as(memo, text) == ("?", "(none)")
    assert world.comments(memo, text)[-1] == gate_comment((G, FX))
    world.refused(world.mark(text, memo, "a"))


def test_a_creditor_id_rule_stands_above_the_ambiguity_flag(world: Books) -> None:
    creditor = "DE98ZZZ09999999999"  # the example ID the scheme's own documents use
    memo = f"CRED+{creditor} SVWZ+AMAZON ONE"
    world.rules(
        'ambiguity_flags = ["AMAZON"]\n'
        f'[[rule]]\nid = "creditor"\nmatch = {{ creditor_id = "{creditor}" }}\n'
        f'target = "{G}"\n'
    )
    world.proposed(world.statement((memo, "-10.00")))
    world.assert_out_of_scope(memo)
    assert world.legs(memo) == [(G, "EUR", FX)]


@pytest.mark.parametrize(
    ("legs", "passed"),
    [
        pytest.param(None, None, id="never-gated"),
        pytest.param([], True, id="passed"),
        pytest.param([((*G.split(":"),), "EUR", FX)], False, id="held"),
    ],
)
def test_the_review_row_carries_the_gates_answer(
    legs: list[tuple[tuple[str, ...], str, str]] | None, passed: bool | None
) -> None:
    """The renderer is asked: with the other gates not recorded, no row it writes is ``a``
    whatever this one says (#46)."""
    from autobook import staging  # noqa: PLC0415 - see the module docstring
    from autobook.pipeline import review_file  # noqa: PLC0415

    row = review_file._from_staging(
        staging.PendingProposal(
            source_account=A,
            line_key="T-1",
            proposal_id=staging.new_proposal_id(),
            post_date=datetime.date(2026, 1, 2),
            amount=-1000,
            currency="EUR",
            name="",
            raw_memo="OVER ONE",
            disposition="create",
            queue_reason=None,
            revision=0,
            proposed_account=FOOD,
            proposed_splits=None,
            method="rule",
            confidence=None,
            rule_id="over",
            fx_gate=None if legs is None else staging.dump_fx_gate(legs),
        )
    )
    assert (row.gates.fx_leg, row.gates.unqueued) == (passed, True)
    assert [leg.account for leg in row.fx_legs] == ([G] if legs else [])


def test_a_stored_result_that_cannot_be_read_is_not_shown_as_none_held(world: Books) -> None:
    world.rules(rule("over", "OVER", LOOSE))
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    world.sql("UPDATE proposals SET fx_gate = '{}'")
    result = world.run("review-file")
    assert (result.code, result.out) == (2, "")
    proposal = world.row("OVER ONE")["proposal_id"]
    assert f"the staged row {proposal} cannot be shown" in result.err


# --- 3. an account that is not imported --------------------------------------------------


@pytest.mark.parametrize("auto", ["true", "false"])
@pytest.mark.parametrize("target", [EURO, CARD])
def test_an_account_of_the_lines_currency_only_is_not_held(
    world: Books, target: str, auto: str
) -> None:
    world.rules(rule("over", "OVER", target) + f"auto = {auto}\n")
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    assert world.disposed("OVER ONE") == ("create", None)
    assert world.legs("OVER ONE") == []
    text = world.review()
    assert not any("FX gate" in line for line in text.splitlines())
    world.recorded(world.mark(text, "OVER ONE", "a"))
    assert world.row("OVER ONE")["status"] == "approved"


@pytest.mark.parametrize("target", [STERLING, ABROAD])
def test_a_deciding_rule_into_an_account_of_another_currency_is_out_of_scope(
    world: Books, target: str
) -> None:
    world.rules(rule("over", "OVER", target))
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    world.assert_out_of_scope("OVER ONE")
    assert world.legs("OVER ONE") == [(target, "EUR", FX)]
    assert world.splits("OVER ONE") == [(target, 1000)]


@pytest.mark.parametrize("target", [STERLING, ABROAD])
def test_a_guess_into_an_account_of_another_currency_is_a_possible_fx_leg(
    world: Books, target: str
) -> None:
    world.rules(rule("over", "OVER", target) + "auto = false\n")
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    assert world.disposed("OVER ONE") == ("queue", POSSIBLE)
    assert world.legs("OVER ONE") == [(target, "EUR", FX)]
    world.refused(world.mark(world.review(), "OVER ONE", "a"))


@pytest.mark.parametrize("auto", ["true", "false"])
@pytest.mark.parametrize("target", [LOOSE, SEVERAL, LOAN])
def test_an_account_whose_currency_is_unknown_is_queued_and_can_be_approved(
    world: Books, target: str, auto: str
) -> None:
    world.rules(rule("over", "OVER", target) + f"auto = {auto}\n")
    world.proposed(world.statement(("OVER ONE", "-10.00")))

    assert world.disposed("OVER ONE") == ("queue", UNKNOWN)
    assert world.legs("OVER ONE") == [(target, "EUR", UNKNOWN)]
    text = world.review()
    assert world.shown_as("OVER ONE", text) == ("?", target)
    assert world.comments("OVER ONE", text)[-1] == gate_comment((target, UNKNOWN))
    world.recorded(world.mark(text, "OVER ONE", "a"))
    row = world.row("OVER ONE")
    assert (row["status"], row["approved_account"]) == ("approved", target)


# --- 4. a source of two currencies -------------------------------------------------------


def test_a_line_into_a_source_of_two_currencies_is_out_of_scope(world: Books) -> None:
    world.rules(rule("over", "OVER", M))
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    world.assert_out_of_scope("OVER ONE")
    assert world.legs("OVER ONE") == [(M, "EUR", TWO)]


@pytest.mark.parametrize(
    ("lines", "currencies"),
    [
        pytest.param([], {"currency": "GBP"}, id="declared"),
        pytest.param([], {"balance_currency": "GBP"}, id="balance"),
        pytest.param([("ABROAD", "-1.00")], {"line_currency": "GBP"}, id="line"),
    ],
)
def test_a_currency_that_staging_holds_counts_for_a_source(
    world: Books, lines: list[tuple[str, str]], currencies: dict[str, Any]
) -> None:
    """B's statement was admitted while the configuration listed GBP, which it no longer
    does."""
    world.open(B, "EUR,GBP")
    world.configure(currencies={B: ("EUR", "GBP")})
    world.rules(rule("over", "OVER", B))
    world.proposed(world.statement(*lines, source=B, **currencies))
    world.configure()
    files = world.statement(("OVER ONE", "-10.00"), month=2)
    world.proposed(files)
    world.assert_out_of_scope("OVER ONE")
    assert world.legs("OVER ONE") == [(B, "EUR", TWO)]

    # `decide` reads the same currencies for an account typed over.
    world.rules(rule("over", "OVER", FOOD))
    world.proposed(files)
    text = world.review()
    assert world.shown_as("OVER ONE", text) == ("?", FOOD)
    assert EXCLUDED in world.refused(world.mark(text, "OVER ONE", "a", B)).err


# --- 5. every posting counts -------------------------------------------------------------


@pytest.mark.parametrize("allows", ["GBP", ""], ids=["gbp-only", "no-currency"])
def test_one_part_of_a_split_holds_the_whole_row(world: Books, allows: str) -> None:
    world.open(G, allows)
    world.rules(split_rule("part", "PART", FEES, G))
    world.proposed(world.statement(("PART ONE", "-10.00")))
    world.assert_out_of_scope("PART ONE")
    assert world.splits("PART ONE") == [(FEES, 100), (G, 900)]
    assert world.legs("PART ONE") == [(G, "EUR", FX)]


def test_one_part_of_a_guessed_split_queues_the_whole_row(world: Books) -> None:
    world.open(G, "")
    world.rules(split_rule("part", "PART", FEES, G) + "auto = false\n")
    world.proposed(world.statement(("PART ONE", "-10.00")))
    assert world.disposed("PART ONE") == ("queue", POSSIBLE)
    text = world.review()
    assert world.shown_as("PART ONE", text) == ("?", "(split)")
    assert world.comments("PART ONE", text)[-1] == gate_comment((G, FX))
    world.refused(world.mark(text, "PART ONE", "a"))


def test_every_part_has_its_own_result(world: Books) -> None:
    world.rules(split_rule("part", "PART", LOOSE, SEVERAL))
    world.proposed(world.statement(("PART ONE", "-10.00")))
    assert world.disposed("PART ONE") == ("queue", UNKNOWN)
    assert world.legs("PART ONE") == [(LOOSE, "EUR", UNKNOWN), (SEVERAL, "EUR", UNKNOWN)]
    text = world.review()
    assert world.comments("PART ONE", text)[-1] == gate_comment(
        (LOOSE, UNKNOWN), (SEVERAL, UNKNOWN)
    )


def test_an_fx_leg_beside_an_unknown_currency_puts_the_row_out_of_scope(
    world: Books,
) -> None:
    world.open(G, "")
    world.rules(split_rule("part", "PART", G, LOOSE))
    world.proposed(world.statement(("PART ONE", "-10.00")))
    world.assert_out_of_scope("PART ONE")
    assert world.legs("PART ONE") == [(LOOSE, "EUR", UNKNOWN), (G, "EUR", FX)]


@pytest.mark.parametrize(("first", "rest"), [(G, LOOSE), (LOOSE, G)])
def test_a_guessed_fx_leg_beside_an_unknown_currency_cannot_be_approved(
    world: Books, first: str, rest: str
) -> None:
    """The unknown currency alone could be: the worst leg decides, wherever it stands."""
    world.open(G, "")
    world.rules(split_rule("part", "PART", first, rest) + "auto = false\n")
    world.proposed(world.statement(("PART ONE", "-10.00")))
    assert world.disposed("PART ONE") == ("queue", POSSIBLE)
    text = world.review()
    assert world.comments("PART ONE", text)[-1] == gate_comment((LOOSE, UNKNOWN), (G, FX))
    assert EXCLUDED in world.refused(world.mark(text, "PART ONE", "a")).err


def test_a_typed_fx_leg_beside_an_unknown_currency_refuses_the_file(world: Books) -> None:
    world.open(G, "")
    world.rules(split_rule("part", "PART", LOOSE, FOOD))
    world.proposed(world.statement(("PART ONE", "-10.00")))
    text = world.mark(world.review(), "PART ONE", "a")
    assert EXCLUDED in world.refused(world.type_posting(text, "PART ONE", 2, G)).err


def test_postings_that_cancel_out_in_an_account_are_no_leg(world: Books) -> None:
    """In an entry of the user's own: it is matched, though LOOSE names no currency."""
    world.write(
        "2026-01-02",
        "by hand",
        f"{A}  -10.00 EUR",
        f"{LOOSE}  2.00 EUR",
        f"{LOOSE}  -2.00 EUR",
        f"{FOOD}  10.00 EUR",
    )
    world.rules(rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("GROCER ONE", "-10.00")))
    row = world.row("GROCER ONE")
    assert (row["disposition"], row["match_source"]) == ("match_existing", "search")
    assert world.legs("GROCER ONE") == []  # stored: the gate looked at the match


def test_parts_that_do_not_cancel_out_are_one_leg(world: Books) -> None:
    world.write(
        "2026-01-02",
        "by hand",
        f"{A}  -10.00 EUR",
        f"{LOOSE}  2.00 EUR",
        f"{LOOSE}  -1.99 EUR",
        f"{FOOD}  9.99 EUR",
    )
    world.rules(rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("GROCER ONE", "-10.00")))
    assert world.disposed("GROCER ONE") == ("queue", UNCONFIRMED)


def test_income_expenses_and_equity_are_never_held(world: Books) -> None:
    world.rules(
        rule("income", "PAY", INCOME)
        + rule("equity", "DRAW", EQUITY)
        + split_rule("part", "PART", FEES, FOOD)
    )
    world.proposed(
        world.statement(("PAY ONE", "10.00"), ("DRAW ONE", "-5.00"), ("PART ONE", "-9.00"))
    )
    for memo in ("PAY ONE", "DRAW ONE", "PART ONE"):
        assert world.row(memo)["queue_reason"] is None, memo
        assert world.legs(memo) == [], memo


def test_an_expense_account_of_another_currency_is_not_the_gates_matter(world: Books) -> None:
    """Validation queues the row, as before, and names the rule in the reason only."""
    world.open(FEES, "GBP")
    world.rules(rule("over", "OVER", FEES))
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    assert world.disposed("OVER ONE") == ("queue", "currency-not-allowed: over")
    assert world.legs("OVER ONE") == []
    row = world.row("OVER ONE")
    assert (row["method"], row["rule_id"]) == (None, None)


def test_a_clearing_account_is_never_held() -> None:
    """No command can name one before #127, so the gate itself is asked."""
    from autobook.pipeline import fx_gate  # noqa: PLC0415 - see the module docstring

    path = tuple(STERLING.split(":"))
    others = {STERLING: ("GBP",)}
    known = fx_gate.Accounts({A: ("EUR",)}, others)
    clearing = fx_gate.Accounts({A: ("EUR",)}, others, frozenset({STERLING}))
    assert fx_gate.held_legs(A, [(path, "EUR", 1000)], known) != ()
    assert fx_gate.held_legs(A, [(path, "EUR", 1000)], clearing) == ()


def test_the_posting_of_the_line_itself_is_no_leg() -> None:
    """Apply will ask the gate about whole entries (#38). Here of a source of two
    currencies, whose postings to other accounts of the user's all touch two."""
    from autobook.pipeline import fx_gate  # noqa: PLC0415 - see the module docstring

    known = fx_gate.Accounts({M: ("EUR", "GBP")}, {EURO: ("EUR",)})
    own, food, euro = (tuple(name.split(":")) for name in (M, FOOD, EURO))
    assert fx_gate.held_legs(M, [(own, "EUR", -9), (food, "EUR", 9)], known) == ()
    assert fx_gate.held_legs(M, [(own, "EUR", -9), (euro, "EUR", 9)], known) == (
        fx_gate.Leg(euro, "EUR", TWO),
    )


@pytest.mark.parametrize("worst", [FX, TWO])
def test_the_worst_leg_and_who_decided_make_the_row(worst: str) -> None:
    """The table of proposal 0005 section 7, as the one decision that every caller asks."""
    from autobook.pipeline import fx_gate  # noqa: PLC0415 - see the module docstring

    unknown, held = (
        fx_gate.Leg((*path.split(":"),), "EUR", result)
        for path, result in ((LOOSE, UNKNOWN), (G, worst))
    )
    for legs in ([held], [held, unknown], [unknown, held]):
        assert fx_gate.verdict(legs, deciding=True) == fx_gate.Verdict("out_of_scope")
        possible = fx_gate.Verdict("queue", POSSIBLE)
        assert fx_gate.verdict(legs, deciding=False) == possible
    for deciding in (True, False):
        only = fx_gate.Verdict("queue", UNKNOWN)
        assert fx_gate.verdict([unknown], deciding=deciding) == only
        assert fx_gate.verdict([], deciding=deciding) is None


# --- 6. the counterpart ------------------------------------------------------------------


@pytest.mark.parametrize("allows", ["GBP", ""], ids=["discarded", "proposed"])
def test_the_counterpart_of_a_held_row_is_not_bookable(world: Books, allows: str) -> None:
    """The split posts 1.00 to G, which the gate holds, and the rest to B."""
    world.open(G, allows)
    world.rules(split_rule("part", "PART", G, B) + rule("back", "BACK", A))
    world.proposed(
        world.statement(("PART ONE", "-10.00")),
        world.statement(("BACK ONE", "9.00"), source=B),
    )
    world.assert_out_of_scope("PART ONE")
    assert world.disposed("BACK ONE") == ("queue", NOT_BOOKABLE)
    assert world.sql("SELECT * FROM transfers_pending") == []


@pytest.mark.parametrize(
    ("other", "auto", "disposition"),
    [
        pytest.param(STERLING, "true", "out_of_scope", id="excluded-by-no-source"),
        pytest.param(G, "false", "queue", id="guess-discarded"),
        pytest.param(LOOSE, "true", "queue", id="unknown"),
    ],
)
def test_the_counterpart_waits_whatever_holds_the_row(
    world: Books, other: str, auto: str, disposition: str
) -> None:
    world.rules(
        split_rule("part", "PART", other, B) + f"auto = {auto}\n" + rule("back", "BACK", A)
    )
    world.proposed(
        world.statement(("PART ONE", "-10.00")),
        world.statement(("BACK ONE", "9.00"), source=B),
    )
    assert world.row("PART ONE")["disposition"] == disposition
    assert world.disposed("BACK ONE") == ("queue", NOT_BOOKABLE)
    assert world.sql("SELECT * FROM transfers_pending") == []


def test_a_counterpart_of_two_currencies_keeps_its_own_reason(world: Books) -> None:
    world.rules(rule("over", "OVER", M) + rule("back", "BACK", A))
    world.proposed(
        world.statement(("OVER ONE", "-10.00")),
        world.statement(("BACK ONE", "10.00"), source=M),
    )
    world.assert_out_of_scope("OVER ONE")
    assert world.disposed("BACK ONE") == ("queue", MULTI_REASON)


@pytest.mark.parametrize(
    ("rules", "booked", "found"),
    [
        pytest.param(TO_POUND, (), ("out_of_scope", None), id="excluded"),
        pytest.param(TO_POUND + "auto = false\n", (), ("queue", POSSIBLE), id="possible"),
        pytest.param(rule("over", "OVER", LOOSE), (), ("queue", UNKNOWN), id="unknown"),
        pytest.param(
            rule("over", "OVER", FOOD),
            (f"{A}  -10.00 EUR", f"{LOOSE}  10.00 EUR"),
            ("queue", UNCONFIRMED),
            id="booked-by-hand",
        ),
        pytest.param(
            rule("over", "OVER", FOOD),
            (f"{A}  -10.00 EUR", f"{G}  8.50 GBP @@ 10.00 EUR"),
            ("queue", CONVERSION),
            id="converted-by-hand",
        ),
    ],
)
def test_a_held_line_is_not_booked_from_the_other_account(
    world: Books, rules: str, booked: tuple[str, ...], found: tuple[str, str | None]
) -> None:
    """B's line would move A by the held line's amount. No posting of the held row says so:
    its rule, or the entry, leads elsewhere."""
    if booked:
        world.write("2026-01-02", "by hand", *booked)
    world.rules(rules + BACK)
    files = (
        world.statement(("OVER ONE", "-10.00")),
        world.statement(("BACK ONE", "10.00"), source=B),
    )
    world.proposed(*files)

    assert world.disposed("OVER ONE") == found
    assert world.disposed("BACK ONE") == ("queue", NOT_BOOKABLE)
    assert world.row("BACK ONE")["proposed_account"] == A
    assert world.sql("SELECT * FROM transfers_pending") == []


def test_a_line_booked_by_hand_as_told_is_not_booked_again_from_the_other_account(
    world: Books,
) -> None:
    world.rules(TO_POUND + BACK)
    files = (
        world.statement(("OVER ONE", "-10.00")),
        world.statement(("BACK ONE", "10.00"), source=B),
    )
    assert world.propose(*files).err == BOOK_THEM.format(1)
    world.write("2026-01-02", "by hand", f"{A}  -10.00 EUR @@ 8.50 GBP", f"{G}  8.50 GBP")
    assert world.propose(*files).err == CHECK_THEM.format(1)
    world.assert_out_of_scope("OVER ONE")
    assert world.disposed("BACK ONE") == ("queue", NOT_BOOKABLE)


@pytest.mark.parametrize(
    ("amount", "month"),
    [("9.99", 1), ("10.00", 2), ("-10.00", 1)],
    ids=["amount", "date", "sign"],
)
def test_a_line_that_is_not_the_other_side_of_a_held_one_is_created(
    world: Books, amount: str, month: int
) -> None:
    world.rules(TO_POUND + BACK)
    world.proposed(
        world.statement(("OVER ONE", "-10.00")),
        world.statement(("BACK ONE", amount), source=B, month=month),
    )
    world.assert_out_of_scope("OVER ONE")
    assert world.disposed("BACK ONE") == ("create", None)


@pytest.mark.parametrize(("first", "kept"), [(A, "SAVE ONE"), (B, "BACK ONE")])
def test_a_held_line_does_not_stop_a_transfer_whose_two_sides_are_there(
    world: Books, first: str, kept: str
) -> None:
    """A has another line of that amount, which posts into B: that one is the other side,
    whichever of the two sides is kept."""
    world.configure(first, *(name for name in (A, B, G, M) if name != first))
    world.rules(TO_POUND + BACK + rule("save", "SAVE", B))
    result = world.propose(
        world.statement(("OVER ONE", "-10.00"), ("SAVE ONE", "-10.00")),
        world.statement(("BACK ONE", "10.00"), source=B),
    )
    waits = "BACK ONE" if kept == "SAVE ONE" else "SAVE ONE"
    assert world.disposed(kept) == ("create", None)
    assert world.disposed(waits) == ("queue", PENDING)
    world.assert_out_of_scope("OVER ONE")
    assert result.err == BOOK_THEM.format(1)


def test_a_held_line_queues_a_split_that_has_only_its_other_line(world: Books) -> None:
    """The split books a line of B, which is there and leads back, and one of G, whose rule
    leads elsewhere. G is a source in EUR here."""
    world.open(G, "EUR")
    world.configure(A, B, G, currencies={G: ("EUR",)})
    world.rules(split_rule("part", "PART", B, G) + BACK + rule("over", "OVER", STERLING))
    world.proposed(
        world.statement(("PART ONE", "-10.00")),
        world.statement(("BACK ONE", "1.00"), source=B),
        world.statement(("OVER ONE", "9.00"), source=G),
    )
    world.assert_out_of_scope("OVER ONE")
    assert world.disposed("PART ONE") == ("queue", NOT_BOOKABLE)
    assert world.disposed("BACK ONE") == ("queue", PENDING)
    assert world.sql("SELECT * FROM transfers_pending") == []


def _approve_back(world: Books, rules: str) -> None:
    """B's line is approved into A before A's own line of that amount arrives."""
    world.rules(rules + BACK)
    world.proposed(world.statement(("BACK ONE", "10.00"), source=B))
    world.recorded(world.mark(world.review(), "BACK ONE", "a"))


@pytest.mark.parametrize(
    ("rules", "reason"),
    [
        pytest.param(TO_POUND, PENDING, id="excluded"),
        pytest.param(TO_POUND + "auto = false\n", f"{POSSIBLE}; {PENDING}", id="possible"),
        pytest.param(rule("over", "OVER", LOOSE), f"{UNKNOWN}; {PENDING}", id="unknown"),
    ],
)
@pytest.mark.parametrize("allows", ["GBP", ""], ids=["discarded", "proposed"])
def test_a_held_line_that_an_approved_transfer_books_is_listed(
    world: Books, rules: str, reason: str, allows: str
) -> None:
    """The user is not told to book it by hand, and can see why it is not booked."""
    world.open(G, allows)
    _approve_back(world, rules)
    approved = world.row("BACK ONE")
    result = world.propose(world.statement(("OVER ONE", "-10.00")))

    assert (result.code, result.err) == (0, "")
    assert world.disposed("OVER ONE") == ("queue", reason)
    assert world.row("OVER ONE")["proposed_splits"] is None
    text = world.review()
    comments = world.comments("OVER ONE", text)
    assert f"#   queued: {reason}" in comments
    assert comments[-1].startswith("#   FX gate: ")
    assert world.row("BACK ONE") == approved
    (held,) = world.sql("SELECT * FROM transfers_pending")
    assert (held["counterpart_account"], held["amount"]) == (A, -1000)
    assert held["proposal_id"] == approved["proposal_id"]


def test_an_out_of_scope_line_is_listed_while_its_other_side_is_approved(
    world: Books,
) -> None:
    world.rules(TO_POUND + BACK)
    files = (
        world.statement(("OVER ONE", "-10.00")),
        world.statement(("BACK ONE", "10.00"), source=B),
    )
    assert world.propose(*files).err == BOOK_THEM.format(1)
    world.assert_out_of_scope("OVER ONE")
    text = world.review()
    assert not world.listed("OVER ONE", text)
    revision = world.row("OVER ONE")["revision"]

    world.recorded(world.mark(text, "BACK ONE", "a"))
    assert world.propose(*files).err == ""
    assert world.disposed("OVER ONE") == ("queue", PENDING)
    assert world.row("OVER ONE")["revision"] == revision + 1
    assert world.listed("OVER ONE", world.review())

    # The approval withdrawn, the line has to be booked by hand again.
    world.recorded(world.mark(text, "BACK ONE", "?"))
    assert world.propose(*files).err == BOOK_THEM.format(1)
    world.assert_out_of_scope("OVER ONE")
    assert world.disposed("BACK ONE") == ("queue", NOT_BOOKABLE)


@pytest.mark.parametrize("copies", [1, 2], ids=["one-entry", "several-entries"])
def test_a_line_booked_by_hand_and_approved_from_its_other_side_says_both(
    world: Books, copies: int
) -> None:
    _approve_back(world, TO_POUND)
    for number in range(copies):
        world.book("2026-01-02", f"by hand {number}", FOOD)
    result = world.propose(world.statement(("OVER ONE", "-10.00")))
    assert result.err == ""
    comments = world.comments("OVER ONE", world.review())
    if copies == 1:
        assert world.disposed("OVER ONE") == ("queue", PENDING)
        assert MAY_BE_BOOKED in comments
    else:
        assert world.disposed("OVER ONE") == ("queue", f"{AMBIGUOUS}; {PENDING}")
        assert MAY_BE_BOOKED not in comments


@pytest.mark.parametrize(
    ("amount", "month"),
    [("-9.99", 1), ("-10.00", 2), ("10.00", 1)],
    ids=["amount", "date", "sign"],
)
def test_a_held_line_that_no_approved_row_books_stays_out_of_scope(
    world: Books, amount: str, month: int
) -> None:
    _approve_back(world, TO_POUND)
    result = world.propose(world.statement(("OVER ONE", amount), month=month))
    world.assert_out_of_scope("OVER ONE")
    assert result.err == BOOK_THEM.format(1)


@pytest.mark.parametrize(
    ("over", "other", "amount"),
    [
        pytest.param(split_rule("over", "OVER", G, B), "REFUND ONE", "9.00", id="posted-to"),
        pytest.param(TO_POUND, "BACK TWO", "10.00", id="posts-into-it"),
    ],
)
def test_a_line_whose_other_side_is_approved_holds_no_other_line(
    world: Books, over: str, other: str, amount: str
) -> None:
    """A's line holds B's second line too, which gets the split's 9.00 or would move A by
    the same 10.00, until B's first line is approved into A."""
    world.rules(over + BACK + rule("refund", "REFUND", FOOD))
    files = (
        world.statement(("OVER ONE", "-10.00")),
        world.statement(("BACK ONE", "10.00"), (other, amount), source=B),
    )
    world.proposed(*files)
    world.assert_out_of_scope("OVER ONE")
    for memo in ("BACK ONE", other):
        assert world.disposed(memo) == ("queue", NOT_BOOKABLE), memo

    world.recorded(world.mark(world.review(), "BACK ONE", "a"))
    world.proposed(*files)
    assert world.disposed("OVER ONE") == ("queue", PENDING)
    assert world.disposed(other) == ("create", None)


# --- 6, continued: a source that left the configuration ----------------------------------


def _removed_source(world: Books) -> str:
    """B's line is out of scope, and then B leaves the configuration."""
    world.rules(TO_POUND + rule("save", "SAVE", B))
    files = world.statement(("OVER ONE", "-10.00"), source=B)
    world.proposed(files)
    world.assert_out_of_scope("OVER ONE")
    world.configure(A, G, M)
    return files


def test_a_held_line_of_a_removed_source_is_not_booked_from_the_other_account(
    world: Books,
) -> None:
    _removed_source(world)
    result = world.propose(world.statement(("SAVE ONE", "10.00")))
    world.assert_out_of_scope("OVER ONE")
    assert result.err == BOOK_THEM.format(1)
    assert world.disposed("SAVE ONE") == ("queue", NOT_BOOKABLE)
    assert world.sql("SELECT * FROM transfers_pending") == []


def test_a_held_line_of_a_removed_source_is_listed_once_its_other_side_is_approved(
    world: Books,
) -> None:
    _removed_source(world)
    files = world.statement(("SAVE ONE", "10.00"))
    world.proposed(files)
    world.recorded(world.mark(world.review(), "SAVE ONE", "a"))
    result = world.propose(files)
    assert (result.code, result.err) == (0, "")
    assert world.disposed("OVER ONE") == ("queue", NOT_CONFIGURED)
    assert world.listed("OVER ONE", world.review())


def test_a_held_line_is_listed_though_the_source_of_its_approved_other_side_is_gone(
    world: Books,
) -> None:
    """The approved row reserves nothing then, but it is still the user's decision."""
    _approve_back(world, TO_POUND)
    world.configure(A, G, M)
    result = world.propose(world.statement(("OVER ONE", "-10.00")))
    assert (result.code, result.err) == (0, "")
    assert world.disposed("OVER ONE") == ("queue", PENDING)
    assert world.sql("SELECT * FROM transfers_pending") == []


# --- 7. an early match is provisional ----------------------------------------------------


def test_an_entry_that_a_held_row_leaves_is_matched_in_the_same_run(world: Books) -> None:
    world.book("2026-01-02", "by hand", FOOD)
    world.rules(rule("to-pound", "TOPOUND", G) + rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("TOPOUND ONE", "-10.00"), ("GROCER TWO", "-10.00")))

    world.assert_out_of_scope("TOPOUND ONE")
    later = world.row("GROCER TWO")
    assert (later["disposition"], later["match_source"]) == ("match_existing", "search")
    assert later["matched_entry"] is not None


def test_a_held_row_waits_for_any_entry_the_other_rows_leave(world: Books) -> None:
    """The second line fits both entries. The first line has the earlier one at first, and
    the last line takes the later one in the end, which leaves the earlier one free."""
    world.book("2026-01-01", "first", FOOD)
    world.book("2026-01-07", "second", FOOD)
    _not_auto(world)
    fill = [(f"FILL {n}", f"-1.{n:02d}") for n in range(3, 12)]
    lines = [("AMAZON ONE", "-10.00"), ("AMAZON TWO", "-10.00"), *fill, ("GROCER", "-10.00")]
    world.proposed(world.statement(*lines))

    assert world.row("GROCER")["disposition"] == "match_existing"
    text = world.review()
    for memo in ("AMAZON ONE", "AMAZON TWO"):
        assert TO_CONFIRM in world.refused(world.mark(text, memo, "a", FOOD)).err


@pytest.mark.parametrize(
    "guess",
    [_not_auto, _stale, _flagged, _neighbour],
    ids=["auto-false", "stale", "flag", "knn"],
)
def test_a_row_whose_own_guess_is_held_is_not_matched(world: Books, guess: Any) -> None:
    world.open(G, "")
    memo = guess(world)
    world.book("2026-02-02", "by hand", FOOD)
    world.proposed(world.statement((memo, "-10.00"), month=2))

    assert world.disposed(memo) == ("queue", POSSIBLE)
    assert world.row(memo)["matched_entry"] is None
    refused = world.refused(world.mark(world.review(), memo, "a", FOOD))
    assert TO_CONFIRM in refused.err


@pytest.mark.parametrize("target", [G, LOOSE, M], ids=["fx-leg", "unknown", "two-currencies"])
def test_a_row_whose_one_candidate_is_held_waits_for_confirmation(
    world: Books, target: str
) -> None:
    """The entry books the line into ``target``; the rule books it to an expense."""
    world.open(G, "")
    world.book("2026-01-02", "by hand", target)
    world.rules(rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("GROCER ONE", "-10.00")))

    row = world.row("GROCER ONE")
    assert world.disposed("GROCER ONE") == ("queue", UNCONFIRMED)
    assert (row["matched_entry"], row["match_source"]) == (None, None)
    assert row["proposed_account"] == FOOD
    text = world.review()
    assert world.shown_as("GROCER ONE", text) == ("?", FOOD)
    for account in (None, FEES):
        refused = world.refused(world.mark(text, "GROCER ONE", "a", account))
        assert TO_CONFIRM in refused.err
    world.recorded(text)
    assert world.row("GROCER ONE")["status"] == "pending"
    world.recorded(world.mark(text, "GROCER ONE", "s"))
    assert world.row("GROCER ONE")["status"] == "skipped"


@pytest.mark.parametrize(
    ("other", "reason"),
    [
        pytest.param(f"{G}  8.50 GBP @@ 10.00 EUR", CONVERSION, id="into-sterling"),
        pytest.param(f"{M}  8.50 GBP @@ 10.00 EUR", CONVERSION, id="into-two-currencies"),
        pytest.param(f"{FOOD}  8.50 GBP @@ 10.00 EUR", CONVERSION, id="paid-abroad"),
        # A price in a currency of no source may be a security's: trade evidence.
        pytest.param(f"{LOOSE}  10.00 EUR @ 1.10 CHF", TRADE, id="trade-evidence"),
    ],
)
def test_nothing_is_created_beside_the_conversion_the_user_booked(
    world: Books, other: str, reason: str
) -> None:
    """The search itself queues such an entry, so no match is dropped (proposal 0005
    section 7: any candidate that moves more than one currency needs the user)."""
    source = f"{A}  -10.00 EUR" + (" @ 1.10 CHF" if "CHF" in other else "")
    world.write("2026-01-02", "by hand", source, other)
    world.rules(rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("GROCER ONE", "-10.00"), ("GROCER TWO", "-7.00")))

    assert world.disposed("GROCER ONE") == ("queue", reason)
    row = world.row("GROCER ONE")
    assert (row["matched_entry"], row["match_held"]) == (None, 1)
    text = world.mark(world.review(), "GROCER TWO", "a")
    # The reason tells of the entry already, as it did before the gate.
    assert world.comments("GROCER ONE", text) == ["#   rule grocer", f"#   queued: {reason}"]
    for account in (None, FEES):
        refused = world.refused(world.mark(text, "GROCER ONE", "a", account))
        assert TO_CONFIRM in refused.err
    world.recorded(world.mark(text, "GROCER ONE", "s"))
    assert world.row("GROCER ONE")["status"] == "skipped"
    assert world.row("GROCER TWO")["status"] == "approved"


def test_a_guess_beside_a_conversion_is_told_as_a_guess_and_refused(world: Books) -> None:
    """The row's own postings are held, which is the reason; a comment tells of the entry."""
    memo = _not_auto(world)
    world.write("2026-01-02", "by hand", f"{A}  -10.00 EUR @@ 8.50 GBP", f"{G}  8.50 GBP")
    world.proposed(world.statement((memo, "-10.00")))
    assert world.disposed(memo) == ("queue", POSSIBLE)
    text = world.review()
    assert world.comments(memo, text)[-2:] == [MAY_BE_BOOKED, gate_comment((G, FX))]
    refused = world.refused(world.mark(text, memo, "a", FOOD))
    assert TO_CONFIRM in refused.err


@pytest.mark.parametrize(
    ("target", "reason"), [(G, POSSIBLE), (LOOSE, UNKNOWN)], ids=["possible", "unknown"]
)
def test_a_held_row_that_fits_several_entries_has_both_reasons(
    world: Books, target: str, reason: str
) -> None:
    """Several candidates bar no `a` (#299), so only the reason tells of them."""
    world.open(G, "")
    world.rules(rule("over", "OVER", target) + "auto = false\n")
    world.book("2026-01-01", "first", FOOD)
    world.book("2026-01-02", "second", FEES)
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    assert world.disposed("OVER ONE") == ("queue", f"{reason}; {AMBIGUOUS}")
    assert MAY_BE_BOOKED not in world.comments("OVER ONE", world.review())


@pytest.mark.parametrize("booked", [LOOSE, FOOD], ids=["both-held", "only-the-proposal"])
def test_the_review_says_that_a_row_of_unknown_currency_may_be_booked(
    world: Books, booked: str
) -> None:
    """`a` is accepted on such a row elsewhere, so the reason alone would mislead."""
    world.rules(rule("over", "OVER", LOOSE))
    world.book("2026-01-02", "by hand", booked)
    world.proposed(world.statement(("OVER ONE", "-10.00"), ("OVER TWO", "-7.00")))

    row = world.row("OVER ONE")
    assert world.disposed("OVER ONE") == ("queue", UNKNOWN)
    assert (row["matched_entry"], row["match_source"]) == (None, None)
    text = world.review()
    assert MAY_BE_BOOKED in world.comments("OVER ONE", text)
    assert MAY_BE_BOOKED not in world.comments("OVER TWO", text)
    refused = world.refused(world.mark(text, "OVER ONE", "a"))
    assert TO_CONFIRM in refused.err
    world.recorded(world.mark(text, "OVER TWO", "a"))


def test_a_held_row_that_fits_two_entries_in_the_end_still_waits(world: Books) -> None:
    """The second line fits both entries. The first line has one of them in the first
    search, so the second line's match is the other; then both matches are dropped."""
    world.book("2026-01-01", "first", FOOD)
    world.book("2026-01-07", "second", FOOD)
    _not_auto(world)
    world.proposed(world.statement(("AMAZON ONE", "-10.00"), ("AMAZON TWO", "-10.00")))
    text = world.review()
    for memo in ("AMAZON ONE", "AMAZON TWO"):
        assert TO_CONFIRM in world.refused(world.mark(text, memo, "a", FOOD)).err


def test_an_ordinary_entry_that_is_trade_evidence_does_not_bar_a_create(world: Books) -> None:
    """The gate holds nothing of it, so the row is as it was before the gate."""
    world.write(
        "2026-01-02", "by hand", f"{A}  -10.00 EUR @ 1.10 CHF", f"{FOOD}  10.00 EUR @ 1.10 CHF"
    )
    world.rules(rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("GROCER ONE", "-10.00")))
    assert world.disposed("GROCER ONE") == ("queue", TRADE)
    world.recorded(world.mark(world.review(), "GROCER ONE", "a"))
    assert world.row("GROCER ONE")["status"] == "approved"


@pytest.mark.parametrize("allows", ["GBP", ""], ids=["discarded", "proposed"])
def test_a_line_booked_by_hand_after_it_was_out_of_scope_is_not_matched(
    world: Books, allows: str
) -> None:
    world.open(G, allows)
    world.rules(rule("to-pound", "TOPOUND", G))
    files = world.statement(("TOPOUND ONE", "-10.00"))
    world.proposed(files)
    world.assert_out_of_scope("TOPOUND ONE")

    world.book("2026-01-02", "by hand", FOOD)
    world.proposed(files)
    world.assert_out_of_scope("TOPOUND ONE")


# --- 8. typed over -----------------------------------------------------------------------


def _two_lines(world: Books) -> str:
    world.rules(rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("GROCER ONE", "-10.00"), ("GROCER TWO", "-7.00")))
    return world.review()


@pytest.mark.parametrize("target", [G, STERLING, M, ABROAD])
def test_typing_over_to_an_fx_leg_refuses_the_file(world: Books, target: str) -> None:
    world.open(G, "")
    text = world.mark(_two_lines(world), "GROCER TWO", "a")
    refused = world.refused(world.mark(text, "GROCER ONE", "a", target))
    assert EXCLUDED in refused.err


@pytest.mark.parametrize("target", [LOOSE, SEVERAL, LOAN])
def test_typing_over_to_an_unknown_currency_keeps_the_edit_and_approves_nothing(
    world: Books, target: str
) -> None:
    text = world.mark(_two_lines(world), "GROCER TWO", "a")
    row_id = world.id_of("GROCER ONE", text)
    result = world.recorded(world.mark(text, "GROCER ONE", "a", target))

    assert (
        f"row {row_id}: not approved, its edit is kept; the `open` directive of the account it"
        " books to should name the row's currency\n"
    ) in result.err
    for value in ("GROCER", "10,00", target):
        assert value not in result.err
    row = world.row("GROCER ONE")
    assert (row["status"], row["approved_account"]) == ("pending", None)
    assert json.loads(row["human_correction"])["saved"] == target.split(":")
    assert world.row("GROCER TWO")["status"] == "approved"

    world.open(target, "EUR")
    again = world.review()
    world.recorded(world.mark(again, "GROCER ONE", "a", target))
    row = world.row("GROCER ONE")
    assert (row["status"], row["approved_account"]) == ("approved", target)


def test_a_result_shown_for_one_account_does_not_cover_another(world: Books) -> None:
    world.rules(rule("over", "OVER", LOOSE))
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    text = world.review()
    assert world.comments("OVER ONE", text)[-1] == gate_comment((LOOSE, UNKNOWN))
    result = world.recorded(world.mark(text, "OVER ONE", "a", SEVERAL))
    assert "not approved" in result.err
    row = world.row("OVER ONE")
    assert (row["status"], row["approved_account"]) == ("pending", None)
    assert json.loads(row["human_correction"])["saved"] == SEVERAL.split(":")


def test_a_result_that_was_shown_does_not_hold_an_edit_of_another_part(world: Books) -> None:
    world.rules(split_rule("part", "PART", FEES, LOOSE))
    world.proposed(world.statement(("PART ONE", "-10.00")))
    text = world.mark(world.review(), "PART ONE", "a")
    world.recorded(world.type_posting(text, "PART ONE", 1, FOOD))
    row = world.row("PART ONE")
    assert row["status"] == "approved"
    assert [p["account"] for p in json.loads(row["approved_splits"])] == [
        FOOD.split(":"),
        LOOSE.split(":"),
    ]


def test_typing_over_to_an_expense_is_accepted(world: Books) -> None:
    text = _two_lines(world)
    world.recorded(world.mark(text, "GROCER ONE", "a", FEES))
    row = world.row("GROCER ONE")
    assert (row["status"], row["approved_account"]) == ("approved", FEES)


def _split(world: Books) -> str:
    world.rules(split_rule("part", "PART", FEES, FOOD))
    world.proposed(world.statement(("PART ONE", "-10.00")))
    return world.mark(world.review(), "PART ONE", "a")


@pytest.mark.parametrize("target", [G, STERLING, M])
def test_a_split_part_typed_over_to_an_fx_leg_refuses_the_file(
    world: Books, target: str
) -> None:
    world.open(G, "")
    text = _split(world)
    refused = world.refused(world.type_posting(text, "PART ONE", 2, target))
    assert EXCLUDED in refused.err


def test_a_split_part_typed_over_to_an_unknown_currency_approves_nothing(
    world: Books,
) -> None:
    result = world.recorded(world.type_posting(_split(world), "PART ONE", 2, LOOSE))
    assert "not approved" in result.err
    row = world.row("PART ONE")
    assert (row["status"], row["approved_splits"]) == ("pending", None)
    assert LOOSE.split(":") in [
        p["account"] for p in json.loads(row["human_correction"])["saved"]
    ]


def test_a_split_the_user_writes_is_gated_too(world: Books) -> None:
    text = _two_lines(world)
    split = world.write_split(text, "GROCER ONE", ("4,00", FOOD), ("6,00", STERLING))
    assert EXCLUDED in world.refused(split).err

    split = world.write_split(text, "GROCER ONE", ("4,00", FOOD), ("6,00", LOOSE))
    assert "not approved" in world.recorded(split).err
    row = world.row("GROCER ONE")
    assert (row["status"], row["approved_splits"]) == ("pending", None)
    assert [p["account"] for p in json.loads(row["human_correction"])["saved"]] == [
        FOOD.split(":"),
        LOOSE.split(":"),
    ]


def test_split_parts_that_cancel_out_do_not_hold_the_row(world: Books) -> None:
    """The user's own split of the row: LOOSE gets 2.00 and gives them back."""
    parts = (("10,00", FOOD), ("2,00", LOOSE), ("-2,00", LOOSE))
    world.recorded(world.write_split(_two_lines(world), "GROCER ONE", *parts))
    row = world.row("GROCER ONE")
    assert row["status"] == "approved"
    assert [p["amount_cents"] for p in json.loads(row["approved_splits"])] == [1000, 200, -200]


def test_a_split_part_typed_over_to_an_expense_is_accepted(world: Books) -> None:
    world.recorded(world.type_posting(_split(world), "PART ONE", 2, INCOME))
    assert world.row("PART ONE")["status"] == "approved"


# --- 9 and 10. a result that changed -----------------------------------------------------


@pytest.mark.parametrize("allows", ["GBP", ""], ids=["fx-leg", "unknown"])
def test_a_row_whose_result_changed_since_the_review_is_left_as_it_was(
    world: Books, allows: str
) -> None:
    world.rules(rule("over", "OVER", EURO) + rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("OVER ONE", "-10.00"), ("GROCER TWO", "-7.00")))
    text = world.review()
    text = world.mark(world.mark(text, "OVER ONE", "a"), "GROCER TWO", "a")
    row_id, before = world.id_of("OVER ONE", text), world.row("OVER ONE")

    world.open(EURO, allows)
    result = world.recorded(text)

    left = f"row {row_id}: left as it was, {CHANGED}; review it again after"
    assert f"{left} `autobook propose`\n" in result.err
    assert world.row("OVER ONE") == before
    assert world.row("GROCER TWO")["status"] == "approved"


def test_an_approved_row_whose_result_changed_says_how_to_withdraw_it(world: Books) -> None:
    """No later review lists an approved row, so a new one is no way out."""
    world.rules(rule("over", "OVER", EURO))
    files = world.statement(("OVER ONE", "-10.00"))
    world.proposed(files)
    text = world.mark(world.review(), "OVER ONE", "a")
    world.recorded(text)
    before = world.row("OVER ONE")
    assert before["status"] == "approved"

    world.open(EURO, "GBP")
    result = world.recorded(text)
    row_id = world.id_of("OVER ONE", text)
    assert (
        f"row {row_id}: left as it was, still approved, though {CHANGED}; to withdraw the"
        " approval, mark it `?` in this file and run `autobook decide` again\n"
    ) in result.err
    assert world.row("OVER ONE") == before

    # The way out it names works.
    world.recorded(world.mark(text, "OVER ONE", "?"))
    row = world.row("OVER ONE")
    assert (row["status"], row["approved_account"]) == ("pending", None)
    world.proposed(files)
    world.assert_out_of_scope("OVER ONE")


def test_a_skipped_row_whose_result_changed_is_not_sent_to_a_new_review(world: Books) -> None:
    world.rules(rule("over", "OVER", EURO))
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    text = world.review()
    world.recorded(world.mark(text, "OVER ONE", "s"))
    world.open(EURO, "GBP")
    result = world.recorded(world.mark(text, "OVER ONE", "a"))
    row_id = world.id_of("OVER ONE", text)
    left = f"row {row_id}: left as it was, still skipped, since {CHANGED}\n"
    assert left in result.err
    assert world.row("OVER ONE")["status"] == "skipped"


@pytest.mark.parametrize(
    ("typed", "allows", "approval"),
    [
        pytest.param(None, "EUR", {"decision": "create", "match": None}, id="approved"),
        pytest.param(LOOSE, "EUR", None, id="unshown-currency"),
        pytest.param(None, "GBP", None, id="changed-result"),
    ],
)
def test_a_row_the_gate_leaves_pending_carries_no_approval(
    world: Books, typed: str | None, allows: str, approval: dict[str, Any] | None
) -> None:
    """No command shows it: ``decide`` stores it once a review holds candidates (#299), so
    the parser is asked."""
    from autobook import staging  # noqa: PLC0415 - see the module docstring
    from autobook.book import reader  # noqa: PLC0415
    from autobook.pipeline import decide, review_parser  # noqa: PLC0415

    world.rules(rule("over", "OVER", EURO))
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    data = world.mark(world.review(), "OVER ONE", "a", typed).encode()
    world.open(EURO, allows)
    coa = reader.read(world.ledger, [tuple(A.split(":"))]).coa()
    store = staging.open_store()
    try:
        with store.transaction():
            review_id = review_parser.read_review_id(data)
            facts = decide.load_facts(store, review_id, coa, {A: ("EUR",)})
    finally:
        store.close()
    (decision,) = review_parser.parse_review_file(data, facts)
    assert decision.approval == approval


@pytest.mark.parametrize(
    ("auto", "allows", "disposition"),
    [
        pytest.param("true", "", "queue", id="unknown"),
        pytest.param("false", "GBP", "queue", id="possible"),
        pytest.param("true", "GBP", "out_of_scope", id="excluded"),
    ],
)
def test_a_result_that_changed_since_the_last_run_is_a_new_revision(
    world: Books, auto: str, allows: str, disposition: str
) -> None:
    world.rules(rule("over", "OVER", EURO) + f"auto = {auto}\n")
    files = world.statement(("OVER ONE", "-10.00"))
    world.proposed(files)
    old = world.mark(world.review(), "OVER ONE", "a")
    revision = world.row("OVER ONE")["revision"]

    world.open(EURO, allows)
    world.proposed(files)

    assert world.row("OVER ONE")["disposition"] == disposition
    assert world.row("OVER ONE")["revision"] == revision + 1
    before = world.snapshot()
    assert world.decide(old).code == 3
    assert world.snapshot() == before


def test_a_result_alone_raises_the_revision(world: Books) -> None:
    """The proposal and the reason stay; one of the two held legs goes."""
    world.rules(split_rule("part", "PART", LOOSE, SEVERAL))
    files = world.statement(("PART ONE", "-10.00"))
    world.proposed(files)
    before = world.row("PART ONE")

    world.open(SEVERAL, "EUR")
    world.proposed(files)

    after = world.row("PART ONE")
    for column in ("disposition", "queue_reason", "proposed_splits", "rule_id"):
        assert after[column] == before[column], column
    assert world.legs("PART ONE") == [(LOOSE, "EUR", UNKNOWN)]
    assert after["revision"] == before["revision"] + 1


def test_an_entry_that_turns_up_raises_the_revision_alone(world: Books) -> None:
    """The proposal, the reason and the legs stay; a create is barred from now on."""
    memo = _not_auto(world)
    files = world.statement((memo, "-10.00"))
    world.proposed(files)
    before = world.row(memo)
    old = world.mark(world.review(), memo, "a", FOOD)

    world.book("2026-01-02", "by hand", FOOD)
    world.proposed(files)

    after = world.row(memo)
    changed = {column for column in after if after[column] != before[column]}
    assert changed == {"match_held", "revision"}
    assert after["revision"] == before["revision"] + 1
    snapshot = world.snapshot()
    assert world.decide(old).code == 3
    assert world.snapshot() == snapshot


# --- 11. out of scope is decided again on every run --------------------------------------


@pytest.mark.parametrize(
    ("then", "found", "account"),
    [
        pytest.param("", ("queue", "no-match"), None, id="rule-removed"),
        pytest.param(rule("to-pound", "TOPOUND", FOOD), ("create", None), FOOD, id="changed"),
    ],
)
def test_an_out_of_scope_row_is_classified_again(
    world: Books, then: str, found: tuple[str, str | None], account: str | None
) -> None:
    world.rules(rule("to-pound", "TOPOUND", G))
    files = world.statement(("TOPOUND ONE", "-10.00"))
    world.proposed(files)
    world.assert_out_of_scope("TOPOUND ONE")

    world.rules(then)
    world.proposed(files)

    row = world.row("TOPOUND ONE")
    assert world.disposed("TOPOUND ONE") == found
    assert (row["proposed_account"], row["proposed_splits"]) == (account, None)
    assert world.legs("TOPOUND ONE") == []
    assert world.listed("TOPOUND ONE", world.review())


def test_an_out_of_scope_row_of_a_removed_source_stays_so(world: Books) -> None:
    world.rules(rule("to-pound", "TOPOUND", G))
    files = world.statement(("TOPOUND ONE", "-10.00"), source=B)
    world.proposed(files)
    world.configure(A, G, M)
    world.proposed(files)
    world.assert_out_of_scope("TOPOUND ONE")


@pytest.mark.parametrize(
    ("then", "account"),
    [
        pytest.param(rule("to-pound", "TOPOUND", FOOD), FOOD, id="changed"),
        pytest.param("", None, id="rule-removed"),
    ],
)
def test_a_corrected_rule_returns_a_row_of_a_removed_source_to_the_review(
    world: Books, then: str, account: str | None
) -> None:
    world.rules(rule("to-pound", "TOPOUND", G))
    files = world.statement(("TOPOUND ONE", "-10.00"), source=B)
    world.proposed(files)
    world.assert_out_of_scope("TOPOUND ONE")

    world.configure(A, G, M)
    world.rules(then)
    result = world.propose(files)

    assert (result.code, result.err) == (0, "")
    row = world.row("TOPOUND ONE")
    assert world.disposed("TOPOUND ONE") == ("queue", NOT_CONFIGURED)
    assert (row["proposed_account"], row["proposed_splits"]) == (account, None)
    assert world.legs("TOPOUND ONE") == []
    assert world.shown_as("TOPOUND ONE", world.review()) == ("?", account or "(none)")
    # Such a row keeps its proposal from then on, like any other of a removed source.
    world.proposed(files)
    assert world.row("TOPOUND ONE")["revision"] == row["revision"]


def test_a_corrected_chart_returns_a_row_of_a_removed_source_to_the_review(
    world: Books,
) -> None:
    world.rules(rule("over", "OVER", STERLING))
    files = world.statement(("OVER ONE", "-10.00"), source=B)
    world.proposed(files)
    world.assert_out_of_scope("OVER ONE")
    world.configure(A, G, M)
    world.open(STERLING, "EUR")
    world.proposed(files)
    assert world.disposed("OVER ONE") == ("queue", NOT_CONFIGURED)
    assert world.shown_as("OVER ONE", world.review()) == ("?", STERLING)


@pytest.mark.parametrize(
    ("proposal", "parts"),
    [
        pytest.param(rule("over", "OVER", EURO), EURO, id="account"),
        pytest.param(split_rule("over", "OVER", FEES, EURO), "(split)", id="split"),
    ],
)
def test_the_proposal_a_row_of_a_removed_source_keeps_is_gated_again(
    world: Books, proposal: str, parts: str
) -> None:
    world.rules(proposal)
    files = world.statement(("OVER ONE", "-10.00"), source=B)
    world.proposed(files)
    world.configure(A, G, M)
    world.proposed(files)
    assert world.legs("OVER ONE") == []

    world.open(EURO, "GBP")
    world.proposed(files)
    assert world.disposed("OVER ONE") == ("queue", NOT_CONFIGURED)
    assert world.legs("OVER ONE") == [(EURO, "EUR", FX)]
    text = world.review()
    assert world.shown_as("OVER ONE", text) == ("?", parts)
    assert EXCLUDED in world.refused(world.mark(text, "OVER ONE", "a")).err


def test_an_excluded_row_of_a_removed_source_that_was_not_excluded_is_listed(
    world: Books,
) -> None:
    """That its source is not configured goes before the gate, whose result is stored."""
    world.open(G, "")
    world.rules(rule("to-pound", "TOPOUND", G))
    files = world.statement(("TOPOUND ONE", "-10.00"), source=B)
    world.proposed(files)
    world.forget("TOPOUND ONE")  # as staged and not yet classified
    world.configure(A, G, M)
    for _ in range(2):
        world.proposed(files)
        assert world.disposed("TOPOUND ONE") == ("queue", NOT_CONFIGURED)
        assert world.legs("TOPOUND ONE") == [(G, "EUR", FX)]
    text = world.review()
    assert world.comments("TOPOUND ONE", text)[-1] == gate_comment((G, FX))
    assert EXCLUDED in world.refused(world.mark(text, "TOPOUND ONE", "a")).err


@pytest.mark.parametrize(
    "other",
    [
        pytest.param(f"{G}  8.50 GBP", id="into-another-source"),
        # Only what the entry moves speaks here: no account in it is of another currency.
        pytest.param(f"{FOOD}  8.50 GBP", id="paid-abroad"),
    ],
)
def test_a_row_of_a_removed_source_waits_while_a_conversion_may_be_its_line(
    world: Books, other: str
) -> None:
    """The entry turns up, and goes, after the source left the configuration."""
    world.rules(rule("grocer", "GROCER", FOOD))
    files = world.statement(("GROCER ONE", "-10.00"), source=B)
    world.proposed(files)
    world.configure(A, G, M)
    world.proposed(files)
    assert MAY_BE_BOOKED not in world.comments("GROCER ONE", world.review())

    world.write("2026-01-02", "by hand", f"{B}  -10.00 EUR @@ 8.50 GBP", other)
    world.proposed(files)
    row = world.row("GROCER ONE")
    assert world.disposed("GROCER ONE") == ("queue", NOT_CONFIGURED)
    assert (row["matched_entry"], row["match_source"]) == (None, None)
    text = world.review()
    assert MAY_BE_BOOKED in world.comments("GROCER ONE", text)
    assert TO_CONFIRM in world.refused(world.mark(text, "GROCER ONE", "a")).err

    world.entries.clear()
    world.write_ledger()
    world.proposed(files)
    text = world.review()
    assert MAY_BE_BOOKED not in world.comments("GROCER ONE", text)
    world.recorded(world.mark(text, "GROCER ONE", "a"))


def test_a_removed_source_waits_for_an_entry_by_the_proposal_the_row_keeps(
    world: Books,
) -> None:
    """The row keeps LOOSE, which the gate holds, whatever the rule says now."""
    world.rules(rule("over", "OVER", LOOSE))
    files = world.statement(("OVER ONE", "-10.00"), source=B)
    world.proposed(files)
    world.configure(A, G, M)
    world.rules(rule("over", "OVER", FOOD))
    world.write("2026-01-02", "by hand", f"{B}  -10.00 EUR", f"{FOOD}  10.00 EUR")
    world.proposed(files)
    assert world.legs("OVER ONE") == [(LOOSE, "EUR", UNKNOWN)]
    text = world.review()
    assert world.shown_as("OVER ONE", text) == ("?", LOOSE)
    assert MAY_BE_BOOKED in world.comments("OVER ONE", text)
    assert TO_CONFIRM in world.refused(world.mark(text, "OVER ONE", "a")).err


def test_the_line_a_held_row_of_a_removed_source_would_book_is_not_bookable(
    world: Books,
) -> None:
    """The row keeps its proposal, which would book A's line, while an entry waits for it."""
    world.rules(BACK + rule("grocer", "GROCER", FOOD))
    back = world.statement(("BACK ONE", "-10.00"), source=B)
    world.proposed(back)
    world.configure(A, G, M)
    world.write("2026-01-02", "by hand", f"{B}  -10.00 EUR", f"{LOOSE}  10.00 EUR")
    world.proposed(back, world.statement(("GROCER ONE", "10.00"), ("GROCER TWO", "-10.00")))

    row = world.row("BACK ONE")
    assert (row["queue_reason"], row["match_held"]) == (NOT_CONFIGURED, 1)
    assert world.disposed("GROCER ONE") == ("queue", NOT_BOOKABLE)
    assert world.disposed("GROCER TWO") == ("create", None)


def test_a_row_of_a_removed_source_keeps_the_result_of_a_discarded_account(
    world: Books,
) -> None:
    """Staging holds no proposal to gate again, so an empty result would say that the gate
    found nothing."""
    world.rules(rule("pound", "POUND", G))
    files = world.statement(("POUND ONE", "-10.00"), source=M)
    world.proposed(files)
    assert world.legs("POUND ONE") == [(G, "EUR", FX)]
    world.configure(A, B, G)
    world.proposed(files)
    assert world.disposed("POUND ONE") == ("queue", NOT_CONFIGURED)
    assert world.legs("POUND ONE") == [(G, "EUR", FX)]


@pytest.mark.parametrize(
    "postings",
    [
        pytest.param((f"{A}  -10.00 EUR", f"{G}  10.00 EUR"), id="one-currency"),
        pytest.param((f"{A}  -10.00 EUR @@ 8.50 GBP", f"{G}  8.50 GBP"), id="conversion"),
    ],
)
@pytest.mark.parametrize("copies", [1, 2], ids=["one-entry", "several-entries"])
def test_propose_does_not_ask_for_a_line_that_may_be_booked(
    world: Books, postings: tuple[str, ...], copies: int
) -> None:
    world.open(G, "")
    world.rules(rule("to-pound", "TOPOUND", G))
    files = world.statement(("TOPOUND ONE", "-10.00"), ("TOPOUND TWO", "-11.00"))
    assert world.propose(files).err == BOOK_THEM.format(2)

    for number in range(copies):
        world.write("2026-01-02", f"by hand {number}", *postings)
    result = world.propose(files)
    world.assert_out_of_scope("TOPOUND ONE")
    assert result.err == BOOK_THEM.format(1) + CHECK_THEM.format(1)


@pytest.mark.parametrize(
    "postings",
    [
        pytest.param((f"{B}  -10.00 EUR", f"{G}  10.00 EUR"), id="one-currency"),
        pytest.param((f"{B}  -10.00 EUR @@ 8.50 GBP", f"{G}  8.50 GBP"), id="conversion"),
    ],
)
@pytest.mark.parametrize("copies", [1, 2], ids=["one-entry", "several-entries"])
def test_propose_does_not_ask_for_a_line_of_a_removed_source_that_may_be_booked(
    world: Books, postings: tuple[str, ...], copies: int
) -> None:
    world.open(G, "")
    world.rules(rule("to-pound", "TOPOUND", G))
    files = world.statement(("TOPOUND ONE", "-10.00"), ("TOPOUND TWO", "-11.00"), source=B)
    world.proposed(files)
    world.configure(A, G, M)
    assert world.propose(files).err == BOOK_THEM.format(2)

    for number in range(copies):
        world.write("2026-01-02", f"by hand {number}", *postings)
    result = world.propose(files)
    world.assert_out_of_scope("TOPOUND ONE")
    assert result.err == BOOK_THEM.format(1) + CHECK_THEM.format(1)

    # The entry was a mistake: the line is to be booked after all.
    world.entries.clear()
    world.write_ledger()
    assert world.propose(files).err == BOOK_THEM.format(2)


def test_propose_asks_again_for_a_line_whose_entry_another_line_takes(world: Books) -> None:
    to_pound = rule("to-pound", "TOPOUND", G)
    world.rules(to_pound + rule("grocer", "GROCER", G))
    world.book("2026-01-02", "by hand", FOOD)
    files = world.statement(("TOPOUND ONE", "-10.00"), ("GROCER ONE", "-10.00"))
    assert world.propose(files).err == CHECK_THEM.format(2)

    world.rules(to_pound + rule("grocer", "GROCER", FOOD))
    result = world.propose(files)
    assert world.row("GROCER ONE")["disposition"] == "match_existing"
    assert result.err == BOOK_THEM.format(1)


def test_propose_says_how_many_lines_it_cannot_book(world: Books) -> None:
    world.rules(rule("to-pound", "TOPOUND", G) + rule("grocer", "GROCER", FOOD))
    files = world.statement(
        ("TOPOUND ONE", "-10.00"), ("TOPOUND TWO", "-11.00"), ("GROCER ONE", "-7.00")
    )
    for _ in range(2):  # also on a run that admits nothing
        result = world.propose(files)
        assert result.code == 0, result.err
        assert result.err == BOOK_THEM.format(2)


def test_propose_says_nothing_of_lines_it_can_book(world: Books) -> None:
    world.rules(rule("grocer", "GROCER", FOOD))
    result = world.propose(world.statement(("GROCER ONE", "-7.00")))
    assert (result.code, result.err) == (0, "")


# --- 12. books of one currency are as before ---------------------------------------------


def _before_the_gate(world: Books) -> None:
    """The store as schema version 5 left it, where it is of a later one."""
    held = {row["name"] for row in world.sql("PRAGMA table_info(proposals)")}
    for column in ("fx_gate", "match_held"):
        if column in held:
            world.sql(f"ALTER TABLE proposals DROP COLUMN {column}")
    world.sql("UPDATE proposals SET classifier_version = '2-000000000000'")
    world.sql("PRAGMA user_version = 5")


def _kept(world: Books) -> dict[str, dict[str, Any]]:
    """Every row, without the gate's columns, the time and the classifier's version."""
    apart = ("fx_gate", "match_held", "ts", "classifier_version")
    return {
        memo: {k: v for k, v in row.items() if k not in apart}
        for memo, row in world.rows().items()
    }


def test_books_of_one_currency_are_as_before(world: Books) -> None:
    for account in (G, M, STERLING, LOOSE, SEVERAL, ABROAD, LOAN):
        del world.opens[account]
    world.write_ledger()
    world.configure(A, B)
    world.book("2026-01-04", "by hand", EURO, "4.00")
    world.rules(
        rule("grocer", "GROCER", FOOD)
        + rule("save", "SAVE", B)
        + rule("card", "CARD", CARD)
        + rule("back", "BACK", A)
        + split_rule("part", "PART", FEES, EURO)
    )
    files = (
        world.statement(
            ("GROCER ONE", "-10.00"),
            ("SAVE ONE", "-100.00"),
            ("CARD ONE", "-5.00"),
            ("PART ONE", "-9.00"),
            ("ZQXV KWJH", "-4.00"),
        ),
        world.statement(("BACK ONE", "100.00"), source=B),
    )
    world.proposed(*files)
    found = {
        memo: (row["disposition"], row["queue_reason"], row["proposed_account"])
        for memo, row in world.rows().items()
    }
    assert found == {
        "GROCER ONE": ("create", None, FOOD),
        "SAVE ONE": ("create", None, B),
        "CARD ONE": ("create", None, CARD),
        "PART ONE": ("create_split", None, None),
        "ZQXV KWJH": ("match_existing", None, None),
        "BACK ONE": ("queue", "pending transfer", A),
    }
    text = world.review()
    assert not any("FX gate" in line for line in text.splitlines())

    _before_the_gate(world)
    before = _kept(world)
    world.proposed(*files)

    assert _kept(world) == before
    world.recorded(world.mark(world.mark(text, "GROCER ONE", "a"), "SAVE ONE", "a"))
    assert world.row("GROCER ONE")["status"] == "approved"
    assert world.row("SAVE ONE")["status"] == "approved"


def test_the_first_run_after_the_upgrade_keeps_the_revision_beside_a_payment_abroad(
    world: Books,
) -> None:
    """``match_held`` is new on such a row. ``decide`` reads it from staging, so an older
    review still counts for the other rows and cannot create this one."""
    world.write("2026-01-01", "abroad", f"{A}  -10.00 EUR", f"{FOOD}  8.50 GBP @@ 10.00 EUR")
    world.rules(rule("grocer", "GROCER", FOOD))
    files = world.statement(("GROCER ONE", "-10.00"), ("GROCER TWO", "-7.00"))
    world.proposed(files)
    text = world.review()
    _before_the_gate(world)
    before = _kept(world)
    world.proposed(files)

    assert _kept(world) == before
    world.refused(world.mark(text, "GROCER ONE", "a"))
    world.recorded(world.mark(text, "GROCER TWO", "a"))


@pytest.mark.parametrize("listed_again", [False, True], ids=["version-5", "review-file"])
@pytest.mark.parametrize("account", [None, FEES], ids=["as-proposed", "typed-over"])
def test_a_conversion_the_search_found_before_the_upgrade_bars_a_create(
    world: Books, listed_again: bool, account: str | None
) -> None:
    """No `propose` has run since, so only the reason in staging tells of the entry, also
    where `review-file` has upgraded the store."""
    world.write("2026-01-01", "by hand", f"{A}  -10.00 EUR", f"{G}  8.50 GBP @@ 10.00 EUR")
    world.rules(rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("GROCER ONE", "-10.00"), ("GROCER TWO", "-7.00")))
    texts = [world.review()]
    _before_the_gate(world)
    assert world.sql("PRAGMA user_version") == [{"user_version": 5}]
    if listed_again:
        texts.append(world.review())
        assert world.sql("PRAGMA user_version") != [{"user_version": 5}]

    for text in texts:
        saved = world.mark(text, "GROCER TWO", "a")
        refused = world.refused(world.mark(saved, "GROCER ONE", "a", account))
        assert TO_CONFIRM in refused.err
    world.recorded(world.mark(saved, "GROCER ONE", "s"))
    assert world.row("GROCER ONE")["status"] == "skipped"
    assert world.row("GROCER TWO")["status"] == "approved"


def test_a_create_approved_beside_a_conversion_before_the_upgrade_can_be_withdrawn(
    world: Books,
) -> None:
    """``propose`` changes no approved row, so the file that approves it again says why not."""
    world.write("2026-01-01", "by hand", f"{A}  -10.00 EUR", f"{G}  8.50 GBP @@ 10.00 EUR")
    world.rules(rule("grocer", "GROCER", FOOD))
    files = world.statement(("GROCER ONE", "-10.00"))
    world.proposed(files)
    text = world.review()
    _before_the_gate(world)
    world.sql("UPDATE proposals SET status = 'approved', approved_account = ?", FOOD)
    world.proposed(files)

    assert TO_CONFIRM in world.refused(world.mark(text, "GROCER ONE", "a")).err
    world.recorded(world.mark(text, "GROCER ONE", "?"))
    row = world.row("GROCER ONE")
    assert (row["status"], row["approved_account"]) == ("pending", None)


def test_a_payment_abroad_does_not_stop_a_transfer_in_books_of_one_currency(
    world: Books,
) -> None:
    """The search queues A's line, as it did before the gate, which holds nothing of it."""
    world.write("2026-01-01", "abroad", f"{A}  -10.00 EUR", f"{FOOD}  8.50 GBP @@ 10.00 EUR")
    world.rules(rule("grocer", "GROCER", FOOD) + BACK)
    world.proposed(
        world.statement(("GROCER ONE", "-10.00")),
        world.statement(("BACK ONE", "10.00"), source=B),
    )
    assert world.disposed("GROCER ONE") == ("queue", CONVERSION)
    assert world.disposed("BACK ONE") == ("create", None)


# --- 13. the lines of a source of two currencies -----------------------------------------


def test_an_out_of_scope_row_is_listed_once_its_source_has_two_currencies(
    world: Books,
) -> None:
    world.open(A, "EUR,GBP")
    world.rules(TO_POUND)
    files = world.statement(("OVER ONE", "-10.00"))
    world.proposed(files)
    world.assert_out_of_scope("OVER ONE")

    world.configure(currencies={A: ("EUR", "GBP")})
    result = world.propose(files)
    assert (result.code, result.err) == (0, "")
    assert world.disposed("OVER ONE") == ("queue", MULTI_REASON)
    assert world.listed("OVER ONE", world.review())


def test_lines_of_a_source_of_two_currencies_stay_queued(world: Books) -> None:
    world.open(G, "")
    world.rules(
        rule("pound", "POUND", G)
        + rule("sterling", "STERLING", STERLING)
        + rule("save", "SAVE", B)
        + rule("euro", "EURO", EURO)
        + rule("grocer", "GROCER", FOOD)
    )
    lines = (
        ("EURO ONE", "-9.00"),
        ("POUND ONE", "-10.00"),
        ("STERLING ONE", "-11.00"),
        ("SAVE ONE", "-12.00"),
        ("GROCER ONE", "-13.00"),
    )
    world.proposed(world.statement(*lines, source=M))

    for memo, _ in lines:
        assert world.disposed(memo) == ("queue", MULTI_REASON), memo
    held = {
        "POUND ONE": (G, FX),
        "STERLING ONE": (STERLING, FX),
        "SAVE ONE": (B, TWO),
        # Not a source, and EUR only: the line's own account has the two currencies.
        "EURO ONE": (EURO, TWO),
    }
    text = world.review()
    for memo, (account, result) in held.items():
        assert world.legs(memo) == [(account, "EUR", result)], memo
        assert world.comments(memo, text)[-1] == gate_comment((account, result)), memo
        world.refused(world.mark(text, memo, "a"))
    assert world.legs("GROCER ONE") == []
    world.recorded(world.mark(text, "GROCER ONE", "a"))
    assert world.row("GROCER ONE")["status"] == "approved"
