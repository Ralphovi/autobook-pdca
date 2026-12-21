"""pytest plugin for C4-verify (autobook-pdca#40): register the off-host markers.

run-verify.sh deselects `applier` and `live_paperless` tests on the host with a fixed
`-m "not applier and not live_paperless"`. The target runs with --strict-markers, and
under it pytest refuses an `-m` expression naming a marker the target does not register:
it exits 4 before collecting, so every bundle came out UNVERIFIABLE once Autobook dropped
`applier`. Registering both here keeps the expression valid whatever the target declares,
and keeps the deselection fixed — it fails closed, never running an off-host test on the
host. Re-registering a marker the target already declares is harmless.
"""

OFFHOST_MARKERS = ("applier", "live_paperless")


def pytest_configure(config):
    for name in OFFHOST_MARKERS:
        config.addinivalue_line("markers", f"{name}: off-host test (registered by C4-verify)")
