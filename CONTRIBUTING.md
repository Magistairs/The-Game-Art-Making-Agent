# Contributing

## Report a bug or ask for a feature

Open an [issue](https://github.com/Magistairs/The-Game-Making-Agent-Art/issues). For a bug,
use the bug report form. Report a security vulnerability privately instead: see
[SECURITY.md](SECURITY.md).

## Run the tests

You need:

- Python 3.11 or newer, with `venv` (Debian or Ubuntu: `python3-venv`);
- PowerShell 7 (`pwsh`).

From the repository root, create `.venv/` with the pinned dependencies (once, and again when
`requirements.txt` changes):

```
pwsh -File tools/install.ps1
```

Then run the tests:

```
./tools/test.ps1
```

## Pull requests

Pull requests are welcome, under the terms of [LICENSE](LICENSE), which says about
contributions:

> Unless You explicitly state otherwise,
> any Contribution intentionally submitted for inclusion in the Work
> by You to the Licensor shall be under the terms and conditions of
> this License, without any additional terms or conditions.

## Automated maintenance

Maintenance of this repository is partly automated: an answer to your issue or pull request
may come from an agent.
