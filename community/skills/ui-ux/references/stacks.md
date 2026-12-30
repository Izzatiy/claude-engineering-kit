# Stack notes (apply only to the stack the project actually uses)

## React + Vite + TypeScript + Tailwind
- Components: typed props, no `any`; composition via children/slots; keep small stateful helpers next to the component.
- Tailwind: use theme tokens (`bg-primary`, `text-muted-foreground`), not arbitrary values (`bg-[#3b82f6]`) unless the design system lacks the token (then add the token). Use `clsx`/`cn` helper if the project has one. Order classes consistently (with the project's formatter if configured).
- State: server state via the project's data library (TanStack Query, SWR, RTK Query); avoid duplicating server state in local state.
- Performance: memoize only measured hotspots; virtualize long lists; lazy-load routes; avoid layout thrash.
- Tests: Vitest + Testing Library (queries by role/label); Playwright for E2E.

## Laravel + PHP (Blade, Livewire, Inertia)
- Blade components (`resources/views/components`) and anonymous components for reuse; `@props` with defaults; merge passed attributes for class composition.
- Livewire: `wire:loading` states, `wire:model.blur` for validation-on-blur, `wire:confirm` for destructive actions; validation rules in the component or FormRequest.
- Inertia + React/Vue: follow the React notes; shared props for auth/flash; `useForm` for form state, errors and `processing`.
- Validation messages from Laravel's validator, rendered next to fields; old input preserved (`old()`).
- Vite: `@vite` directive; don't add a second bundler.

## Other stacks
Detect from manifests and follow their idioms; do not port patterns from these stacks blindly.
