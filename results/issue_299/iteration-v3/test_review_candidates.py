"""The review file shows the entries that match a row or hold it back, and ``decide`` records
what the user decides on them.

The review-file specification (``docs/design/specs/review-file/v1.md``), R1 to R4. Every
statement is built by ``tests/fixtures/synthetic/ofx_builder.py``; the ledger, the rules
file and the configuration are written to ``tmp_path``, and everything in them is invented.
The commands are called as ``autobook.cli.main([...])``, and staging is read back with plain
SQL. ``review-file`` finds the configuration where it looks by default.

A = ``Assets:Checking`` and B = ``Assets:Savings`` are EUR sources; M = ``Assets:Pound`` is
a source with EUR and GBP statements.

Nothing of Autobook is imported at module scope or in a fixture: a missing piece must fail
a test, not the collection.
"""

from __future__ import annotations

import datetime
import importlib
import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

from tests.test_propose_classify import Result, marked, rule, shown, trade
from tests.test_propose_correlate import OPENED, Ledger

A = "Assets:Checking"
B = "Assets:Savings"
M = "Assets:Pound"
DEPOSIT = "Assets:Deposit"  # the user's own, with no statements
FOOD = "Expenses:Food"
FUN = "Expenses:Fun"
NEW = "Expenses:New"
INCOME = "Income:Interest"

DAY = datetime.date(2026, 1, 6)

# Which refusal it was: fixed texts of `decide`.
LOST = "the row's recorded match is no longer in the ledger"
GONE = "the ledger no longer holds the matched entry as the review showed it"
CHANGED = "the matched entry has changed since the review"
CLAIMED = "another row already claims the matched entry"
NOT_OFFERED = "`m` is not offered on this line"
CANNOT_MATCH = "this candidate cannot be the match"
IDENTICAL = "identical entries share this line"
TWO_M = "two `m` on one entry in one account and currency"
UNSHOWN = "a create over a match the review did not show as proposed"
NO_FIT = "the matched entry no longer fits the line"
TO_CONFIRM = "the entry in the ledger has to be confirmed first"

HELD = (
    "#   an entry already in the ledger may be this line, so a is refused, whatever the account"
)
HELD_COMMENT = f"{HELD}: m on its candidate line confirms it; else mark it s, or leave it at ?"
# What `a` does beside an entry that may be the line, and how to confirm the entry.
BOOKED_BESIDE = (
    "#   an entry already in the ledger may be this line, and creating the row books it again: "
)
M_CONFIRMS = f"{BOOKED_BESIDE}m on its candidate line confirms it"
NOT_A_COPY = f"{M_CONFIRMS}, where the ledger holds no copy of it"
SEARCH_AGAIN = (
    f"{BOOKED_BESIDE}run `autobook propose`, which matches the row to the entry if no other"
    " fits, and review again"
)
CONFIGURE = (
    f"{BOOKED_BESIDE}to confirm the entry, configure the source account again, run"
    " `autobook propose` and review again"
)
SKIP_IT = f"{BOOKED_BESIDE}if it is, mark the row s, or leave it at ?"
OTHER_SIDE = (
    "#   an entry already in the ledger may be the other side of this line, and creating the"
    " row books it again: if it is, mark the row s, or leave it at ?"
)
REMOVE_COPY = "to confirm the entry, remove its copy from the ledger and review again"
LOST_COMMENT = (
    "#   the entry this row was matched to is not in the ledger any more: run"
    " `autobook propose` and review again before you approve the row"
)
IN_LEDGER = "#   already in the ledger: typing an account and marking it a would book it twice"


class Books(Ledger):
    """:class:`Ledger` with M configured, and what a test of candidate lines does."""

    def __init__(self, root: Path, capsys: pytest.CaptureFixture[str]) -> None:
        self.deposit = "EUR"
        super().__init__(root, capsys)
        self.configure(A, B, M, currencies={M: ("EUR", "GBP")})
        default = root / "xdg-config" / "autobook" / "config.toml"
        default.parent.mkdir(parents=True, exist_ok=True)
        default.symlink_to(self.config)  # its paths stay those of the file it names

    # -- the ledger --

    def write_ledger(self, *booked: tuple[str, str, str]) -> None:
        assert not booked
        opened = OPENED.replace(f"open {DEPOSIT} EUR", f"open {DEPOSIT} {self.deposit}")
        self.ledger.write_text(opened + "".join(self.entries), encoding="utf-8")

    def open_deposit(self, currencies: str) -> None:
        self.deposit = currencies
        self.write_ledger()

    def write(self, narration: str, *postings: str, autobook_id: str | None = None) -> int:
        """Append an entry of 6 January with these posting lines; its number."""
        self.entries.append(_entry(narration, postings, autobook_id))
        self.write_ledger()
        return len(self.entries) - 1

    def paid(self, narration: str, source: str = A, autobook_id: str | None = None) -> int:
        """An entry of 10.00 EUR from ``source`` to Expenses:Food."""
        postings = (f"{source}  -10.00 EUR", f"{FOOD}  10.00 EUR")
        return self.write(narration, *postings, autobook_id=autobook_id)

    def edit(self, number: int, narration: str, *postings: str, **meta: str) -> None:
        self.entries[number] = _entry(narration, postings, meta.get("autobook_id"))
        self.write_ledger()

    def delete(self, number: int) -> None:
        self.entries[number] = ""
        self.write_ledger()

    def copy(self, number: int) -> None:
        self.entries.append(self.entries[number])
        self.write_ledger()

    def content_hash_of_all(self, narration: str) -> str:
        """The one content hash of the entries with this ``narration``."""
        reader = importlib.import_module("autobook.book.reader")
        identity = importlib.import_module("autobook.book.identity")
        entries, errors, _ = reader.load(self.ledger)
        assert not errors
        (found,) = {
            identity.content_hash(e)
            for e in entries
            if getattr(e, "narration", None) == narration
        }
        return str(found)

    # -- statements --

    def propose_again(self) -> None:
        """Another ``autobook propose``: the first file handed over once more adds no row."""
        self.proposed(str(self.root / "statement-1.ofx"))

    def spent(self, *memos: str, source: str = A) -> None:
        """Propose a line of -10.00 EUR of 5 January for each of ``memos``."""
        lines = [(memo, -1000, 5) for memo in memos]
        self.proposed(self.lines(source, *lines, currency="EUR"))

    # -- the review loop --

    def review(self) -> str:
        result = self.run("review-file")
        assert result.code == 0, result.err
        return result.out

    def checked(self, text: str) -> Result:
        """``decide --check``, which writes nothing."""
        saved = self.root / "checked.txt"
        saved.write_text(text, encoding="utf-8")
        saved.chmod(0o600)
        before = self.snapshot()
        result = self.run(
            "decide", "--check", "--config", str(self.config), "--from", str(saved)
        )
        assert self.snapshot() == before
        return result

    def accepted(self, text: str) -> str:
        """``decide`` takes ``text``; what it says."""
        checked = self.checked(text)
        result = self.decide(text)
        assert result.code == 0, result.err
        assert (checked.code, checked.err) == (0, result.err)
        return result.err

    def refused(self, text: str, why: str, code: int = 5) -> None:
        """``decide`` refuses ``text`` for ``why``, and leaves every table as it was."""
        checked = self.checked(text)
        before = self.snapshot()
        result = self.decide(text)
        assert result.code == code, result.err
        assert why in result.err, result.err
        assert (checked.code, checked.err) == (code, result.err)
        assert self.snapshot() == before

    # -- the file --

    def row_id(self, text: str, memo: str) -> str:
        proposal = self.proposal(memo)
        (found,) = [row_id for row_id in shown(text) if proposal.endswith(row_id)]
        return found

    def under(self, text: str, memo: str) -> dict[str, list[str]]:
        """The candidate lines under the row of ``memo``: by line ID, the other columns."""
        row_id = self.row_id(text, memo)
        cells = [line.split() for line in text.splitlines() if line.startswith(f"{row_id}.")]
        return {c[0]: c[1:] for c in cells if c[0].count(".") == 1}

    def line(self, text: str, memo: str, narration: str) -> str:
        """The ID of the candidate line with ``narration`` under the row of ``memo``."""
        (found,) = [
            line_id
            for line_id, cells in self.under(text, memo).items()
            if " ".join(cells).endswith(f" {narration}")
        ]
        return found

    def choose(self, text: str, memo: str, narration: str) -> str:
        """``text`` with ``m`` on that candidate line."""
        return _mark(text, self.line(text, memo, narration), "m")

    def mark(self, text: str, memo: str, status: str, account: str | None = None) -> str:
        return marked(text, self.row(memo), status, account)

    def comments(self, text: str, memo: str) -> list[str]:
        """The comment lines directly above the row's line."""
        row_id = self.row_id(text, memo)
        found: list[str] = []
        for line in text.splitlines():
            if line.split(" ", 1)[0] == row_id:
                return found
            found = [*found, line] if line.startswith("#   ") else []
        raise AssertionError("the row is not in the review file")

    # -- staging --

    def baseline(self, text: str, memo: str) -> dict[str, Any]:
        """What the review ``text`` records of the row."""
        (review,) = self.sql(
            "SELECT baselines FROM reviews WHERE review_id = ?", text.split()[2]
        )
        found: dict[str, Any] = json.loads(review["baselines"])[self.proposal(memo)]
        return found

    def approvals(self, memo: str) -> dict[str, Any]:
        """The approvals of the row that are not null, by review ID."""
        proposal = self.proposal(memo)
        found = {}
        for review in self.sql("SELECT review_id, baselines FROM reviews"):
            record = json.loads(review["baselines"]).get(proposal, {})
            if record.get("approved") is not None:
                found[review["review_id"]] = record["approved"]
        return found

    def state(self, memo: str) -> tuple[Any, ...]:
        row = self.row(memo)
        return (
            row["status"],
            row["matched_entry"],
            row["match_source"],
            row["approved_account"],
        )


