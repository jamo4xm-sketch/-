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

## Coding behaviour (Karpathy guidelines)
From forrestchang/andrej-karpathy-skills (MIT), based on Andrej Karpathy's notes
on LLM coding mistakes. The `ponytail` skill goes deeper on rules 2 and 3.
For trivial tasks, use judgement.

1. **Think before coding.** State assumptions. If a request has more than one
   reading, say so instead of picking silently. If a simpler way exists, say so.
   If something is unclear, stop and ask.
2. **Simplicity first.** The least code that solves the problem: no extra
   features, no single-use abstractions, no unrequested options, no handling
   for impossible cases. If 200 lines could be 50, rewrite it.
3. **Surgical changes.** Touch only what the request needs. Do not reformat or
   refactor nearby code; match the existing style. Mention unrelated dead code,
   do not delete it. Remove only what your own change left unused. Every
   changed line should trace back to the request.
4. **Goal-driven execution.** Turn the task into a checkable goal ("write a
   test that reproduces the bug, then make it pass"). For multi-step work,
   give a short plan with a check for each step, and loop until each check
   passes.
