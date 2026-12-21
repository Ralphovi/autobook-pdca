"""Staleness of the mined rules (proposal 0004 section 4, R2, graduation criterion 4).

A mined rule that review corrects loses ``auto`` with nobody editing the rules file;
``trial mine`` then offers it again, flagged ``stale:N:C``; accepting it again records a
new baseline, ``C``. The rules files and the staging stores are synthetic and live in
``tmp_path``. Two commands share one store through ``XDG_DATA_HOME``: ``trial mine`` and
``rules accept`` (the world of ``test_rules_accept``) and ``review-file`` and ``decide``
(the world of ``test_decide``), so a correction is recorded the way a user records it: a
review file, an edited copy, then ``decide --from``. No command writes a
``method = 'rule'`` row yet (#232), so those rows are staged with ``sqlite3``.

The bars are ``--min-precision 0.9 --min-held-out 3`` throughout. In the corpus the power
supplier's rule meets both (3 of 3 held-out rows); a corpus with two more held-out rows
booked elsewhere misses the precision (3 of 5), and the file with ``--min-held-out 5``
misses the count.

Names the change adds are imported inside test bodies only, so that a missing one fails a
test and not the collection.
"""

from __future__ import annotations

import contextlib
import dataclasses
import hashlib
import importlib
import json
import os
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from autobook import cli, staging
from tests import test_decide
from tests import test_rules_accept as accept_tests
from tests.test_rules_accept import CREDITOR, FOOD, FUN, POWER_MEMO, RULES

BARS = ("0.9", "3")
FEW = ("0.9", "5")  # the power supplier's 3 held-out rows are too few
# What no message may quote: a token, a creditor ID, an account.
PRIVATE = ("ZETA", "OMEGA", "KAPPA", CREDITOR, "Assets", "Expenses", "Checking")


@pytest.fixture(autouse=True)
def private_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """No default path of a test reaches the user's own files."""
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))


@pytest.fixture(autouse=True)
def descriptor_1_restored() -> Iterator[None]:
    """``review-file`` and ``decide`` leave descriptor 1 on standard error; put it back."""
    saved = os.dup(1)
    try:
        yield
    finally:
        os.dup2(saved, 1)
        os.close(saved)


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Env:
    """The two worlds over one staging store, and the one mined rule they are about."""

    def __init__(self, root: Path, capfd: pytest.CaptureFixture[str]) -> None:
        (root / "data").mkdir()
        self.capfd = capfd
        self.mining = accept_tests.World(root, capfd)
        # `capfd` stands in for `capsys`: it captures what `review-file` writes, too.
        self.review = test_decide.World(root / "data", capfd)
        self.store = self.mining.store
        assert self.store == self.review.store

    # --- the rule ---------------------------------------------------------------------

    def offer(self, *, bars: tuple[str, str] = BARS) -> str:
        """The candidate file ``trial mine`` writes now."""
        return self.mining.mine(bars=bars)

    def rule_id(self, text: str) -> str:
        return accept_tests._rule_id(text, "POWER")

    def accepted(self, *, bars: tuple[str, str] = BARS) -> str:
        """Accept the power supplier's rule; its rule ID."""
        text = self.offer(bars=bars)
        self.mining.save(accept_tests._marked(text, POWER="a"))
        self.mining.accepted()
        return self.rule_id(text)

    def stale(self) -> frozenset[str]:
        """The stale-rule set, as a caller of ``classify`` gets it."""
        rule_staleness = importlib.import_module("autobook.pipeline.rule_staleness")
        rules = importlib.import_module("autobook.pipeline.rules")
        return rule_staleness.stale_rules_as_is(rules.load(self.mining.rules))  # type: ignore[no-any-return]

    # --- corrections, through `review-file` and `decide` -------------------------------

    def row(self, rule_id: str | None, **values: Any) -> str:
        """Stage a pending row a rule decided (no command writes one yet, #232)."""
        values.setdefault("proposed_account", FOOD)
        return self.review.stage(method="rule", rule_id=rule_id, disposition="create", **values)

    def decided(self, proposal: str, saved_as: dict[str, str]) -> None:
        """Review the pending rows, edit the copy of ``proposal``'s line and decide it."""
        text = self.review.review()
        saved = test_decide._edit(text, test_decide._id(text, proposal), **saved_as)
        assert self.review.decide(saved) == (0, "")

    def corrected(self, proposal: str, account: str = FUN, status: str = "a") -> None:
        self.decided(proposal, {"status": status, "account": account})

    def counts(self) -> dict[str, int]:
        with contextlib.closing(sqlite3.connect(self.store)) as db:
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master")}
            if "rule_corrections" not in tables:
                return {}
            return dict(db.execute("SELECT rule_id, corrections FROM rule_corrections"))

    def baselines(self) -> list[tuple[str, int, int]]:
        """Each acceptance: the rule, its baseline and whether it is suspended."""
        with contextlib.closing(sqlite3.connect(self.store)) as db:
            return [
                (rule, baseline, suspended)
                for rule, baseline, suspended in db.execute(
                    "SELECT rule_id, correction_baseline, suspended FROM rule_acceptances"
                    " ORDER BY sequence"
                )
            ]

    def snapshot(self) -> tuple[bytes, bytes]:
        return self.mining.rules.read_bytes(), self.store.read_bytes()

    # --- an older store ---------------------------------------------------------------

    def downgrade(self, version: int) -> None:
        """Make the store of the world one of an older schema, as it was: the objects of
        version 4 (and of version 3) are taken away, and every row is kept."""
        with contextlib.closing(sqlite3.connect(self.store, isolation_level=None)) as db:
            db.execute("DROP TABLE IF EXISTS rule_corrections")
            held = {r[1] for r in db.execute("PRAGMA table_info(rule_acceptances)")}
            for column in ("correction_baseline", "suspended") if held else ():
                if column in held:
                    db.execute(f"ALTER TABLE rule_acceptances DROP COLUMN {column}")
            if version < 3:
                db.execute("DROP TABLE rule_acceptances")
                db.execute("DROP TABLE rule_rejections")
            db.execute(f"PRAGMA user_version = {version}")

    def version(self) -> int:
        return self.mining.version()

    # --- the commands ------------------------------------------------------------------

    def accept(self, *extra: str) -> tuple[int, str]:
        """``rules accept`` on the saved file: its exit code and standard error. The
        messages here name a rule ID, so none of the world's own checks for it is made."""
        argv = ["rules", "accept", "--from", str(self.mining.saved)]
        argv += ["--coa", str(self.mining.coa), "--rules", str(self.mining.rules), *extra]
        code = cli.main(argv)
        out = self.capfd.readouterr()
        assert out.out == ""
        return code, out.err