def _entry(narration: str, postings: Sequence[str], autobook_id: str | None) -> str:
    meta = "" if autobook_id is None else f'  autobook-id: "{autobook_id}"\n'
    lines = "".join(f"  {posting}\n" for posting in postings)
    return f'2026-01-06 * "{narration}"\n{meta}{lines}'


def _mark(text: str, line_id: str, status: str) -> str:
    found, count = re.subn(
        rf"^({re.escape(line_id)} +)\S", rf"\g<1>{status}", text, flags=re.MULTILINE
    )
    assert count == 1
    return found


def _match(identity: str, fingerprint: str | None = None) -> dict[str, Any]:
    return {
        "decision": "match",
        "match": {"identity": identity, "fingerprint": fingerprint or identity},
    }


CREATE: dict[str, Any] = {"decision": "create", "match": None}


def _shown(record: dict[str, Any], screen: str) -> dict[str, list[str]]:
    """The identities a screen of ``shown`` holds, by account."""
    return {
        ":".join(searched["account"]): sorted(e["identity"] for e in searched["entries"])
        for searched in record["shown"][screen]
    }


def _autobook_id(last: str) -> str:
    return "AB-" + "0" * 25 + last


# Added to an entry, these move a second currency and leave its EUR postings as they are.
POUNDS = (f"{FUN}  1.00 GBP", f"{NEW}  -1.00 GBP")


@pytest.fixture
def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Books:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg-config"))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    return Books(tmp_path, capsys)


# --- 1. the match `propose` found --------------------------------------------------------


def test_the_matched_entry_stands_under_its_row_and_a_confirms_it(world: Books) -> None:
    world.paid("by hand")
    world.spent("SHOP ONE")
    entry = world.content_hash("by hand")

    text = world.review()

    assert shown(text)[world.row_id(text, "SHOP ONE")] == ("?", "(none)")
    line_id = f"{world.row_id(text, 'SHOP ONE')}.m{entry[:12]}"
    assert world.under(text, "SHOP ONE") == {
        line_id: ["-", "2026-01-06", "-10,00", "EUR", FOOD, "by", "hand"]
    }
    assert not any("may be this line" in c for c in world.comments(text, "SHOP ONE"))

    before = world.snapshot()
    world.accepted(text)
    assert world.snapshot() == before  # saved as written, nothing changes

    world.accepted(world.mark(text, "SHOP ONE", "a"))

    assert world.state("SHOP ONE") == ("approved", entry, "search", None)
    assert world.approvals("SHOP ONE") == {text.split()[2]: _match(entry)}


def test_an_entry_booked_after_propose_is_said_to_be_booked_again_by_a(world: Books) -> None:
    """Staging holds no match, so the row shows its proposal, and `a` creates."""
    world.spent("GROCER ONE")
    world.assert_create("GROCER ONE", FOOD)
    assert not any("already in the ledger" in line for line in world.review().splitlines())
    world.paid("by hand")

    text = world.review()

    assert shown(text)[world.row_id(text, "GROCER ONE")] == ("?", FOOD)
    assert len(world.under(text, "GROCER ONE")) == 1
    assert world.comments(text, "GROCER ONE") == ["#   rule grocer", SEARCH_AGAIN]

    # As the comment says: `propose` matches the entry, and `a` then confirms it.
    world.propose_again()
    later = world.review()
    assert world.comments(later, "GROCER ONE") == []
    world.accepted(world.mark(later, "GROCER ONE", "a"))
    assert world.state("GROCER ONE")[:3] == (
        "approved",
        world.content_hash("by hand"),
        "search",
    )


def test_a_row_is_told_of_an_entry_only_where_nothing_else_tells_of_it(world: Books) -> None:
    world.paid("by hand")
    world.spent("GROCER ONE", "GROCER TWO")
    text = world.review()
    # One line is matched. The entry is that line's, so the other is a second payment.
    for memo in ("GROCER ONE", "GROCER TWO"):
        assert len(world.under(text, memo)) == 1
        assert not any("already in the ledger" in c for c in world.comments(text, memo))

    world.paid("second")
    world.paid("third")
    world.propose_again()
    text = world.review()
    queued = [m for m in ("GROCER ONE", "GROCER TWO") if world.row(m)["queue_reason"]]
    assert queued
    for memo in queued:
        world.assert_queued(memo, "ambiguous match")
        assert not any(BOOKED_BESIDE in c for c in world.comments(text, memo))


def test_a_trade_line_is_not_sent_to_propose_which_matches_none(world: Books) -> None:
    world.rules(trade("broker", A))
    world.paid("by hand")
    world.spent("SECURITIES ONE")
    world.assert_queued("SECURITIES ONE", "no-clearing-account: broker")

    text = world.review()

    assert world.comments(text, "SECURITIES ONE")[-1] == SKIP_IT
    world.refused(world.choose(text, "SECURITIES ONE", "by hand"), NOT_OFFERED)
    world.accepted(world.mark(text, "SECURITIES ONE", "s"))
    assert world.state("SECURITIES ONE")[0] == "skipped"


def test_a_row_of_an_account_not_configured_is_told_to_configure_it(world: Books) -> None:
    several: dict[str, tuple[str, ...]] = {M: ("EUR", "GBP")}
    world.spent("GROCER ONE")
    world.configure(B, M, currencies=several)
    world.proposed(world.lines(B, ("PAY ONE", 77, 5)))
    world.assert_queued("GROCER ONE", "the source account is not configured")
    world.paid("by hand")

    assert world.comments(world.review(), "GROCER ONE")[-1] == CONFIGURE

    # As the comment says.
    world.configure(A, B, M, currencies=several)
    world.propose_again()
    world.accepted(world.mark(world.review(), "GROCER ONE", "a"))
    entry = world.content_hash("by hand")
    assert world.state("GROCER ONE") == ("approved", entry, "search", None)


# --- 2. an ambiguous line ----------------------------------------------------------------


def _ambiguous(world: Books) -> str:
    world.paid("first")
    world.paid("second")
    world.spent("GROCER ONE")
    world.assert_queued("GROCER ONE", "ambiguous match")
    return world.review()


