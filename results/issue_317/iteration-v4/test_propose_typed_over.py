"""``autobook propose`` proposes a row again with the account or split the user typed for it.

Proposal 0005 section 7, *A user's edit survives*, and the review-file specification, R3,
*A destination typed over*. A **kept edit** is a ``pending`` row whose
``human_correction`` holds a ``saved`` destination. Every statement is built by
``tests/fixtures/synthetic/ofx_builder.py``; the ledger, the rules file and the
configuration are written to ``tmp_path``, and everything in them is invented. The commands
are called as ``autobook.cli.main([...])``, and staging is read back with the standard
library's ``sqlite3``. The world is ``test_propose_correlate``'s.

A kept edit is made in one of two ways. Through the commands alone, A's ``open`` loses its
currency after ``review-file``, so ``decide`` queues the row with the edit
(:meth:`Books.keep`). As it will be once a review records its searches (#299), the row's
record of them is added to the review with SQL (:meth:`Books.searched`); the rest runs
through the commands. What no review shows yet either, a match confirmed and a rebind, is
recorded with the code ``decide`` records it with (:meth:`Books.recorded`), and the status
that a writer leaves is set with SQL.

Nothing of Autobook is imported at module scope or in a fixture: a missing module must
fail a test, not the collection.
"""

from __future__ import annotations

import dataclasses
import importlib
import json
import os
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

import pytest

from tests.test_propose_classify import marked, postings, rule, shown, trade
from tests.test_propose_correlate import DUPLICATED, RULES, A, B, Ledger

# M is a source of two currencies, or of one until a test says otherwise.
M = "Assets:Pound"
FOOD = "Expenses:Food"
FEES = "Expenses:Fees"
FUN = "Expenses:Fun"

X = "GROCER ONE"  # a line of A that the rule `grocer`, R, books to Expenses:Food
R = "grocer"

QUEUED_BY_DECIDE = "queued, its source or clearing account cannot book it"
ELSEWHERE = (
    "the ledger already holds an entry of this amount that does not move the typed account"
)


