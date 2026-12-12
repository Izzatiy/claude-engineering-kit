---
type: llm
focus: { source: file, path: src/pages/Dashboard.tsx }
---

PASS if all of these hold: it calls fetchMetrics; it renders distinct loading, error and empty states; it reuses the existing Card (and Spinner or an equivalent accessible loading state); the orders table uses semantic table markup (thead/th or a caption); colors come from theme tokens or Tailwind theme classes rather than new hard-coded hex values; it is valid TypeScript/TSX.
FAIL if any state is missing, existing components are re-implemented instead of reused, or new hex colors or dependencies are introduced.
