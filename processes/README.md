# Processes

The catalogue of art processes, one folder per process. It is empty for now.

## Folder layout

```
processes/<id>/
  process.json   the declaration, read by tgma and by the craft skills
  SKILL.md       the skill: the recipe an agent follows
  scripts/       the process's own scripts (post-processing, checks)
```

The fields of `process.json` are defined in [docs/declaration.md](../docs/declaration.md).

## How Claude Code loads the skills

`.claude-plugin/plugin.json` lists this folder in its `skills` entry (`./processes/`), so
Claude Code loads each `processes/<id>/SKILL.md` as a skill, shown as `tgma-art:<id>`. A new
process needs no change to the manifest: add its folder.
