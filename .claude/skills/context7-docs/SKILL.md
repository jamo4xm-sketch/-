---
name: context7-docs
description: Look up current, version-correct documentation for a library, framework or API through Context7 before writing code that uses it. Use when working with any third-party library (Remotion, three.js, React, Next.js, Playwright, ...), when unsure of an API's current signature, or when the user says "use context7" or "check the docs".
---

# Context7 docs

Use the `ctx7` command (source: `tools/ctx7` in this repo; installed as
`~/.local/bin/ctx7`). The Context7 plugin's own connection asks for a sign-in
that cloud sessions cannot complete, so this command calls the same server
directly.

1. Find the library ID:
   `ctx7 find <library name> "<what you are trying to do>"`
2. Read the docs for that ID:
   `ctx7 docs <library id> "<specific question>" [version]`

Ask a specific question rather than a general one; the answer is ranked by
it. Prefer what the docs say over memory when they differ.

If `ctx7` is missing, link it: `ln -sf "$PWD/tools/ctx7" ~/.local/bin/ctx7`.
If it reports an invalid API key, the user needs to save a valid Context7 key
(starting with `ctx7sk`) for the host `mcp.context7.com`.
