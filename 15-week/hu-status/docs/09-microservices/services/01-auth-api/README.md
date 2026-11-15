# synkro-auth-api

> Real SynkroTech service record, Week 12 — 2026-10-25.
> Component delivery is distinct from an accepted/deployed full platform.

---

## Responsibility

Own internal user identity, credentials, refresh/logout, ADMIN-only registration/creation audit, a bounded ADMIN user search (HU-AUTH-18/#297) and scoped SERVICE-token issuance.

---

## Location in the architecture

| Field | Value |
|-------|-------|
| Number in catalog | 01 |
| Local port | 8080 internal; internal service ports are not localhost bindings |
| Repository | [synkro-auth-api](https://github.com/code-corhuila/synkro-auth-api) |
| Frozen inspected main | [e3ea374fbfb428e2583b5a776295e60b0e229696](https://github.com/code-corhuila/synkro-auth-api/commit/e3ea374fbfb428e2583b5a776295e60b0e229696) |
| Owner team | Development team, as recorded in domain-map.md and context contacts; no fixed domain service owner is invented |
| Coordination / contact | [AsolanoT](https://github.com/AsolanoT), existing technical lead and DOCS-97 assignee; JordanRG420 requested peer reviewer. This is not a fabricated review or staffed on-call assignment |
| DB engine | PostgreSQL auth_schema / auth_app |
| Communicates with | No domain HTTP calls |
| Consumed by | Gateway, Auth Login through Host transport; authorized operators for InitialAdminCli |
| Status | Delivered v2.0.0 component; not full-root deployment/acceptance |

---

## Responsibilities (what this service DOES)

Login/refresh/logout, known-ID user/token lookup, bounded ADMIN user search, ADMIN registration and initial ADMIN CLI; only Auth owns the private signing key.

## Out of scope (what it does NOT do)

This service owns only its documented responsibility/store; it does not write another domain store or introduce another business context. No broker/event contract is adopted. See [consequences and unresolved implementation](decisions.md#consequences-and-unresolved-implementation) for the service-specific gaps; the [runbook](runbook.md) gives the applicable operational actions.

---

## How to run it locally

Use [Local setup](../../../10-devops/local-setup.md) against the exact [release/candidate lock](../../../10-devops/releases/2.0.0.md), protected inputs, owning migrations and initial ADMIN procedure. PostgreSQL Infra main/qa/develop now contain the promoted composition. Use the exact reviewed root and immutable owner pins from the [current acceptance/merge audit](../../../15-project-control/infra-final-acceptance-2026-11-02.md), rather than an arbitrary all-main checkout. From that reviewed root:

```bash
python scripts/synkro.py up dev
python scripts/synkro.py status dev
docker ps --filter label=com.docker.compose.project=synkro-dev --filter label=com.docker.compose.service=synkro-auth-api --format '{{.ID}} {{.Status}}'
```

These are supported candidate operation/status commands, not executions performed by this documentation change. status checks the selected engine; container state alone is not synkro-auth-api business acceptance. The [runbook](runbook.md) gives diagnostic context and recovery boundaries.

---

## Related documents

- [Data model](data-model.md), [events](events.md), [decisions](decisions.md), [runbook](runbook.md)
- [Public contract](../../../07-api/contracts/openapi/synkro-auth-api.yaml)
- [Domain map](../../../02-domain/domain-map.md), [canonical data](../../../06-data/models.md), [catalog](../../service-catalog.md)
- [Navigation and portal scope](../../../12-ux-ui/navigation-map.md), [release evidence](../../../10-devops/releases/2.0.0.md)

## AUTH-19 candidate

Auth API #44 implements POST /api/v1/auth/users/{id}/password-reset under Accepted ADR-021, using the owning DB's
V018–V026 from DB #27. Portal #23 consumes it. Authorization precedes body decoding and replay lookup; the JDBC
adapter owns the single atomic reset/audit/receipt transaction and shared per-user lock. The private receipt is never
returned. See the [OpenAPI contract](../../../07-api/contracts/openapi/synkro-auth-api.yaml) and
[daily cleanup procedure](../../../10-devops/local-setup.md#auth-19-receipt-cleanup). DB #27 is integrated in develop;
API #44 pins that merge and passed affected verification. API #44 and Portal #23 are integrated in develop. See the [post-merge record](../../../15-project-control/documentation-verification.md#auth-19-db-integration-and-api-reference--2026-11-11).