@pytest.mark.parametrize("narration", ["first", "second"])
def test_an_ambiguous_line_takes_no_m(world: Books, narration: str) -> None:
    text = _ambiguous(world)

    assert len(world.under(text, "GROCER ONE")) == 2
    assert world.baseline(text, "GROCER ONE")["offer"] == "no_chosen_match"
    world.refused(world.choose(text, "GROCER ONE", narration), NOT_OFFERED)


def test_a_creates_over_both_entries_of_an_ambiguous_line(world: Books) -> None:
    text = _ambiguous(world)
    entries = sorted(world.content_hash(n) for n in ("first", "second"))

    world.accepted(world.mark(text, "GROCER ONE", "a"))

    assert world.state("GROCER ONE") == ("approved", None, None, FOOD)
    assert world.approvals("GROCER ONE") == {text.split()[2]: CREATE}
    record = world.baseline(text, "GROCER ONE")
    assert _shown(record, "exact") == {A: entries}
    assert _shown(record, "transfer") == {A: []}


# --- 3. a line of a multi-currency source, and claims -------------------------------------


def test_m_chooses_a_candidate_of_a_multi_currency_line(world: Books) -> None:
    world.paid("first", M)
    world.paid("second", M)
    world.spent("SHOP ONE", source=M)
    first = world.content_hash("first")
    text = world.review()
    assert world.baseline(text, "SHOP ONE")["offer"] == "full"

    saved = world.choose(text, "SHOP ONE", "first")
    world.accepted(saved)

    assert world.state("SHOP ONE") == ("approved", first, "chosen", None)
    assert world.approvals("SHOP ONE") == {text.split()[2]: _match(first)}
    assert world.under(saved, "SHOP ONE")[world.line(text, "SHOP ONE", "second")][0] == "-"
    record = world.baseline(text, "SHOP ONE")
    assert _shown(record, "exact") == {
        M: sorted([first, world.content_hash("second")]),
    }
    assert _shown(record, "transfer") == {M: []}
    # `propose` matches no line of M, so each review says what `a` would do.
    assert world.comments(text, "SHOP ONE")[-1] == M_CONFIRMS


def test_an_entry_another_line_claims_is_shown_and_cannot_be_chosen(world: Books) -> None:
    world.paid("first", M)
    world.paid("second", M)
    world.spent("SHOP ONE", "SHOP TWO", source=M)
    text = world.review()
    world.accepted(world.choose(text, "SHOP ONE", "first"))

    later = world.review()

    assert len(world.under(later, "SHOP TWO")) == 2
    world.refused(world.choose(later, "SHOP TWO", "first"), CLAIMED)
    world.accepted(world.choose(later, "SHOP TWO", "second"))
    assert world.row("SHOP TWO")["matched_entry"] == world.content_hash("second")


def test_the_two_lines_of_a_conversion_each_take_its_entry(world: Books) -> None:
    """A claim is per account and currency: the EUR and the GBP side are two lines."""
    world.write("conversion", f"{M}  -10.00 EUR @@ 9.00 GBP", f"{M}  9.00 GBP")
    world.proposed(
        world.lines(M, ("SWAP OUT", -1000, 5), currency="EUR"),
        world.lines(M, ("SWAP IN", 900, 5), currency="GBP"),
    )
    text = world.review()
    both = world.choose(text, "SWAP OUT", "conversion")

    world.accepted(world.choose(both, "SWAP IN", "conversion"))

    entry = world.content_hash("conversion")
    for memo in ("SWAP OUT", "SWAP IN"):
        assert world.state(memo) == ("approved", entry, "chosen", None)


def _far_copy(narration: str, source: str) -> str:
    """An entry with the same ``autobook-id``, two months after the others."""
    postings = (f"{source}  -3.00 EUR", f"{FOOD}  3.00 EUR")
    return _entry(narration, postings, _autobook_id("A")).replace("2026-01-06", "2026-03-06")


def test_m_is_not_promised_for_an_entry_with_a_copy_elsewhere(world: Books) -> None:
    """The copy has no line under the row, and `decide` counts it (G2)."""
    world.paid("by hand", M, _autobook_id("A"))
    world.entries.append(_far_copy("far away", M))
    world.write_ledger()
    world.spent("SHOP ONE", source=M)

    text = world.review()

    assert len(world.under(text, "SHOP ONE")) == 1
    assert world.comments(text, "SHOP ONE")[-1] == BOOKED_BESIDE + REMOVE_COPY
    world.refused(world.choose(text, "SHOP ONE", "by hand"), GONE)

    world.paid("second", M)
    text = world.review()
    assert world.comments(text, "SHOP ONE")[-1] == NOT_A_COPY
    world.accepted(world.choose(text, "SHOP ONE", "second"))

    # As the first comment says.
    world.delete(1)
    world.accepted(world.choose(text, "SHOP ONE", "by hand"))
    assert world.state("SHOP ONE")[:3] == ("approved", _autobook_id("A"), "chosen")


def test_m_is_not_promised_for_an_entry_another_row_claims(world: Books) -> None:
    """The claim on the first entry is unclear, for it has a copy; that on the second is
    not. So the third line may be a copy of the first, and `m` takes neither."""
    first = world.paid("first", M)
    world.paid("second", M)
    world.spent("SHOP ONE", "SHOP TWO", "SHOP THREE", source=M)
    text = world.review()
    both = world.choose(text, "SHOP ONE", "first")
    world.accepted(world.choose(both, "SHOP TWO", "second"))
    world.copy(first)

    text = world.review()

    assert world.comments(text, "SHOP THREE")[-1] == BOOKED_BESIDE + REMOVE_COPY
    world.refused(world.choose(text, "SHOP THREE", "first"), IDENTICAL)
    world.refused(world.choose(text, "SHOP THREE", "second"), CLAIMED)


def test_a_create_is_bound_to_the_entry_another_row_claims(world: Books) -> None:
    world.paid("by hand")
    world.spent("GROCER ONE", "GROCER TWO")
    entry = world.content_hash("by hand")
    rows = sorted(
        ("GROCER ONE", "GROCER TWO"), key=lambda m: world.row(m)["matched_entry"] or ""
    )
    other, claimant = rows
    assert world.row(claimant)["matched_entry"] == entry
    assert world.row(other)["matched_entry"] is None
    text = world.review()
    assert len(world.under(text, other)) == 1

    world.accepted(world.mark(text, other, "a"))

    assert world.state(other) == ("approved", None, None, FOOD)
    assert _shown(world.baseline(text, other), "exact") == {A: [entry]}


def test_an_entry_the_bookmark_accounts_for_is_not_shown(world: Books) -> None:
    world.paid("reconciled")
    world.bookmark(A, 6, ledger=-1000, bank=-1000)
    world.entries.append(f'2026-01-08 * "later"\n  {A}  -10.00 EUR\n  {FOOD}  10.00 EUR\n')
    world.write_ledger()
    world.proposed(world.lines(A, ("SHOP ONE", -1000, 7)))

    text = world.review()

    assert [cells[1] for cells in world.under(text, "SHOP ONE").values()] == ["2026-01-08"]


def test_a_matched_entry_the_bookmark_accounts_for_has_a_comment_and_no_line(
    world: Books,
) -> None:
    world.paid("by hand")
    world.spent("SHOP ONE")
    world.bookmark(A, 6, ledger=-1000, bank=-1000)

    text = world.review()

    assert world.under(text, "SHOP ONE") == {}
    assert world.comments(text, "SHOP ONE") == [IN_LEDGER]


# --- 4. what holds a row back without being its match --------------------------------------


def _disagreeing(world: Books) -> str:
    """A line of B, 9.00, beside Autobook's entry of 10.00 from A."""
    world.write("booked", f"{A}  -10.00 EUR", f"{B}  10.00 EUR", autobook_id=_autobook_id("A"))
    world.proposed(world.lines(B, ("FROMCHECK ONE", 900, 5)))
    assert "transfer amounts disagree" in world.row("FROMCHECK ONE")["queue_reason"]
    return world.review()


