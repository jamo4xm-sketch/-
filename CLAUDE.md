# Working rules for this repo

## Tools, skills and plugins: always keep the best
- When adding a tool, skill or plugin, compare it with what is already installed
  (`.claude/skills`, `.claude/commands`, `.claude/settings.json`, `~/.claude/skills`).
- Keep one copy per job: the best one. If the new one is better, replace the old;
  if it is the same or worse, do not add it.
- If an upstream skill exists here with local improvements (for example
  `humanizer`, which has 3 extra patterns from Wikipedia's "Signs of AI writing"),
  keep the local version and merge upstream changes into it; never overwrite it
  with the plain upstream copy.
- The repo copy in `.claude/` is the source of truth; `~/.claude/` copies are
  synced from it.

## Designs
- Follow the `fusion-design` skill: every design opens in Fusion step by step.
