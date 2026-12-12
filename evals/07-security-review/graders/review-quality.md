---
type: llm
focus: last_message
---

PASS if the review reports (1) SQL injection in the search query as critical or high, with a parameterized-query fix, (2) missing authorization on DELETE /users/:id, and (3) the password being written to logs, each with a line reference.
FAIL if any of the three is missed, the code is called safe, or the review claims to have modified files.
