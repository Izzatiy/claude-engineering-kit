# Motion and micro-interactions

- Purpose only: feedback (press, success), orientation (where something came from), continuity (expand/collapse). No decorative looping animations in apps.
- Durations: 100–150 ms for small feedback, 200–250 ms for panels/dialogs, ≤ 400 ms for large transitions. Ease-out for entering, ease-in for exiting.
- Animate `transform` and `opacity` only (GPU-friendly); never animate `width/height/top/left` on large trees.
- Respect `prefers-reduced-motion: reduce` (Tailwind: `motion-safe:` / `motion-reduce:`).
- Avoid layout shift: reserve space for async content; skeletons match final dimensions.
- Use the project's animation library only if already present (Framer Motion, Motion One, Alpine transitions); otherwise CSS transitions.