class Books(Ledger):
    """:class:`Ledger` with what a test of a typed destination does and reads."""

    # -- setting out --

    def again(self) -> None:
        """Another ``autobook propose``. It takes a file, so the first one is handed over
        once more, which stages nothing."""
        self.proposed(str(self.root / "statement-1.ofx"))

    def start(self, *more: tuple[str, int, int], memo: str = X) -> None:
        """Propose the line ``memo`` of A, -10.00 on the 10th, and ``more`` lines of A."""
        self.proposed(self.lines(A, (memo, -1000, 10), *more))

    def proposed_with(self, account: str) -> None:
        """X, proposed by R, typed over with ``account`` and proposed with it."""
        self.start()
        self.keep(account)
        self.again()

    def unbookable_source(self, text: str) -> str:
        """``decide`` over ``text`` while A's ``open`` names no currency; what it says."""
        before = self.ledger.read_text(encoding="utf-8")
        opening = f"open {A} EUR\n"
        assert opening in before
        self.ledger.write_text(before.replace(opening, f"open {A}\n"), encoding="utf-8")
        result = self.decide(text)
        self.ledger.write_text(before, encoding="utf-8")
        assert result.code == 0, result.err
        return result.err

    def keep(self, account: str, memo: str = X, *, text: str | None = None) -> str:
        """Type ``account`` over the row and keep the edit; the review as saved."""
        saved = marked(text or self.review(), self.row(memo), "a", account)
        assert QUEUED_BY_DECIDE in self.unbookable_source(saved)
        row = self.row(memo)
        assert (row["status"], row["approved_account"]) == ("pending", None)
        return saved

    def keep_unknown(self, account: str) -> None:
        """The same with an account of unknown currency: ``decide`` keeps such an edit, for
        the review did not show the gate's result."""
        self.save(self.review(), "a", account)
        assert self.decision_of() == ("pending", None)

    def searched(self, text: str, memo: str = X) -> str:
        """Record for the row in the review ``text`` that A was searched, as a review will
        once it records its searches, so that ``decide`` keeps an edit that changes them."""
        review_id = text.split()[2]
        (review,) = self.sql("SELECT baselines FROM reviews WHERE review_id = ?", review_id)
        baselines = json.loads(review["baselines"])
        baselines[self.proposal(memo)] = {
            "offer": "no_chosen_match",
            "held_match": None,
            "lines": [],
            "shown": {"exact": [{"account": A.split(":"), "currency": "EUR", "entries": []}]},
            "approved": None,
            "unrelated": None,
        }
        self.sql(
            "UPDATE reviews SET baselines = ? WHERE review_id = ?",
            json.dumps(baselines),
            review_id,
        )
        return text

    def save(self, text: str, status: str, account: str | None = None, memo: str = X) -> None:
        """``decide`` over ``text`` with the row marked, and typed over with ``account``."""
        result = self.decide(marked(text, self.row(memo), status, account))
        assert result.code == 0, result.err

    def recorded(
        self,
        text: str,
        kind: str,
        entry: str | None = None,
        *,
        held: str | None = None,
        orphaned: bool = False,
        memo: str = X,
    ) -> None:
        """Record a decision that no review can show yet (#299), as ``decide`` records one:
        of ``kind``, on ``entry``, where the review showed a match of the source ``held``.
        ``orphaned``: the row's entry has gone, and the review says so."""
        contracts = importlib.import_module("autobook.contracts")
        decide = importlib.import_module("autobook.pipeline.decide")
        parser = importlib.import_module("autobook.pipeline.review_parser")
        staging = importlib.import_module("autobook.staging")
        proposal = self.proposal(memo)
        match = None if entry is None else parser.MatchChoice(None, entry, entry)
        decision = parser.Decision(proposal, kind, match=match, held_source=held)
        store = staging.open_store(self.store)
        try:
            with store.transaction():
                facts = decide.load_facts(store, text.split()[2], contracts.CoaContract(()))
                if orphaned:
                    row, listed = facts.staged[proposal], facts.listed[proposal]
                    offer = {"offer": "orphan", "orphaned_claim": row.matched_entry}
                    row = dataclasses.replace(row, orphaned=True)
                    listed = dataclasses.replace(listed, baseline=offer)
                    facts = dataclasses.replace(
                        facts,
                        staged={**facts.staged, proposal: row},
                        listed={**facts.listed, proposal: listed},
                    )
                assert decide.record(store, facts, [decision]) == []
        finally:
            store.close()

    def confirm(self, text: str, memo: str = X) -> None:
        """Confirm the row's match."""
        entry = self.row(memo)["matched_entry"]
        self.recorded(text, "confirm", entry, held="search", memo=memo)

    def split(self, text: str, *parts: tuple[str, str], memo: str = X) -> str:
        """``text`` with the row marked ``a`` and booked as a split the user writes, each
        part an amount and an account."""
        row = self.row(memo)
        (row_id,) = [i for i in shown(text) if row["proposal_id"].endswith(i)]
        lines = [(f"-10,00 {row['currency']}", A), *parts]
        return marked(text, row, "a", "(split)") + "".join(
            f"{row_id}.{n}  >  {amount}  {account}\n"
            for n, (amount, account) in enumerate(lines)
        )

    def close(self, account: str) -> None:
        self.entries.append(f"2026-01-05 close {account}\n")
        self.write_ledger()

    def empty_ledger(self) -> None:
        """Delete every entry a test booked."""
        self.entries.clear()
        self.write_ledger()

    # -- reading --

    def record(self, memo: str = X) -> Any:
        """``human_correction``, decoded."""
        stored = self.row(memo)["human_correction"]
        return None if stored is None else json.loads(stored)

    def count(self) -> int:
        """The corrections counted against R."""
        found = self.sql("SELECT corrections FROM rule_corrections WHERE rule_id = ?", R)
        return found[0]["corrections"] if found else 0

    def proposal_of(self, memo: str = X) -> tuple[Any, ...]:
        row = self.row(memo)
        return (row["disposition"], row["queue_reason"], row["proposed_account"])

    def decision_of(self, memo: str = X) -> tuple[Any, ...]:
        row = self.row(memo)
        return (row["status"], row["approved_account"])

    def shown_as(self, text: str, memo: str = X) -> tuple[str, str]:
        """The row's status and account column in the review ``text``."""
        proposal = self.proposal(memo)
        (found,) = [at for row_id, at in shown(text).items() if proposal.endswith(row_id)]
        return found

    def comments(self, text: str, memo: str = X) -> list[str]:
        """The comment lines above the row line."""
        proposal, notes = self.proposal(memo), []
        for line in text.splitlines():
            if line.startswith("#   "):
                notes.append(line[4:])
            elif not line.startswith("#"):
                if proposal.endswith(line.split()[0]):
                    return notes
                notes = []
        raise AssertionError("the row is not in the review file")

    def indexed(self) -> list[str]:
        """The destinations of the rows the kNN index learns as corrected."""
        decide = importlib.import_module("autobook.pipeline.decide")
        normaliser = importlib.import_module("autobook.pipeline.normaliser")
        staging = importlib.import_module("autobook.staging")
        store = staging.open_store(self.store)
        try:
            found = decide.corrected_rows(store, normaliser.load())
        finally:
            store.close()
        return [":".join(row.destination_account) for row in found]

    def of_the_rule(self) -> list[Any]:
        """:meth:`Store.rule_corrected` of R."""
        staging = importlib.import_module("autobook.staging")
        store = staging.open_store(self.store)
        try:
            return list(store.rule_corrected(R))
        finally:
            store.close()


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


def saved_as(account: str) -> list[str]:
    """An account as ``human_correction`` holds it."""
    return account.split(":")


# --- 1 to 3: proposed again, approved, counted once --------------------------------------