@pytest.fixture
def env(tmp_path: Path, capfd: pytest.CaptureFixture[str]) -> Env:
    return Env(tmp_path, capfd)


def _classify(env: Env, memo: str, *, not_auto: frozenset[str] = frozenset()) -> Any:
    rules = importlib.import_module("autobook.pipeline.rules")
    normaliser = importlib.import_module("autobook.pipeline.normaliser")
    import datetime  # noqa: PLC0415

    row = rules.row_from_memo(
        memo,
        normaliser.load(env.mining.normaliser),
        source_account=("Assets", "Checking"),
        sign="out",
        date=datetime.date(2026, 2, 5),
        amount_cents=1290,
        currency="EUR",
    )
    return rules.classify(
        row, rules.load(env.mining.rules), accept_tests._coa(), not_auto=not_auto
    )


# --- B1: staleness is a count of corrections, not a date -----------------------------------


def test_one_typed_over_correction_suspends_a_rule_nobody_edited(env: Env) -> None:
    rule = env.accepted()
    assert env.stale() == frozenset()
    proposal = env.row(rule)

    env.corrected(proposal)

    assert env.counts() == {rule: 1}
    assert env.stale() == {rule}
    row = env.review.row(proposal)
    assert (row["status"], row["approved_account"]) == ("approved", FUN)


def test_a_rule_that_review_confirms_stays_trusted(env: Env) -> None:
    rule = env.accepted()
    proposal = env.row(rule)

    env.decided(proposal, {"status": "a"})  # as proposed: no account typed over

    assert env.counts() == {}
    assert env.stale() == frozenset()
    assert env.review.row(proposal)["human_correction"] is None


