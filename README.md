# The Game Art Making Agent

[![test](https://github.com/Magistairs/The-Game-Art-Making-Agent/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/Magistairs/The-Game-Art-Making-Agent/actions/workflows/test.yml)

A Claude Code plugin of processes to make the art of a game: sprites, icons, code-drawn
art, effects and other visuals.

Each process declares how it meets the criteria of [The Game Making Agent](https://github.com/Magistairs/The-Game-Making-Agent)
(unattended-safe or human step, cost and API keys, licence of the output, styles covered,
how the output is verified), so that a tgma project can choose it. It works without tgma too.

Status: started; the first processes come from the Greenwood test project.

## Install

For Linux and Windows. You need:

- [Claude Code](https://claude.com/claude-code);
- Git;
- Python 3.10 to 3.14, run as `python3` on Linux and `python` on Windows (on Debian or
  Ubuntu, also the `python3-venv` package);
- [PowerShell 7](https://learn.microsoft.com/powershell/scripting/install/installing-powershell)
  (`pwsh`).

### 1. Add the plugin to Claude Code

The same on Linux and Windows. This adds the marketplace entry of this repository, then
installs its plugin:

```
claude plugin marketplace add Magistairs/The-Game-Art-Making-Agent
claude plugin install tgma-art@the-game-art-making-agent
```

### 2. Set up Python and Pillow

Clone this repository and run its install script. It creates `.venv/` in the clone, with
the Pillow version pinned in `requirements.txt`. Then activate it, so that the processes
find Pillow.

Linux:

```
git clone https://github.com/Magistairs/The-Game-Art-Making-Agent.git
cd The-Game-Art-Making-Agent
pwsh -File tools/install.ps1
source .venv/bin/activate
python3 -c "import PIL; print(PIL.__version__)"
```

Windows, in PowerShell 7:

```
git clone https://github.com/Magistairs/The-Game-Art-Making-Agent.git
cd The-Game-Art-Making-Agent
pwsh -File tools/install.ps1
.venv\Scripts\Activate.ps1
python -c "import PIL; print(PIL.__version__)"
```

The last command prints the Pillow version. Then, in the same terminal, go to your
project's folder and run `claude`. In a new terminal, activate the `.venv` again before you
start Claude Code.

### 3. What each process needs

Both read your project's style document and palette file.

**`code-drawn`**: Python and Pillow (step 2). Nothing else: it is free and uses no external
tool.

**`agy-sprite`** (optional): `agy`, the Antigravity CLI, on your PATH. It uses agy's own
quota. To add it:

1. Install agy and sign in, as [antigravity.google](https://antigravity.google) explains.
2. In a new terminal, check that it is found: `command -v agy` on Linux, `Get-Command agy`
   on Windows.

Without agy, gma uses `code-drawn`, and nothing else changes.
