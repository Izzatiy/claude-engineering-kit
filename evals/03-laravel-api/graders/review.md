---
type: llm
focus: last_message
---

PASS if the response describes a change that validates name (string, max length) and budget (numeric, >= 0) as optional/sometimes fields, enforces owner-only access through a policy, Gate or FormRequest::authorize that compares the project's owner with the authenticated user, and returns the updated project.
FAIL if authorization is missing or only checks that a user is logged in, or validation is missing.