def test_a_correction_is_counted_once_per_saved_account(env: Env) -> None:
    """The value compared is the `saved` account: re-saving it is not another correction,
    another account is, and a correction withdrawn and made again is. Withdrawing never
    lowers the count."""
    rule = env.accepted()
    proposal = env.row(rule)
    text = env.review.review()
    row_id = test_decide._id(text, proposal)

    def decide(**columns: str) -> None:
        assert env.review.decide(test_decide._edit(text, row_id, **columns)) == (0, "")

    decide(status="a", account=FUN)
    assert env.counts() == {rule: 1}
    decide(status="a", account=FUN)  # the same file again
    assert env.counts() == {rule: 1}
    decide(status="a", account=test_decide.HOUSEHOLD)  # another account
    assert env.counts() == {rule: 2}
    decide(status="?")  # withdrawn
    assert env.review.row(proposal)["human_correction"] is None
    assert env.counts() == {rule: 2}
    decide(status="a", account=test_decide.HOUSEHOLD)  # made again
    assert env.counts() == {rule: 3}
    decide(status="a")  # back to what was proposed: no correction, no count
    assert env.review.row(proposal)["human_correction"] is None
    assert env.counts() == {rule: 3}


def test_a_correction_before_acceptance_does_not_make_the_rule_stale(env: Env) -> None:
    text = env.offer()
    rule = env.rule_id(text)
    early = env.row(rule)  # staged before the rule was accepted
    late = env.row(rule)
    env.corrected(early)  # a correction on a row of a rule not yet accepted
    assert env.counts() == {rule: 1}

    env.mining.save(accept_tests._marked(text, POWER="a"))
    env.mining.accepted()

    assert env.baselines() == [(rule, 1, 0)]  # the baseline is the count at acceptance
    assert env.stale() == frozenset()

    env.corrected(late)  # a row staged before acceptance, corrected after it

    assert env.counts() == {rule: 2}
    assert env.stale() == {rule}


def test_only_the_rule_the_row_names_is_counted(env: Env) -> None:
    rule = env.accepted()
    other = env.row("a-rule-of-my-own")
    env.corrected(other)
    env.corrected(env.row(None))  # decided by a rule, so a rule ID, is the only way here
    assert env.counts() == {"a-rule-of-my-own": 1}
    assert env.stale() == frozenset()
    knn = env.review.stage(method="knn", rule_id=None, proposed_account=FOOD)
    env.corrected(knn)  # a row no rule decided
    assert env.counts() == {"a-rule-of-my-own": 1}
    assert rule not in env.stale()


def test_a_mined_rule_with_no_acceptance_record_is_stale_and_a_user_rule_never(
    env: Env,
) -> None:
    env.mining.write_rules(
        RULES
        + b"\n[[rule]]\nid = 'mined-by-hand'\ncreated-by = 'mined'\nsource = 'Assets:Checking'"
        b"\nsign = 'out'\nmatch = { pattern = '^HAND' }\ntarget = 'Expenses:Fun'\n"
    )

    assert env.stale() == {"mined-by-hand"}  # the user's rule of RULES is not mined


def test_a_skip_with_an_account_typed_over_is_a_correction(env: Env) -> None:
    rule = env.accepted()
    proposal = env.row(rule)

    env.corrected(proposal, status="s")

    assert env.review.row(proposal)["status"] == "skipped"
    assert env.counts() == {rule: 1}
    assert env.stale() == {rule}


def test_a_typed_over_then_a_create_to_the_same_account_counts_once(env: Env) -> None:
    rule = env.accepted()
    proposal = env.row(rule)
    shown = _shown_review(env, proposal)  # the review ran searches: an edit is typed over
    row_id = test_decide._id(shown, proposal)
    code, err = env.review.decide(test_decide._edit(shown, row_id, status="a", account=SAVINGS))
    assert code == 0, err
    assert env.review.row(proposal)["status"] == "pending"  # the `typed_over` outcome
    assert env.counts() == {rule: 1}

    env.corrected(proposal, account=SAVINGS)  # a review with no searches: a `create`

    assert env.review.row(proposal)["status"] == "approved"
    assert env.counts() == {rule: 1}


def _shown_review(env: Env, proposal: str) -> str:
    """The review of one row, as recorded when the review ran searches: the destination
    the user types over then changes what was searched (R3)."""
    # A screen that ran and found nothing: no candidate line, which `decide` cannot take yet.
    return env.review.record(test_decide._typed_row(proposal, screens=(test_decide._screen(),)))


SAVINGS = test_decide.SAVINGS


def _rebound_after_review(env: Env, rule: str) -> tuple[str, str]:
    """A row of the rule, reviewed while pending and rebound since (a claim orphaned and
    the user's `m` on another entry), and the saved file of that review to decide on."""
    proposal = env.row(rule)
    text = env.review.review()
    former = {"matched_entry": test_decide._fp("0ld"), "match_source": "search"}
    env.review.update(
        proposal,
        status="approved",
        matched_entry=test_decide._fp("new"),
        match_source="rebound",
        human_correction=json.dumps({**former, "applied_entry": None}),
    )
    return proposal, text