def test_an_entry_of_another_amount_is_an_e_line_that_a_creates_over(world: Books) -> None:
    text = _disagreeing(world)

    ((line_id, cells),) = world.under(text, "FROMCHECK ONE").items()
    assert line_id.partition(".")[2].startswith("e")
    assert cells[:4] == ["-", "2026-01-06", "10,00", "EUR"]
    record = world.baseline(text, "FROMCHECK ONE")
    assert _shown(record, "transfer")[B] == [_autobook_id("A")]
    world.refused(_mark(text, line_id, "m"), CANNOT_MATCH)

    world.accepted(world.mark(text, "FROMCHECK ONE", "a"))

    assert world.state("FROMCHECK ONE") == ("approved", None, None, A)
    assert world.approvals("FROMCHECK ONE") == {text.split()[2]: CREATE}


@pytest.mark.parametrize("claimed", [False, True], ids=["free", "claimed by a line of B"])
def test_an_entry_found_only_in_the_destination_is_an_e_line(
    world: Books, claimed: bool
) -> None:
    world.write("arrived", f"{B}  10.00 EUR", f"{INCOME}  -10.00 EUR")
    entry = world.content_hash("arrived")
    files = [world.lines(A, ("TOSAVE ONE", -1000, 5))]
    if claimed:
        files.append(world.lines(B, ("PAY ONE", 1000, 5)))
    world.proposed(*files)
    if claimed:
        assert world.row("PAY ONE")["matched_entry"] == entry

    text = world.review()

    line_id = world.line(text, "TOSAVE ONE", "arrived")
    assert line_id.partition(".")[2] == f"e{entry[:12]}"
    lines = text.splitlines()
    (at,) = [n for n, line in enumerate(lines) if line.startswith(f"{line_id} ")]
    assert lines[at - 1] == f"#   only in {B}"
    record = world.baseline(text, "TOSAVE ONE")
    assert _shown(record, "exact") == {A: [], B: [entry]}
    world.refused(_mark(text, line_id, "m"), CANNOT_MATCH)

    world.accepted(world.mark(text, "TOSAVE ONE", "a"))

    assert world.state("TOSAVE ONE") == ("approved", None, None, B)
    assert world.approvals("TOSAVE ONE") == {text.split()[2]: CREATE}


@pytest.mark.parametrize("booked", ["before propose", "after propose"])
def test_an_entry_found_only_in_the_destination_is_warned_of(world: Books, booked: str) -> None:
    """`propose` queues no row for it, so nothing but the comment says what `a` does."""
    if booked == "before propose":
        world.write("arrived", f"{B}  10.00 EUR", f"{INCOME}  -10.00 EUR")
    world.proposed(world.lines(A, ("TOSAVE ONE", -1000, 5)))
    world.assert_create("TOSAVE ONE", B)
    if booked == "after propose":
        assert OTHER_SIDE not in world.comments(world.review(), "TOSAVE ONE")
        world.write("arrived", f"{B}  10.00 EUR", f"{INCOME}  -10.00 EUR")

    text = world.review()

    assert world.comments(text, "TOSAVE ONE") == ["#   rule to-savings", OTHER_SIDE]


def test_a_transfer_booked_after_propose_at_another_amount_is_warned_of(world: Books) -> None:
    world.spent("GROCER ONE")
    world.assert_create("GROCER ONE", FOOD)
    postings = (f"{A}  -10.50 EUR", f"{B}  10.50 EUR")
    world.write("booked", *postings, autobook_id=_autobook_id("A"))

    text = world.review()

    ((line_id, _),) = world.under(text, "GROCER ONE").items()
    assert line_id.partition(".")[2].startswith("e")
    assert world.comments(text, "GROCER ONE") == ["#   rule grocer", OTHER_SIDE]


def test_a_matched_row_is_not_warned_of_another_entry(world: Books) -> None:
    """There `a` confirms the match and books nothing."""
    world.paid("by hand")
    world.spent("SHOP ONE")
    postings = (f"{A}  -10.50 EUR", f"{B}  10.50 EUR")
    world.write("booked", *postings, autobook_id=_autobook_id("A"))

    text = world.review()

    assert len(world.under(text, "SHOP ONE")) == 2
    assert world.comments(text, "SHOP ONE") == []


def test_a_validated_claim_hides_an_entry_from_the_transfer_screen(world: Books) -> None:
    text = _disagreeing(world)
    (line,) = world.baseline(text, "FROMCHECK ONE")["lines"]
    (entry,) = line["entries"]
    world.proposed(world.lines(B, ("ARRIVED ONE", 1000, 6)))
    claimed = {"status": "applied", "applied_entry": entry["identity"]}
    world.set("ARRIVED ONE", matched_entry=entry["identity"], **claimed)
    # The claim alone does not hide it: nothing says that the entry is as it was applied.
    found = _shown(world.baseline(world.review(), "FROMCHECK ONE"), "transfer")
    assert found == {A: [entry["identity"]], B: [entry["identity"]]}

    world.set("ARRIVED ONE", applied_hash=entry["fingerprint"])

    # It is a claim in B, so it says nothing of the entry's other side.
    found = _shown(world.baseline(world.review(), "FROMCHECK ONE"), "transfer")
    assert found == {A: [entry["identity"]], B: []}


def test_a_split_is_searched_for_what_it_moves_in_each_own_account(world: Books) -> None:
    """Two parts of 1.00 and 3.00 to B: one entry of 4.00 there may be both."""
    world.rules(
        """
[[rule]]
id = "parts"
match = { pattern = '^PARTS(?!\\w)' }
splits = [
  { account = "Assets:Savings", type = "fixed", cents = 100 },
  { account = "Assets:Savings", type = "fixed", cents = 300 },
  { account = "Expenses:Food", type = "remainder" },
]
"""
    )
    world.write("arrived", f"{B}  4.00 EUR", f"{INCOME}  -4.00 EUR")
    world.proposed(world.lines(A, ("PARTS ONE", -1000, 5)))
    assert world.row("PARTS ONE")["disposition"] == "create_split"

    text = world.review()

    entry = world.content_hash("arrived")
    line_id = world.line(text, "PARTS ONE", "arrived")
    assert line_id.partition(".")[2] == f"e{entry[:12]}"
    assert world.under(text, "PARTS ONE")[line_id][2:4] == ["4,00", "EUR"]
    assert _shown(world.baseline(text, "PARTS ONE"), "exact") == {A: [], B: [entry]}


# --- 5. identical entries -------------------------------------------------------------------


@pytest.mark.parametrize("ids", [(None, None), (None, "A")], ids=["one identity", "two"])
def test_identical_entries_share_a_line_that_takes_no_m(
    world: Books, ids: tuple[str | None, ...]
) -> None:
    for last in ids:
        world.paid("twice", M, last and _autobook_id(last))
    world.spent("SHOP ONE", source=M)

    text = world.review()

    ((line_id, _),) = world.under(text, "SHOP ONE").items()
    assert f"#   2 identical entries\n{line_id} " in text
    assert world.comments(text, "SHOP ONE")[-1] == BOOKED_BESIDE + REMOVE_COPY
    world.refused(_mark(text, line_id, "m"), IDENTICAL)


# --- 6. a candidate line is read-only but for its mark ------------------------------------


@pytest.mark.parametrize(
    ("old", "new", "why"),
    [
        (None, "", "a candidate line of the row is missing"),
        (None, "twice", "the ID occurs twice"),
        ("2026-01-06", "2026-01-07", "the date differs from the review"),
        ("-10,00", "-11,00", "the amount or currency differs from the review"),
        (FOOD, FUN, "the account differs from the review"),
    ],
    ids=["deleted", "repeated", "date", "amount", "account"],
)
def test_an_edited_candidate_line_is_refused(
    world: Books, old: str | None, new: str, why: str
) -> None:
    world.paid("by hand")
    world.spent("SHOP ONE")
    text = world.review()
    line_id = world.line(text, "SHOP ONE", "by hand")
    (line,) = [found for found in text.splitlines() if found.startswith(f"{line_id} ")]
    if old is None:
        edited = f"{line}\n{line}\n" if new else ""
    else:
        edited = line.replace(old, new) + "\n"

    world.refused(world.mark(text, "SHOP ONE", "a").replace(f"{line}\n", edited), why)


