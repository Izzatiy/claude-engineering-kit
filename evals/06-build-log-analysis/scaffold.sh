#!/bin/bash
set -e
mkdir -p src/lib
echo 'export const formatMoney = (n: number) => n.toFixed(2);' > src/lib/currency.ts
{
  for i in $(seq 1 2200); do echo "[build] transforming src/components/Widget$i.tsx (${i}ms)"; done
  echo "src/pages/Checkout.tsx(3,29): error TS2307: Cannot find module '@/lib/money' or its corresponding type declarations."
  for i in $(seq 2201 4200); do echo "[build] transforming src/components/Panel$i.tsx (${i}ms)"; done
  for i in $(seq 1 16); do echo "src/pages/Checkout.tsx($((40+i)),12): error TS2304: Cannot find name 'formatMoney'."; done
  echo "Found 17 errors in 1 file."
  echo "Error: Process completed with exit code 2."
} > ci.log
