# States and forms checklist

## Component states
| State | Requirement |
|---|---|
| hover | subtle change; never the only affordance |
| focus-visible | 2 px outline/ring with ≥ 3:1 contrast, offset from the element |
| active/pressed | immediate feedback |
| disabled | reduced emphasis + `disabled`/`aria-disabled`; explain why when not obvious |
| loading | spinner or skeleton; keep size stable; prevent double submit |
| selected/current | `aria-current`/`aria-selected`, not color alone |

## Data states
- **Loading**: skeleton mirroring final layout (no layout shift). For < 300 ms, avoid flashing spinners.
- **Empty**: what this area is for + primary next action; distinguish "no data yet" from "no results for this filter" (offer clear-filters).
- **Error**: human message, retry action, keep previous data if available; log technical detail, don't show stack traces.
- **Partial / stale / offline**: indicate clearly.

## Forms
- Visible `<label>` for every field (placeholder is not a label). Mark optional or required consistently.
- Input types and `autocomplete` attributes (`email`, `tel`, `current-password`, `one-time-code`).
- Validate on blur and on submit; don't yell while the user is typing the first time.
- Error message next to the field, linked via `aria-describedby`, plus a summary at top for long forms; focus the first invalid field on submit.
- Preserve user input on errors; disable submit while submitting; show success confirmation.
- Server-side validation is authoritative; client-side is UX only.
- Long forms: group with fieldsets/legends, logical order, single column.