def test_a_kept_edit_is_proposed_again_and_approved_unchanged(world: Books) -> None:
    world.start()
    assert world.proposal_of() == ("create", None, FOOD)
    old = world.review()
    world.keep(B, text=old)
    kept = world.row(X)
    assert world.count() == 1

    world.again()

    row = world.row(X)
    assert (row["status"], *world.proposal_of()) == ("pending", "create", None, B)
    assert row["revision"] > kept["revision"]
    for column in ("method", "rule_id", "human_correction"):
        assert row[column] == kept[column], column
    assert (row["method"], row["rule_id"]) == ("rule", R)
    text = world.review()
    assert world.shown_as(text) == ("?", B)
    assert world.comments(text) == []

    # The review written before the run is of the older proposal.
    before = world.snapshot()["proposals"]
    stale = world.decide(marked(old, world.row(X), "a"))
    assert stale.code == 3, stale.err
    assert world.snapshot()["proposals"] == before

    world.save(text, "a")
    assert world.decision_of() == ("approved", B)
    assert world.count() == 1
    record = world.record()
    assert (record["proposed"], record["saved"]) == (saved_as(FOOD), saved_as(B))
    assert len(world.of_the_rule()) == 1
    assert world.indexed() == [B]


# --- 4: stable ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "rules",
    [None, RULES.replace(FOOD, FEES), ""],
    ids=["nothing changed", "R has another target", "R is removed"],
)
def test_a_kept_edit_stays_whatever_the_rules_say(world: Books, rules: str | None) -> None:
    world.proposed_with(B)
    assert world.proposal_of() == ("create", None, B)
    before, count = world.unchanged(), world.count()
    if rules is not None:
        world.rules(rules)

    world.again()

    assert world.unchanged() == before
    assert world.count() == count == 1


# --- 5: transfers ------------------------------------------------------------------------


def test_the_typed_transfer_is_booked_once(world: Books) -> None:
    world.rules(RULES + rule("savings-in", "SAVINGS", FOOD))
    world.start()
    world.keep(B)

    world.proposed(world.lines(B, ("SAVINGS IN", 1000, 10)))

    assert world.proposal_of() == ("create", None, B)
    assert world.reservations() == [(B, 1000, world.proposal(X))]
    world.assert_queued("SAVINGS IN", "pending transfer")


def test_the_typed_account_is_screened(world: Books) -> None:
    world.start()
    world.proposed(world.lines(B, ("B SIDE", 900, 10)))
    booked = world.proposal("B SIDE")
    world.sql("UPDATE proposals SET status = 'applied' WHERE proposal_id = ?", booked)
    world.book(10, (A, -900), (B, 900), autobook_id=booked)
    world.keep(B)

    world.again()

    assert world.proposal_of() == ("queue", "transfer amounts disagree", B)


def test_a_typed_account_of_two_currencies_is_queued_never_out_of_scope(
    world: Books,
) -> None:
    world.configure(currencies={M: ("EUR",)})
    world.start()
    world.keep(M)
    world.configure(currencies={M: ("EUR", "GBP")})

    world.again()

    # R is a deciding rule, but it did not name M: the gate queues, as for a guess.
    assert world.proposal_of() == ("queue", "possible FX leg", M)
    row = world.row(X)
    assert (row["method"], row["rule_id"]) == ("rule", R)
    assert world.reservations() == []
    assert any(note.startswith("FX gate:") for note in world.comments(world.review()))


def test_a_typed_account_of_unknown_currency_is_accepted_once_shown(world: Books) -> None:
    """M is no source here, and its ``open`` names several currencies. ``decide`` keeps the
    edit, for the review did not show the gate's result. The next one does, and ``a``
    approves what it shows."""
    world.configure(A, B)
    world.start()
    world.save(world.review(), "a", M)
    assert world.decision_of() == ("pending", None)

    world.again()

    assert world.proposal_of() == ("queue", "destination currency unknown", M)
    world.save(world.review(), "a")
    assert world.decision_of() == ("approved", M)
    assert world.count() == 1


# --- 6: an entry that fits X in A --------------------------------------------------------


def test_an_entry_that_moves_the_typed_account_is_the_match(world: Books) -> None:
    world.start()
    world.keep(B)
    record = world.record()
    world.book(10, (A, -1000), (B, 1000), narration="moved")

    world.again()

    world.assert_matched(X, world.content_hash("moved"))
    assert world.record() == record

    world.empty_ledger()
    world.again()
    assert world.proposal_of() == ("create", None, B)


@pytest.mark.parametrize("matched", [False, True], ids=["not matched before", "matched before"])
@pytest.mark.parametrize("approved_at_once", [False, True], ids=["kept", "approved at once"])
def test_an_entry_that_does_not_move_the_typed_account_is_not_taken(
    world: Books, matched: bool, approved_at_once: bool
) -> None:
    other = ("OTHER LINE", -1000, 11)
    if matched:
        world.book(10, (A, -1000), (FEES, 1000), narration="booked")
        world.start(other)
        world.assert_matched(X, world.content_hash("booked"))
        world.keep(B)
    else:
        world.start(other)
        world.keep(B)
        world.book(10, (A, -1000), (FEES, 1000), narration="booked")

    world.again()

    assert world.proposal_of() == ("queue", ELSEWHERE, B)
    row = world.row(X)
    assert (row["matched_entry"], row["match_source"], row["match_held"]) == (None, None, None)
    assert world.reservations() == []
    world.assert_matched("OTHER LINE", world.content_hash("booked"))
    before = world.unchanged()
    world.again()
    assert world.unchanged() == before

    # From there, the expense account of the entry is typed over B.
    if approved_at_once:  # the known limit: a second booking, as on the base
        world.save(world.review(), "a", FEES)
        assert world.decision_of() == ("approved", FEES)
    else:
        world.keep(FEES)
        world.again()
        world.assert_matched(X, world.content_hash("booked"))


