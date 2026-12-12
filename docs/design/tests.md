# Tests

| Kind | Used | Why | Command |
|---|---|---|---|
| Unit | yes | declaration lint, post-processing scripts on fixtures; the code-drawn fixtures (coin, shaded character) are re-drawn and compared to their reference pixel hashes | `pwsh -File tools/test.ps1` |
| Integration | no | the processes are independent scripts; nothing to integrate yet | |
| Real play tests | yes, as functional tests | a test project re-runs each unattended process and compares the output to a reference | playtester only |
| Screenshots or captures | no | outputs are images already, compared directly | |
| UI tests | no | no UI | |

## When the full suite runs

Unit tests run on every PR (`toolchain.test`). GitHub Actions also runs them on every PR and
push to `main`, on Linux and Windows with Python 3.10 and 3.14
(`.github/workflows/test.yml`). Functional runs of the processes run in the
playtester only. Processes with a human or agy step are checked by the playtester or the
human, never in a PR.
