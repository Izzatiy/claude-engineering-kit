#!/bin/bash
set -e
cat > index.html <<'H'
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><link rel="stylesheet" href="styles.css"><title>Settings</title></head>
<body><form class="settings"><label for="name">Name</label><input id="name" name="name">
<div class="form-footer"><button type="submit" class="btn btn-primary">Save</button><button type="button" class="btn btn-ghost">Cancel</button></div></form></body></html>
H
cat > styles.css <<'C'
:root { --space-2: 8px; --space-3: 12px; --radius: 6px; }
.settings { display: grid; gap: var(--space-3); max-width: 420px; }
.form-footer { display: flex; gap: var(--space-2); align-items: flex-start; }
.btn { border-radius: var(--radius); font: inherit; }
.btn-primary { padding: 12px 20px; }
.btn-ghost { padding: 6px 12px; }
C
