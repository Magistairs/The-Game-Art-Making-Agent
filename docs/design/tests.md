# Tests

| Kind | Used | Why | Command |
|---|---|---|---|
| Unit | yes | declaration lint, post-processing scripts on fixtures | `pwsh -File tools/test.ps1` |
| Integration | no | the processes are independent scripts; nothing to integrate yet | |
| Real play tests | yes, as functional tests | a test project re-runs each unattended process and compares the output to a reference | playtester only |
| Screenshots or captures | no | outputs are images already, compared directly | |
| UI tests | no | no UI | |

## When the full suite runs

Unit tests run on every PR (`toolchain.test`). Functional runs of the processes run in the
playtester only. Processes with a human or agy step are checked by the playtester or the
human, never in a PR.
