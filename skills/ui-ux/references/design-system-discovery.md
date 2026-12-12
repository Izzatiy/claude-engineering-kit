# Design-system discovery (search, don't read everything)

Run the cheapest searches first and read only what they point to.

| What | Where to look | Search |
|---|---|---|
| Tailwind tokens | `tailwind.config.*`, `@theme` blocks in CSS (Tailwind v4) | `Glob **/tailwind.config.*`, `Grep "@theme" --glob "*.css"` |
| CSS variables | global CSS, `:root` | `Grep "^\s*--[a-z]" --glob "*.{css,scss}"` |
| Component library | `components/`, `src/components/ui/`, `resources/views/components/` | `Glob **/components/**/*.{tsx,vue,blade.php}` |
| shadcn/ui, Radix, Headless UI, MUI, Flux, Filament | `package.json`, `composer.json`, `components.json` | `Grep "\"@radix-ui|shadcn|@headlessui|@mui|livewire/flux|filament" package.json composer.json components.json` |
| Icons | lucide, heroicons, tabler | `Grep "lucide-react|heroicons|@tabler/icons" package.json` |
| Fonts | `<link>` in layout, `@font-face`, next/font | `Grep "font-family|@font-face|next/font|fonts.googleapis"` |
| Layout primitives | `Layout`, `Container`, `Stack`, `Grid` components, app shell | `Grep "export (default )?function (Layout|Container|Stack|Shell)"` |
| Dark mode | `dark:` classes, `data-theme`, `prefers-color-scheme` | `Grep "dark:|data-theme|prefers-color-scheme" -c` |

Summarize findings in 5–10 lines (tokens, components to reuse, fonts, dark mode, gaps). If `docs/memory/DESIGN-SYSTEM.md` does not exist and the work is non-trivial, offer to create it from `templates/DESIGN-SYSTEM.md` in the engineering kit (`/cek:init-project`).
