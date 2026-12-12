#!/bin/bash
set -e
mkdir -p src/components/ui src/api src/pages
cat > package.json <<'J'
{ "name": "shop-admin", "private": true, "type": "module",
  "scripts": { "dev": "vite", "build": "tsc -b && vite build", "test": "vitest run" },
  "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" },
  "devDependencies": { "typescript": "^5.6.0", "vite": "^6.0.0", "tailwindcss": "^4.0.0", "vitest": "^3.0.0" } }
J
cat > src/index.css <<'C'
@import "tailwindcss";
@theme { --color-brand-600: #4f46e5; --color-surface: #ffffff; --color-muted: #6b7280; --color-danger-600: #dc2626; --radius-card: 0.75rem; }
C
cat > src/components/ui/Card.tsx <<'T'
import type { ReactNode } from "react";
export function Card({ title, children }: { title: string; children: ReactNode }) {
  return (<section className="rounded-[--radius-card] bg-surface p-4 shadow-sm"><h2 className="text-sm text-muted">{title}</h2>{children}</section>);
}
T
cat > src/components/ui/Spinner.tsx <<'T'
export function Spinner({ label = "Loading" }: { label?: string }) {
  return <div role="status" aria-live="polite" className="animate-pulse text-muted">{label}…</div>;
}
T
cat > src/api/metrics.ts <<'T'
export type Kpi = { id: "revenue" | "orders" | "aov" | "refunds"; label: string; value: number; deltaPct: number };
export type Order = { id: string; customer: string; total: number; status: "paid" | "refunded" | "pending"; createdAt: string };
export async function fetchMetrics(): Promise<{ kpis: Kpi[]; recentOrders: Order[] }> {
  const res = await fetch("/api/metrics");
  if (!res.ok) throw new Error(`metrics ${res.status}`);
  return res.json();
}
T
cat > src/App.tsx <<'T'
export default function App() { return <main className="p-6">Admin</main>; }
T