@pytest.mark.parametrize("day", [9, 11], ids=["earlier line", "later line"])
def test_the_entry_is_told_of_whichever_line_comes_first(world: Books, day: int) -> None:
    world.start(("OTHER LINE", -1000, day))
    world.keep(B)
    world.book(10, (A, -1000), (FEES, 1000), narration="booked")

    world.again()

    assert world.proposal_of() == ("queue", ELSEWHERE, B)
    assert world.reservations() == []
    world.assert_matched("OTHER LINE", world.content_hash("booked"))
    before = world.unchanged()
    world.again()
    assert world.unchanged() == before

    # Once the user says whose entry it is, there is nothing to tell of any more.
    world.confirm(world.review(), "OTHER LINE")
    world.again()
    assert world.proposal_of() == ("create", None, B)


@pytest.mark.parametrize(
    ("first", "second", "proposal"),
    [
        (FEES, FUN, ("queue", "ambiguous match", B)),
        (B, FEES, ("queue", ELSEWHERE, B)),
        (FEES, B, ("queue", ELSEWHERE, B)),
        (B, B, ("create", None, B)),
    ],
    ids=["neither moves B", "the first does", "the second does", "both do"],
)
def test_two_entries_that_earlier_lines_take(
    world: Books, first: str, second: str, proposal: tuple[str, str | None, str]
) -> None:
    """The window of X, on the 10th, holds both entries; each other line is the first that
    fits one of them. X is told of an entry that does not move B, for nobody has confirmed
    whose it is. One that does is left to the line that has it, as for any row."""
    world.start(("FIRST LINE", -1000, 3), ("SECOND LINE", -1000, 4))
    world.keep(B)
    world.book(8, (A, -1000), (first, 1000), narration="one")
    world.book(9, (A, -1000), (second, 1000), narration="two")

    world.again()

    world.assert_matched("FIRST LINE", world.content_hash("one"))
    world.assert_matched("SECOND LINE", world.content_hash("two"))
    assert world.proposal_of() == proposal


def test_a_transfer_beside_two_that_are_booked_is_paired(world: Books) -> None:
    """The ledger holds two transfers of the amount, and both sides of each have their line.
    That of X is a third one: its other side waits for it, whatever its own rule says."""
    world.rules(RULES + rule("savings-in", "SAVINGS", FOOD))
    world.start(("FIRST LINE", -1000, 3), ("SECOND LINE", -1000, 8))
    world.keep(B)
    world.book(6, (A, -1000), (B, 1000), narration="one")
    world.book(9, (A, -1000), (B, 1000), narration="two")

    world.proposed(
        world.lines(
            B, ("FIRST SIDE", 1000, 3), ("SECOND SIDE", 1000, 8), ("SAVINGS IN", 1000, 10)
        )
    )

    for which, entry in (("FIRST", "one"), ("SECOND", "two")):
        world.assert_matched(f"{which} LINE", world.content_hash(entry))
        world.assert_matched(f"{which} SIDE", world.content_hash(entry))
    assert world.proposal_of() == ("create", None, B)
    assert world.reservations() == [(B, 1000, world.proposal(X))]
    world.assert_queued("SAVINGS IN", "pending transfer")


