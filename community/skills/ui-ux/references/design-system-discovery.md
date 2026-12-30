# Design-system discovery (search, don't read everything)

Run the cheapest searches first and read only what they point to.

| What | Where to look |
|---|---|
| Tailwind tokens | the Tailwind configuration file, or theme blocks in the CSS (Tailwind v4) |
| CSS variables | the global stylesheet and its root selector |
| Component library | the shared components folder of the framework in use |
| UI kits (shadcn/ui, Radix, Headless UI, MUI, Flux, Filament) | the project's declared dependencies |
| Icons (lucide, heroicons, tabler) | the project's declared dependencies |
| Fonts | font links in the layout, font-face rules, the framework's font loader |
| Layout primitives | layout, container, stack and grid components; the app shell |
| Dark mode | dark variants, a theme attribute, the color-scheme media query |

Summarize findings in 5–10 lines (tokens, components to reuse, fonts, dark mode, gaps). If `docs/memory/DESIGN-SYSTEM.md` does not exist and the work is non-trivial, offer to create it with `/cek:init-project`.
