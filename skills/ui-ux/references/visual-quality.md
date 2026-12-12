# Visual quality rules

## Typography
- Use the project's type scale. If none exists, use a modular scale (e.g. 12/14/16/18/20/24/30/36/48) with 2–3 weights.
- Body 15–16 px (web), line-height 1.5–1.6; headings line-height 1.1–1.3; letter-spacing slightly negative only on large headings.
- Max ~65ch per line for reading text. Numbers in tables: tabular figures (`font-variant-numeric: tabular-nums`), right-aligned.
- Hierarchy through size + weight + color contrast, never color alone.

## Color
- Neutral-first UI: one brand/primary color for primary actions and focus; semantic colors (success, warning, danger, info) only for meaning.
- Contrast: text ≥ 4.5:1 (≥ 3:1 for ≥ 24 px or 18.66 px bold), UI components and focus indicators ≥ 3:1.
- Define colors as tokens (CSS variables / Tailwind theme); support dark mode by swapping tokens, not by sprinkling overrides.
- Avoid pure black on pure white for large surfaces; use near-black text and subtle surface layering (background, surface, raised).

## Spacing and layout
- 4/8 px spacing scale. Related items closer together than unrelated ones (proximity).
- Consistent alignment edges; avoid arbitrary one-off margins.
- Cards and sections: consistent padding (e.g. 16/24 px), consistent radius, one elevation system.
- Dashboards: most important KPI top-left, group related metrics, label units, show comparison/trend context.

## Avoid generic AI-generated patterns
- No gratuitous gradients, glassmorphism, glowing shadows, or emoji as icons unless the brand uses them.
- No centered-everything hero layouts for application screens; apps are dense, aligned, scannable.
- No lorem-ipsum-level copy: write real labels, helpful empty states, specific error messages.
- No random icon per bullet; icons must aid recognition.
- No inconsistent radii/shadows between components on the same screen.
- Don't invent a new palette when the project already has one.

## Microcopy
- Buttons are verbs ("Save changes", "Create invoice"). Errors say what happened and how to fix it. Confirm destructive actions with the object's name.