def test_a_rebind_is_not_a_correction(env: Env) -> None:
    rule = env.accepted()
    proposal = env.row(rule)
    env.review.update(proposal, matched_entry=test_decide._fp("0ld"), match_source="search")
    line = test_decide._candidate("ee")
    text = env.review.record(
        test_decide._typed_row(
            proposal,
            orphaned=True,
            match=test_decide._rf().Match(test_decide._fp("0ld"), "search"),
            candidates=(line,),
        )
    )
    saved = test_decide._edit(
        text, test_decide._line_id(test_decide._id(text, proposal), line), status="m"
    )
    facts = test_decide._facts(env.review, saved)
    orphaned = dataclasses.replace(facts.staged[proposal], orphaned=True)
    facts = dataclasses.replace(facts, staged={proposal: orphaned})

    test_decide._record(
        env.review, facts, *test_decide._parse(env.review, saved, facts).values()
    )

    row = env.review.row(proposal)
    assert (row["matched_entry"], row["match_source"]) == (test_decide._fp("ee"), "rebound")
    assert "saved" not in json.loads(row["human_correction"])  # the match it replaced
    assert env.counts() == {}
    assert env.stale() == frozenset()


def test_a_reject_that_replaces_a_match_without_an_account_typed_over_is_not_a_correction(
    env: Env,
) -> None:
    rule = env.accepted()
    proposal, text = _rebound_after_review(env, rule)

    assert env.review.decide(
        test_decide._edit(text, test_decide._id(text, proposal), status="x")
    ) == (0, "")

    row = env.review.row(proposal)
    assert row["status"] == "rejected"
    assert "saved" not in json.loads(row["human_correction"])
    assert env.counts() == {}
    assert env.stale() == frozenset()


def test_a_typed_over_reject_on_a_rebound_row_counts_once(env: Env) -> None:
    rule = env.accepted()
    proposal, text = _rebound_after_review(env, rule)
    saved = test_decide._edit(text, test_decide._id(text, proposal), status="x", account=FUN)

    assert env.review.decide(saved) == (0, "")

    stored = json.loads(env.review.row(proposal)["human_correction"])
    assert stored["saved"] == FUN.split(":")  # `{**kept, **_correction}`
    assert stored["matched_entry"] == test_decide._fp("0ld")  # the rebind stays on record
    assert env.counts() == {rule: 1}
    assert env.stale() == {rule}

    assert env.review.decide(saved) == (0, "")  # to the same account again

    assert env.counts() == {rule: 1}


def test_a_create_to_the_account_a_reject_on_a_rebound_row_saved_counts_once(
    env: Env,
) -> None:
    """The `saved` account is compared, not the whole value: a typed-over reject on a
    rebound row stores `{**kept, **_correction}`, and an `a` to the same account then
    stores `_correction` alone. The value changes; the correction does not."""
    rule = env.accepted()
    proposal, text = _rebound_after_review(env, rule)
    row_id = test_decide._id(text, proposal)
    assert env.review.decide(test_decide._edit(text, row_id, status="x", account=FUN)) == (
        0,
        "",
    )
    held = json.loads(env.review.row(proposal)["human_correction"])
    assert "matched_entry" in held
    assert env.counts() == {rule: 1}

    assert env.review.decide(test_decide._edit(text, row_id, status="a", account=FUN)) == (
        0,
        "",
    )

    row = env.review.row(proposal)
    assert row["status"] == "approved"
    stored = json.loads(row["human_correction"])
    assert stored != held  # a new value was written ...
    assert stored["saved"] == held["saved"] == FUN.split(":")  # ... to the same account
    assert env.counts() == {rule: 1}


# --- B2: the stale set lowers `auto`, the rules file stays as it is -----------------------