# --- 7. the ledger or a claim changed since the review ------------------------------------


def _edited(world: Books, number: int, source: str) -> None:
    world.edit(number, "edited", f"{source}  -10.00 EUR", f"{FOOD}  10.00 EUR")


@pytest.mark.parametrize(
    ("change", "confirming", "choosing"),
    [("edit", LOST, GONE), ("delete", LOST, GONE), ("copy", GONE, GONE)],
)
@pytest.mark.parametrize("decision", ["a", "m"])
def test_a_match_is_refused_once_its_entry_changed(
    world: Books, change: str, confirming: str, choosing: str, decision: str
) -> None:
    source = A if decision == "a" else M
    number = world.paid("by hand", source)
    world.spent("SHOP ONE", source=source)
    text = world.review()
    saved = (
        world.mark(text, "SHOP ONE", "a")
        if decision == "a"
        else world.choose(text, "SHOP ONE", "by hand")
    )
    if change == "edit":
        _edited(world, number, source)
    else:
        getattr(world, change)(number)

    world.refused(saved, confirming if decision == "a" else choosing)


@pytest.mark.parametrize("source", [A, M], ids=["confirm", "choose"])
def test_an_entry_autobook_created_and_the_user_edited_is_refused(
    world: Books, source: str
) -> None:
    number = world.paid("by hand", source, _autobook_id("A"))
    world.spent("SHOP ONE", source=source)
    text = world.review()
    saved = (
        world.mark(text, "SHOP ONE", "a")
        if source == A
        else world.choose(text, "SHOP ONE", "by hand")
    )
    postings = (f"{source}  -10.00 EUR", f"{FOOD}  10.00 EUR")
    world.edit(number, "edited", *postings, autobook_id=_autobook_id("A"))

    world.refused(saved, CHANGED)


@pytest.mark.parametrize("source", [A, M], ids=["confirm", "choose"])
def test_an_entry_another_row_claimed_since_is_refused(world: Books, source: str) -> None:
    world.paid("by hand", source)
    lines = [("SHOP ONE", -1000, 5), ("SHOP TWO", -1000, 6)]
    world.proposed(world.lines(source, *lines, currency="EUR"))
    text = world.review()
    saved = (
        world.mark(text, "SHOP ONE", "a")
        if source == A
        else world.choose(text, "SHOP ONE", "by hand")
    )
    # As a later decision leaves the other row: the entry is its match now.
    world.set("SHOP TWO", matched_entry=world.content_hash("by hand"), match_source="search")

    world.refused(saved, CLAIMED)


@pytest.mark.parametrize("source", [A, M], ids=["confirm", "choose"])
def test_an_entry_the_bookmark_accounts_for_since_is_refused(world: Books, source: str) -> None:
    """The entry is there as shown and nobody claims it, but it can be no line's any more."""
    world.paid("by hand", source)
    world.spent("SHOP ONE", source=source)
    text = world.review()
    saved = (
        world.mark(text, "SHOP ONE", "a")
        if source == A
        else world.choose(text, "SHOP ONE", "by hand")
    )
    world.bookmark(source, 6, ledger=-1000, bank=-1000)

    world.refused(saved, NO_FIT)


def test_a_claim_by_hash_holds_an_entry_that_has_gained_an_id_since(world: Books) -> None:
    number = world.paid("by hand", M)
    world.spent("SHOP ONE", "SHOP TWO", source=M)
    world.accepted(world.choose(world.review(), "SHOP ONE", "by hand"))
    postings = (f"{M}  -10.00 EUR", f"{FOOD}  10.00 EUR")
    world.edit(number, "by hand", *postings, autobook_id=_autobook_id("A"))
    text = world.review()
    (record,) = world.baseline(text, "SHOP TWO")["lines"]
    assert record["entries"][0]["identity"] == _autobook_id("A")
    assert world.row("SHOP ONE")["matched_entry"] == record["entries"][0]["fingerprint"]

    world.refused(world.choose(text, "SHOP TWO", "by hand"), CLAIMED)


def test_m_takes_an_entry_beside_one_whose_claim_is_unclear(world: Books) -> None:
    """The entry of the other row has gained a copy: that is not this row's concern (G2)."""
    world.paid("first", M)
    second = world.paid("second", M)
    world.spent("SHOP ONE", "SHOP TWO", source=M)
    world.accepted(world.choose(world.review(), "SHOP ONE", "second"))
    world.copy(second)
    text = world.review()

    world.accepted(world.choose(text, "SHOP TWO", "first"))

    entry = world.content_hash("first")
    assert world.state("SHOP TWO") == ("approved", entry, "chosen", None)
    assert world.approvals("SHOP TWO") == {text.split()[2]: _match(entry)}


def test_a_confirms_an_entry_beside_one_whose_claim_is_unclear(world: Books) -> None:
    first = world.paid("first")
    world.spent("SHOP ONE")
    world.accepted(world.mark(world.review(), "SHOP ONE", "a"))
    world.paid("second")
    world.proposed(world.lines(A, ("SHOP TWO", -1000, 6)))
    entry = world.content_hash("second")
    world.assert_matched("SHOP TWO", entry)
    world.copy(first)

    world.accepted(world.mark(world.review(), "SHOP TWO", "a"))

    assert world.state("SHOP TWO") == ("approved", entry, "search", None)


def test_two_m_on_one_entry_are_refused_and_a_released_claim_is_free(world: Books) -> None:
    world.paid("by hand", M)
    world.spent("SHOP ONE", "SHOP TWO", source=M)
    text = world.review()
    one = world.choose(text, "SHOP ONE", "by hand")
    world.refused(world.choose(one, "SHOP TWO", "by hand"), TWO_M)
    world.accepted(one)

    # The same review again: SHOP ONE gives the entry up, SHOP TWO takes it (C125).
    world.accepted(world.choose(text, "SHOP TWO", "by hand"))

    assert world.state("SHOP ONE") == ("pending", None, None, None)
    assert world.approvals("SHOP ONE") == {}
    assert world.state("SHOP TWO")[:3] == (
        "approved",
        world.content_hash("by hand"),
        "chosen",
    )


def test_a_create_is_bound_to_what_was_shown_whatever_the_ledger_does_since(
    world: Books,
) -> None:
    first, second = world.paid("first"), world.paid("second")
    world.spent("GROCER ONE")
    entries = sorted(world.content_hash(n) for n in ("first", "second"))
    text = world.review()
    _edited(world, first, A)
    world.delete(second)

    world.accepted(world.mark(text, "GROCER ONE", "a"))

    assert world.state("GROCER ONE") == ("approved", None, None, FOOD)
    assert _shown(world.baseline(text, "GROCER ONE"), "exact") == {A: entries}
    assert world.approvals("GROCER ONE") == {text.split()[2]: CREATE}


# --- 8. a lost match ------------------------------------------------------------------------


def test_a_lost_match_is_given_up_before_the_row_is_approved(world: Books) -> None:
    number = world.paid("first", M)
    world.paid("second", M)
    world.spent("SHOP ONE", source=M)
    text = world.review()
    world.accepted(world.choose(text, "SHOP ONE", "first"))
    revision = world.row("SHOP ONE")["revision"]
    _edited(world, number, M)

    world.refused(world.choose(text, "SHOP ONE", "second"), LOST)
    world.accepted(text)  # `?` books nothing

    assert world.state("SHOP ONE") == ("pending", None, None, None)
    assert world.row("SHOP ONE")["revision"] > revision
    world.refused(text, "", code=3)


def test_a_lost_search_match_bars_a_choice_until_the_next_propose(world: Books) -> None:
    number = world.paid("one")
    world.spent("SHOP ONE")
    _edited(world, number, A)
    world.write("swap", f"{A}  -10.00 EUR", f"{FOOD}  10.00 EUR", *POUNDS)
    text = world.review()
    assert world.baseline(text, "SHOP ONE")["offer"] == "fx_confirmation"

    world.refused(world.choose(text, "SHOP ONE", "swap"), LOST)

    world.propose_again()
    later = world.review()
    world.accepted(world.choose(later, "SHOP ONE", "swap"))
    assert world.state("SHOP ONE")[:3] == ("approved", world.content_hash("swap"), "chosen")