def test_many_edits_of_one_amount_are_searched_a_fixed_number_of_times(
    world: Books, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each fits the one entry and leaves it to the next, which must not have all that
    follow searched again."""
    memos = [f"GROCER {number}" for number in range(12)]
    world.proposed(world.lines(A, *((memo, -1000, 10) for memo in memos)))
    text = world.review()
    for memo in memos:
        text = marked(text, world.row(memo), "a", B)
    world.unbookable_source(text)
    world.book(10, (A, -1000), (FEES, 1000))
    correlator = importlib.import_module("autobook.pipeline.correlator")
    search, searched = correlator.match_existing, []

    def counted(lines: Iterable[Any], *facts: Any) -> Any:
        some = list(lines)
        searched.extend(some)
        return search(some, *facts)

    monkeypatch.setattr(correlator, "match_existing", counted)
    world.again()

    assert {world.proposal_of(memo) for memo in memos} == {("queue", ELSEWHERE, B)}
    assert len(searched) <= 2 * len(memos)


# An entry of X's amount in A that moves an expense account; the same, M, whose currency is
# unknown where it is no source; and the same in a second currency.
FEES_ENTRY = f"  {A}  -10.00 EUR\n  {FEES}  10.00 EUR\n"
POUND_ENTRY = f"  {A}  -10.00 EUR\n  {M}  10.00 EUR\n"
ABROAD_ENTRY = f"  {A}  -10.00 EUR @@ 8.00 GBP\n  {FEES}  8.00 GBP\n"


@pytest.mark.parametrize("day", [None, 9, 11], ids=["alone", "earlier line", "later line"])
@pytest.mark.parametrize(
    ("typed", "entry", "reason"),
    [
        (M, FEES_ENTRY, f"destination currency unknown; {ELSEWHERE}"),
        (B, POUND_ENTRY, ELSEWHERE),
        (B, ABROAD_ENTRY, ELSEWHERE),
    ],
    ids=["typed account held", "account of the entry held", "entry in two currencies"],
)
def test_an_entry_the_gate_holds_does_not_bar_the_typed_account(
    world: Books, typed: str, entry: str, reason: str, day: int | None
) -> None:
    world.configure(A, B)
    world.start(*([] if day is None else [("OTHER LINE", -1000, day)]))
    (world.keep_unknown if typed == M else world.keep)(typed)
    world.entries.append(f'2026-01-10 * "booked"\n{entry}')
    world.write_ledger()

    world.again()

    assert world.proposal_of() == ("queue", reason, typed)
    assert world.row(X)["match_held"] is None
    world.save(world.review(), "a")
    assert world.decision_of() == ("approved", typed)


def test_an_entry_that_moves_the_typed_account_and_is_held_has_to_be_confirmed(
    world: Books,
) -> None:
    """A guard, with the base's gate: the entry is likely the booking the user asked for."""
    world.configure(A, B)
    world.start()
    world.keep_unknown(M)
    world.book(10, (A, -1000), (M, 1000))

    world.again()

    assert world.proposal_of() == ("queue", "destination currency unknown", M)
    assert world.row(X)["match_held"] == 1
    refused = world.decide(marked(world.review(), world.row(X), "a"))
    assert refused.code == 5
    assert world.decision_of() == ("pending", None)


def test_two_entries_that_fit_leave_the_typed_account_proposed(world: Books) -> None:
    world.start()
    world.keep(B)
    world.book(10, (A, -1000), (FEES, 1000))
    world.book(11, (A, -1000), (FUN, 1000))

    world.again()

    assert world.proposal_of() == ("queue", "ambiguous match", B)


def test_a_reason_of_the_search_itself_stands(world: Books) -> None:
    """It tells of the entry too, and of what is wrong with it."""
    copied = "AB-" + "0" * 26
    world.start()
    world.keep(B)
    world.book(10, (A, -1000), (FEES, 1000), autobook_id=copied)
    world.book(25, (A, -500), (FEES, 500), autobook_id=copied)

    world.again()

    assert world.proposal_of() == ("queue", DUPLICATED, B)
    assert world.row(X)["match_held"] is None


GIVES_UP = "OTHER LINE"


@pytest.mark.parametrize("why", ["its own edit", "the gate"])
@pytest.mark.parametrize("later", [False, True], ids=["alone", "a later line takes the other"])
def test_an_entry_an_earlier_line_gives_up_counts_for_the_row(
    world: Books, why: str, later: bool
) -> None:
    """OTHER LINE is the first that fits the entry that moves B, but it is refused: it has an
    edit to another account, or the gate holds what its rule proposes. The entry is free
    again, so X must not be told only of the one that does not move B."""
    world.rules(RULES + rule("held", GIVES_UP, M))
    world.configure(A, B)
    world.start((GIVES_UP, -1000, 3), *([("LATER LINE", -1000, 12)] if later else []))
    world.keep(B)
    if why == "its own edit":
        world.keep(FUN, GIVES_UP)
    world.book(6, (A, -1000), (B, 1000), narration="moved")
    world.book(10, (A, -1000), (FEES, 1000), narration="fees")

    world.again()

    assert world.proposal_of() == ("queue", "ambiguous match", B)
    if why == "its own edit":
        assert world.proposal_of(GIVES_UP) == ("queue", ELSEWHERE, FUN)
    else:
        assert world.row(GIVES_UP)["match_held"] == 1
    if later:
        world.assert_matched("LATER LINE", world.content_hash("fees"))
    before = world.unchanged()
    world.again()
    assert world.unchanged() == before


def test_an_entry_the_row_gives_up_counts_for_a_later_line_the_gate_holds(
    world: Books,
) -> None:
    """Two entries fit HELD LINE once X does not take the first, so no one entry has to be
    confirmed for it."""
    world.rules(RULES + rule("held", "HELD LINE", M))
    world.configure(A, B)
    world.start(("HELD LINE", -1000, 15))
    world.keep(B)
    world.book(12, (A, -1000), (FEES, 1000))
    world.book(18, (A, -1000), (FUN, 1000))

    world.again()

    assert world.proposal_of() == ("queue", ELSEWHERE, B)
    world.assert_queued("HELD LINE", "destination currency unknown; ambiguous match")
    assert world.row("HELD LINE")["match_held"] is None


# --- 7: how the edit ends or changes -----------------------------------------------------


def test_the_proposed_account_typed_back_ends_the_edit(world: Books) -> None:
    world.proposed_with(B)
    world.save(world.searched(world.review()), "a", FOOD)

    assert world.decision_of() == ("pending", None)
    assert "saved" not in world.record()
    # B is still proposed until the next `propose`, and no rule is named for it.
    text = world.review()
    assert world.shown_as(text) == ("?", B)
    assert world.comments(text) == []
    world.rules(RULES.replace(FOOD, FEES))
    world.again()
    assert world.proposal_of() == ("create", None, FEES)
    assert world.record() is None
    assert world.count() == 1


def approved_as_first_proposed(world: Books) -> str:
    """X proposed with B, then Expenses:Food typed back and approved at once; the
    review, which shows B."""
    world.proposed_with(B)
    text = world.review()
    world.save(text, "a", FOOD)
    assert world.decision_of() == ("approved", FOOD)
    assert "saved" not in world.record()
    return text


def test_the_proposed_account_approved_is_no_correction(world: Books) -> None:
    approved_as_first_proposed(world)

    assert world.indexed() == []
    staleness = importlib.import_module("autobook.pipeline.rule_staleness")
    normaliser = importlib.import_module("autobook.pipeline.normaliser")
    rows = world.of_the_rule()
    assert staleness.corrected(rows, ("Expenses", "Fees"), normaliser.load()) == ()
    assert world.count() == 1


def test_the_same_review_saved_with_a_question_mark_brings_the_edit_back(
    world: Books,
) -> None:
    text = approved_as_first_proposed(world)

    world.save(text, "?")

    assert world.decision_of() == ("pending", None)
    assert world.record() == {"proposed": saved_as(FOOD), "saved": saved_as(B)}
    before = world.unchanged()
    world.again()
    assert world.unchanged() == before


@pytest.mark.parametrize(
    ("typed", "approved", "count"), [(None, B, 1), (FUN, FUN, 2)], ids=["B", "C"]
)
def test_the_same_review_saved_with_an_approval_records_it(
    world: Books, typed: str | None, approved: str, count: int
) -> None:
    text = approved_as_first_proposed(world)

    world.save(text, "a", typed)

    assert world.decision_of() == ("approved", approved)
    record = world.record()
    assert (record["proposed"], record["saved"]) == (saved_as(FOOD), saved_as(approved))
    assert world.indexed() == [approved]
    assert world.count() == count


def test_another_account_typed_over_is_the_edit_from_then_on(world: Books) -> None:
    world.proposed_with(B)

    world.keep(FUN)

    assert world.record() == {"proposed": saved_as(FOOD), "saved": saved_as(FUN)}
    world.again()
    assert world.proposal_of() == ("create", None, FUN)
    assert world.count() == 2


@pytest.mark.parametrize(
    ("typed", "count"), [(None, 1), (FUN, 2)], ids=["B approved", "C approved"]
)
def test_an_approval_withdrawn_brings_the_edit_back(
    world: Books, typed: str | None, count: int
) -> None:
    world.proposed_with(B)
    text = world.review()
    world.save(text, "a", typed)
    assert world.decision_of() == ("approved", typed or B)

    world.save(text, "?")

    assert world.decision_of() == ("pending", None)
    assert world.record() == {"proposed": saved_as(FOOD), "saved": saved_as(B)}
    assert world.count() == count
    before = world.unchanged()
    world.again()
    assert world.unchanged() == before


# `s` and `x`, and the status each leaves.
SET_ASIDE = pytest.mark.parametrize(
    ("mark", "status"), [("s", "skipped"), ("x", "rejected")], ids=["skipped", "rejected"]
)


@SET_ASIDE
def test_a_row_set_aside_keeps_the_edit(world: Books, mark: str, status: str) -> None:
    world.proposed_with(B)

    world.save(world.review(), mark)

    assert world.decision_of() == (status, None)
    assert world.record() == {
        "proposed": saved_as(FOOD),
        "saved": saved_as(B),
        "kept_edit": saved_as(B),
    }
    assert world.count() == 1


@SET_ASIDE
def test_a_row_set_aside_before_it_is_proposed_again_keeps_the_edit(
    world: Books, mark: str, status: str
) -> None:
    """The review still shows what R proposed, and the user leaves it as it is: that takes
    back no edit, and the same edit typed again is no second correction."""
    world.start()
    world.keep(B)
    text = world.review()
    assert world.shown_as(text) == ("?", FOOD)

    world.save(text, mark)

    assert world.decision_of() == (status, None)
    assert world.record()["proposed"] == saved_as(FOOD)
    assert world.record()["saved"] == saved_as(B)

    world.keep(B, text=text)
    assert world.count() == 1
    world.again()
    assert world.proposal_of() == ("create", None, B)


@SET_ASIDE
def test_the_proposed_account_typed_back_on_a_row_set_aside_is_no_edit(
    world: Books, mark: str, status: str
) -> None:
    world.proposed_with(B)

    world.save(world.review(), mark, FOOD)

    assert world.decision_of() == (status, None)
    assert world.record() == {"proposed": saved_as(FOOD), "kept_edit": saved_as(B)}
    assert world.count() == 1


def test_a_trade_rule_ends_the_edit(world: Books) -> None:
    world.proposed_with(B)
    world.rules(RULES + trade("broker", A).replace("SECURITIES", "GROCER"))

    world.again()

    disposition, reason, account = world.proposal_of()
    assert (disposition, account) == ("queue", None)
    assert reason.startswith("no-clearing-account")
    assert world.record() is None


# --- 8: an account that can no longer be booked ------------------------------------------


def test_a_closed_account_queues_the_row_and_stays_shown(world: Books) -> None:
    world.start()
    world.keep(B)
    world.close(B)

    world.again()

    assert world.proposal_of() == ("queue", "account-not-open", B)
    assert world.shown_as(world.review()) == ("?", B)

    world.empty_ledger()
    world.again()
    assert world.proposal_of() == ("create", None, B)


def test_a_booking_made_before_the_account_was_closed_is_the_match(world: Books) -> None:
    """Case 6 goes before case 8: the booking exists, so nothing is created in the account
    that is closed on the line's date."""
    world.start()
    world.keep(B)
    world.book(5, (A, -1000), (B, 1000), narration="moved")
    world.close(B)

    world.again()

    world.assert_matched(X, world.content_hash("moved"))
    assert world.record()["saved"] == saved_as(B)

    world.empty_ledger()
    world.close(B)
    world.again()
    assert world.proposal_of() == ("queue", "account-not-open", B)


def test_a_closed_account_is_told_of_beside_the_entry_that_fits(world: Books) -> None:
    world.start()
    world.keep(B)
    world.book(5, (A, -1000), (FEES, 1000))
    world.close(B)

    world.again()

    assert world.proposal_of() == ("queue", f"account-not-open; {ELSEWHERE}", B)


# --- 9: a split the user wrote -----------------------------------------------------------


def split_kept(world: Books) -> tuple[tuple[tuple[str, ...], int], ...]:
    """X booked as a split with one part to B, and the edit kept; its parts."""
    world.start()
    saved = world.split(world.review(), ("4,00 EUR", B), ("6,00 EUR", FUN))
    assert QUEUED_BY_DECIDE in world.unbookable_source(saved)
    return ((tuple(saved_as(B)), 400), (tuple(saved_as(FUN)), 600))


def test_a_kept_split_is_proposed_and_approved_unchanged(world: Books) -> None:
    parts = split_kept(world)

    world.again()

    assert world.proposal_of() == ("create_split", None, None)
    assert postings(world.row(X)) == parts
    text = world.review()
    assert world.shown_as(text) == ("?", "(split)")
    assert world.comments(text) == []
    listed = [line.split()[2:] for line in text.splitlines() if " > " in line]
    assert listed == [["-10,00", "EUR", A], ["4,00", "EUR", B], ["6,00", "EUR", FUN]]

    world.save(text, "a")
    row = world.row(X)
    assert (row["status"], row["approved_account"]) == ("approved", None)
    assert row["approved_splits"] == row["proposed_splits"]
    assert world.count() == 1


def test_an_entry_has_to_move_every_account_of_a_split(world: Books) -> None:
    parts = split_kept(world)
    world.book(10, (A, -1000), (B, 1000))

    world.again()

    assert world.proposal_of() == ("queue", ELSEWHERE, None)
    assert postings(world.row(X)) == parts


def test_a_closed_part_is_told_of_beside_the_reason_of_the_gate(world: Books) -> None:
    """M is no source here, so its currency is unknown. The user can accept that as shown,
    but not the closed account, for which ``decide`` refuses the whole file."""
    world.configure(A, B)
    world.start()
    saved = world.split(world.review(), ("4,00 EUR", B), ("6,00 EUR", M))
    assert world.decide(saved).code == 0
    assert world.decision_of() == ("pending", None)
    world.close(B)

    world.again()

    reason = "destination currency unknown; account-not-open"
    assert world.proposal_of() == ("queue", reason, None)
    assert f"queued: {reason}" in world.comments(world.review())

    world.empty_ledger()
    world.again()
    assert world.proposal_of() == ("queue", "destination currency unknown", None)


def test_a_currency_the_gate_already_refuses_is_told_of_once(world: Books) -> None:
    world.configure(currencies={M: ("EUR",)})
    world.start()
    world.keep(M)
    world.configure(currencies={M: ("GBP",)})
    opened = world.ledger.read_text(encoding="utf-8")
    assert f"open {M} EUR,GBP,USD\n" in opened
    world.ledger.write_text(
        opened.replace(f"open {M} EUR,GBP,USD\n", f"open {M} GBP\n"), encoding="utf-8"
    )

    world.again()

    assert world.proposal_of() == ("queue", "possible FX leg", M)


# --- 10: nothing was proposed before -----------------------------------------------------


def test_an_account_typed_where_nothing_was_proposed(world: Books) -> None:
    memo = "UNKNOWN SHOP"
    world.start(memo=memo)
    assert world.proposal_of(memo) == ("queue", "no-match", None)
    world.keep(B, memo)

    world.again()

    assert world.proposal_of(memo) == ("create", None, B)
    assert world.record(memo) == {"proposed": None, "saved": saved_as(B)}
    text = world.review()
    assert world.shown_as(text, memo) == ("?", B)
    world.save(text, "a", memo=memo)
    assert world.decision_of(memo) == ("approved", B)
    assert world.indexed() == [B]
    assert world.sql("SELECT * FROM rule_corrections") == []


# --- 11: an edit on a matched row --------------------------------------------------------


def matched_with_an_edit(world: Books) -> None:
    """X matched to an entry that moves B, the edit to B on record."""
    world.start()
    world.keep(B)
    world.book(10, (A, -1000), (B, 1000), narration="moved")
    world.again()
    world.assert_matched(X, world.content_hash("moved"))


def b_is_proposed_once_the_entry_is_deleted(world: Books) -> None:
    assert world.record()["saved"] == saved_as(B)
    world.empty_ledger()
    world.again()
    assert world.proposal_of() == ("create", None, B)


def test_another_account_approved_and_withdrawn_leaves_the_edit(world: Books) -> None:
    matched_with_an_edit(world)
    text = world.review()
    world.save(text, "a", FUN)
    assert world.decision_of() == ("approved", FUN)

    world.save(text, "?")

    # B only: a matched row names no rule that C could correct.
    assert world.count() == 1
    b_is_proposed_once_the_entry_is_deleted(world)


def test_a_match_confirmed_and_withdrawn_leaves_the_edit(world: Books) -> None:
    matched_with_an_edit(world)
    text = world.review()
    world.confirm(text)
    assert world.decision_of() == ("approved", None)
    assert world.record() == {"proposed": saved_as(FOOD), "kept_edit": saved_as(B)}

    world.save(text, "?")

    assert world.count() == 1
    b_is_proposed_once_the_entry_is_deleted(world)


ANOTHER = "f" * 64  # the entry that a rebind takes in place of one that has gone
KEPT = {"proposed": saved_as(FOOD), "kept_edit": saved_as(B)}


def rebound(world: Books, *, applied: bool = False) -> tuple[str, dict[str, Any]]:
    """The match confirmed, and written if ``applied``; then its entry has gone and the row
    is bound to another. The review, and what the record keeps of the match replaced."""
    matched_with_an_edit(world)
    text = world.review()
    world.confirm(text)
    former = world.row(X)["matched_entry"]
    if applied:
        world.set(X, status="applied", applied_entry=former)
    world.recorded(text, "match", ANOTHER, orphaned=True)
    assert world.row(X)["match_source"] == "rebound"
    return text, {
        "matched_entry": former,
        "match_source": "search",
        "applied_entry": former if applied else None,
    }


def test_a_rebind_withdrawn_leaves_the_edit(world: Books) -> None:
    text, replaced = rebound(world)
    assert world.decision_of() == ("approved", None)
    assert world.record() == {**replaced, **KEPT}

    world.save(text, "?")

    assert world.decision_of() == ("pending", None)
    b_is_proposed_once_the_entry_is_deleted(world)


def test_a_repair_withdrawn_leaves_the_record_as_it_was(world: Books) -> None:
    """The row is applied again, not pending: it has no kept edit, only the record of one,
    which another repair needs as well."""
    text, replaced = rebound(world, applied=True)
    assert world.record() == {**replaced, **KEPT}

    for _ in range(2):
        world.recorded(text, "keep", held="rebound")
        row = world.row(X)
        assert (row["status"], row["applied_entry"]) == ("applied", replaced["applied_entry"])
        assert world.record() == KEPT

        world.recorded(text, "match", ANOTHER, orphaned=True)
        assert world.record() == {**replaced, **KEPT}


def test_a_rebound_row_rejected_keeps_both_records(world: Books) -> None:
    text, replaced = rebound(world)

    world.save(text, "x")

    assert world.decision_of() == ("rejected", None)
    assert world.record() == {**replaced, **KEPT, "saved": saved_as(B)}
    assert world.count() == 1


def test_a_skip_of_the_matched_row_leaves_the_edit(world: Books) -> None:
    matched_with_an_edit(world)

    world.save(world.review(), "s")

    assert world.decision_of() == ("skipped", None)
    assert world.record()["saved"] == saved_as(B)


# --- a source account that is not configured ---------------------------------------------


def test_an_unconfigured_source_proposes_the_edit_and_not_one_taken_back(
    world: Books,
) -> None:
    world.proposed_with(B)
    world.configure(B, M)

    world.again()

    assert world.proposal_of() == ("queue", "the source account is not configured", B)

    world.save(world.searched(world.review()), "a", FOOD)
    world.again()
    assert world.proposal_of() == ("queue", "the source account is not configured", FOOD)
    assert world.record() is None


@pytest.mark.parametrize(
    "entry",
    [FEES_ENTRY, POUND_ENTRY, ABROAD_ENTRY],
    ids=["an expense", "account held by the gate", "in two currencies"],
)
def test_an_unconfigured_source_tells_of_the_entry_beside_its_own_reason(
    world: Books, entry: str
) -> None:
    """``a`` is accepted beside the entry, so the reason has to tell of it."""
    world.configure(A, B)
    world.start()
    world.keep(B)
    world.configure(B)
    world.entries.append(f'2026-01-10 * "booked"\n{entry}')
    world.write_ledger()

    world.again()

    reason = f"the source account is not configured; {ELSEWHERE}"
    assert world.proposal_of() == ("queue", reason, B)
    assert world.row(X)["match_held"] is None
    text = world.review()
    assert world.comments(text) == [f"queued: {reason}"]
    world.save(text, "a")
    assert world.decision_of() == ("approved", B)


def test_an_unconfigured_source_still_bars_a_create_beside_the_typed_booking(
    world: Books,
) -> None:
    """A guard, with the base's gate: the entry moves the typed account, and is held."""
    world.configure(A, B)
    world.start()
    world.keep_unknown(M)
    world.configure(B)
    world.book(10, (A, -1000), (M, 1000))

    world.again()

    assert world.proposal_of() == ("queue", "the source account is not configured", M)
    assert world.row(X)["match_held"] == 1
    refused = world.decide(marked(world.review(), world.row(X), "a"))
    assert refused.code == 5
    assert world.decision_of() == ("pending", None)