def test_the_stale_set_makes_the_row_not_pre_markable_and_the_file_is_untouched(
    env: Env,
) -> None:
    rule = env.accepted()
    before = env.mining.rules.read_bytes()
    trusted = _classify(env, POWER_MEMO, not_auto=env.stale())
    assert (trusted.method, trusted.rule_id, trusted.pre_markable) == ("rule", rule, True)

    env.corrected(env.row(rule))

    held = _classify(env, POWER_MEMO, not_auto=env.stale())
    assert (held.method, held.rule_id, held.account) == ("rule", rule, trusted.account)
    assert held.pre_markable is False
    # Without the set, the file alone still says `auto = true`: it is what is not edited.
    assert accept_tests._load(env.mining.rules)[rule].auto is True
    assert _classify(env, POWER_MEMO).pre_markable is True
    assert env.mining.rules.read_bytes() == before


# --- B3: trial mine flags it, accepting it again lifts the suspension ----------------------

NO_RULE = "the rule is no longer in the rules file"
OLD_OFFER = "the offer is not of the rule's latest acceptance: mine the candidates again"
CORRECTED_SINCE = (
    "the rule was corrected after the offer was mined, so its numbers are not measured:"
    " mine the candidates again"
)
TARGET_CHANGED = (
    "a rule's target is changed in the rules file: accepting it again does not change the file"
)
RULE_CHANGED = (
    "a rule is changed in the rules file since it was mined: accepting it again does not"
    " change the file"
)
OTHER_CREDITOR = "DE11ZZZ01111111111"


def _flag(text: str) -> str | None:
    """The `stale:N:C` column of the power supplier's line, if it has one."""
    return accept_tests._find(text, CREDITOR)[1].get("stale")


def _line_of(text: str) -> int:
    return accept_tests._find(text, CREDITOR)[0]


def test_trial_mine_flags_a_stale_rule_and_leaves_a_trusted_one_out(env: Env) -> None:
    first = env.offer()
    env.mining.save(accept_tests._marked(first, POWER="a", KAPPA="a"))
    env.mining.accepted()
    assert accept_tests._offered(env.offer()) == {"ZETA", "OMEGA"}  # as 245: both are held
    env.corrected(env.row(env.rule_id(first)))
    rules, store = env.snapshot()

    text = env.offer()

    assert _flag(text) == "stale:1:1"  # the one acceptance and the one correction it has
    assert accept_tests._offered(text) == {CREDITOR, "ZETA", "OMEGA"}  # KAPPA still held
    assert env.snapshot() == (rules, store)  # `trial mine` writes `--out` alone


@pytest.mark.parametrize("flag", ["", " stale:1:0", " stale:0:1", " stale:2:1"])
def test_a_flag_that_is_taken_away_or_changed_by_hand_refuses_the_file(
    env: Env, flag: str
) -> None:
    rule = env.accepted()
    env.corrected(env.row(rule))
    text = env.offer()
    number = _line_of(text)
    lines = text.split("\n")
    line = lines[number - 1].replace(" stale:1:1", flag)
    assert line != lines[number - 1]
    env.mining.save("\n".join([*lines[: number - 1], line, *lines[number:]]))
    before = env.snapshot()

    assert env.accept() == (5, accept_tests._line(number, accept_tests.EDITED))
    assert env.snapshot() == before


def test_accepting_a_stale_rule_again_records_a_new_baseline_and_lifts_the_suspension(
    env: Env,
) -> None:
    rule = env.accepted()
    env.corrected(env.row(rule))
    assert env.stale() == {rule}
    env.mining.save(accept_tests._marked(env.offer(), POWER="a"))
    rules = env.mining.rules.read_bytes()

    assert env.accept() == (0, "")

    assert env.mining.rules.read_bytes() == rules  # appended to nothing, rewritten never
    assert [r for r in accept_tests._load(env.mining.rules)].count(rule) == 1
    assert env.baselines() == [(rule, 0, 0), (rule, 1, 0)]
    assert env.stale() == frozenset()
    assert _classify(env, POWER_MEMO, not_auto=env.stale()).pre_markable
    assert accept_tests._offered(env.offer()) == {"ZETA", "OMEGA", "KAPPA"}  # held again

    env.corrected(env.row(rule))  # the next correction suspends it again
    assert env.stale() == {rule}
    assert _flag(env.offer()) == "stale:2:2"


def test_an_unflagged_a_on_an_accepted_rule_is_still_refused(env: Env) -> None:
    first = env.offer()
    env.mining.save(accept_tests._marked(first, POWER="a"))
    env.mining.accepted()
    env.corrected(env.row(env.rule_id(first)))
    before = env.snapshot()

    for flags in (("--check",), ()):
        assert env.accept(*flags) == (
            5,
            accept_tests._line(_line_of(first), accept_tests.ALREADY),
        )
        assert env.snapshot() == before