@pytest.mark.parametrize("change", ["edit", "delete"])
def test_a_lost_match_is_not_said_to_be_in_the_ledger(world: Books, change: str) -> None:
    number = world.paid("by hand")
    world.spent("SHOP ONE")
    if change == "edit":
        _edited(world, number, A)
    else:
        world.delete(number)

    text = world.review()

    # The edited entry stands under the row, but nothing has matched it yet.
    assert len(world.under(text, "SHOP ONE")) == (1 if change == "edit" else 0)
    assert world.comments(text, "SHOP ONE") == [LOST_COMMENT]


@pytest.mark.parametrize("reviewed", ["before", "after"])
def test_a_create_over_a_lost_match_is_refused(world: Books, reviewed: str) -> None:
    """G3 does not reach an account typed over; G4 does. The deleted entry left the row
    nothing to be a second booking of, but its line has to be searched again."""
    number = world.paid("by hand")
    world.spent("SHOP ONE")
    text = world.review()
    world.delete(number)
    if reviewed == "after":
        text = world.review()

    world.refused(world.mark(text, "SHOP ONE", "a", FUN), LOST)

    world.propose_again()
    world.accepted(world.mark(world.review(), "SHOP ONE", "a", FUN))
    assert world.state("SHOP ONE") == ("approved", None, None, FUN)


@pytest.mark.parametrize("chosen", [False, True], ids=["search", "chosen"])
def test_an_account_typed_over_that_is_searched_is_kept_over_a_lost_match(
    world: Books, chosen: bool
) -> None:
    """It books nothing, so it is accepted. Only a chosen match is given up for it."""
    if chosen:
        text = _offered(world)
        world.accepted(world.choose(text, "SHOP ONE", "by hand"))
    else:
        world.paid("by hand")
        world.spent("SHOP ONE")
        text = world.review()
    entry = world.row("SHOP ONE")["matched_entry"]
    revision = world.row("SHOP ONE")["revision"]
    world.delete(0)

    said = world.accepted(world.mark(text, "SHOP ONE", "a", B))

    assert "not approved, its edit is kept" in said
    kept = (None, None) if chosen else (entry, "search")
    assert world.state("SHOP ONE") == ("pending", *kept, None)
    assert world.approvals("SHOP ONE") == {}
    assert world.row("SHOP ONE")["revision"] == revision + chosen
    if chosen:
        world.refused(world.mark(text, "SHOP ONE", "a", FUN), "", code=3)


@pytest.mark.parametrize("source", [A, M], ids=["search", "chosen"])
@pytest.mark.parametrize(("mark", "status"), [("s", "skipped"), ("x", "rejected")])
def test_giving_a_lost_match_up_outdates_every_older_review(
    world: Books, source: str, mark: str, status: str
) -> None:
    number = world.paid("by hand", source)
    world.spent("SHOP ONE", source=source)
    text = world.review()
    if source == M:
        world.accepted(world.choose(text, "SHOP ONE", "by hand"))
    revision = world.row("SHOP ONE")["revision"]
    world.delete(number)

    world.accepted(world.mark(text, "SHOP ONE", mark))

    assert world.row("SHOP ONE")["status"] == status
    assert world.row("SHOP ONE")["revision"] == revision + 1
    assert world.approvals("SHOP ONE") == {}
    world.refused(world.mark(text, "SHOP ONE", "a", FUN), "", code=3)


# --- 9. a match section 7 only offers -------------------------------------------------------


def _offered(world: Books, account: str | None = None) -> str:
    """SHOP ONE matched to Autobook's entry, which the user then has move two currencies;
    the review written after that. ``account`` is set as the row's proposal."""
    number = world.paid("by hand", autobook_id=_autobook_id("A"))
    world.spent("SHOP ONE")
    assert world.row("SHOP ONE")["matched_entry"] == _autobook_id("A")
    postings = (f"{A}  -10.00 EUR", f"{FOOD}  10.00 EUR", *POUNDS)
    world.edit(number, "by hand", *postings, autobook_id=_autobook_id("A"))
    if account is not None:
        world.set("SHOP ONE", proposed_account=account)
    return world.review()


def test_an_offered_match_is_shown_with_how_to_confirm_it(world: Books) -> None:
    text = _offered(world)

    record = world.baseline(text, "SHOP ONE")
    assert (record["offer"], record["held_match"]) == ("fx_confirmation", None)
    assert [line["fx_offered"] for line in record["lines"]] == [True]
    assert shown(text)[world.row_id(text, "SHOP ONE")] == ("?", "(none)")
    line_id = world.line(text, "SHOP ONE", "by hand")
    assert world.comments(text, "SHOP ONE")[-1] == (
        f"#   an entry already in the ledger may be this line: m on {line_id} confirms it; a"
        " needs an account first: with an asset or liability account it then at most queues"
        " this row, with any other it books the line again"
    )
    # Its posting lines show every movement.
    assert f"{line_id}.3 " in text


def test_an_offered_match_with_a_copy_elsewhere_is_not_sent_to_m(world: Books) -> None:
    """The copy has the ID, a date outside the window and no line, and G2 counts it."""
    _offered(world)
    copy = _entry("by hand", (f"{A}  -1.00 EUR", f"{FOOD}  1.00 EUR"), _autobook_id("A"))
    world.entries.append(copy.replace("2026-01-06", "2026-03-06"))
    world.write_ledger()

    text = world.review()

    assert len(world.under(text, "SHOP ONE")) == 1
    assert f"may be this line: {REMOVE_COPY}; " in world.comments(text, "SHOP ONE")[-1]
    world.refused(world.choose(text, "SHOP ONE", "by hand"), GONE)


def test_m_confirms_an_offered_match(world: Books) -> None:
    text = _offered(world)

    world.accepted(world.choose(text, "SHOP ONE", "by hand"))

    assert world.state("SHOP ONE") == ("approved", _autobook_id("A"), "chosen", None)
    fingerprint = world.baseline(text, "SHOP ONE")["lines"][0]["entries"][0]["fingerprint"]
    assert world.approvals("SHOP ONE") == {
        text.split()[2]: _match(_autobook_id("A"), fingerprint)
    }


def test_a_typed_account_creates_over_an_offered_match(world: Books) -> None:
    text = _offered(world)

    world.accepted(world.mark(text, "SHOP ONE", "a", FUN))

    assert world.state("SHOP ONE") == ("approved", None, None, FUN)
    assert world.approvals("SHOP ONE") == {text.split()[2]: CREATE}


def test_a_creates_over_an_offered_match_it_did_not_show_as_proposed(world: Books) -> None:
    """G3's exception."""
    text = _offered(world, account=FOOD)
    assert world.comments(text, "SHOP ONE")[-1].endswith("confirms it; a books the line again")

    world.accepted(world.mark(text, "SHOP ONE", "a"))

    assert world.state("SHOP ONE") == ("approved", None, None, FOOD)
    assert _shown(world.baseline(text, "SHOP ONE"), "exact") == {A: [_autobook_id("A")]}


def test_a_is_refused_over_a_match_that_is_not_offered(world: Books) -> None:
    """The same without the exception: an identical copy, so no line is held as the match."""
    number = world.paid("by hand")
    world.spent("SHOP ONE")
    world.copy(number)
    world.set("SHOP ONE", proposed_account=FOOD)
    text = world.review()
    assert world.baseline(text, "SHOP ONE")["held_match"] is None

    world.refused(world.mark(text, "SHOP ONE", "a"), UNSHOWN)


