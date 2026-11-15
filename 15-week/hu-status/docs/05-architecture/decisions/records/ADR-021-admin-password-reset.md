# ADR-021 — ADMIN Password Reset: Endpoint, Request Replay and Audit

| Field | Value |
|---|---|
| **ID** | ADR-021 |
| **Proposal date** | 2026-11-10 |
| **Status** | Proposed |
| **Acceptance evidence** | None yet. The HU owner's 2026-11-10 policy answers on HU-AUTH-19 / #306 ([comment](https://github.com/code-corhuila/synkro-docs/issues/306#issuecomment-6783221914)) are inputs to this record, not its acceptance. Acceptance is recorded only when an explicit decision exists, and it is not an individual GitHub review, a CI result, a merge or an implementation claim. |
| **Authors** | Angel Gustavo Solano Trujillo — HU-ARQ-31 owner |
| **Reviewers** | Requested: Sergio Andrés Ordóñez Díaz, Fredman Santiago Plazas Artunduaga. Main publication requires the approval of `ariel5253` (CODEOWNERS). No approval is claimed. |
| **Modifies** | ADR-004 Decision 6 (endpoint register) and Decision 7 (Auth endpoints), **extended only**: one endpoint is added and no existing endpoint changes |
| **Builds on** | ADR-014 (ADMIN-only operations and atomic audit), ADR-017 (stateless-JWT boundary), ADR-016 (Host session and operation recovery), ADR-006 (local token validation), ADR-009 (shared PostgreSQL, schema per domain) |
| **Traced to** | HU-ARQ-31 / #309; HU-AUTH-19 / #306; FR-010; NFR-004/006/009 |

---

## Context

An ADMIN has no way to restore a user's access: the Auth contract has registration, login, refresh, logout, lookup, search and service tokens, and `security-policy.md` states that no password-change endpoint is implemented. HU-AUTH-19 / #306 adds one administrative operation. [ADR-004](ADR-004-api-contract-extensions.md) is Accepted and immutable, and its Decision 6 says that adding an endpoint later requires a new ADR, so this operation needs a record before it can be presented as architecture-backed. [ADR-019](ADR-019-customer-search-and-reactivation.md) extended the same register for Customers; this record extends it for Auth.

**What the delivered Auth code does today** (inspected on `synkro-auth-api` `develop` at `eeb4cf3` and `synkro-auth-db` `develop` at `8a8deb6`; reported runtime results are not evidence for this record):

- Passwords are hashed through the `PasswordHasher` port with bcrypt cost 12. The policy is 8 characters minimum and 72 bytes (UTF-8) maximum, enforced by the registration validator that the initial-administrator command also reuses.
- Login and refresh both require `active = true`. Refresh rows are deactivated, never deleted; `revokeAllOf(owner)` runs in its own transaction under a per-owner advisory lock that rotation also takes.
- `user_creation_audit` (V014–V017) is single-purpose: `outcome` is fixed to `SUCCESS`, `created_user_id` is `UNIQUE`, and `operation` is a closed set of two creation operations. `auth_app` has `SELECT` and `INSERT` on it only.
- `idempotency_key` has a global primary key and `resource_type IN ('USER','SERVICE_TOKEN')`.
- Person access JWTs are stateless and are not revoked by refresh-row changes ([ADR-017](ADR-017-refresh-reuse-and-jwt-revocation-boundaries.md)). That record also says password-change refresh invalidation stays a security requirement if such a flow is introduced, and that administrator recovery remains TD-009.