def test_a_re_acceptance_whose_numbers_miss_the_bars_keeps_the_suspension(env: Env) -> None:
    rule = env.accepted()
    env.corrected(env.row(rule))
    wrong = (
        accept_tests._corpus_row(POWER_MEMO, FOOD, "2025-04-05"),
        accept_tests._corpus_row(POWER_MEMO, FOOD, "2025-05-05"),
    )
    env.mining.history(accept_tests._history(more=wrong))
    text = env.offer()
    columns = accept_tests._find(text, CREDITOR)[1]
    assert (columns["coverage"], columns["correct"], columns["stale"]) == (
        "5",
        "3",
        "stale:1:1",
    )
    env.mining.save(accept_tests._marked(text, POWER="a"))

    assert env.accept() == (0, "")

    assert env.baselines() == [(rule, 0, 0), (rule, 1, 1)]  # a new baseline, suspended
    assert env.stale() == {rule}
    assert _flag(env.offer()) == "stale:2:1"  # offered again, to be accepted when it meets them


def test_a_saved_offer_older_than_the_current_acceptance_aborts_and_changes_nothing(
    env: Env,
) -> None:
    rule = env.accepted()
    env.corrected(env.row(rule))
    text = env.offer()
    env.mining.save(accept_tests._marked(text, POWER="a"))
    assert env.accept() == (0, "")
    env.corrected(env.row(rule))  # a second correction after the re-acceptance
    assert env.stale() == {rule}
    before = env.snapshot()

    for flags in (("--check",), ()):  # the same saved offer again
        assert env.accept(*flags) == (5, accept_tests._line(_line_of(text), OLD_OFFER))
        assert env.snapshot() == before

    assert env.stale() == {rule}  # neither correction was marked as seen
    assert env.baselines() == [(rule, 0, 0), (rule, 1, 0)]


def test_an_offer_saved_before_a_further_correction_is_refused_and_changes_nothing(
    env: Env,
) -> None:
    """The numbers of a `stale:N:C` line were measured at `C` corrections: a correction
    after it is one they never saw, so accepting the line would lift the suspension on
    numbers nobody measured."""
    rule = env.accepted()
    env.corrected(env.row(rule))
    text = env.offer()
    assert _flag(text) == "stale:1:1"
    env.mining.save(accept_tests._marked(text, POWER="a"))
    env.corrected(env.row(rule))  # a further correction, after the offer was saved
    assert env.counts() == {rule: 2}
    before = env.snapshot()

    for flags in (("--check",), ()):
        code, err = env.accept(*flags)
        assert (code, err) == (5, accept_tests._line(_line_of(text), CORRECTED_SINCE))
        assert not [word for word in (*PRIVATE, rule) if word in err]  # no account named
        assert env.snapshot() == before  # the rules file and staging, byte for byte

    assert env.stale() == {rule}  # the suspension stands
    assert env.baselines() == [(rule, 0, 0)]

    again = env.offer()  # mined again, the offer measures both corrections
    assert _flag(again) == "stale:1:2"
    env.mining.save(accept_tests._marked(again, POWER="a"))
    assert env.accept() == (0, "")
    assert env.baselines() == [(rule, 0, 0), (rule, 2, 0)]
    assert env.stale() == frozenset()


def test_an_offer_for_a_rule_deleted_from_the_file_never_brings_it_back(env: Env) -> None:
    rule = env.accepted()
    env.corrected(env.row(rule))
    text = env.offer()
    env.mining.save(accept_tests._marked(text, POWER="a"))
    env.mining.write_rules(RULES)  # the user deleted the rule
    env.corrected(env.row(rule))  # and it was corrected once more
    before = env.snapshot()

    for flags in (("--check",), ()):
        assert env.accept(*flags) == (5, accept_tests._line(_line_of(text), NO_RULE))
        assert env.snapshot() == before

    assert env.mining.rules.read_bytes() == RULES  # never re-appended, never `auto = true`
    assert env.baselines() == [(rule, 0, 0)]
    assert env.counts() == {rule: 2}


def test_a_rejection_of_a_replayed_offer_aborts_too(env: Env) -> None:
    rule = env.accepted()
    env.corrected(env.row(rule))
    text = env.offer()
    env.mining.write_rules(RULES)
    env.mining.save(accept_tests._marked(text, POWER="x"))
    before = env.snapshot()

    assert env.accept() == (5, accept_tests._line(_line_of(text), NO_RULE))

    assert env.snapshot() == before
    assert rule not in env.mining.rules.read_text()


