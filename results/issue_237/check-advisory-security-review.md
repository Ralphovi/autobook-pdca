Attacker-reachable inputs this diff touches: the handed-back review file and rule candidate file (only the refusal path for an unaccepted file-system type), and the file-system type name from `/proc/self/mountinfo`, part of which whoever mounted a FUSE file system chooses.

**No security finding.**

What I checked:

- `src/autobook/pipeline/handback.py:203-209`: the new refusal is a plain string literal. The type found, the path and the file content are not interpolated, and `$XDG_RUNTIME_DIR` is printed literally, not expanded. A mounter-chosen `fuse.<subtype>` therefore cannot reach standard error through `decide` or through `rules accept` (`src/autobook/cli.py:626-630`).
- `src/autobook/pipeline/handback.py:180-210`: the accepted list, the condition and the order of the owner, mode, ACL and type checks are unchanged. No file that was refused before is now accepted, and the refusal still comes before the file is read or parsed.
- `tests/test_review_file_privacy.py:395-414`: the tests cover the refusing side. Every refused type asserts that the found name is absent, and the shared helper asserts exit 5, "nothing was recorded" and an unchanged world digest for `rules accept`. The frozen `gate-logs/C4-verify.log` shows 11 failures without the production change and a pass with it. I did not re-run the tests.
- `.oss-scanner/threat_model.md:599-601`: this patch edits the rubric itself. The added sentence matches the code, and the reworded `ENOENT`/`ENOTDIR`/`ENAMETOOLONG` exception says what it said before. No property or severity level is weakened.
- `docs/design/architecture/06-runtime-view.md:65-72`: the added sentences do not advise relaxing any permission or using an unaccepted type. The existing warning against putting the file directly in `/tmp` or `/dev/shm` is still there.

<!-- pdca:leaf-complete -->
