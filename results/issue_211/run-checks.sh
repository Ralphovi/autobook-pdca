#!/usr/bin/env bash
# Binding checks for issue_211. Run from the harness root:
#   bash results/issue_211/run-checks.sh BASE_V1_MD PATCHED_V1_MD PROPOSAL_0005_MD
# Scripts are the harness's, unedited; every call is timeout-bounded.
set -u
B=$1; P=$2; Z=$3
r() { echo "\$ $*"; timeout 120 "$@"; echo "exit=$?"; echo; }
echo "# BASE    = $B ($(git hash-object "$B"))"
echo "# PATCHED = $P ($(git hash-object "$P"))"
echo
echo "## Precondition on BASE"
r python3 -I results/issue_199/check-decision-table.py "$B"
r python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md "$B"
r python3 -I results/issue_199/check-table-ownership.py --diff "$B" "$B" --own Status=unverified
echo "\$ grep -c '#211' BASE"; grep -c '#211' "$B"; echo
echo "## Patched"
r python3 -I results/issue_199/check-decision-table.py "$P"
r python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md "$P"
r python3 -I results/issue_199/check-table-ownership.py --diff "$B" "$P" --own Status=unverified
r python3 -I results/issue_199/check-table-ownership.py --diff "$B" "$P" --own Status=pending
r python3 -I results/issue_198/check-0005-anchors.py "$P" "$Z"
PAT='#199|i199|#204|i204|#205|i205|#211|i211|next revision|later revision|interim'
echo "\$ (P) grep -ciE '$PAT' BASE"; grep -ciE "$PAT" "$B"; echo
echo "\$ (P) grep -ciE '$PAT' PATCHED"; grep -ciE "$PAT" "$P"; echo