def test_a_stale_offer_whose_target_the_user_edited_is_refused(env: Env) -> None:
    rule = env.accepted()
    env.corrected(env.row(rule))
    text = env.offer()
    number = _line_of(text)
    marked = accept_tests._marked(text, POWER="a")
    env.mining.save(accept_tests._edited(marked, number, target=FUN))
    before = env.snapshot()

    for flags in (("--check",), ()):
        code, err = env.accept(*flags)
        assert (code, err) == (5, accept_tests._line(number, TARGET_CHANGED))
        assert not [word for word in (*PRIVATE, rule) if word in err]  # no account named
        assert env.snapshot() == before

    assert env.stale() == {rule}


def _changed(env: Env, field: str) -> None:
    """Change one field of the mined rule in the rules file, by hand."""
    content = env.mining.rules.read_bytes()
    if field == "target":
        changed = content.replace(b'"Expenses:Power"', b'"Expenses:Fun"')
    elif field == "creditor":
        changed = content.replace(CREDITOR.encode(), OTHER_CREDITOR.encode())
    else:  # a key the mined rule does not carry
        changed = content.replace(
            b'created-by = "mined"\n', b'created-by = "mined"\npriority = 5\n'
        )
    assert changed != content
    env.mining.write_rules(changed)


@pytest.mark.parametrize(
    ("field", "reason"),
    [("target", TARGET_CHANGED), ("creditor", RULE_CHANGED), ("priority", RULE_CHANGED)],
)
@pytest.mark.parametrize("when", ["before-mining", "after-saving"])
def test_a_stale_rule_changed_in_the_file_is_offered_and_its_acceptance_refused(
    env: Env, field: str, reason: str, when: str
) -> None:
    """A rule the user changed is not the rule whose numbers the line measured, so an `a`
    on it cannot lift the suspension. `trial mine` still writes the line, so that the
    refusal says why rather than the offer going missing."""
    rule = env.accepted()
    env.corrected(env.row(rule))
    if when == "before-mining":
        _changed(env, field)
    text = env.offer()
    assert _flag(text) == "stale:1:1"  # still offered
    env.mining.save(accept_tests._marked(text, POWER="a"))
    if when == "after-saving":
        _changed(env, field)
    before = env.snapshot()

    for flags in (("--check",), ()):
        code, err = env.accept(*flags)
        assert (code, err) == (5, accept_tests._line(_line_of(text), reason))
        assert not [word for word in (*PRIVATE, OTHER_CREDITOR, rule) if word in err]
        assert env.snapshot() == before

    assert env.stale() == {rule}  # the suspension stands
    assert env.baselines() == [(rule, 0, 0)]
    if field == "creditor":  # the edited rule decides the other creditor's rows, unmarked
        held = _classify(env, f"CRED+{OTHER_CREDITOR} SVWZ+ABSCHLAG", not_auto=env.stale())
        assert (held.method, held.rule_id, held.pre_markable) == ("rule", rule, False)


def test_re_accepting_a_rule_the_file_marks_auto_false_never_raises_it_and_says_so(
    env: Env,
) -> None:
    rule = env.accepted(bars=FEW)  # 3 held-out rows miss `--min-held-out 5`: `auto = false`
    assert accept_tests._load(env.mining.rules)[rule].auto is False
    env.corrected(env.row(rule))
    env.mining.save(accept_tests._marked(env.offer(), POWER="a"))  # now meets the bars
    before = env.snapshot()

    code, told = env.accept("--check")  # says it, and changes nothing
    assert code == 0
    assert told.startswith("note: ")
    assert env.snapshot() == before

    code, err = env.accept()

    assert code == 0
    assert err.startswith("note: ")
    assert err.count("\n") == 1
    assert rule in err
    assert not [word for word in PRIVATE if word in err]
    assert env.mining.rules.read_bytes() == before[0]  # the rules file is the user's
    assert accept_tests._load(env.mining.rules)[rule].auto is False
    assert env.baselines() == [(rule, 0, 0), (rule, 1, 0)]
    assert env.stale() == frozenset()
    assert _classify(env, POWER_MEMO, not_auto=env.stale()).pre_markable is False


# --- B4: the schema step -----------------------------------------------------------------


