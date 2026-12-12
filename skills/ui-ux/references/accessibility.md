# Accessibility (WCAG 2.2 AA) essentials

- Semantic elements first: `button` for actions, `a` for navigation, headings in order, landmarks (`header`, `nav`, `main`, `footer`).
- Every interactive element reachable and operable by keyboard; logical tab order; no keyboard traps; Escape closes dialogs/menus.
- Visible focus indicator (never `outline: none` without a replacement). Focus target size ≥ 24×24 px (2.2), touch targets ≥ 44×44 px recommended.
- Dialogs: focus moves in on open, is trapped inside, returns to the trigger on close; `role="dialog"` + `aria-modal` + labelled title.
- Images: meaningful `alt`; decorative images `alt=""`. Icon-only buttons need `aria-label`.
- Forms: label association, `aria-invalid`, errors announced (`aria-live="polite"` or focus management).
- Color: contrast rules in `visual-quality.md`; never convey meaning by color alone.
- Motion: honor `prefers-reduced-motion`; no flashing > 3 times per second.
- Dynamic updates (toasts, async results): polite live regions.
- Test: keyboard-only pass; if available run `npx @axe-core/cli <url>` or Playwright + `@axe-core/playwright` (only if already a project dependency or the user approves adding it).