@pytest.mark.parametrize("cents", ["10.00", "8.00"], ids=["m line", "e line"])
def test_the_exception_needs_every_m_line_of_the_match_offered(
    world: Books, cents: str
) -> None:
    """C233: a copy with the ID that moves one currency. At the row's amount section 7
    would match it, so `a` is refused; at another its line is evidence, which does not
    count."""
    _offered(world, account=FOOD)
    postings = (f"{A}  -{cents} EUR", f"{FOOD}  {cents} EUR")
    world.write("copy", *postings, autobook_id=_autobook_id("A"))
    text = world.review()
    kinds = {i.partition(".")[2][0] for i in world.under(text, "SHOP ONE")}
    offered = [line["fx_offered"] for line in world.baseline(text, "SHOP ONE")["lines"]]
    assert sorted(offered) == [False, True]
    saved = world.mark(text, "SHOP ONE", "a")

    if cents == "10.00":
        assert kinds == {"m"}
        world.refused(saved, UNSHOWN)
        world.delete(1)  # the review showed it all the same
        world.refused(saved, UNSHOWN)
    else:
        assert kinds == {"m", "e"}
        world.accepted(saved)
        assert world.state("SHOP ONE") == ("approved", None, None, FOOD)


def test_the_exception_does_not_judge_an_entry_changed_since(world: Books) -> None:
    """C234: the create is bound to the entry as shown, which `apply` compares."""
    text = _offered(world, account=FOOD)
    postings = (f"{A}  -10.00 EUR", f"{FOOD}  10.00 EUR")
    world.edit(0, "by hand", *postings, autobook_id=_autobook_id("A"))

    world.accepted(world.mark(text, "SHOP ONE", "a"))

    assert world.state("SHOP ONE") == ("approved", None, None, FOOD)


def test_the_exception_ends_once_section_7_no_longer_only_offers(world: Books) -> None:
    """G3's third condition (C238): the entry is as shown, its ground is gone."""
    world.write("by hand", f"{A}  -10.00 EUR", f"{DEPOSIT}  10.00 EUR")
    world.spent("SHOP ONE")
    world.set("SHOP ONE", proposed_account=FOOD)
    world.open_deposit("EUR,GBP")
    text = world.review()
    assert [line["fx_offered"] for line in world.baseline(text, "SHOP ONE")["lines"]] == [True]
    saved = world.mark(text, "SHOP ONE", "a")
    world.open_deposit("EUR")

    world.refused(saved, UNSHOWN)

    world.open_deposit("EUR,GBP")
    world.accepted(saved)


def test_m_confirms_the_entry_of_a_row_the_fx_gate_holds(world: Books) -> None:
    """The rule books into M, which holds GBP too: the gate holds the row's own postings, so
    ``a`` is refused, and the comment sends the user to the entry's line."""
    world.rules(rule("shop", "SHOP", M) + "auto = false\n")
    world.paid("by hand")
    world.spent("SHOP ONE")
    entry = world.content_hash("by hand")
    assert world.row("SHOP ONE")["match_held"] == 1

    text = world.review()

    assert HELD_COMMENT in world.comments(text, "SHOP ONE")
    world.refused(world.mark(text, "SHOP ONE", "a", FOOD), TO_CONFIRM)
    world.accepted(world.choose(text, "SHOP ONE", "by hand"))
    assert world.state("SHOP ONE") == ("approved", entry, "chosen", None)


def test_a_held_row_is_not_sent_to_m_where_the_entry_has_a_copy(world: Books) -> None:
    world.rules(rule("shop", "SHOP", M) + "auto = false\n")
    world.paid("by hand", autobook_id=_autobook_id("A"))
    world.spent("SHOP ONE")
    assert world.row("SHOP ONE")["match_held"] == 1
    world.entries.append(_far_copy("far away", A))
    postings = (f"{A}  -10.50 EUR", f"{B}  10.50 EUR")
    world.write("booked", *postings, autobook_id=_autobook_id("B"))

    text = world.review()

    assert len(world.under(text, "SHOP ONE")) == 2
    assert f"{HELD}: mark it s, or leave it at ?" in world.comments(text, "SHOP ONE")
    assert OTHER_SIDE not in world.comments(text, "SHOP ONE")  # no `a` books here
    world.refused(world.choose(text, "SHOP ONE", "by hand"), GONE)


# --- 10. an account typed over ---------------------------------------------------------------


def test_an_account_that_was_not_searched_keeps_the_edit_and_says_so(world: Books) -> None:
    world.spent("GROCER ONE", "GROCER TWO")
    text = world.review()
    saved = world.mark(world.mark(text, "GROCER ONE", "a", B), "GROCER TWO", "a")

    said = world.accepted(saved)

    row_id = world.row_id(text, "GROCER ONE")
    assert f"row {row_id}: not approved, its edit is kept" in said
    row = world.row("GROCER ONE")
    assert (row["status"], row["approved_account"]) == ("pending", None)
    assert json.loads(row["human_correction"])["saved"] == B.split(":")
    assert world.approvals("GROCER ONE") == {}
    assert world.state("GROCER TWO") == ("approved", None, None, FOOD)


def test_an_expense_typed_over_is_an_approved_create(world: Books) -> None:
    world.spent("GROCER ONE")
    text = world.review()

    world.accepted(world.mark(text, "GROCER ONE", "a", FUN))

    assert world.state("GROCER ONE") == ("approved", None, None, FUN)
    assert world.approvals("GROCER ONE") == {text.split()[2]: CREATE}


# --- 11. one approval at most ----------------------------------------------------------------


@pytest.mark.parametrize("mark", ["?", "s", "x"])
def test_at_most_one_review_holds_an_approval(world: Books, mark: str) -> None:
    world.paid("by hand")
    world.spent("SHOP ONE")
    entry = world.content_hash("by hand")
    first, second = world.review(), world.review()

    world.accepted(world.mark(first, "SHOP ONE", "a"))
    world.accepted(world.mark(second, "SHOP ONE", "a"))

    assert world.approvals("SHOP ONE") == {second.split()[2]: _match(entry)}

    world.accepted(world.mark(second, "SHOP ONE", mark))

    assert world.approvals("SHOP ONE") == {}


@pytest.mark.parametrize("end", ["typed over", "source closed"])
def test_an_a_that_only_queues_the_row_ends_its_approval(world: Books, end: str) -> None:
    world.spent("GROCER ONE")
    text = world.review()
    world.accepted(world.mark(text, "GROCER ONE", "a"))
    assert world.approvals("GROCER ONE") == {text.split()[2]: CREATE}

    if end == "typed over":
        world.accepted(world.mark(text, "GROCER ONE", "a", B))
    else:
        world.entries.append(f"2026-01-02 close {A}\n")
        world.write_ledger()
        assert "queued" in world.accepted(world.mark(text, "GROCER ONE", "a"))

    assert world.state("GROCER ONE") == ("pending", None, None, None)
    assert world.approvals("GROCER ONE") == {}


# --- 12. a recorded match seen again ---------------------------------------------------------


def _seen_again(world: Books, copies: int, *, beside: bool = False) -> str:
    """SHOP ONE approved with a chosen match on an entry there are ``copies`` of, and a
    review of the approved row, which only the renderer writes. ``beside``: the entry has an
    ``autobook-id``, one like it without an ID shares its line, and there is a SHOP TWO."""
    if beside:
        world.paid("by hand", M)
    number = world.paid("by hand", M, _autobook_id("A") if beside else None)
    for _ in range(copies - 1):
        world.copy(number)
    world.spent("SHOP ONE", *(["SHOP TWO"] if beside else []), source=M)
    entry = world.content_hash_of_all("by hand")
    chosen = _autobook_id("A") if beside else entry
    world.set("SHOP ONE", status="approved", matched_entry=chosen, match_source="chosen")

    review_file = importlib.import_module("autobook.pipeline.review_file")
    staging = importlib.import_module("autobook.staging")
    found: tuple[Any, ...] = (review_file.Entry(chosen, entry, copies),)
    if beside:
        found = (*found, review_file.Entry(entry, entry))
    row = review_file.ReviewRow(
        proposal_id=world.proposal("SHOP ONE"),
        date=datetime.date(2026, 1, 5),
        amount=-1000,
        currency="EUR",
        source_account=M,
        description="",
        status="approved",
        multi_currency=True,
        match=review_file.Match(chosen, "chosen"),
        candidates=(
            review_file.Candidate("m", DAY, found, -1000, "EUR", FOOD, narration="by hand"),
        ),
        screens=(
            review_file.Screen("exact", M, found),
            review_file.Screen("transfer", M),
        ),
    )
    review = review_file.write_review_file(staging.new_ulid(), [row])
    revision = world.row("SHOP ONE")["revision"]
    store = staging.open_store()
    try:
        with store.transaction():
            store.record_review(
                review.review_id,
                {
                    row.proposal_id: {
                        "row_id": review.row_ids[row.proposal_id],
                        "revision": revision,
                    }
                },
                review.gate_results,
                review.baselines,
            )
    finally:
        store.close()
    return str(review.text)


