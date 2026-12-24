Attacker-reachable inputs this diff touches: **none**. No attacker-reachable input touched: the patch changes help text, design prose and a test module, and leaves the review-file check (`src/autobook/pipeline/handback.py`) and the parser as they were.

Because the new text tells users how to keep a private file and how to repair a refused one, I also read it for unsafe advice. I found no Critical, High or Medium issue. The two Low notes below are optional and neither needs a human decision.

- **Low** (needs a user-side misconfiguration), `src/autobook/cli.py:139-140`, `docs/design/architecture/06-runtime-view.md:87`: the repair `setfacl -b FILE && chmod 600 FILE` is offered for any refused file, but it restores privacy only from now on. Input and who controls it: a review file that another local user could write (`0664` or `0666`, or a named ACL write entry) in a directory they can reach, against the advice to use a `0700` directory. That user can change a row's status to `a`; after the repair `decide` accepts the file, because `handback._checked` sees only the current mode and ACL. A concrete case is a synthetic file set to `0666`, one row edited from `?` to `a`, then `chmod 600`, then `decide --from`. A possible fix is one sentence saying to create the file afresh if others could have written it. The `chmod 600` advice for an existing file is what the brief asks for.
- **Low**, `src/autobook/cli.py:132-133`: `--help` asks for a `0700` directory of the user's own but, unlike ch.6 and proposal 0005 §12, does not say to keep the file out of synced folders. A `0700` folder that a sync client uploads satisfies the help, `decide` accepts the file, and the counterparty names leave the machine. A possible fix is to add "not in a shared or synced folder" to that sentence.

Also checked, with no finding:
- The documented command creates the file under `umask 077`, and both texts say a redirection keeps an existing file's mode.
- The claim that a `0700` directory protects files with wider modes holds for files created inside it. `chmod 700` also masks any inherited named ACL entries on the directory.
- The test's data comes from the synthetic `test_decide.World`, and it drives only a script and commands the test or the help text supplies.
- The C4-ci log reports 3186 passed with no skips, so the `setfacl` repair cases were not skipped. I did not rerun them.

<!-- pdca:leaf-complete -->
