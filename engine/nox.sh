#!/usr/bin/env bash
# Delegate a PDCA gate to Autobook's single-sourced gate runner, `nox`.
#
# PDCA runs gate commands from THIS project's root (`pdca_harness.gates` uses
# `cwd=cfg.root`), but `nox` must run inside the Autobook checkout. This wrapper is
# the one place that knows where that checkout is: it `cd`s there and execs
# `nox -s "$@"`. It re-declares NO gates — Autobook's noxfile.py owns every gate
# definition; PDCA only orchestrates this runner
# (`[gates] runner = "./engine/nox.sh"`, subcmd = "gate").
#
# Where it runs, in priority order:
#   1. $PDCA_WORKTREE — the per-cycle git worktree the driver creates for Do/Check
#      when worktree isolation is on ([driver].worktree). The gate MUST test the
#      SAME tree the builder edited, so this wins.
#   2. $AUTOBOOK_REPO — explicit override for a bespoke setup.
#   3. ../autobook — the sibling primary checkout (isolation off, or a
#      --working-tree run).
# A cycle never mutates the human's checkout: with isolation on, (1) is a
# throwaway worktree; only an explicit isolation-off run touches ../autobook.
#
# Only `gate` is wired. Ledger (Beancount) tests are part of it; the paperless tests
# (`nox -s live`, marker `live_paperless`) are not a gate here — C4-verify runs a
# bundle's own paperless tests in the test environment (engine/scripts/run-verify.sh).
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
autobook_repo="${PDCA_WORKTREE:-"${AUTOBOOK_REPO:-"$(cd "$here/../../autobook" 2>/dev/null && pwd || true)"}"}"

if [[ -z "$autobook_repo" || ! -f "$autobook_repo/noxfile.py" ]]; then
  # CI (.github/workflows/check-gates.yml) checks out only this repo, so there is no
  # Autobook tree to gate. Say so instead of failing: Autobook's own CI runs this gate on
  # every Autobook PR. Locally a missing checkout is a setup error and stays one.
  if [[ -n "${CI:-}" ]]; then
    echo "PDCA-UNVERIFIABLE: no Autobook checkout in CI — nox -s $* runs in Autobook's own CI"
    exit 77
  fi
  echo "nox.sh: Autobook checkout not found (looked for a noxfile.py at '${autobook_repo:-<unset>}')." >&2
  echo "        Expected \$PDCA_WORKTREE (set by the driver), \$AUTOBOOK_REPO, or a sibling ../autobook." >&2
  exit 2
fi

# nox on PATH wins; otherwise the instance venv's (make install puts it there through
# [install].extra_bootstrap = engine/scripts/install-target-deps.sh).
nox_bin="$(command -v nox || true)"
if [[ -z "$nox_bin" && -x "$here/../.venv/bin/nox" ]]; then
  nox_bin="$here/../.venv/bin/nox"
fi
if [[ -z "$nox_bin" ]]; then
  echo "nox.sh: \`nox\` is not on PATH and not in .venv. Run \`make install\`." >&2
  echo "        PDCA delegates every Autobook gate to it; there is no fallback." >&2
  exit 2
fi

cd "$autobook_repo"

# The driver applies patch.diff to the lane without tracking the files it adds
# (eduralph/pdca-harness#1119), so a check that reads `git ls-files` (Autobook's docs link
# check) calls a link to a new file broken, and no rebuild can clear that. Mark the lane's
# untracked files intent-to-add: `git ls-files` then lists them, and no content is staged.
# Only in the driver's own worktree, never in a human's checkout: the lane is reset to its
# base before every gate read. Remove this once #1119 is fixed.
if [[ -n "${PDCA_WORKTREE:-}" && -f .git ]]; then
  # The lane's own index, whatever git variables this run inherited.
  git=(env -u GIT_INDEX_FILE -u GIT_DIR -u GIT_WORK_TREE git -c core.hooksPath=/dev/null -c core.fsmonitor=)
  mark_added() {
    local added
    mapfile -d '' -t added < <("${git[@]}" ls-files --others --exclude-standard -z)
    wait "$!" || return 1 # mapfile hides a failed listing
    ((${#added[@]})) || return 0
    printf '%s\0' "${added[@]}" |
      "${git[@]}" --literal-pathspecs add --intent-to-add --pathspec-from-file=- --pathspec-file-nul
  }
  if ! mark_added; then
    echo "nox.sh: could not mark the patch's new files as tracked; a docs link to one of them may be reported as broken (pdca-harness#1119)" >&2
  fi
fi

exec "$nox_bin" -s "$@"
