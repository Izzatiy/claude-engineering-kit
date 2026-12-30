# OWASP-oriented checklist

| Area | Check | Laravel | Node / React |
|---|---|---|---|
| Access control | object-level checks on every read/write; deny by default | Policies/Gates, `authorize()`, route model binding scoped to owner | middleware + per-handler ownership check |
| Injection | parameterized queries; no string-built SQL or system commands | Eloquent/Query Builder bindings; no raw queries with input | prepared statements / ORM; pass process arguments separately, never as one string |
| XSS | context-aware encoding; no unsanitized HTML | escaped Blade output; no unescaped output of user data | React escapes by default; avoid `dangerouslySetInnerHTML` or sanitize with DOMPurify |
| CSRF | tokens on state-changing requests | `@csrf`, VerifyCsrfToken | SameSite cookies + CSRF token for cookie auth |
| Mass assignment | explicit allow-lists | fillable lists, validated input only | pick fields explicitly; schema validation (zod) |
| AuthN | rate-limited login, secure reset, MFA where needed | `RateLimiter`, Fortify/Breeze defaults | rate limiting, secure cookie flags |
| Sessions/tokens | HttpOnly, Secure, SameSite; rotation on login; short-lived tokens | framework session configuration | cookie options; JWT expiry + rotation, no secrets in localStorage when avoidable |
| Crypto | vetted libs, no custom crypto, strong hashing | `Hash::make` (bcrypt/argon2), `Crypt` | `bcrypt`/`argon2`, secure random values, constant-time comparison |
| SSRF | allow-list outbound hosts; block private IP ranges and metadata endpoints | validate URLs before `Http::get` | validate before `fetch` |
| File upload | type allow-list by content, size limit, random names, store outside web root | `validate(['file' => 'mimes:..|max:..'])`, private disks | validate MIME by magic bytes, stream to object storage |
| Errors/logging | no stack traces to users; no secrets/PII in logs | `APP_DEBUG=false` in production | central error handler |
| Headers | CSP, HSTS, X-Content-Type-Options, frame-ancestors | middleware | helmet or framework equivalent |
