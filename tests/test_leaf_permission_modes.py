"""autobook-pdca runs every claude leaf in auto mode, with the account's MCP connectors denied.

Under acceptEdits a headless leaf was refused any tool outside --allowedTools. In auto the
classifier judges those calls instead, and `--setting-sources project` does not keep the
claude.ai connectors (mail, drive, home automation…) out — a live probe under exactly those
flags could call one. So every leaf moved to auto carries `--disallowedTools mcp__*`, placed
before --allowedTools so the prompt the harness appends is never read as a tool name. The
builder is exempt: the harness runs it with `--strict-mcp-config`.
"""

from __future__ import annotations

import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Leaves that were on auto before this change, with a human present; their MCP access is
# unchanged here.
_INTERACTIVE_ALREADY_AUTO = {"planner", "signoff", "act"}


def _leaves() -> dict[str, list[str]]:
    cfg = tomllib.loads((ROOT / "pdca.toml").read_text(encoding="utf-8"))["leaves"]
    out: dict[str, list[str]] = {}
    for name, leaf in cfg.items():
        if isinstance(leaf, dict) and "argv" in leaf:
            out[name] = leaf["argv"]
        elif isinstance(leaf, list):        # [[leaves.advisory]] and friends
            for i, entry in enumerate(leaf):
                if isinstance(entry, dict) and "argv" in entry:
                    out[f"{name}:{entry.get('id', i)}"] = entry["argv"]
    return {n: a for n, a in out.items() if a and a[0] == "claude"}


class EveryClaudeLeaf(unittest.TestCase):
    def test_runs_in_auto_mode(self) -> None:
        for name, argv in _leaves().items():
            with self.subTest(leaf=name):
                i = argv.index("--permission-mode")
                self.assertEqual(argv[i + 1], "auto")

    def test_denies_mcp_tools_before_its_allowlist(self) -> None:
        for name, argv in _leaves().items():
            if name in _INTERACTIVE_ALREADY_AUTO or name.startswith("builder"):
                continue
            with self.subTest(leaf=name):
                i = argv.index("--disallowedTools")
                self.assertEqual(argv[i + 1], "mcp__*")
                if "--allowedTools" in argv:
                    self.assertLess(i, argv.index("--allowedTools"))

    def test_the_sizer_has_only_read_and_write(self) -> None:
        argv = _leaves()["sizer"]
        self.assertEqual(argv[argv.index("--tools") + 1], "Read,Write")


if __name__ == "__main__":
    unittest.main()
