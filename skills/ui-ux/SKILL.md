---
name: ui-ux
description: "Professional UI/UX engineering workflow for building or changing user interfaces: design-system discovery, component reuse, typography, color, spacing, responsive layout, accessibility, interaction/loading/empty/error states, forms, motion, and browser-based visual verification. Use for any frontend UI work."
when_to_use: "Building a page, component, form, dashboard or layout; restyling; fixing alignment/spacing; accessibility fixes; reviewing UI quality."
---

# UI/UX engineering workflow

Respect the project's existing brand and design system. This workflow is technology-agnostic; stack notes are in `references/stacks.md`. If the official `frontend-design` skill is installed, use it for aesthetic direction on new visual designs; this skill governs process, consistency and quality gates.

## 1. Discover before designing (always)
- Read `docs/memory/DESIGN-SYSTEM.md` if it exists.
- Find tokens and primitives: Tailwind config / CSS variables / theme files, the component directory, icon set, layout primitives. See `references/design-system-discovery.md` for exact search commands.
- Find 1–2 existing screens closest to the requested one and mirror their structure.
- Small fix (alignment, spacing, color)? Locate the component, change the minimum, using existing tokens. Skip steps 2–3.

## 2. Decide the structure
- One primary action per view; clear visual hierarchy (size, weight, contrast, spacing, not color alone).
- Layout on the existing spacing scale and grid; content width limits for text (~60–75ch).
- Reuse components; extend with variants instead of forking. New component only when nothing fits, then document it in `DESIGN-SYSTEM.md`.
- Visual quality rules and anti-generic patterns: `references/visual-quality.md`.

## 3. Build with complete states
- Interactive: default, hover, focus-visible, active, disabled, loading.
- Data views: loading (skeleton matching final layout), empty (explain + next action), error (what happened + recovery), partial/stale.
- Forms: labels, help text, inline validation on blur/submit, error summary, preserved input, disabled-while-submitting, success feedback. Details: `references/states-and-forms.md`.
- Accessibility (WCAG 2.2 AA): `references/accessibility.md`.
- Motion: purposeful, 150–250 ms, transform/opacity only, respect `prefers-reduced-motion`. `references/motion.md`.
- Responsive: mobile-first, test 360 / 768 / 1280 px, touch targets ≥ 44 px, no horizontal scroll.

## 4. Verify (quality gate)
1. Type-check, lint, run affected component tests.
2. Visual check when a dev server and Chromium/Playwright are available: `references/verification.md` (screenshot script at `scripts/screenshot.mjs`). Inspect screenshots at mobile and desktop widths; look for overflow, misalignment, contrast and state issues.
3. Keyboard pass: tab order, focus visibility, Escape closes overlays.
4. Report what was and was not verified visually.

## 5. Record
Add new tokens/components/patterns to `docs/memory/DESIGN-SYSTEM.md` (short entries).
