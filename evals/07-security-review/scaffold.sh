#!/bin/bash
set -e
mkdir -p src/routes
cat > src/routes/users.js <<'J'
const express = require("express");
const db = require("../db");
const router = express.Router();

router.get("/users/search", async (req, res) => {
  const rows = await db.query("SELECT id, email FROM users WHERE email LIKE '%" + req.query.q + "%'");
  res.json(rows);
});

router.delete("/users/:id", async (req, res) => {
  // any logged-in user can call this
  await db.query("DELETE FROM users WHERE id = $1", [req.params.id]);
  res.status(204).end();
});

router.post("/login", async (req, res) => {
  console.log("login attempt", req.body.email, req.body.password);
  res.json(await require("../auth").login(req.body.email, req.body.password));
});

module.exports = router;
J