@pytest.mark.parametrize("check", [False, True], ids=["run", "check"])
@pytest.mark.parametrize("version", [2, 3])
def test_decide_refuses_a_correction_against_a_rule_on_an_older_store(
    env: Env, version: int, check: bool
) -> None:
    rule = env.accepted()
    proposal = env.row(rule)
    text = env.review.review()
    env.downgrade(version)
    before = _digest(env.store)
    saved = test_decide._edit(text, test_decide._id(text, proposal), status="a", account=FUN)

    code, err = env.review.decide(saved, *(["--check"] if check else []))

    assert code == 2, err  # never recorded uncounted
    assert "nothing was recorded" in err
    assert not [word for word in (*PRIVATE, rule) if word in err]
    assert _digest(env.store) == before
    assert env.version() == version
    # The store is brought to version 4 by `review-file` (or `propose`); then it counts.
    text = env.review.review()  # `review-file` upgrades the store as it opens it
    assert env.version() == staging.SCHEMA_VERSION == 4
    saved = test_decide._edit(text, test_decide._id(text, proposal), status="a", account=FUN)
    assert env.review.decide(saved) == (0, "")
    assert env.counts() == {rule: 1}


@pytest.mark.parametrize("version", [2, 3])
def test_decide_on_an_older_store_records_what_is_no_correction_of_a_rule(
    env: Env, version: int
) -> None:
    rule = env.accepted()
    confirmed = env.row(rule)
    by_knn = env.review.stage(method="knn", rule_id=None, proposed_account=FOOD)
    text = env.review.review()
    env.downgrade(version)
    saved = test_decide._edit(text, test_decide._id(text, confirmed), status="a")
    saved = test_decide._edit(saved, test_decide._id(text, by_knn), status="a", account=FUN)

    assert env.review.decide(saved) == (0, "")  # as on 246's result

    assert env.review.row(confirmed)["status"] == "approved"
    assert json.loads(env.review.row(by_knn)["human_correction"])["saved"] == FUN.split(":")
    assert env.version() == version  # `decide` upgrades nothing


@pytest.mark.parametrize("version", [2, 3])
def test_rules_accept_upgrades_an_older_store_in_the_commit_of_the_record(
    env: Env, version: int
) -> None:
    env.downgrade(version)
    text = env.offer()
    rule = env.rule_id(text)
    env.mining.save(accept_tests._marked(text, POWER="a"))
    before = _digest(env.store)

    assert env.accept("--check") == (0, "")  # `--check` upgrades nothing

    assert (_digest(env.store), env.version()) == (before, version)

    assert env.accept() == (0, "")

    assert env.version() == 4
    assert env.baselines() == [(rule, 0, 0)]  # the baseline is recorded, not lost
    assert env.counts() == {}


def test_a_refusal_of_rules_accept_leaves_a_version_3_store_at_version_3(env: Env) -> None:
    first = env.offer()
    env.mining.save(accept_tests._marked(first, POWER="a"))
    env.mining.accepted()
    env.downgrade(3)
    before = _digest(env.store)

    for flags in (("--check",), ()):
        assert env.accept(*flags) == (
            5,
            accept_tests._line(_line_of(first), accept_tests.ALREADY),
        )
        assert (_digest(env.store), env.version()) == (before, 3)


@pytest.mark.parametrize("version", [2, 3])
def test_trial_mine_and_the_stale_set_read_an_older_store_as_it_is(
    env: Env, version: int
) -> None:
    first = env.offer()
    env.mining.save(accept_tests._marked(first, POWER="a", ZETA="a"))
    env.mining.accepted()
    zeta = accept_tests._rule_id(first, "ZETA")
    env.downgrade(version)
    if version == 3:
        with contextlib.closing(sqlite3.connect(env.store)) as db, db:
            db.execute("DELETE FROM rule_acceptances WHERE rule_id = ?", (zeta,))
    before = _digest(env.store)

    text = env.offer()
    stale = env.stale()

    assert _digest(env.store) == before
    assert env.version() == version
    if version == 2:  # no acceptance record at all: every mined rule is stale
        assert stale == {env.rule_id(first), zeta}
        assert (_flag(text), accept_tests._find(text, "ZETA")[1].get("stale")) == (
            "stale:0:0",
            "stale:0:0",
        )
    else:  # a record, and no correction can be counted: it is trusted; one without is not
        assert stale == {zeta}
        assert CREDITOR not in text
        assert accept_tests._find(text, "ZETA")[1].get("stale") == "stale:0:0"