@pytest.mark.parametrize("copies", [1, 2], ids=["pre-marked m", "held match"])
def test_a_match_seen_again_keeps_it_while_the_ledger_fits(world: Books, copies: int) -> None:
    text = _seen_again(world, copies)
    ((_, cells),) = world.under(text, "SHOP ONE").items()
    assert cells[0] == ("m" if copies == 1 else "-")
    entry = world.row("SHOP ONE")["matched_entry"]

    world.accepted(text)

    assert world.state("SHOP ONE") == ("approved", entry, "chosen", None)
    assert world.approvals("SHOP ONE") == {text.split()[2]: _match(entry)}


def test_a_held_match_stands_beside_a_like_entry_another_row_claims(world: Books) -> None:
    """The other row claims the entry without an ID, by its hash: no claim on this one."""
    text = _seen_again(world, 1, beside=True)
    entry = world.content_hash_of_all("by hand")
    world.set("SHOP TWO", status="approved", matched_entry=entry, match_source="chosen")

    world.accepted(text)

    assert world.state("SHOP ONE") == ("approved", _autobook_id("A"), "chosen", None)
    assert world.approvals("SHOP ONE") == {text.split()[2]: _match(_autobook_id("A"), entry)}


@pytest.mark.parametrize("again", [False, True], ids=["first", "after the whole file"])
def test_a_held_match_is_approved_again_without_its_row(world: Books, again: bool) -> None:
    """C32: the row left out keeps the match, and the approval that goes with it."""
    text = _seen_again(world, 2)
    entry = world.row("SHOP ONE")["matched_entry"]
    if again:
        world.accepted(text)
    without = "".join(f"{line}\n" for line in text.splitlines() if line.startswith("#"))
    assert not shown(without)

    world.accepted(without)

    assert world.state("SHOP ONE") == ("approved", entry, "chosen", None)
    assert world.approvals("SHOP ONE") == {text.split()[2]: _match(entry)}


def test_a_pre_marked_match_is_withdrawn_without_its_row(world: Books) -> None:
    text = _seen_again(world, 1)
    without = "".join(f"{line}\n" for line in text.splitlines() if line.startswith("#"))

    world.accepted(without)

    assert world.state("SHOP ONE") == ("pending", None, None, None)
    assert world.approvals("SHOP ONE") == {}


@pytest.mark.parametrize("copies", [1, 2], ids=["pre-marked m", "held match"])
@pytest.mark.parametrize("change", ["copied", "deleted"])
def test_a_match_seen_again_is_refused_once_the_ledger_no_longer_fits(
    world: Books, copies: int, change: str
) -> None:
    text = _seen_again(world, copies)
    if change == "copied":
        world.copy(0)
    else:
        for number in range(copies):
            world.delete(number)

    world.refused(text, GONE if change == "copied" else LOST)


# --- 13. a row whose screens found nothing -----------------------------------------------


def test_a_row_with_nothing_found_is_written_as_before(world: Books) -> None:
    world.spent("GROCER ONE", "SHOP ONE")
    world.spent("SHOP TWO", source=M)
    text = world.review()
    review_file = importlib.import_module("autobook.pipeline.review_file")
    staging = importlib.import_module("autobook.staging")
    store = staging.open_store()
    try:
        rows = [review_file._from_staging(p) for p in staging.pending_queue(store)]
    finally:
        store.close()

    bare = review_file.write_review_file(text.split()[2], rows)

    assert text.splitlines()[1:] == bare.text.splitlines()[1:]


# --- 14. what `review-file` reads ------------------------------------------------------------


@pytest.mark.parametrize("configured", [True, False])
def test_an_empty_queue_is_nothing_to_review(world: Books, configured: bool) -> None:
    if not configured:
        world.config.unlink()

    result = world.run("review-file")

    assert (result.code, result.out) == (1, "")
    assert "nothing to review" in result.err


@pytest.mark.parametrize("broken", ["ledger", "no configuration"])
def test_with_a_pending_row_the_ledger_has_to_load(world: Books, broken: str) -> None:
    world.spent("GROCER ONE")
    if broken == "ledger":
        world.ledger.write_text("not a directive\n", encoding="utf-8")
    else:
        world.config.unlink()
    before = world.snapshot()

    result = world.run("review-file")

    assert (result.code, result.out) == (2, ""), result.err
    for quoted in ("GROCER", "10.00", "10,00", A, FOOD):
        assert quoted not in result.err
    assert world.snapshot() == before


def _huge(world: Books, number: str) -> None:
    """An entry that fits SHOP ONE and moves ``number`` GBP between two other accounts."""
    postings = (f"{A}  -10.00 EUR", f"{FOOD}  10.00 EUR")
    pounds = (f"{FUN}  {number} GBP", f"{NEW}  -({number}) GBP")
    world.write("huge", *postings, *pounds)


def _power(zeros: int) -> str:
    """1 with so many hundred ``zeros``: no number that long can be written in a ledger,
    but a product of them can."""
    return " * ".join(["1" + "0" * 100] * zeros)


@pytest.mark.parametrize(
    ("number", "digits", "recorded"),
    [
        ("1" + "0" * 110, 111, {"amount_cents": 10**112}),
        ("0." + "0" * 110 + "1", 112, {"units": "0." + "0" * 110 + "1"}),
        (_power(6), 601, {"amount_cents": 10**602}),
        (_power(7), 701, {"units": "1" + "0" * 700 + ".00"}),
        (_power(50), 5001, {"units": "1" + "0" * 5000 + ".00"}),
    ],
    ids=["written out", "decimals", "cents", "over the integers", "over Python's limit"],
)
def test_a_posting_of_many_digits_is_shown_like_any_other(
    world: Books, number: str, digits: int, recorded: dict[str, Any]
) -> None:
    _huge(world, number)
    world.spent("SHOP ONE", "GROCER TWO")

    text = world.review()

    assert set(shown(text)) >= {world.row_id(text, m) for m in ("SHOP ONE", "GROCER TWO")}
    ((line_id, _),) = world.under(text, "SHOP ONE").items()
    (posting,) = [line for line in text.splitlines() if line.startswith(f"{line_id}.2 ")]
    amount = posting.split()[2]
    assert len(re.sub(r",00$|,", "", amount)) == digits
    (line,) = world.baseline(text, "SHOP ONE")["lines"]
    assert line["postings"][2] == {"account": FUN.split(":"), "currency": "GBP", **recorded}

    # The file is taken back, and the amount is still read-only.
    world.accepted(text)
    altered = posting.replace(f" {amount} ", f" {amount.replace('1', '2')} ")
    differs = "the amount or currency differs from the review"
    world.refused(text.replace(posting, altered), differs)
    world.accepted(_mark(text, line_id, "m"))
    assert world.state("SHOP ONE")[0] == "approved"


def test_an_entry_the_file_cannot_show_is_named_as_the_cause(world: Books) -> None:
    """Written out, its amount is longer than a line of the file can be."""
    _huge(world, _power(90))
    world.spent("SHOP ONE")
    before = world.snapshot()

    result = world.run("review-file")

    assert (result.code, result.out) == (2, "")
    proposal = world.proposal("SHOP ONE")
    assert (
        f"an entry of the ledger that may belong to the staged row {proposal} cannot be shown"
        in result.err
    )
    assert "huge" not in result.err
    assert world.snapshot() == before
