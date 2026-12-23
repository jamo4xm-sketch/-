---
name: design-md
description: 134 ready DESIGN.md design systems (colours, fonts, spacing, components, rules) inspired by well-known sites such as Stripe, Linear, Apple, Notion, Vercel, Airbnb and Spotify. Use when the user wants a page, app or UI that looks like a named brand or "in the style of" a site, wants a ready design system to start from, or asks for a DESIGN.md.
---

# DESIGN.md library

From VoltAgent/awesome-design-md (MIT, see LICENSE). Each file in
`brands/<name>/DESIGN.md` is a plain-text design system an agent reads before
building UI: colour tokens, type scale, spacing, radius, shadows, components
and do/don't rules.

## Use

1. List the choices: `ls .claude/skills/design-md/brands` (or `~/.claude/skills/design-md/brands`).
   If the user named no brand, suggest 2-3 that fit the product.
2. Copy the chosen file to the project root as `DESIGN.md`. If a `DESIGN.md`
   already exists, ask before replacing it.
3. Read it fully, then build or restyle the UI following its tokens and rules.
4. Finish with the `impeccable` plugin if it is available (`/impeccable polish`,
   `/impeccable critique`). It reads `DESIGN.md` too.

## Rules

- Use the file as a style direction, not a copy of the brand: never use the
  brand's name, logo, icons, photos or licensed fonts in the user's product.
  Swap licensed fonts for the free fallbacks in the file's font stack.
- Mixing is fine: e.g. the layout rules of one and the palette of another.
  Write the merged result to `DESIGN.md` so later work stays consistent.
