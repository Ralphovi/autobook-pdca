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
FOOD = "Expenses:Food"
FEES = "Expenses:Fees"
INCOME = "Income:Salary"
EQUITY = "Equity:Drawings"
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
UNCONFIRMED = "an entry already in the ledger needs your confirmation"
NOT_CONFIGURED = "the source account is not configured"
MAY_BE_BOOKED = (
    "#   an entry already in the ledger may be this line, so a is refused, whatever the"
    " account: mark it s, or leave it at ?"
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
        stored = self.row(memo)["fx_gate"]
        return [
            (":".join(leg["account"]), leg["currency"], leg["result"])
            for leg in json.loads(stored)
        ]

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
    assert "FX-leg gate" in refused.err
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


def test_a_deciding_rule_into_an_account_of_another_currency_is_out_of_scope(
    world: Books,
) -> None:
    world.rules(rule("over", "OVER", STERLING))
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    world.assert_out_of_scope("OVER ONE")
    assert world.legs("OVER ONE") == [(STERLING, "EUR", FX)]
    assert world.splits("OVER ONE") == [(STERLING, 1000)]


def test_a_guess_into_an_account_of_another_currency_is_a_possible_fx_leg(
    world: Books,
) -> None:
    world.rules(rule("over", "OVER", STERLING) + "auto = false\n")
    world.proposed(world.statement(("OVER ONE", "-10.00")))
    assert world.disposed("OVER ONE") == ("queue", POSSIBLE)
    assert world.legs("OVER ONE") == [(STERLING, "EUR", FX)]
    world.refused(world.mark(world.review(), "OVER ONE", "a"))


@pytest.mark.parametrize("auto", ["true", "false"])
@pytest.mark.parametrize("target", [LOOSE, SEVERAL])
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
    world.proposed(world.statement(("OVER ONE", "-10.00"), month=2))
    world.assert_out_of_scope("OVER ONE")
    assert world.legs("OVER ONE") == [(B, "EUR", TWO)]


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


def test_a_clearing_account_is_never_held() -> None:
    """No command can name one before #127, so the gate itself is asked."""
    from autobook.pipeline import fx_gate  # noqa: PLC0415 - see the module docstring

    path = tuple(STERLING.split(":"))
    others = {STERLING: ("GBP",)}
    known = fx_gate.Accounts({A: ("EUR",)}, others)
    clearing = fx_gate.Accounts({A: ("EUR",)}, others, frozenset({STERLING}))
    assert fx_gate.held_legs(A, [(path, "EUR", 1000)], known) != ()
    assert fx_gate.held_legs(A, [(path, "EUR", 1000)], clearing) == ()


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
        assert "confirmed first" in world.refused(world.mark(text, memo, "a", FOOD)).err


@pytest.mark.parametrize(
    ("guess", "found"),
    [
        pytest.param(_not_auto, ("queue", POSSIBLE), id="auto-false"),
        pytest.param(_stale, ("queue", POSSIBLE), id="stale"),
        pytest.param(_flagged, ("queue", POSSIBLE), id="flag"),
        pytest.param(_neighbour, ("queue", POSSIBLE), id="knn"),
    ],
)
def test_a_row_whose_own_guess_is_held_is_not_matched(
    world: Books, guess: Any, found: tuple[str, str]
) -> None:
    world.open(G, "")
    memo = guess(world)
    world.book("2026-02-02", "by hand", FOOD)
    world.proposed(world.statement((memo, "-10.00"), month=2))

    assert world.disposed(memo) == found
    assert world.row(memo)["matched_entry"] is None
    refused = world.refused(world.mark(world.review(), memo, "a", FOOD))
    assert "confirmed first" in refused.err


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
        assert "confirmed first" in refused.err
    world.recorded(text)
    assert world.row("GROCER ONE")["status"] == "pending"
    world.recorded(world.mark(text, "GROCER ONE", "s"))
    assert world.row("GROCER ONE")["status"] == "skipped"


CONVERSION = "the entry moves more than one currency"
TRADE = "the entry is trade evidence"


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
    assert world.row("GROCER ONE")["matched_entry"] is None
    text = world.mark(world.review(), "GROCER TWO", "a")
    # The reason tells of the entry already, as it did before the gate.
    assert world.comments("GROCER ONE", text) == ["#   rule grocer", f"#   queued: {reason}"]
    for account in (None, FEES):
        refused = world.refused(world.mark(text, "GROCER ONE", "a", account))
        assert "confirmed first" in refused.err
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
    assert "confirmed first" in refused.err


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
    assert world.disposed("OVER ONE") == ("queue", f"{reason}; ambiguous match")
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
    assert "confirmed first" in refused.err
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
        assert "confirmed first" in world.refused(world.mark(text, memo, "a", FOOD)).err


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


@pytest.mark.parametrize("target", [G, STERLING, M])
def test_typing_over_to_an_fx_leg_refuses_the_file(world: Books, target: str) -> None:
    world.open(G, "")
    text = world.mark(_two_lines(world), "GROCER TWO", "a")
    refused = world.refused(world.mark(text, "GROCER ONE", "a", target))
    assert "FX-leg gate" in refused.err


@pytest.mark.parametrize("target", [LOOSE, SEVERAL])
def test_typing_over_to_an_unknown_currency_keeps_the_edit_and_approves_nothing(
    world: Books, target: str
) -> None:
    text = world.mark(_two_lines(world), "GROCER TWO", "a")
    row_id = world.id_of("GROCER ONE", text)
    result = world.recorded(world.mark(text, "GROCER ONE", "a", target))

    assert f"row {row_id}: not approved" in result.err
    assert "`open`" in result.err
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
    assert "FX-leg gate" in refused.err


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


def test_split_parts_that_cancel_out_do_not_hold_the_row(world: Books) -> None:
    """The user's own split of the row: LOOSE gets 2.00 and gives them back."""
    world.rules(rule("grocer", "GROCER", FOOD))
    world.proposed(world.statement(("GROCER ONE", "-10.00")))
    text = world.review()
    row_id = world.id_of("GROCER ONE", text)
    parts = (("-10,00", A), ("10,00", FOOD), ("2,00", LOOSE), ("-2,00", LOOSE))
    saved = world.mark(text, "GROCER ONE", "a", "(split)").split("\n")
    at = next(i for i, line in enumerate(saved) if line.split(" ", 1)[0] == row_id)
    saved[at + 1 : at + 1] = [
        f"{row_id}.{n} > {amount} EUR {name}" for n, (amount, name) in enumerate(parts)
    ]
    world.recorded("\n".join(saved))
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

    assert f"row {row_id}: left as it was" in result.err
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
    assert "still approved" in result.err
    assert "mark it `?` in this file" in result.err
    assert "review it again" not in result.err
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
    assert "still skipped" in result.err
    assert "review it again" not in result.err
    assert world.row("OVER ONE")["status"] == "skipped"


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
    assert "FX-leg gate" in world.refused(world.mark(text, "TOPOUND ONE", "a")).err


def test_a_row_of_a_removed_source_waits_while_a_conversion_may_be_its_line(
    world: Books,
) -> None:
    """The entry turns up, and goes, after the source left the configuration."""
    world.rules(rule("grocer", "GROCER", FOOD))
    files = world.statement(("GROCER ONE", "-10.00"), source=B)
    world.proposed(files)
    world.configure(A, G, M)
    world.proposed(files)
    assert MAY_BE_BOOKED not in world.comments("GROCER ONE", world.review())

    world.write("2026-01-02", "by hand", f"{B}  -10.00 EUR @@ 8.50 GBP", f"{G}  8.50 GBP")
    world.proposed(files)
    row = world.row("GROCER ONE")
    assert world.disposed("GROCER ONE") == ("queue", NOT_CONFIGURED)
    assert (row["matched_entry"], row["match_source"]) == (None, None)
    text = world.review()
    assert MAY_BE_BOOKED in world.comments("GROCER ONE", text)
    assert "confirmed first" in world.refused(world.mark(text, "GROCER ONE", "a")).err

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
    assert "confirmed first" in world.refused(world.mark(text, "OVER ONE", "a")).err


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


BOOK_THEM = "note: {} bank line(s) Autobook cannot book; book them by hand\n"
CHECK_THEM = (
    "note: {} bank line(s) Autobook cannot book may be in the ledger already; check before"
    " you book them by hand\n"
)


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
    for account in (G, M, STERLING, LOOSE, SEVERAL):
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


# --- 13. the lines of a source of two currencies -----------------------------------------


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