**Owner policy inputs** (HU owner, 2026-11-10, recorded on #306): the ADMIN types the new password; no first-login change; inactive targets are rejected; an ADMIN may reset only non-ADMIN users; all active refresh credentials of the target are revoked in the same transaction; issued person JWTs stay valid until expiry; and the operation requires an `Idempotency-Key` with the retry conditions detailed in Decisions 5 and 6.

**Constraints:**

- The error catalog is closed ([`07-api/guidelines.md`](../../../07-api/guidelines.md)): no new code and no `409`; a domain rule is `422 BUSINESS_RULE_VIOLATION`. `204` is not used.
- The gateway already routes `/api/v1/auth/` as a protected prefix, so no gateway change is part of this record.
- The actor identity comes only from the validated access token, never from a header or a body field.
- Auth owns `auth_schema`; migrations belong to `synkro-auth-db` and are additive. No password, password hash, token or request body appears in a log, trace, audit record or shared evidence.
- Accepted ADR files stay unchanged.

**Out of scope:** public or e-mail recovery, a self-service password change, forced change at next login, role or `active` management, immediate JWT revocation, an administrator-recovery procedure (TD-009) and any Host change.

---

## Decision 1 — Route and contract

### Options

**A — `POST /api/v1/auth/users/{id}/password-reset`.** An administrative action on a known user, with the secret in the body.
- **Pros:** names exactly one act, so authorization, audit and tests cover one surface; creates no general user-update contract.
- **Cons:** a verb-like segment in an otherwise resource-style API.

**B — `PUT /api/v1/auth/users/{id}/password`.** Replace a password sub-resource.
- **Pros:** resource-style.
- **Cons:** `PUT` suggests an idempotent replacement of a readable value, while this operation also revokes sessions and appends an audit record; the password is write-only and cannot be read back.

**C — `PATCH /api/v1/auth/users/{id}` with a password field.**
- **Pros:** no new path.
- **Cons:** needs a general user-update contract that would also expose `role` and `active` and widen this story into role administration.

### Decision

**Option A.**

```
POST /api/v1/auth/users/{id}/password-reset
Authorization: Bearer <access token of a human ADMIN>
Idempotency-Key: <8 to 128 characters>            required
Content-Type: application/json

{ "newPassword": "<8 characters to 72 UTF-8 bytes>", "confirmPassword": "<equal to newPassword>" }
```

`200` with `Cache-Control: no-store`:

```json
{ "userId": "<uuid>", "passwordResetAt": "<RFC 3339 UTC>" }
```

The response never contains a password, a hash or a token. A replay returns the same body, with the `passwordResetAt` of the first execution.

**Check order** (the use case; nothing below runs before the step above it passes):

1. Missing or invalid token → `401 UNAUTHORIZED` (security chain).
2. A service token or a caller without the human `ADMIN` role → `403 FORBIDDEN`.
3. The caller's account must exist and be active, else `403 FORBIDDEN` with a generic message. This is stricter than registration, which only checks that the account exists.
4. Input validation → `400 VALIDATION_ERROR` naming the field and never repeating a value: malformed `id`, missing or out-of-range `Idempotency-Key`, `newPassword` outside the policy, `confirmPassword` different from `newPassword`.
5. **Replay lookup** for (caller, key) — Decision 5. Authorization has already passed, so no unauthorized caller can learn anything about a key.
6. Target eligibility — Decision 2.
7. The atomic unit — Decision 4.

**Errors** (closed catalog):

| Status | Code | When |
|---|---|---|
| 400 | `VALIDATION_ERROR` | step 4 |
| 401 | `UNAUTHORIZED` | no or invalid credentials |
| 403 | `FORBIDDEN` | non-ADMIN, service token, caller account absent or inactive |
| 404 | `NOT_FOUND` | the target does not exist |
| 422 | `BUSINESS_RULE_VIOLATION` | target is an ADMIN (including the caller), target is inactive, or the key was used with a different request |
| 500 | `INTERNAL_ERROR` | persistence failure; the outcome is **uncertain**, see Decision 6 |

### Dominant criterion

**Keep the operation narrow**, so that authorization, audit and tests cover exactly one administrative act and no general user-update surface appears.

### Accepted cost

- One more endpoint to secure, in `synkro-auth-api`, restricted to `ADMIN`.
- A verb-like path next to resource-style ones.

---

## Decision 2 — Who may reset whom

### Options

**A — Only active non-ADMIN targets** (`SALESPERSON`, `INVENTORY`). Any ADMIN target, including the caller, is rejected.
- **Pros:** the operation can never change an administrator account, so it cannot take over a peer or reduce the set of usable administrators; the last usable ADMIN is protected by construction.
- **Cons:** an ADMIN who forgets or compromises their own password has no recovery through this feature.

**B — Any active user except the caller.**
- **Pros:** an ADMIN can recover another ADMIN.
- **Cons:** any ADMIN can take over a peer account; the audit records it but does not prevent it.

**C — Any user, including the caller and inactive accounts.**
- **Pros:** the broadest recovery.
- **Cons:** a mistyped self-reset by the only ADMIN leaves no usable administrator and no recovery procedure; an inactive account silently receives a credential for a future reactivation.

### Decision

**Option A.** The target must exist (`404`), must not be an `ADMIN` (`422`, field `id`) and must be active (`422`, field `id`). The same conditions are enforced again inside the atomic unit (`WHERE active AND role <> 'ADMIN'`), so a target that changes between the check and the write cannot be reset. Because the target can never be an ADMIN, a caller resetting themselves is rejected by the same rule.

### Dominant criterion

**An administrative reset must never create, take over or remove a usable administrator**, because no recovery path exists yet (TD-009).

### Accepted cost

- TD-009 stays open and unsolved: this feature is not an administrator-recovery path, and `InitialAdminCli` is not one either ([ADR-014](ADR-014-admin-only-registration-and-initial-administrator.md), [ADR-017](ADR-017-refresh-reuse-and-jwt-revocation-boundaries.md)).
- Resetting an inactive user is refused until a reactivation path exists; no endpoint reactivates users today.

---

## Decision 3 — Effect on refresh credentials and issued JWTs

### Options

**A — Revoke the target's refresh credentials in the same transaction; leave issued access JWTs to expire (ADR-017).**
- **Pros:** satisfies the password-change refresh invalidation that ADR-017 leaves as a requirement; needs no change in any receiving service.
- **Cons:** an access JWT already issued stays usable until its own expiry.

**B — Do not touch sessions.**
- **Pros:** a simpler transaction.
- **Cons:** a compromised password keeps renewing sessions for up to seven days after the reset.

**C — Revoke refresh credentials and also invalidate issued JWTs immediately** (per-subject token version, denylist or introspection).
- **Pros:** closes the residual window.
- **Cons:** a new mechanism in every receiving service, new availability and propagation behavior, and a decision that reopens ADR-006 and ADR-017 (ADR-017 Option B). It is not part of this record.

### Decision

**Option A.** Inside the atomic unit (Decision 4), every refresh row of the target with `active = true` is set to `active = false` under the same per-owner advisory lock that rotation uses, so a rotation in flight cannot keep a replacement alive. Rows are not deleted. Already-issued person JWTs remain valid until their expiry (one hour nominal plus the documented clock-skew allowance). **No immediate revocation is claimed or implemented.**

### Dominant criterion

**Every revocation claim must match an enforcement mechanism that the system owns and can test** (the criterion of ADR-017).

### Accepted cost

- A target's current access JWT stays usable until it expires. The Host renews 60 seconds before expiry ([ADR-016](ADR-016-host-session-renewal-and-operation-recovery.md)); that renewal then fails, so the target's session ends at the next renewal, at most about one hour after the reset.
- Revoked rows are `active = false` and unexpired, which is the shape ADR-017 treats as a known used credential. If a stale device later presents an old refresh credential, existing reuse detection returns `401` and invalidates **all** active refresh rows of that owner, including a session the target opened after the reset. This is the same behavior logout already has; distinguishing "revoked by reset" from "used" would need a state column on `refresh_token` and is not adopted.
- A login that verified the old password just before the commit and stores its refresh credential just after it leaves one refresh credential obtained with the retired password. The window is one bcrypt verification; closing it would need a credential-version check at issuance, which is not adopted.

---

## Decision 4 — Atomic unit and audit storage

### Options

**A — A dedicated append-only success-audit table, written in the same transaction as the password change and the revocation.** Denials and failures go to the security log, as in ADR-014 Option B.
- **Pros:** a committed password change cannot lack its attribution or its revocation; the creation-attribution table is untouched.
- **Cons:** a new table, migrations, grants and tests; an audit-persistence failure blocks the reset.

**B — Reuse `user_creation_audit`.**
- **Pros:** no new table.
- **Cons:** it would need `outcome`, `operation` and the one-row-per-user uniqueness relaxed, which weakens the constraints that make creation attribution unambiguous.

**C — Log-only audit.**
- **Pros:** no table.
- **Cons:** the log line and the password update cannot commit together (rejected by ADR-014 Option C for the same reason).

### Decision

**Option A.** One new table in `synkro-auth-db`, by additive migrations, in the order and style of V014–V017:

`auth_schema.password_reset_audit`

| Column | Rule |
|---|---|
| `audit_id` | `uuid`, primary key, generated by Auth (no default) |
| `operation` | `text`, `CHECK (operation = 'PASSWORD_RESET')` |
| `actor_user_id` | `uuid NOT NULL`, the ADMIN from the validated token |
| `target_user_id` | `uuid NOT NULL` |
| `idempotency_key` | `text NOT NULL`, 8 to 128 characters |
| `outcome` | `text`, `CHECK (outcome = 'SUCCESS')`: failures create no row |
| `occurred_at` | `timestamptz NOT NULL` |
| `correlation_id` | `text NOT NULL`, not empty |
| — | `UNIQUE (actor_user_id, idempotency_key)` |

Both user columns are foreign keys to `system_user` with `ON DELETE RESTRICT`, each in its own migration with its own index; `auth_app` gets `SELECT` and `INSERT` only, `auth_reader` gets `SELECT`, nobody gets `UPDATE`, `DELETE` or `TRUNCATE`; every `V` has its `U`. The table holds no password, hash, token or request body.

The unit runs on **one connection in one transaction at `READ COMMITTED`**, owned by the persistence adapter (the use case never holds a transaction type):

1. `INSERT` the audit row `ON CONFLICT (actor_user_id, idempotency_key) DO NOTHING`. Zero rows means the key is already recorded: nothing else is written and the existing record is returned (Decision 5).
2. Take the per-owner advisory lock of the target (the existing refresh-token lock).
3. `UPDATE system_user SET password_hash = ? WHERE user_id = ? AND active AND role <> 'ADMIN'`. Zero rows rolls everything back.
4. `UPDATE refresh_token SET active = false WHERE user_id = ? AND active`.

The new hash is computed **before** the transaction, so locks are not held during the bcrypt work. Any failure rolls back all four steps: no key, no audit row, no new password, no revocation. The key record **is** the audit row, so a key can never be marked complete without its effects. Rejected and failed attempts are recorded by the component that detects them, in the security log (`synkro.auth.security`), with correlation id, caller, reason and, when it parsed as a UUID, the target id; never a password or body.

### Dominant criterion

**Attributable and atomic**: the password change, the revocation, the audit and the key commit together or not at all, without altering the creation-attribution guarantees.

### Accepted cost

- One table, four migrations, grants, rollbacks and CI assertions, plus retention and access handling for records that contain user identifiers.
- A failure to persist the audit blocks the reset.
- Rejected attempts depend on security logging outside the transaction; losing those logs is an observability incident (as in ADR-014).
- `synkro-auth-api` CI pins `AUTH_DB_REF`, so the database change must be integrated before the API change.

---

## Decision 5 — Request replay and equivalence

The owner required: the key is bound to the actor, the operation and the request; an actor can never query or repeat another actor's operation; the same key with an equivalent request answers `200` with no new effect; a different request answers `422`; concurrent requests with one key execute once; and equivalence must not store the plaintext password, a request body or an unprotected fast hash that allows offline guessing.

### Options

**A — Verify the submitted password against the target's current bcrypt hash.** The key record is the audit row, scoped to the actor and storing the target id.
- **Pros:** creates no new password-derived data at rest and no new key to manage; costs exactly what a login verification costs; the offline-guessing surface stays the one `system_user.password_hash` that already exists.
- **Cons:** equivalence means "the credential now stored equals the submitted password"; if the target's password changed again after the first execution, a replay of the older key is refused.

**B — A keyed fingerprint**, for example HMAC-SHA-256 over (actor, operation, target, password) with a server-side secret.
- **Pros:** independent of later password changes.
- **Cons:** a new secret to provision, protect and rotate (an Infra and ADR-012 change; rotation breaks replay of older keys); a fast hash, so whoever obtains both the database and the key can test passwords offline at high speed.

**C — Store a second slow salted hash of the request** (bcrypt or Argon2) in the record.
- **Pros:** independent of later changes; no server secret.
- **Cons:** an extra password-equivalent hash per reset, kept forever in an append-only table, which retains verifiable hashes of retired passwords; two slow hashes per request.

### Decision

**Option A.** The record is scoped to **(actor, key)**: the unique constraint is `(actor_user_id, idempotency_key)`, so a key used by another actor is simply unknown to the caller. There is no cross-actor read, no collision and no existence signal. The `operation` column and the dedicated table bind the key to this operation; keys of registration and service tokens live in other tables. The target is bound by `target_user_id`; the password is bound by Option A's verification.

Flow, after Decision 1 steps 1 to 4:

- No record for (caller, key): execute the atomic unit.
- A record exists: it is **equivalent** only if its `target_user_id` equals the path `id` **and** `PasswordHasher.matches(newPassword, target's current hash)` is true. Equivalent → `200` with the original body and **no** password change, revocation or audit row. Otherwise → `422 BUSINESS_RULE_VIOLATION`, field `Idempotency-Key`, with no effect.
- Two concurrent requests with one key: the unique-index claim in step 1 of the atomic unit blocks the second until the first commits or rolls back. If the first commits, the second sees the record and takes the replay branch; if it rolls back, the second executes. One effective execution either way.
- A replay never re-evaluates target eligibility and never touches sessions, so a replay sent after the target opened a new session leaves that session untouched.

**Key handling:** none is introduced. The bcrypt salt is embedded in the stored hash, the cost stays the policy value of 12, and the comparison is the library's constant-time check. There is no pepper, no HMAC key and no rotation procedure.

### Dominant criterion

**Introduce no new password-derived material at rest and no new key to manage.** Equivalence reuses the exact verification the system already performs, so replay safety does not widen what an attacker with database access can test.

### Accepted cost

- A replay of an older key after the target's password changed again answers `422`, although that key's request was once honored. It is conservative and has no effect.
- Each replay costs one bcrypt verification.
- Equivalence is judged against the stored credential, not against a stored copy of the first request.
- Concurrent requests with **different** keys for the same target are not replays: they are serialized by the per-owner lock, both are audited, the last commit defines the password, and the second revocation also revokes any credential created in between.

---

## Decision 6 — Portal confirmation, uncertain outcome and in-memory intent

### Options

**A — Explicit confirmation, a retained in-memory intent and manual same-key retry.**
- **Pros:** the person sees the target before anything is sent; a lost response can be resolved without a second effect; the secret never reaches browser storage.
- **Cons:** a reload or logout loses the intent.

**B — Persist the intent in `sessionStorage`** to survive a reload.
- **Pros:** retry survives a reload.
- **Cons:** a password at rest in browser storage, readable by any script in the origin; rejected by the secrecy rules.

**C — Keep no intent; every submit uses a new key.**
- **Pros:** no retained secret.
- **Cons:** a retried unknown outcome becomes a second reset, a second revocation and a second audit row.

### Decision

**Option A.**

- **Entry point:** a "Restablecer contraseña" action inside the authenticated Users administration (directory row and user profile), for an active non-ADMIN user. No button exists on the public login screen. The API remains authoritative; the UI only avoids offering a guaranteed rejection.
- **Unambiguous target:** the confirmation panel (inline, never a modal) names the user (name, e-mail, role and id) before and during confirmation.
- **Confirmation:** the person types and confirms the password (show/hide control, accessible labels and errors), then must confirm explicitly on a step that repeats the target and states the effects: the user's renewable sessions end, access tokens already issued may remain valid until they expire (about one hour), and the password must be handed over through a channel outside the application.
- **Pending:** controls are disabled and a synchronous guard rejects a second submit.
- **Uncertain outcome** (timeout, lost response, network error or `500`): the Portal says **"No se pudo confirmar el resultado."** It does not claim that the operation failed or that nothing changed. It offers only a manual retry with the **same key and the same request**; it never creates another intent on its own. Discarding is a separate action that clears the secret and states that the earlier attempt cannot be confirmed.
- **In-memory only:** the intent (key, target, password) lives in RAM, bound to the real subject and Host `sessionId` it was created under, and is retired when that identity changes, on logout, on cancel and on success. It is never written to `sessionStorage`, `localStorage`, the URL, logs or the console.
- **Limit, stated to the person:** after a reload, a logout or any loss of that state the Portal cannot confirm or resend the earlier operation, and it never rebuilds it automatically. Any later reset needs a new explicit confirmation and a new key. **A login attempt is never used as automatic reconciliation and the target's credentials are never requested.**

### Dominant criterion

**Resolve uncertainty without replaying a secret blindly or persisting it**, in line with the in-memory registration intent of HU-AUTH-16 and the recovery rules of ADR-016.

### Accepted cost

- A reload or logout in the middle of an uncertain attempt leaves its outcome unresolved from the Portal; the ADMIN must open a fresh confirmation, which may repeat a reset that had already been applied.
- XSS can still read in-memory state of the page; the in-memory rule narrows exposure, it is not a boundary.

---

## Consequences

**What changes in the system:**

- `synkro-auth-api` gains one ADMIN-only endpoint, a use case, a persistence port and a JDBC adapter that owns the transaction.
- `synkro-auth-db` gains one table by four additive migrations, with grants and rollbacks.
- `synkro-auth-portal` gains a reset action, form, confirmation and an in-memory intent inside Users administration.
- The Host and the gateway do not change.

**What must be watched:**

- Any reset path that skips the ADMIN rule, the target rules or the atomic unit.
- The reuse-detection interaction and the login-in-flight window of Decision 3.
- Logs, traces, audit rows or evidence that contain a password.
- Loss of the security logs that carry rejected attempts.
- A requirement for immediate JWT invalidation, a recovery path for administrators (TD-009), forced password change or a self-service change reopens this record through a new ADR.

**Implementation scenarios that must pass before the operation is reported as delivered** (tests precede production code, and planned verification is not completed evidence):

- An authorized ADMIN resets an active SALESPERSON and an active INVENTORY user; the old password stops authenticating and the new one authenticates; other users are unchanged.
- Anonymous or invalid credentials → `401`; SALESPERSON, INVENTORY and SERVICE called directly → `403`; none of them changes a password or an audit row.
- Unknown target → `404`; ADMIN target, self and inactive target → `422`; invalid password, mismatched confirmation, malformed id and missing key → `400`; none leaves a partial mutation.
- The target's active refresh credentials are revoked; its issued access JWT is not claimed revoked.
- Audit failure and persistence failure leave no password change, no revocation and no key.
- Same key and equivalent request → `200`, no second audit row, no new revocation; same key with another password or target → `422`; another actor's key is unknown to the caller; two concurrent same-key requests execute once.
- Response lost after commit, and failure before commit, resolved by a same-key retry; a replay after the target opened a new session does not revoke it.
- No password, hash or body in logs, audit rows, error bodies, URLs or browser storage.

---

## Affected documents

This record is the only file of this PR besides the register. Its downstream documents are updated later, with actual evidence, in the existing consolidation (HU-DOCS-98 / Docs PR #300), not here.

| Document | Required change |
|----------|-----------------|
| [ADR register](../README.md) | Add ADR-021 as `Proposed`; mark ADR-004 Decisions 6/7 as extended. ADR-004 itself is **not** edited |
| `07-api/contracts/openapi/synkro-auth-api.yaml` | Add the operation of Decision 1 once implemented and verified |
| `07-api/authentication.md`, `00-governance/security-policy.md` | Replace "no implemented password-change endpoint" with the reset and the credential effects of Decision 3 |
| `06-data/models.md`, `06-data/data-dictionary.md` | Specify `password_reset_audit` |
| `02-domain/entities-and-rules.md` | Add the target rules of Decision 2 |
| `11-quality/testing-strategy.md`, `04-requirements/traceability-matrix.md` | Planned scenarios, then actual test references |
| `12-ux-ui/navigation-map.md`, `12-ux-ui/wireframes.md` | The reset action in Users administration |
| `15-project-control/technical-backlog.md` | TD-009 remains pending and unchanged |

---

## Immutability rule

While this ADR is `Proposed` it can be edited. Once it is `Accepted` it is not edited; any change is a new ADR that names this one, and the sections it replaces, in its **Modifies** field.

---

## References

- [ADR-004](ADR-004-api-contract-extensions.md) Decisions 6 and 7; [ADR-006](ADR-006-token-validation-per-service.md); [ADR-009](ADR-009-shared-instance-schema-per-domain.md); [ADR-014](ADR-014-admin-only-registration-and-initial-administrator.md); [ADR-016](ADR-016-host-session-renewal-and-operation-recovery.md); [ADR-017](ADR-017-refresh-reuse-and-jwt-revocation-boundaries.md); [ADR-019](ADR-019-customer-search-and-reactivation.md) (precedent for extending the ADR-004 register).
- [HU-ARQ-31 / #309](https://github.com/code-corhuila/synkro-docs/issues/309); [HU-AUTH-19 / #306](https://github.com/code-corhuila/synkro-docs/issues/306).
- [Error catalog and conventions](../../../07-api/guidelines.md); [security rules](../../../00-governance/security-rules.md).
