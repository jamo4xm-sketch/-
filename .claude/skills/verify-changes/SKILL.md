---
name: verify-changes
description: Verify that every substantial change in the current changeset actually works, by exercising it with real tools such as temporary tests, Playwright or the browser, API requests and scripts, instead of just reading the code. Reports which changes are proven, which are broken, and which couldn't be fully verified, with steps for the user to confirm those themselves. Use when the user asks to verify, check, test or prove that their changes or diff work before committing or merging.
---

# Verify changes

Prove that each substantial change in the current changeset works, by running it, not by reading it. Reading the code is not verification.

## Scope

- Use the uncommitted changes: staged, unstaged and untracked files. If there are none, use this branch's commits vs the default branch (`git diff $(git merge-base HEAD origin/HEAD)`). If the user names a range or files, use that.
- **Substantial** means anything that changes behaviour: logic, APIs, UI, data handling, config that affects runtime, queries, migrations. Skip pure formatting, comments, docs, type-only tweaks and mechanical renames, but list what you skipped.

## Steps

1. **List the substantial changes.** For each one, write down in a sentence what "correct" means: the expected behaviour, the inputs, the edge cases and what must not break.
2. **Learn how to run the project:** the scripts in `package.json` or a Makefile, the test runner, how to start the dev server, required env vars and seed data. Record `git status` now so you can restore the tree exactly at the end.
3. **Run the existing checks first:** typecheck, lint and the existing tests that touch the changed code.
4. **Exercise each change with whatever fits best.** Combine methods when one isn't enough:
   - **logic and functions:** write temporary unit tests with the project's test runner that cover the happy path and the edge cases
   - **UI:** start the dev server and drive it with Playwright or the browser tools. Click through the real flow, check the rendered result and the console for errors, and take screenshots as evidence
   - **API and backend:** start the server and send real requests (`curl` or a small script). Check status codes, response bodies, error cases and auth
   - **CLI and scripts:** run them with realistic and edge-case input
   - **data and migrations:** run them against a local or throwaway database, and test rolling them back if that's supported
5. **Bugs:** if a change doesn't behave as it should, don't fix it silently. Capture what happened vs what was expected, and include it in the report. Offer to fix it.
6. **Clean up everything you added:** delete the temporary tests, scripts, screenshots and fixtures, stop any servers and browsers you started, and run `git status` to confirm the tree matches step 2. Never commit anything.

## Safety

- Use local or development environments only. Don't send writes, deletes, payments, emails or other side effects to production or shared services without asking first.
- Don't print or save secrets in tests, logs or the report.

## Report

Be honest. A change is ✅ only if you actually ran it and watched it behave correctly.

```
## Verification report (N substantial changes)

### ✅ Verified
- **<change>** (path/to/file.ts): <how: e.g. 6 temp tests incl. empty input + unicode; Playwright flow login → dashboard>. Evidence: <key output>

### ❌ Broken
- **<change>**: expected <x>, got <y>. Repro: <steps>. Likely cause: <file:line>

### ⚠️ Not fully verified
- **<change>**: <what you tried and what went wrong (e.g. needs prod credentials, external service down, no way to run it locally)>
  How to confirm yourself: <concrete numbered steps, commands, URLs or what to click and what to expect>

### Skipped (not substantial)
- <file>: <reason>

Cleanup: <temp files removed, servers stopped, git status clean>
```

If even one change is ❌ or ⚠️, say so clearly at the top of your reply. Never bury it.
